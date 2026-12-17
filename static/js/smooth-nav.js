/* ===== Instant Link Prefetch (Hover / Focus / Speculation Rules) ===== */

(function () {
  var prefetched = new Set();

  function canPrefetch(url) {
    if (!url || url.origin !== window.location.origin) return false;
    if (url.pathname === window.location.pathname && url.hash) return false;
    if (url.href === window.location.href) return false;
    return !/\.(zip|tar|gz|png|jpg|jpeg|webp|gif|svg|pdf|xml|json)$/i.test(url.pathname);
  }

  function prefetchUrl(href) {
    if (!href) return;
    var url;
    try {
      url = new URL(href, window.location.href);
    } catch (e) {
      return;
    }
    if (!canPrefetch(url) || prefetched.has(url.href)) return;
    prefetched.add(url.href);

    var link = document.createElement('link');
    link.rel = 'prefetch';
    link.as = 'document';
    link.href = url.href;
    document.head.appendChild(link);
  }

  // Native Speculation Rules when supported by Chromium-based browsers
  if (HTMLScriptElement.supports && HTMLScriptElement.supports('speculationrules')) {
    var rules = document.createElement('script');
    rules.type = 'speculationrules';
    rules.textContent = JSON.stringify({
      prefetch: [{
        source: 'document',
        where: {
          and: [
            { href_matches: '/*' },
            { not: { href_matches: '/index.json' } }
          ]
        },
        eagerness: 'moderate'
      }]
    });
    document.head.appendChild(rules);
  }

  function handleIntent(e) {
    var anchor = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (anchor) prefetchUrl(anchor.href);
  }

  document.addEventListener('pointerenter', handleIntent, { capture: true, passive: true });
  document.addEventListener('focusin', handleIntent, { passive: true });
})();
