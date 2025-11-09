function isLikelyAdNode(el) {
	if (!el || !(el instanceof Element)) return false;
	const cls = (el.className || '').toString().toLowerCase();
	const id = (el.id || '').toLowerCase();
	const text = (el.textContent || '').trim().toLowerCase();
	const patterns = [
		'ad', 'ads', 'advert', 'advertisement', 'sponsor', 'sponsored', 'promo', 'promotion', 'banner', 'offer', 'deal'
	];
	if (patterns.some(p => cls.includes(p) || id.includes(p) || text.startsWith(p))) return true;
	const rect = el.getBoundingClientRect();
	const commonSizes = [[300,250],[728,90],[160,600],[970,250]];
	if (commonSizes.some(([w,h]) => Math.abs(rect.width - w) < 5 && Math.abs(rect.height - h) < 5)) return true;
	return false;
}

function applyBlockedStyle(el) {
	el.classList.add('ai-blocked');
}

window.__heuristics = { isLikelyAdNode, applyBlockedStyle };

