document.addEventListener("DOMContentLoaded", async () => {
    const apiBaseEl = document.getElementById("apiBase");
    const apiKeyEl = document.getElementById("apiKey");
    const saveBtn = document.getElementById("saveBtn");

    // Load stored values
    const { apiBase, apiKey } = await chrome.storage.local.get(["apiBase", "apiKey"]);
    apiBaseEl.value = apiBase || "http://localhost:8000";
    apiKeyEl.value = apiKey || "";

    // Save settings + test API connection
    saveBtn.addEventListener("click", async () => {
        const baseURL = apiBaseEl.value.trim();
        const key = apiKeyEl.value.trim();

        // Save to chrome storage
        await chrome.storage.local.set({ apiBase: baseURL, apiKey: key });

        // Prepare correct backend endpoint
        const testURL = `${baseURL}/api/moderate/ad`;

        try {
            // Test API: send a sample request
            const res = await fetch(testURL, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "x-api-key": key
                },
                body: JSON.stringify({
                    phone: "9618373352"   // sample payload
                })
            });

            if (!res.ok) {
                alert(`❌ API Error: ${res.status} ${res.statusText}`);
            } else {
                alert("✅ Settings saved & API connected successfully!");
            }
        } catch (err) {
            console.error(err);
            alert("❌ Failed to reach backend. Check API Base URL.");
        }

        window.close();
    });
});
