/* article-scenes.js: one drawing per article that follows the reader.
   AS.define({base, scenes:[{at:/heading/, title, cap, s:{state}, t:[from,to], dur, unit}], draw(s,t,W,H,scene)})
   Beside the text from 1180 px; below that, one figure inside each section. Plays once, then waits. */
(function () {
'use strict';
var calm = matchMedia('(prefers-reduced-motion:reduce)'), wide = matchMedia('(min-width:1180px)');
var T = {
  clamp: function (v, a, b) { return Math.max(a, Math.min(b, v)); },
  mix: function (a, b, k) { return a + (b - a) * k; },
  ease: function (k) { return k * k * (3 - 2 * k); },
  n: function (v, d) { return (v < 0 && +v.toFixed(d) !== 0 ? '\u2212' : '') + Math.abs(v).toFixed(d || 0).replace(/\B(?=(\d{3})+(?!\d)(?=\.|$))/g, ','); },
  path: function (p) { return 'M' + p.map(function (q) { return q[0].toFixed(1) + ' ' + q[1].toFixed(1); }).join('L'); },
  line: function (p, c, o) { return '<path class="sl ' + c + '" d="' + T.path(p) + '"' + (o == null ? '' : ' opacity="' + o.toFixed(2) + '"') + '/>'; },
  area: function (a, b, c, o) { return '<path class="' + c + '" d="' + T.path(a.concat(b.slice().reverse())) + 'Z"' + (o == null ? '' : ' opacity="' + o.toFixed(2) + '"') + '/>'; },
  text: function (x, y, s, c, a) { return '<text x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '"' + (c ? ' class="' + c + '"' : '') + (a ? ' text-anchor="' + a + '"' : '') + '>' + s + '</text>'; },
  rect: function (x, y, w, h, c, r) { return '<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + Math.max(0, w).toFixed(1) + '" height="' + Math.max(0, h).toFixed(1) + '" class="' + c + '"' + (r ? ' rx="' + r + '"' : '') + '/>'; },
  circ: function (x, y, r, c) { return '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + r.toFixed(1) + '" class="' + c + '"/>'; },
  g: function (o, s) { return o < 0.01 ? '' : '<g opacity="' + Math.min(1, o).toFixed(2) + '">' + s + '</g>'; },
  /* a plot frame: maps values to the sheet and draws its own ticks */
  plot: function (x, y, w, h, xr, yr, xt, yt, xl, yl) {
    var P = { X: function (v) { return x + (v - xr[0]) / (xr[1] - xr[0]) * w; }, Y: function (v) { return y + h - (v - yr[0]) / (yr[1] - yr[0]) * h; } }, s = '';
    yt.forEach(function (v) { if (v < yr[0] || v > yr[1]) return; s += T.line([[x, P.Y(v)], [x + w, P.Y(v)]], 'l-g') + T.text(x - 7, P.Y(v) + 4, T.n(v, v % 1 ? 1 : 0), '', 'end'); });
    xt.forEach(function (v) { var l = T.n(v, v % 1 ? 1 : 0), e = P.X(v) + l.length * 4 > x + w + 10; s += T.text(e ? x + w + 9 : P.X(v), y + h + 17, l, '', e ? 'end' : 'middle'); });
    s += T.line([[x, y + h], [x + w, y + h]], 'l-t thin') + (yl ? T.text(x, y - 9, yl, 'tk') : '') + (xl ? T.text(x + w, y + h + 33, xl, 'tk', 'end') : '');
    P.s = s; P.x = x; P.y = y; P.w = w; P.h = h; return P;
  },
  read: function (x, y, k, v, c) { return T.text(x, y, k, 'tk') + T.text(x, y + 25, v, 'tb ' + (c || '')); }
};
function Stage(A, list, small) {
  var f = document.createElement('figure'), me = { el: f, i: -1, on: false };
  f.className = 'as-fig dw' + (small ? ' as-in' : '');
  f.innerHTML = '<div class="as-head"><b></b><span></span></div><svg role="img"></svg><div class="as-ctl"><button type="button">Pause</button><input type="range" min="0" max="1000" value="0" aria-label="Move through the drawing"><output></output></div><figcaption></figcaption>';
  var svg = f.querySelector('svg'), ctl = f.querySelector('.as-ctl'), btn = f.querySelector('button'), rng = f.querySelector('input'), out = f.querySelector('output');
  var W = small ? 360 : 520, H = small ? 430 : 500, cur = {}, from = {}, to = {}, t0 = 0, k = 0, playing = false, last = 0, raf = 0, sc;
  svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
  function time() { return sc.hold != null ? sc.hold : sc.t ? T.mix(sc.t[0], sc.t[1], k) : 0; }
  function paint(now) {
    var m = calm.matches ? 1 : T.clamp((now - t0) / 650, 0, 1), e = T.ease(m);
    for (var key in to) cur[key] = T.mix(key in from ? from[key] : to[key], to[key], e);
    svg.innerHTML = A.draw(cur, time(), W, H, sc, small);
    if (sc.t) { rng.value = Math.round(k * 1000); out.textContent = sc.fmt ? sc.fmt(time()) : T.n(time(), 0) + ' ' + (sc.unit || 's'); }
    return m < 1;
  }
  function loop(now) {
    raf = 0; if (!me.on) return;
    var dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (playing) { k += dt / sc.dur; if (k >= 1) { k = 1; playing = false; } label(); }
    if (paint(now) || playing) raf = requestAnimationFrame(loop);
  }
  function wake() { if (!raf && me.on) { last = performance.now(); raf = requestAnimationFrame(loop); } }
  function label() { btn.textContent = playing ? 'Pause' : k >= 1 ? 'Again' : 'Play'; }
  btn.onclick = function () { if (k >= 1) k = 0; playing = !playing; label(); wake(); };
  rng.oninput = function () { playing = false; k = rng.value / 1000; label(); wake(); };
  me.scene = function (i) {
    if (i === me.i) return; me.i = i; sc = list[i]; from = Object.assign({}, cur); to = Object.assign({}, A.base, sc.s); t0 = performance.now();
    k = calm.matches || !sc.t ? 1 : 0; playing = !!sc.t && !calm.matches; ctl.hidden = !sc.t;
    f.querySelector('b').textContent = sc.title; f.querySelector('.as-head span').textContent = (i + 1) + ' of ' + list.length;
    f.querySelector('figcaption').textContent = sc.cap; svg.setAttribute('aria-label', sc.title + '. ' + sc.cap); label(); wake();
  };
  me.show = function (on) { if (on === me.on) return; me.on = on; if (on) { t0 = Math.min(t0, performance.now()); wake(); } };
  me.redraw = function () { if (sc) paint(1e12); };
  return me;
}
function start(A) {
  var body = document.querySelector('.article-body'); if (!body) return;
  var heads = [].slice.call(body.querySelectorAll('h2,h3')), list = [];
  A.scenes.forEach(function (s) { var h = heads.filter(function (h) { return s.at.test(h.textContent); })[0]; if (h) { s.h = h; list.push(s); } });
  if (!list.length) return;
  var wrap = document.createElement('div'), side = document.createElement('aside'); wrap.className = 'as-wrap'; side.className = 'as-side'; side.setAttribute('aria-label', 'Drawing that follows the text');
  body.parentNode.insertBefore(wrap, body); wrap.appendChild(body); wrap.appendChild(side);
  var big = Stage(A, list, false); side.appendChild(big.el); big.scene(0);
  var small = list.map(function (s, i) { var g = Stage(A, list, true), n = s.h.nextElementSibling; s.h.parentNode.insertBefore(g.el, n && n.tagName === 'P' ? n.nextSibling : n); return g; });
  var seen = new IntersectionObserver(function (es) { es.forEach(function (e) { var i = small.map(function (g) { return g.el; }).indexOf(e.target); if (e.isIntersecting) small[i].scene(i); small[i].show(e.isIntersecting && !wide.matches); }); }, { threshold: 0.35 });
  small.forEach(function (g) { seen.observe(g.el); });
  var due = false;
  function follow() {
    due = false; if (!wide.matches) { big.show(false); return; }
    var y = innerHeight * 0.42, at = 0; list.forEach(function (s, i) { if (s.h.getBoundingClientRect().top < y) at = i; });
    var r = wrap.getBoundingClientRect(); big.scene(at); big.show(r.top < innerHeight && r.bottom > 0);
  }
  function ask() { if (!due) { due = true; requestAnimationFrame(follow); } }
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask); follow();
}
window.AS = { T: T, define: function (A) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { start(A); }); else start(A); } };
})();
