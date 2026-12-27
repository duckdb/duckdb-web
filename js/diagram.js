// Plays animated diagrams only while they are on screen.
(function() {
	var diagrams = document.querySelectorAll('.diagram.is-animated');
	if (!diagrams.length) return;

	if (!('IntersectionObserver' in window)) {
		diagrams.forEach(function(diagram) {
			diagram.classList.add('is-playing');
		});
		return;
	}

	var observer = new IntersectionObserver(function(entries) {
		entries.forEach(function(entry) {
			entry.target.classList.toggle('is-playing', entry.isIntersecting);
		});
	}, { threshold: 0.4 });

	diagrams.forEach(function(diagram) {
		observer.observe(diagram);
	});
})();
