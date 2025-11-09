(function(){
	// Anti-anti-adblock stubs
	if (!window.googletag) {
		window.googletag = { cmd: [], pubads: () => ({ addEventListener(){}, refresh(){}, setRequestNonPersonalizedAds(){} }) };
	}
	if (!window.pbjs) {
		window.pbjs = { que: [], adUnits: [], requestBids(){}, setConfig(){}, addAdUnits(){} };
	}
	if (!window.apstag) {
		window.apstag = { init(){}, fetchBids(_c, cb){ cb && cb([]); }, setDisplayBids(){} };
	}
})();

