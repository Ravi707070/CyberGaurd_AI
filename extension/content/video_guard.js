(function(){
	function tryYouTubeAdapter(){
		if (location.hostname.includes('youtube.com') && window.__yt_guard){ window.__yt_guard(); }
	}
	function tryTwitchAdapter(){
		if (location.hostname.includes('twitch.tv') && window.__twitch_guard){ window.__twitch_guard(); }
	}
	const run = () => { tryYouTubeAdapter(); tryTwitchAdapter(); };
	setInterval(run, 2000);
})();

