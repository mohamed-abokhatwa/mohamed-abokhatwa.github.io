/* m3d.js: one viewer for every 3D model on the site. A scene is M3D.scene(name, function (v) { return { views, controls, T, build, change, draw, out, chart } }).
   v gives st (the stage), val (what the reader chose), data (the figure's data- attributes), all (still geometry), sec (a machine cut open), label, ask (draw again). */
(function (root) {
'use strict';
var M3 = root.M3, scenes = {}, live = [], doc = document;
function el(t, c, p, x) { var e = doc.createElement(t); if (c) e.className = c; if (x !== undefined) e.textContent = x; if (p) p.appendChild(e); return e; }
function dark() { var t = doc.documentElement.getAttribute('data-theme'); return t ? t === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; }
function mount(g) {
  var stg = g.querySelector('.m3-stage') || el('div', 'm3-stage', g), cv = el('canvas', '', stg), labs = el('div', 'm3-labs', stg), cap = g.querySelector('figcaption'), st; cv.tabIndex = 0; cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', (g.dataset.alt || 'Interactive 3D model') + '. Turn it with the arrow keys, zoom with plus and minus.');
  try { st = M3.stage(cv, labs); } catch (e) { st = null; if (root.console) console.warn(e); } if (!st || !st.ok) { cv.remove(); labs.remove(); return null; }
  var inf = null, v = { st: st, val: {}, data: g.dataset, fig: g, all: null, secs: [], t: 0, playing: false, M3: M3, P: M3.P }, S = null, need = true, seen = true, last = 0, put = function (e) { g.insertBefore(e, cap); return e; };
  v.set2 = function (id, x) { v.val[id] = x; if (rows[id]) rows[id].show(); };
  v.max = function (id, n) { var w = rows[id]; if (w && w.i) { w.i.max = n; if (v.val[id] > n) v.val[id] = n; w.show(); } };
  v.info = function (t, x, act) { if (!inf) { inf = doc.createElement('div'); inf.className = 'm3-info'; inf.setAttribute('aria-live', 'polite'); stg.parentNode.insertBefore(inf, stg.nextSibling); } inf.innerHTML = ''; el('b', '', inf, t); el('span', '', inf, x); if (act) { var b = el('button', '', inf, act[0]); b.type = 'button'; b.onclick = act[1]; } };
  v.ask = function () { need = true; }; v.label = function (t, p, c, first) { return st.label(t, p, c, first); };
  v.sec = function (m, t, cut, o) { var q = { o: st.U(m), t: t || M3.ID, p: Object.assign({}, cut ? { cut: cut } : {}, o || {}) }; v.secs.push(q); return q; };
  v.fresh = function () { st.free(); v.secs = []; v.all = new M3.Mesh(); S.build(); v.still = v.all.p.length ? st.U(v.all) : null; v.all = null; need = true; };
  S = scenes[g.dataset.m3](v); g.classList.add('on');
  /* the buttons on the picture */
  var vb = el('div', 'm3-views', stg), names = Object.keys(S.views), bs = {}; if (names.length > 1) names.forEach(function (n, i) { var b = bs[n] = el('button', '', vb, n); b.type = 'button'; b.setAttribute('aria-pressed', i === 0); b.onclick = function () { look(n); }; });
  function look(n, now) { var q = S.views[n]; if (typeof q === 'function') q = q(); names.forEach(function (k) { if (bs[k]) bs[k].setAttribute('aria-pressed', k === n); }); v.view = n; if (S.onview) S.onview(n); (now ? st.jump : st.fly)(q); need = true; }
  if (doc.fullscreenEnabled && g.requestFullscreen) { var fb = el('button', '', vb, 'Full screen'); fb.type = 'button'; fb.onclick = function () { if (doc.fullscreenElement) doc.exitFullscreen(); else g.requestFullscreen(); }; g.addEventListener('fullscreenchange', function () { fb.textContent = doc.fullscreenElement ? 'Close' : 'Full screen'; setTimeout(size, 60); }); }
  v.go = function (q) { names.forEach(function (k) { if (bs[k]) bs[k].setAttribute('aria-pressed', 'false'); }); st.fly(q); need = true; };
  var hint = el('span', 'm3-hint', stg, matchMedia('(pointer: coarse)').matches ? 'Drag to turn, two fingers to zoom' : 'Drag to turn'); cv.addEventListener('pointerdown', function () { hint.classList.add('off'); }, { once: true });
  cv.addEventListener('dblclick', function () { st.zoom(.7); });
  /* time */
  var play, bar, now; if (S.T) { var tb = put(el('div', 'm3-bar')); play = el('button', 'm3-play', tb, 'Play'); play.type = 'button'; bar = el('input', '', tb); bar.type = 'range'; bar.min = 0; bar.max = 1000; bar.value = 0; bar.setAttribute('aria-label', 'Time'); now = el('span', 'm3-now', tb); play.onclick = function () { run(!v.playing); }; bar.oninput = function () { run(false); time(bar.value / 1000 * T()); }; }
  function T() { return typeof S.T === 'function' ? S.T() : S.T; } function run(p) { v.playing = p; if (p && S.T && v.t >= T() - 1e-6) time(0); if (play) play.textContent = p ? 'Pause' : 'Play'; need = true; }
  function time(t) { v.t = Math.max(0, Math.min(T(), t)); if (bar) { bar.value = Math.round(v.t / T() * 1000); now.textContent = v.t.toFixed(T() > 60 ? 0 : 1) + ' s of ' + T(); } if (S.time) S.time(v.t); mark(); need = true; }
  /* what the reader can change */
  var box = null, rows = {}; (S.controls || []).forEach(function (c) {
    if (!box) box = put(el('div', 'm3-ctl')); v.val[c.id] = g.dataset[c.id.toLowerCase()] !== undefined ? (c.of ? g.dataset[c.id.toLowerCase()] : +g.dataset[c.id.toLowerCase()]) : c.v;
    if (c.of) { var w = el('div', 'm3-seg', box, c.t); w.setAttribute('role', 'group'); w.setAttribute('aria-label', c.t); var r = el('div', '', w), L = c.of.map(function (o) { var b = el('button', '', r, o[1]); b.type = 'button'; b.onclick = function () { set(c.id, o[0]); }; return [o[0], b]; }); rows[c.id] = { w: w, show: function () { L.forEach(function (q) { q[1].setAttribute('aria-pressed', String(q[0]) === String(v.val[c.id])); }); } }; }
    else { var lb = el('label', '', box, c.t), o = el('b', '', lb), i = el('input', '', lb); i.type = 'range'; i.min = c.min; i.max = c.max; i.step = c.step; i.oninput = function () { set(c.id, +i.value); }; rows[c.id] = { w: lb, i: i, show: function () { i.value = v.val[c.id]; o.textContent = c.f ? c.f(v.val[c.id]) : v.val[c.id] + (c.u ? ' ' + c.u : ''); } }; }
    rows[c.id].show(); });
  function set(id, x) { v.val[id] = x; if (rows[id]) rows[id].show(); if (S.change) S.change(id); show(); plot(); need = true; }
  v.set = function (o) { Object.keys(o).forEach(function (k) { v.val[k] = o[k]; if (rows[k]) rows[k].show(); }); if (S.change) S.change('*'); show(); plot(); need = true; }; v.show = function (id, on) { if (rows[id]) rows[id].w.hidden = !on; };
  /* a small chart with the moment marked */
  var ch = S.chart ? put(el('div', 'm3-chart')) : null, ox = null, line = null; function plot() { if (!ch) return; var c = ox = S.chart(), w = Math.max(200, ch.clientWidth - 28), h = 120, l = 34, y0 = c.lo, y1 = c.hi, X = function (x) { return l + (w - l) * x / c.T; }, Y = function (y) { return h - 16 - (h - 24) * (y - y0) / (y1 - y0); }, s = '<svg viewBox="0 0 ' + w + ' ' + h + '" aria-hidden="true">'; c.ticks.forEach(function (q) { s += '<line x1="' + l + '" x2="' + w + '" y1="' + Y(q) + '" y2="' + Y(q) + '" stroke="var(--border)"/><text x="' + (l - 6) + '" y="' + (Y(q) + 4) + '" text-anchor="end">' + q + '</text>'; }); (c.lim || []).forEach(function (q) { s += '<line x1="' + l + '" x2="' + w + '" y1="' + Y(q) + '" y2="' + Y(q) + '" stroke="var(--fire)" stroke-dasharray="5 4"/>'; }); c.s.forEach(function (q) { var d = ''; q.y.forEach(function (y, i) { d += (i ? 'L' : 'M') + X(q.x[i]).toFixed(1) + ' ' + Y(Math.max(y0, Math.min(y1, y))).toFixed(1); }); s += '<path d="' + d + '" fill="none" stroke="' + q.c + '" stroke-width="2"/>'; }); s += '<line class="m" y1="4" y2="' + (h - 16) + '" stroke="var(--text-primary)"/></svg><div class="m3-key">' + c.s.map(function (q) { return '<span><i style="background:' + q.c + '"></i>' + q.n + '</span>'; }).join('') + (c.limt ? '<span><i style="background:var(--fire)"></i>' + c.limt + '</span>' : '') + '</div>'; ch.innerHTML = s; line = ch.querySelector('.m'); ox.X = X; mark(); }
  function mark() { if (line) { var x = ox.X(Math.min(ox.T, v.t)); line.setAttribute('x1', x); line.setAttribute('x2', x); } }
  /* the numbers */
  var out = S.out ? put(el('div', 'm3-out')) : null, cells = []; function show() { if (!out) return; S.out(v.t).forEach(function (q, i) { var c = cells[i]; if (!c) { c = cells[i] = { d: el('div', '', out) }; c.b = el('b', '', c.d); c.s = el('span', '', c.d); } if (c.x !== q[1]) c.b.textContent = c.x = q[1]; if (c.y !== q[0]) c.s.textContent = c.y = q[0]; var k = q[2] || ''; if (c.d.className !== k) c.d.className = k; }); }
  function keeps() { return [].map.call(vb.children, function (b) { return [vb.offsetLeft + b.offsetLeft + b.offsetWidth / 2, vb.offsetTop + b.offsetTop + b.offsetHeight / 2 - cv.offsetTop, b.offsetWidth, b.offsetHeight, 2]; }); }
  if (g.dataset.embed && cap && !g.closest('.m3-noembed')) share(g, cap);
  function size() { st.resize(); plot(); need = true; }
  st.fit = S.fit || function (asp) { return Math.max(1, (S.wide || 1.25) / asp); }; st.lens = S.lens || 1; if (S.range) { st.min = S.range[0]; st.max = S.range[1]; } st.resize(); v.fresh(); look(names[0], true); if (S.T) time(S.t0 || 0); show(); plot();
  function frame(dt) {
    st.dark = dark(); if (v.playing && S.T) { time(v.t + dt * (typeof S.speed === 'function' ? S.speed() : S.speed || 1)); if (v.t >= T() - 1e-6) run(false); } var mv = st.move(dt), go = v.playing || S.alive && !st.calm; if (!(mv || go || need || st.dirty || st.busy())) return; need = false; st.dirty = false; if (go && !st.calm) st.time += dt; if (S.step) S.step(dt);
    if (v.still) st.draw(v.still, M3.ID, S.stillcut ? S.stillcut() : null); v.secs.forEach(function (q) { if (!q.off) st.draw(q.o, q.t, q.p); }); S.draw(dt); st.flush(); st.place(keeps().concat(S.keep ? S.keep() : [])); if (go) show(); else show(); if (go && dt > 0) st.pace(dt * 1000);
  }
  if ('IntersectionObserver' in root) new IntersectionObserver(function (e) { seen = e[e.length - 1].isIntersecting; if (seen) need = true; if (seen && S.auto && !v.auto && !st.calm) { v.auto = true; run(true); } }, { threshold: .25 }).observe(stg);
  (function loop(n) { requestAnimationFrame(loop); var dt = Math.min(.05, Math.max(0, (n - last) / 1000 || 0)); last = n; if (seen && !doc.hidden) frame(dt); })(0);
  root.addEventListener('resize', size); if (root.ResizeObserver) new ResizeObserver(function () { size(); }).observe(stg); new MutationObserver(function () { need = true; plot(); }).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  v.size = size; v.time = function (t) { run(false); time(t); show(); }; v.look = look; v.run = run; v.frame = function () { need = true; frame(.016); }; v.S = S; v.show2 = show; g.m3 = v; live.push(v); g.dispatchEvent(new CustomEvent('m3ready', { bubbles: true, detail: v })); return v;
}
/* "Use this model": the code that puts the model in somebody else's page, with the credit in it */
function share(g, cap) {
  var b = el('button', 'm3-use', cap, 'Use this model in your page'), p = null; b.type = 'button'; b.setAttribute('aria-expanded', 'false');
  b.onclick = function () {
    if (p) { p.hidden = !p.hidden; b.setAttribute('aria-expanded', !p.hidden); return; }
    var id = g.dataset.embed, code = '<iframe src="https://abokhatwa.com/embed.html?m=' + id + '" title="' + (g.dataset.alt || '3D model').replace(/"/g, '&quot;') + '" width="100%" height="' + (g.dataset.m3 === 'vessel' ? 840 : 760) + '" style="border:1px solid #ccc" loading="lazy" allowfullscreen></iframe>\n<p>3D model by <a href="https://abokhatwa.com/' + location.pathname.replace(/^.*\//, '') + '">Mohamed Abokhatwa, abokhatwa.com</a> (CC BY-NC 4.0)</p>';
    p = el('div', 'm3-code'); cap.parentNode.insertBefore(p, cap.nextSibling); el('b', '', p, 'Paste this where the model should appear'); var t = el('textarea', '', p); t.readOnly = true; t.rows = 5; t.value = code; t.setAttribute('aria-label', 'Code for your page'); t.onfocus = function () { t.select(); };
    var r = el('div', '', p), c = el('button', 'm3-play', r, 'Copy the code'); c.type = 'button'; c.onclick = function () { var ok = function () { c.textContent = 'Copied'; setTimeout(function () { c.textContent = 'Copy the code'; }, 2500); if (root.gtag) root.gtag('event', 'model_code', { item: id }); }; if (navigator.clipboard) navigator.clipboard.writeText(code).then(ok, function () { t.focus(); }); else { t.focus(); if (doc.execCommand('copy')) ok(); } };
    var w = el('a', '', r, 'See it alone'); w.href = 'embed.html?m=' + id; w.target = '_blank'; w.rel = 'noopener'; el('span', '', p, 'Free for teaching and other non-commercial pages, as long as the credit line stays. For commercial use, please ask.'); b.setAttribute('aria-expanded', 'true');
  };
}
root.M3D = { scene: function (n, f) { scenes[n] = f; }, mount: mount, live: live };
})(window);
