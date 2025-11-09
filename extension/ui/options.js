document.addEventListener('DOMContentLoaded', async () => {
	const els = {
		mode: document.getElementById('mode'),
		whitelist: document.getElementById('whitelist'),
		telemetry: document.getElementById('telemetry'),
		pause: document.getElementById('pause'),
		apiBase: document.getElementById('apiBase'),
		apiKey: document.getElementById('apiKey'),
		save: document.getElementById('save'),
	};
	const data = await chrome.storage.local.get(['mode','whitelist','telemetry','pause','apiBase','apiKey']);
	els.mode.value = data.mode || 'standard';
	els.whitelist.value = (data.whitelist || []).join(', ');
	els.telemetry.checked = !!data.telemetry;
	els.pause.checked = !!data.pause;
	els.apiBase.value = data.apiBase || 'http://localhost:8000';
	els.apiKey.value = data.apiKey || '';

	els.save.addEventListener('click', async () => {
		const whitelist = els.whitelist.value.split(',').map(s => s.trim()).filter(Boolean);
		await chrome.storage.local.set({
			mode: els.mode.value,
			whitelist,
			telemetry: els.telemetry.checked,
			pause: els.pause.checked,
			apiBase: els.apiBase.value,
			apiKey: els.apiKey.value,
		});
		alert('Saved');
	});
});

