function toDataURL(img) {
	try {
		const canvas = document.createElement('canvas');
		canvas.width = img.naturalWidth || img.width;
		canvas.height = img.naturalHeight || img.height;
		const ctx = canvas.getContext('2d');
		ctx.drawImage(img, 0, 0);
		return canvas.toDataURL('image/png');
	} catch (e) {
		return null;
	}
}

function blurNode(node) {
	node.style.filter = 'blur(8px)';
	node.style.transition = 'filter 200ms ease';
}

async function scanAndModerate() {
	const texts = [];
	const images = [];

	// Gather visible text snippets
	document.querySelectorAll('p, span, h1, h2, h3, h4, h5, h6, a').forEach((el) => {
		const rect = el.getBoundingClientRect();
		if (rect.width > 0 && rect.height > 0) {
			const t = el.innerText?.trim();
			if (t && t.length > 10) texts.push({ el, text: t.slice(0, 500) });
		}
	});

	// Gather images (likely ad slots)
	document.querySelectorAll('img').forEach((img) => {
		const rect = img.getBoundingClientRect();
		if (rect.width > 50 && rect.height > 50) images.push({ el: img, dataUrl: toDataURL(img) });
	});

	// Evaluate text nodes
	for (const item of texts) {
		try {
			const res = await chrome.runtime.sendMessage({ type: 'CYBERGUARD_MODERATE', text: item.text });
			if (res?.ok && res.data?.label === 'offensive') blurNode(item.el);
		} catch (_) {}
	}

	// Evaluate image nodes
	for (const item of images) {
		if (!item.dataUrl) continue;
		try {
			const res = await chrome.runtime.sendMessage({ type: 'CYBERGUARD_MODERATE', imageBase64: item.dataUrl });
			if (res?.ok && res.data?.label === 'offensive') blurNode(item.el);
		} catch (_) {}
	}
}

// Initial scan and periodic rescans
scanAndModerate();
setInterval(scanAndModerate, 8000);

