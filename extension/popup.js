document.addEventListener('DOMContentLoaded', async () => {
	const apiBaseEl = document.getElementById('apiBase');
	const apiKeyEl = document.getElementById('apiKey');
	const saveBtn = document.getElementById('saveBtn');

	const { apiBase, apiKey } = await chrome.storage.local.get(['apiBase', 'apiKey']);
	apiBaseEl.value = apiBase || 'http://localhost:8000';
	apiKeyEl.value = apiKey || '';

	saveBtn.addEventListener('click', async () => {
		await chrome.storage.local.set({ apiBase: apiBaseEl.value, apiKey: apiKeyEl.value });
		window.close();
	});
});

