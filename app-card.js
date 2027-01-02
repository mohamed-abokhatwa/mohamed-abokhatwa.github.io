/* App card: show only the store that fits the phone, and count views and clicks in Google Analytics (no personal data). */
(function () {
  var c = document.querySelector('.app-card'); if (!c) return;
  var ua = navigator.userAgent, and = /android/i.test(ua), ios = /iphone|ipad|ipod/i.test(ua);
  var tool = c.getAttribute('data-app-tool');
  function ev(n, s) { if (window.gtag) window.gtag('event', n, { app_tool: tool, app_store: s, transport_type: 'beacon' }); }
  c.querySelectorAll('a[data-store]').forEach(function (a) {
    var s = a.getAttribute('data-store');
    if ((and && s === 'ios') || (ios && s === 'play')) { a.style.display = 'none'; return; }
    if (and || ios) a.className = 'app-main';
    a.addEventListener('click', function () { ev('app_card_click', s); });
  });
  if ('IntersectionObserver' in window) {
    var o = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { ev('app_card_view', and ? 'play' : ios ? 'ios' : 'desktop'); o.disconnect(); } }, { threshold: 0.5 });
    o.observe(c);
  }
})();
