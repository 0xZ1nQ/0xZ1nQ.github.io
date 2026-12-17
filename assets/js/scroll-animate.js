// ===== Lightweight Scroll Animation — Snappy entrance without article delay =====

(function () {
if (typeof anime === 'undefined') return;

var animate = anime.animate;
var stagger = anime.stagger;
var cubicBezier = anime.cubicBezier;

var CARD_ANIM = { translateY: 16, scale: 0.99, duration: 300, stagger: 45 };
var CATEGORY_ANIM = { translateY: 14 };
var SAFETY_TIMEOUT_MS = 2500;

document.addEventListener('DOMContentLoaded', function () {
  var started = false;

  function startObserving() {
    if (started) return;
    started = true;

    // --- Post cards: fast cubic-bezier entrance (no spring wobble) ---
    var cards = document.querySelectorAll('.post-card');
    var cardBatch = [];
    var cardFlushTimer = null;

    function flushCardBatch() {
      if (cardBatch.length === 0) return;
      var targets = cardBatch.slice();
      cardBatch = [];

      animate(targets, {
        opacity: [0, 1],
        translateY: [CARD_ANIM.translateY, 0],
        scale: [CARD_ANIM.scale, 1],
        duration: CARD_ANIM.duration,
        ease: cubicBezier(0.22, 1, 0.36, 1),
        delay: stagger(CARD_ANIM.stagger),
        onComplete: function () {
          targets.forEach(function (el) { el.style.willChange = ''; });
        },
      });
    }

    var cardObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.style.willChange = 'transform, opacity';
          cardBatch.push(entry.target);
          cardObserver.unobserve(entry.target);
        }
      });

      cancelAnimationFrame(cardFlushTimer);
      cardFlushTimer = requestAnimationFrame(flushCardBatch);
    }, {
      threshold: 0.05,
      rootMargin: '0px 0px 40px 0px'
    });

    cards.forEach(function (card) {
      cardObserver.observe(card);
    });

    // --- Category / Event cards: immediate GPU-friendly rAF fade ---
    var catContainer = document.getElementById('termsContainer');
    if (catContainer) {
      catContainer.style.transition = 'none';
      catContainer.style.opacity = '0';
      catContainer.style.transform = 'translateY(' + CATEGORY_ANIM.translateY + 'px)';
      requestAnimationFrame(function () {
        requestAnimationFrame(function () {
          catContainer.style.transition = 'opacity 0.25s cubic-bezier(0.22, 1, 0.36, 1), transform 0.25s cubic-bezier(0.22, 1, 0.36, 1)';
          catContainer.style.opacity = '1';
          catContainer.style.transform = 'translateY(0)';
        });
      });
    }
  }

  if (document.documentElement.classList.contains('spectra-revisit')) {
    startObserving();
    return;
  }

  var siteWrapper = document.querySelector('.site-wrapper');
  if (siteWrapper) {
    siteWrapper.addEventListener('spectra:revealed', startObserving, { once: true });
    setTimeout(startObserving, SAFETY_TIMEOUT_MS);
  } else {
    startObserving();
  }
});
})();
