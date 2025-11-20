// background.js
// CyberGuard — Optimized Background Logic (2025 Updated)

/**************************************
 * STORAGE HELPERS
 **************************************/
function getStorage(keys) {
  return new Promise((resolve) => chrome.storage.local.get(keys, resolve));
}

function setStorage(obj) {
  return new Promise((resolve) => chrome.storage.local.set(obj, resolve));
}

/**************************************
 * INSTALL DEFAULTS
 **************************************/
chrome.runtime.onInstalled.addListener(async () => {
  await setStorage({
    apiBase: "http://localhost:8000",
    apiKey: "",
    mode: "standard",
    whitelist: [],
    telemetry: false,
    pause: false
  });

  console.log("CyberGuard installed and initialized");
});

/**************************************
 * REQUEST CACHE — AVOID DUPLICATE CALLS
 **************************************/
const recentCache = new Map(); // key -> {timestamp, response}
const CACHE_TTL = 1000 * 60 * 2; // 2 minutes

function cacheKeyFor(text, imageBase64, url) {
  const t = text ? text.slice(0, 400) : "";
  const img = imageBase64 ? imageBase64.slice(0, 400) : "";
  return `${t}::${img}::${url}`;
}

/**************************************
 * BACKEND FETCH HANDLER
 **************************************/
async function moderateFetch(apiBase, apiKey, mode, payload) {
  const base = apiBase.replace(/\/$/, "");

  const primary = `${base}/api/moderate/ad`;
  const fallback = `${base}/moderate/ad`;

  const headers = {
    "Content-Type": "application/json",
    "x-api-key": apiKey || "",
    "x-mode": mode || "standard"
  };

  async function doFetch(url) {
    const res = await fetch(url, {
      method: "POST",
      headers,
      body: JSON.stringify(payload),
      keepalive: true
    });

    if (!res.ok) {
      const msg = await res.text().catch(() => "");
      throw new Error(`HTTP ${res.status}: ${msg}`);
    }

    return res.json();
  }

  try {
    return await doFetch(primary);
  } catch (e1) {
    console.warn("Primary moderation endpoint failed:", e1);

    try {
      return await doFetch(fallback);
    } catch (e2) {
      console.warn("Fallback moderation endpoint failed:", e2);

      // Safe fallback
      return { label: "safe", confidence: 1.0 };
    }
  }
}

/**************************************
 * MAIN MODERATION FUNCTION
 **************************************/
async function moderate(text, imageBase64, url, signals) {
  const { apiBase, apiKey, mode } = await getStorage([
    "apiBase",
    "apiKey",
    "mode"
  ]);

  // --- PREVENT EMPTY REQUESTS (fixes 400 errors) ---
  const emptyText = !text || text.trim().length < 5;
  if (emptyText && !imageBase64) {
    return { label: "safe", confidence: 1.0 };
  }

  // --- CACHE CHECK ---
  const key = cacheKeyFor(text || "", imageBase64 || "", url);
  const now = Date.now();

  if (recentCache.has(key)) {
    const entry = recentCache.get(key);
    if (now - entry.timestamp < CACHE_TTL) {
      return entry.response;
    }
  }

  // --- CALL BACKEND ---
  try {
    const payload = {
      text: text || null,
      image_base64: imageBase64 || null,
      url: url || null,
      signals: signals || null
    };

    const result = await moderateFetch(apiBase, apiKey, mode, payload);
    recentCache.set(key, { timestamp: now, response: result });

    // Autoclean cache when too big
    if (recentCache.size > 2000) {
      const keys = Array.from(recentCache.keys()).slice(0, 400);
      keys.forEach((k) => recentCache.delete(k));
    }

    return result;
  } catch (err) {
    console.error("Moderation error:", err);
    return { label: "safe", confidence: 1.0 };
  }
}

/**************************************
 * CONTENT-SCRIPT MESSAGE LISTENER
 **************************************/
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type !== "CYBERGUARD_MODERATE") return;

  (async () => {
    try {
      const { pause, whitelist } = await getStorage(["pause", "whitelist"]);
      const url = msg.url || sender?.tab?.url || "";

      // --- EXTENSION PAUSED ---
      if (pause) {
        return sendResponse({ label: "safe", confidence: 1.0 });
      }

      // --- WHITELIST CHECK ---
      try {
        const hostname = new URL(url).hostname;
        if (whitelist.includes(hostname)) {
          return sendResponse({ label: "safe", confidence: 1.0 });
        }
      } catch (_) {}

      // --- SPECIAL CASE: YouTube Ad Nodes ---
      // YouTube ads are blocked in content.js without backend
      if (
        url.includes("youtube.com") &&
        (!msg.text || msg.text.trim().length < 5) &&
        !msg.imageBase64
      ) {
        return sendResponse({ label: "safe", confidence: 1.0 });
      }

      // --- MODERATION CALL ---
      const res = await moderate(
        msg.text || "",
        msg.imageBase64 || null,
        url,
        msg.signals || null
      );

      sendResponse(res);
    } catch (err) {
      console.error("CYBERGUARD_MODERATE error:", err);
      sendResponse({ label: "safe", confidence: 1.0 });
    }
  })();

  return true; // keep listener async
});
