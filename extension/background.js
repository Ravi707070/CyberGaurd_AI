chrome.runtime.onInstalled.addListener(() => {
	chrome.storage.local.set({ apiBase: 'http://localhost:8000', apiKey: '', mode: 'standard', whitelist: [], telemetry: false, pause: false });
});

async function moderateTextAndImage(text, imageBase64, url, signals) {
	const { apiBase, apiKey, mode } = await chrome.storage.local.get(['apiBase', 'apiKey', 'mode']);
	const res = await fetch(`${apiBase}/moderate/ad`, {
		method: 'POST',
		headers: { 'Content-Type': 'application/json', 'x-api-key': apiKey || '', 'x-mode': mode || 'standard' },
		body: JSON.stringify({ text, image_base64: imageBase64 || null, url: url || null, signals: signals || null })
	});
	return res.json();
}

chrome.runtime.onMessage.addListener(async (msg, sender, sendResponse) => {
	if (msg.type === 'CYBERGUARD_MODERATE') {
		const { pause, whitelist } = await chrome.storage.local.get(['pause','whitelist']);
		const url = msg.url || (sender?.tab?.url || '');
		if (pause) return sendResponse({ ok: true, data: { label: 'safe', confidence: 1 } });
		if (whitelist && url) {
			try { const u = new URL(url); if (whitelist.includes(u.hostname)) return sendResponse({ ok: true, data: { label: 'safe', confidence: 1 } }); } catch(_){}
		}
		moderateTextAndImage(msg.text || '', msg.imageBase64 || null, url, msg.signals || null)
			.then((data) => sendResponse({ ok: true, data }))
			.catch((err) => sendResponse({ ok: false, error: String(err) }));
		return true;
	}
});

async function applyRulesForMode() {
	const { mode } = await chrome.storage.local.get(['mode']);
	const id = mode === 'paranoid' ? 'paranoid' : mode === 'strict' ? 'strict' : 'base';
	const enable = id === 'base' ? ['base'] : id === 'strict' ? ['strict'] : ['paranoid'];
	const disable = ['base','strict','paranoid'].filter(x => !enable.includes(x));
	try {
		await chrome.declarativeNetRequest.updateEnabledRulesets({ enableRulesetIds: enable, disableRulesetIds: disable });
	} catch (_) {}
}

chrome.storage.onChanged.addListener((changes, area) => {
	if (area === 'local' && changes.mode) applyRulesForMode();
});

chrome.runtime.onStartup.addListener(applyRulesForMode);
chrome.runtime.onInstalled.addListener(applyRulesForMode);

chrome.alarms.create('update_rules', { periodInMinutes: 60 * 24 });
chrome.alarms.onAlarm.addListener(async (alarm) => {
	if (alarm.name !== 'update_rules') return;
	applyRulesForMode();
});

