window.__yt_guard = function(){
	const player = document.querySelector('video');
	if (!player) return;
	const adText = document.querySelector('.ytp-ad-text, .ytp-ad-player-overlay, .ytp-ad-preview-text');
	if (adText) {
		player.muted = true;
		try { player.currentTime = player.duration; } catch(_){}
		const skipBtn = document.querySelector('.ytp-ad-skip-button, .ytp-ad-skip-button-modern');
		skipBtn && skipBtn.click();
	}
};

