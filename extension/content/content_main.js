const H = window.__heuristics;

function sendToBackend(payload) {
	return new Promise((resolve) => {
		chrome.runtime.sendMessage({ type: 'CYBERGUARD_MODERATE', ...payload }, (res) => resolve(res));
	});
}

function observeMutations() {
	const obs = new MutationObserver(async (mutations) => {
		for (const m of mutations) {
			for (const node of m.addedNodes) {
				if (!(node instanceof Element)) continue;
				if (H.isLikelyAdNode(node)) {
					H.applyBlockedStyle(node);
					// async AI validation
					const text = node.innerText?.slice(0, 500) || '';
					const res = await sendToBackend({ text, url: location.href, signals: { domain: location.hostname } });
					if (!(res?.ok && res.data?.label === 'offensive')) node.classList.remove('ai-blocked');
				}
				// check images inside node
				node.querySelectorAll && node.querySelectorAll('img').forEach(async (img) => {
					if (H.isLikelyAdNode(img)) H.applyBlockedStyle(img);
					try {
						const canvas = document.createElement('canvas');
						canvas.width = img.naturalWidth || img.width; canvas.height = img.naturalHeight || img.height;
						const ctx = canvas.getContext('2d'); ctx.drawImage(img, 0, 0);
						const dataUrl = canvas.toDataURL('image/png');
						await sendToBackend({ imageBase64: dataUrl, url: location.href, signals: { domain: location.hostname } });
					} catch(_){}
				});
			}
		}
	});
	obs.observe(document.documentElement, { childList: true, subtree: true });
}

function initialScan() {
	document.querySelectorAll('iframe, img, [class], [id]').forEach(async (el) => {
		if (!H.isLikelyAdNode(el)) return;
		H.applyBlockedStyle(el);
		const text = el.innerText?.slice(0, 500) || '';
		await sendToBackend({ text, url: location.href, signals: { domain: location.hostname } });
	});
}

initialScan();
observeMutations();

