// content.js
// CyberGuard content script — YouTube Ad Block + Movie Popup Block + AI Moderation

/**************************************
 * CONFIG
 **************************************/
const SCAN_INTERVAL = 5000;
const POPUP_HIDE_INTERVAL = 2000;
const MAX_TEXT_LENGTH = 1000;
const MIN_TEXT_LENGTH = 5;

/**************************************
 * HARD POPUP + REDIRECT BLOCKER (Movie-Site Level)
 **************************************/

// Freeze window.location to block forced redirects
try {
  Object.defineProperty(window, "location", {
    configurable: false,
    enumerable: true,
    writable: false,
    value: window.location
  });
} catch (_) {}

// Block redirect methods
["assign", "replace", "reload"].forEach(fn => {
  try {
    if (window.location[fn]) {
      window.location[fn] = function () {
        console.warn("CyberGuard blocked redirect:", fn);
      };
    }
  } catch (_) {}
});

// Block timed popup triggers
const originalSetTimeout = window.setTimeout;
window.setTimeout = function (fn, delay) {
  if (typeof fn === "string" && fn.includes("window.open")) {
    console.warn("CyberGuard blocked timed popup.");
    return;
  }
  return originalSetTimeout(fn, delay);
};

// Block malicious click hijackers
document.addEventListener(
  "click",
  (e) => {
    const target = e.target;

    // Inline JS popup triggers
    const onclick = target.getAttribute && target.getAttribute("onclick");
    if (onclick && /open\(|window\.open/.test(onclick)) {
      e.stopImmediatePropagation();
      e.preventDefault();
      console.warn("CyberGuard blocked onclick popup.");
    }

    // Overlay full-screen click traps
    if (target.id === "overlay" || target.classList.contains("overlay")) {
      e.stopImmediatePropagation();
      e.preventDefault();
      console.warn("CyberGuard blocked overlay popup.");
    }

    // Malicious redirect links
    if (
      target.tagName === "A" &&
      /(adclick|redirect|tracking|go\.php)/i.test(target.href)
    ) {
      e.stopImmediatePropagation();
      e.preventDefault();
      console.warn("CyberGuard blocked malicious redirect link.");
    }
  },
  true
);

// Block injected popup scripts
document.addEventListener(
  "DOMNodeInserted",
  (e) => {
    if (e.target.nodeType === 1 && e.target.tagName === "SCRIPT") {
      const txt = e.target.innerHTML || "";
      if (txt.includes("window.open") || txt.includes("onclick=")) {
        console.warn("CyberGuard removed popup script.");
        e.target.remove();
      }
    }
  },
  true
);

/**************************************
 * UTIL: safe attribute helpers
 **************************************/
function markHidden(el) {
  try {
    el.style.display = "none";
    el.setAttribute("data-cyberguard-hidden", "1");
  } catch (_) {}
}

function markProcessing(el) {
  try {
    el.setAttribute("data-cyberguard-processing", "1");
  } catch (_) {}
}

function unmarkProcessing(el) {
  try {
    el.removeAttribute("data-cyberguard-processing");
  } catch (_) {}
}

/**************************************
 * 1) BLOCK JS POPUP WINDOWS (fallback)
 **************************************/
(function blockWindowOpen() {
  const originalOpen = window.open;
  window.open = function (url) {
    console.warn("CyberGuard blocked popup:", url);
    return null;
  };
})();

/**************************************
 * 2) POPUP OVERLAY HIDING
 **************************************/
const popupSelectors = [
  ".popup",
  "#popup",
  "[class*='popup']",
  "[id*='popup']",
  ".modal",
  "[class*='modal']",
  ".ad-overlay",
  ".overlay-ad",
  ".backdrop",
  ".subscribe-popup",
  ".newsletter-popup",
  ".cookie-popup"
];

function hidePopupOverlays() {
  popupSelectors.forEach((sel) => {
    document.querySelectorAll(sel).forEach((el) => {
      if (el.nodeType === 1 && !el.getAttribute("data-cyberguard-hidden")) {
        markHidden(el);
      }
    });
  });
}
setInterval(hidePopupOverlays, POPUP_HIDE_INTERVAL);

/**************************************
 * 3) IMAGE → BASE64
 **************************************/
function safeImageToBase64(img) {
  try {
    if (!img || !img.naturalWidth) return null;
    const canvas = document.createElement("canvas");
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(img, 0, 0);
    return canvas.toDataURL("image/png");
  } catch {
    return null;
  }
}

/**************************************
 * 4) AI Communication Helper
 **************************************/
function moderateElementViaRuntime(el, text = "", imgBase64 = null, signals = null) {
  return new Promise((resolve) => {
    try {
      chrome.runtime.sendMessage(
        {
          type: "CYBERGUARD_MODERATE",
          text,
          imageBase64: imgBase64,
          url: window.location.href,
          signals
        },
        (data) => resolve(data)
      );
    } catch (_) {
      resolve(null);
    }
  });
}

/**************************************
 * 5) YOUTUBE AD SELECTORS
 **************************************/
const youtubeAdSelectors = [
  "ytd-promoted-video-renderer",
  "ytd-ad-slot-renderer",
  "ytd-display-ad-renderer",
  "ytd-promoted-sparkles-text-search-renderer",
  "ytd-in-feed-ad-layout-renderer",
  "ytd-in-feed-ad-renderer",
  "ytd-promoted-sparkles-web-renderer",
  "div.video-ads",
  "#player-ads",
  "#masthead-ad",
  "ad-simple-container",
  "ytd-companion-slot-renderer",
  "ytd-ad-slot"
];

/**************************************
 * 6) AD HANDLER (PATCHED)
 **************************************/
const processedSet = new WeakSet();
const inFlightSet = new WeakSet();
let concurrentCalls = 0;
const MAX_CONCURRENT_CALLS = 6;

async function handleElement(el) {

  // 🔥 FIX: skip non-HTML nodes (TextNodes, CommentNodes)
  if (!el || el.nodeType !== 1) return;

  // 🔥 FIX: skip nodes without .matches()
  if (typeof el.matches !== "function") return;

  if (processedSet.has(el) || inFlightSet.has(el)) return;

  /***********************
   * AUTO-BLOCK YOUTUBE ADS
   ***********************/
  if (el.matches(youtubeAdSelectors.join(","))) {
    console.warn("CyberGuard: YouTube Ad Blocked →", el.tagName);
    markHidden(el);
    processedSet.add(el);
    return;
  }

  markProcessing(el);
  inFlightSet.add(el);
  concurrentCalls++;

  try {

    // ----- IMAGE -----
    if (el.tagName === "IMG") {
      const b64 = safeImageToBase64(el);
      if (b64) {
        const res = await moderateElementViaRuntime(el, "", b64, { type: "image" });
        if (res && res.label !== "safe") markHidden(el);
        processedSet.add(el);
        return;
      }
    }

    // ----- TEXT -----
    const txt = (el.innerText || "").trim().slice(0, MAX_TEXT_LENGTH);
    if (txt.length >= MIN_TEXT_LENGTH) {
      const res = await moderateElementViaRuntime(el, txt, null, { type: "text" });
      if (res && res.label !== "safe") markHidden(el);
      processedSet.add(el);
      return;
    }

    // ----- ARIA-LABEL FALLBACK -----
    const ariaLabel = el.getAttribute && el.getAttribute("aria-label");
    if (ariaLabel && /(sponsored|advertisement|promo)/i.test(ariaLabel)) {
      const res = await moderateElementViaRuntime(el, ariaLabel, null, {
        type: "text-fallback"
      });
      if (res && res.label !== "safe") markHidden(el);
      processedSet.add(el);
      return;
    }

    processedSet.add(el);

  } catch (_) {

  } finally {
    unmarkProcessing(el);
    inFlightSet.delete(el);
    concurrentCalls = Math.max(0, concurrentCalls - 1);
  }
}

/**************************************
 * 7) SCAN ADS
 **************************************/
async function scanAdsOnce() {
  if (concurrentCalls >= MAX_CONCURRENT_CALLS) return;

  const selectors = [
    "img[src*='ad']",
    ".advertisement",
    ".adsbygoogle",
    ".sponsored",
    ".sponsor",
    "iframe[src*='ad']",
    "iframe[src*='banner']",
    "iframe[src*='promo']"
  ];

  selectors.forEach((sel) => {
    document.querySelectorAll(sel).forEach((el) => handleElement(el));
  });

  youtubeAdSelectors.forEach((sel) => {
    document.querySelectorAll(sel).forEach((el) => handleElement(el));
  });

  document.querySelectorAll("p,span,a,div").forEach((el) => {
    if (processedSet.has(el) || el.nodeType !== 1) return;
    const txt = (el.innerText || "").trim();
    if (/(sponsored|advertisement|promo|promoted|ad)/i.test(txt)) {
      handleElement(el);
    }
  });
}

/**************************************
 * 8) MUTATION OBSERVER (PATCHED)
 **************************************/
const mutationObserver = new MutationObserver(() => {
  setTimeout(scanAdsOnce, 80);
});

mutationObserver.observe(document.body, { childList: true, subtree: true });

/**************************************
 * 9) INTERVAL SCAN
 **************************************/
scanAdsOnce();
setInterval(scanAdsOnce, SCAN_INTERVAL);

/**************************************
 * 10) CLEANUP
 **************************************/
window.addEventListener("unload", () => {
  try {
    mutationObserver.disconnect();
  } catch (_) {}
});
