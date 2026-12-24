/* m3-load.js: brings a 3D model in only when the reader comes near it. The picture in the figure stays if WebGL 2 is missing. */
(function () {
  var V = '1', PL = ['floor', 'station', 'size', 'tower'], got = {}, me = document.currentScript, base = me ? me.src.replace(/m3-load\.js.*$/, '') : '';
  function add(f, k) { return new Promise(function (ok, no) { var s = document.createElement('script'); s.src = base + f + '?v=' + V + (k ? '&again=1' : ''); s.onload = ok; s.onerror = no; document.head.appendChild(s); }); }
  function js(f) { return got[f] || (got[f] = add(f).catch(function () { return new Promise(function (r) { setTimeout(r, 800); }).then(function () { return add(f, 1); }); })); }
  function start(g) { if (g.m3on) return; g.m3on = true; js('model3d.js').then(function () { return js('model3d-parts.js'); }).then(function () { return js('m3d.js'); }).then(function () { return PL.indexOf(g.dataset.m3) >= 0 ? js('m3d-plant.js') : 0; }).then(function () { return js('m3d-' + g.dataset.m3 + '.js'); }).then(function () { window.M3D.mount(g); }).catch(function (e) { g.classList.remove('on'); g.classList.add('off'); if (window.console) console.warn('3D model not loaded', e); }); }
  function go() { var L = document.querySelectorAll('figure.m3[data-m3]'); if (!('IntersectionObserver' in window)) return L.forEach(start); var o = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { o.unobserve(e.target); start(e.target); } }); }, { rootMargin: '500px 0px' }); L.forEach(function (g) { o.observe(g); }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
})();
