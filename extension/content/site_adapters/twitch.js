window.__twitch_guard = function(){
	const video = document.querySelector('video');
	if (!video) return;
	const adOverlay = document.querySelector('[data-test-selector="ad-banner-default-text"]');
	if (adOverlay){
		video.muted = true;
		try { video.currentTime = video.currentTime + 30; } catch(_){}
	}
};

