/* never-sleeps.js: the page around never-sleeps-core.js. Everything shown comes from read(); the true fault is used only to judge an answer. */
(function () {
'use strict';
var S = window.NS, $ = function (i) { return document.getElementById(i); }, G = S.GAUGE, NG = G.length;
var still = window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches;
var NAME = { leak: 'A leak', valve: 'A valve left partly closed', air: 'Air trapped at a high point', gauge: 'A pressure gauge reads wrong', meter: 'A flow meter reads wrong', pump: 'A worn pump' };
var off = 0, replay = 0, tab = 'chg', guess = { type: '', km: 21, at: -1 }, said = '', trend = 0, W = 1100, M = 62, crew = null, cache = {};

/* ---------------- time and memory ---------------- */
function clock() { return Date.now() / 1000 + off; }
function now() { return replay ? S.caseOf(replay).start + 5400 : clock(); }
function cur() { return replay || Math.max(1, S.number(clock())); }
function store() { try { return JSON.parse(localStorage.getItem('never-sleeps-1')) || {}; } catch (e) { return {}; } }
function mine(n) { return store()[n] || {}; }
function keep(n, o) { var a = store(); a[n] = Object.assign(a[n] || {}, o); try { localStorage.setItem('never-sleeps-1', JSON.stringify(a)); } catch (e) {} }
function phase() { var t = now(), c = S.caseOf(cur()); return replay ? 'open' : t < c.start + 180 ? 'quiet' : t < c.end ? 'open' : 'fixed'; }
function two(v) { return (v < 10 ? '0' : '') + v; }
function hm(t) { var d = new Date(t * 1000); return two(d.getUTCHours()) + ':' + two(d.getUTCMinutes()); }
function day(t) { return new Date(t * 1000).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' }); }
function dur(s) { s = Math.max(1, Math.round(s)); return s < 60 ? s + ' s' : s < 5400 ? Math.floor(s / 60) + ' min' + (s < 600 && s % 60 ? ' ' + s % 60 + ' s' : '') : (s / 3600).toFixed(1) + ' h'; }
function sg(v, d) { var s = Math.abs(v).toFixed(d); return (+s === 0 ? '' : v < 0 ? '\u2212' : '+') + s; }
function lps(v) { return Math.round(v * 1000).toLocaleString('en-US'); }

/* ---------------- evidence: the mean of the last ten minutes against normal running ---------------- */
function evidence() {
  var t = now(), key = cur() + '|' + Math.floor(t / 60); if (cache.key === key) return cache.ev;
  var c = S.caseOf(cur()), n = S.running(t), d = G.map(function () { return 0; }), q = [0, 0], k = 0, e = S.expected(t);
  for (var i = 0; i < 10; i++) { var u = t - i * 60; if (u < S.EPOCH || S.running(u) !== n || (i && phase() === 'open' && u < c.start + 60)) continue; var r = S.read(u, true); k++; for (var j = 0; j < NG; j++) d[j] += r.p[j] - e.p[j]; q[0] += r.q[0]; q[1] += r.q[1]; }
  var ev = { n: n, e: e, d: d.map(function (v) { return v / k; }), q: [q[0] / k, q[1] / k] };
  cache = { key: key, ev: ev }; return ev;
}
/* the change the chosen fault would cause at the chosen place, at the size that fits the gauges best */
function theory() {
  var g = guess, ev = evidence(), ok = g.type && (g.type === 'leak' || g.type === 'valve' || g.type === 'air' ? g.km !== null : g.at >= 0); if (!ok) return null;
  if (g.type === 'meter') return function () { return 0; };
  if (g.type === 'gauge') return function (km) { return km === G[g.at] ? ev.d[g.at] : 0; };
  var ws = ev.n === 3 ? [1, 1, 1] : [1, 1];
  function make(v) { if (g.type === 'pump') { var w = ws.slice(); w[0] = 1 - v * 0.15; return S.steady(w, null); } return S.steady(ws, g.type === 'leak' ? { km: g.km, cda: v * 0.01 } : { km: g.km, k: v * 90 }); }
  function miss(v) { var s = make(v), a = 0; for (var j = 0; j < NG; j++) { var u = s.head(G[j]) - ev.e.head(G[j]) - ev.d[j]; a += u * u; } return a; }
  var lo = 0, hi = 1, r = 0.618; for (var i = 0; i < 26; i++) { var a = hi - r * (hi - lo), b = lo + r * (hi - lo); if (miss(a) < miss(b)) hi = b; else lo = a; }
  var s = make((lo + hi) / 2); return function (km) { return s.head(km) - ev.e.head(km); };
}

/* ---------------- drawing ---------------- */
function PM(w) { return w < 600 ? 46 : 78; }   /* side margin of the evidence charts */
function X(km) { return M + (W - 2 * M) * km / 42; }
function path(pts) { return pts.map(function (p, i) { return (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join(''); }
function tx(x, y, s, cls, a) { return '<text x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" class="' + (cls || '') + '" text-anchor="' + (a || 'middle') + '">' + s + '</text>'; }
function placed() { return guess.type === 'leak' || guess.type === 'valve' || guess.type === 'air'; }
function pin(y0, y1, top) { if (!placed() || guess.km === null || phase() !== 'open' || mine(cur()).done) return ''; var x = X(guess.km), a = x > W - 90 ? 'end' : x < 90 ? 'start' : 'middle';
  return '<g class="g-grab" tabindex="0" role="slider" aria-label="Position of the fault, km" aria-valuemin="0" aria-valuemax="42" aria-valuenow="' + guess.km.toFixed(1) + '"><line class="g-pinl" x1="' + x + '" x2="' + x + '" y1="' + y0 + '" y2="' + y1 + '"/><rect x="' + (x - 22) + '" y="' + y0 + '" width="44" height="' + (y1 - y0) + '" fill="transparent"/><circle class="g-pin" cx="' + x + '" cy="' + top + '" r="9"/>' + tx(x, y0 - 4, guess.km.toFixed(1) + ' km', 'pin halo', a) + '</g>'; }

function section() {
  var svg = $('nsSec'), H = W < 600 ? 290 : 380, B = H - 26, T = 40, r = S.read(now()), e = S.expected(now()), big = W >= 600; svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
  var Y = function (h) { return B - (h + 12) / 215 * (B - T); }, gr = S.PROF.map(function (p) { return [X(p[0]), Y(p[1])]; }), o = '';
  o += '<path class="g-ground" d="' + path([[0, H], [0, Y(8)]].concat(gr, [[W, Y(118)], [W, H]])) + 'Z"/><path class="g-pipe" d="' + path(gr) + '"/><path class="g-flow" d="' + path(gr) + '"/>';
  o += '<path class="g-norm" d="' + path([[X(0), Y(e.head(0))], [X(42), Y(e.head(42))]]) + '"/>';
  var hg = G.map(function (km, i) { return [X(km), Y(r.p[i] + S.ground(km))]; }); hg.forEach(function (p, i) { o += '<line class="g-stem" x1="' + p[0] + '" x2="' + p[0] + '" y1="' + p[1] + '" y2="' + Y(S.ground(G[i])) + '"/>'; });
  o += '<path class="g-hgl" d="' + path(hg.concat([[X(42), Y(S.HOUT)]])) + '"/>';
  S.VALVE.forEach(function (k) { var x = X(k), y = Y(S.ground(k)); o += '<path class="g-valve" d="M' + (x - 7) + ' ' + (y - 5) + 'v10l14 -10v10z"/>'; });
  S.HIGH.forEach(function (k) { var x = X(k), y = Y(S.ground(k)); o += '<circle class="g-air" cx="' + x + '" cy="' + (y - 9) + '" r="4.5"/>'; });
  hg.forEach(function (p, i) { o += '<circle class="g-dot" cx="' + p[0] + '" cy="' + p[1] + '" r="5"/>' + tx(p[0] + (i === 0 && big ? 4 : 0), p[1] - 12, r.p[i].toFixed(big ? 1 : 0), 'v halo'); });
  /* pumps, tank */
  var on = [0, 1, 2, 3].map(function (k) { return r.kw[k] > 0; }), rad = big ? 9 : 6; 'ABCD'.split('').forEach(function (l, i) { var x = big ? 14 + (i % 2) * 24 : 8 + (i % 2) * 15, y = Y(8) - (big ? 50 : 34) + Math.floor(i / 2) * (big ? 24 : 15) - 2; o += '<circle class="g-pump ' + (on[i] ? 'on' : '') + '" cx="' + x + '" cy="' + y + '" r="' + rad + '"/>' + (on[i] ? '<path class="g-vane" d="M' + (x - rad + 3) + ' ' + y + 'h' + (2 * rad - 6) + 'M' + x + ' ' + (y - rad + 3) + 'v' + (2 * rad - 6) + '"/>' : ''); });
  var tk = S.tank(now()), x0 = X(42) + 6, tw = Math.min(44, W - x0 - 4), th = big ? 44 : 30, yb = Y(118); o += '<rect class="g-water" x="' + x0 + '" width="' + tw + '" y="' + (yb - th * tk.level / 6) + '" height="' + th * tk.level / 6 + '"/><path class="g-tank" d="M' + x0 + ' ' + (yb - th) + 'V' + yb + 'H' + (x0 + tw) + 'V' + (yb - th) + '"/>';
  for (var k = 0; k <= 40; k += 10) o += tx(X(k), H - 8, k + (k ? '' : ' km'), '');
  if (big) o += tx(16, 22, 'Pressure at each gauge, m of water. Dashed: normal running.', 'lab', 'start');
  var me = mine(cur()), c = S.caseOf(cur()); if (me.done && c.km && phase() === 'open') o += '<circle class="g-crew" cx="' + X(c.km) + '" cy="' + Y(S.ground(c.km)) + '" r="9"/>' + tx(X(c.km), Y(S.ground(c.km)) + 26, c.km.toFixed(1) + ' km', 'pin halo');
  if (crew !== null) o += '<circle class="g-crew" cx="' + X(crew) + '" cy="' + (Y(S.ground(crew)) - 1) + '" r="8"/>';
  o += pin(T - 14, B, T - 4); svg.innerHTML = o;
}
function readings() {
  var r = S.read(now(), true), e = S.expected(now()), tk = S.tank(now()), k = [0, 1, 2, 3].filter(function (i) { return r.kw[i] > 0; });
  var L = [[lps(r.q[0]) + ' l/s', 'leaving the station, normal ' + lps(e.q[0])], [lps(r.q[1]) + ' l/s', 'reaching the tank, normal ' + lps(e.q[1])], [sg((r.q[0] - r.q[1]) * 1000, 0) + ' l/s', 'out minus in, normal about 0'], [r.p[0].toFixed(1) + ' m', 'pressure at the pumps, normal ' + e.p[0].toFixed(0)], [k.map(function (i) { return Math.round(r.kw[i]); }).join(' \u00b7 '), 'pumps ' + k.map(function (i) { return 'ABCD'[i]; }).join(', ') + ': kW, normal ' + Math.round(e.kw)], [tk.level.toFixed(2) + ' m', 'water in the tank, of 6 m']];
  $('nsRead').innerHTML = L.map(function (a) { return '<div><b>' + a[0] + '</b><span>' + a[1] + '</span></div>'; }).join('');
}

function plot() {
  var svg = $('nsPlot'), w0 = W, m0 = M, open = phase() === 'open', o = '', c = S.caseOf(cur()); W = Math.max(300, svg.clientWidth || 700); M = PM(W); var H = W < 600 ? 300 : 340; $('nsTip').textContent = '';
  if (tab === 'chg') {
    var ev = evidence(), f = open && !mine(cur()).done ? theory() : null, hi = Math.max.apply(null, ev.d.concat([0])), lo = Math.min.apply(null, ev.d.concat([0])), sp = Math.max(1.6, hi - lo), T = 34, B = H - 30; hi += sp * 0.16; lo -= sp * 0.16; if (hi - lo < 2) { hi = Math.max(hi, 0.6); lo = Math.min(lo, -0.6); } var Y = function (v) { return B - (v - lo) / (hi - lo) * (B - T); }, st = [0.5, 1, 2, 5, 10].filter(function (q) { return (hi - lo) / q <= 7; })[0];
    $('nsCap').textContent = 'How far each gauge has moved from normal running, in metres of water (mean of the last ten minutes).';
    for (var v = Math.ceil(lo / st) * st; v <= hi; v += st) o += '<line class="' + (Math.abs(v) < 1e-9 ? 'g-zero' : 'g-axis') + '" x1="' + (M - 30) + '" x2="' + (W - 8) + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/>' + tx(M - 36, Y(v) + 4, sg(v, st < 1 ? 1 : 0), '', 'end');
    if (f) { var P = []; if (guess.type === 'gauge') G.forEach(function (k) { P.push([X(k), Y(f(k))]); }); else for (var k = 0; k <= 42; k += 0.1) P.push([X(k), Y(f(Math.min(42, k)))]); o += '<path class="g-theory" d="' + path(P) + '"/>'; $('nsTip').textContent = 'The dashed line is what your choice would cause. A good answer passes through the dots and agrees with the two flow meters.'; }
    ev.d.forEach(function (d, i) { o += '<line class="g-stem" x1="' + X(G[i]) + '" x2="' + X(G[i]) + '" y1="' + Y(0) + '" y2="' + Y(d) + '"/><circle class="g-dot" cx="' + X(G[i]) + '" cy="' + Y(d) + '" r="6"/>' + tx(X(G[i]), Y(d) + (d < 0 ? 21 : -12), sg(d, 1), 'v halo'); });
    for (k = 0; k <= 40; k += 10) o += tx(X(k), H - 8, k + (k ? '' : ' km'), ''); o += pin(T - 12, B, T - 2);
  } else if (tab === 'rec') {
    $('nsCap').textContent = open ? 'Each line is one gauge, in its place along the pipe. Time runs downwards, and the zero is the first movement seen.' : 'The fast recorder wakes up when a pressure moves suddenly. Nothing has triggered it yet.';
    if (open) { var F = S.fast(c), z = 0, T2 = 34, B2 = H - 28, i, j; if (F.wave) { var a = 1e9; G.forEach(function (g) { a = Math.min(a, Math.abs(g - c.km) * 1000 / S.A); }); z = a; }
      var t0 = -6, t1 = W < 600 ? 44 : 44, Yt = function (t) { return T2 + (t - t0) / (t1 - t0) * (B2 - T2); }, amp = 0.8; G.forEach(function (g, n) { var b = F.p[n][60]; F.p[n].forEach(function (v) { amp = Math.max(amp, Math.abs(v - b)); }); }); var sc = (W - 2 * M) * 2.6 / 42 / amp;
      for (i = 0; i <= 40; i += 10) o += '<line class="' + (i ? 'g-axis' : 'g-zero') + '" x1="' + (W < 600 ? 22 : 38) + '" x2="' + (W - 4) + '" y1="' + Yt(i) + '" y2="' + Yt(i) + '"/>' + tx(W < 600 ? 18 : 34, Yt(i) + 4, i + (W < 600 ? '' : ' s'), '', 'end');
      G.forEach(function (g, n) { var b = 0, k = 0, P = []; for (j = 0; j < F.t.length && F.t[j] < 0; j++) { b += F.p[n][j]; k++; } b /= k; for (j = 0; j < F.t.length; j++) { var t = F.t[j] - z; if (t >= t0 && t <= t1) P.push([X(g) + (F.p[n][j] - b) * sc, Yt(t)]); } o += '<line class="g-axis" x1="' + X(g) + '" x2="' + X(g) + '" y1="' + T2 + '" y2="' + B2 + '"/><path class="g-trace" d="' + path(P) + '"/>' + tx(X(g), H - 8, g + (n ? '' : ' km'), ''); });
      if (F.wave && placed() && !mine(cur()).done) { var near = 1e9; G.forEach(function (g) { near = Math.min(near, Math.abs(g - guess.km) * 1000 / S.A); }); var fan = function (e) { var t = -near + Math.abs(e - guess.km) * 1000 / S.A, k = e; if (t > t1) { k = guess.km + (e > guess.km ? 1 : -1) * (t1 + near) * S.A / 1000; t = t1; } return [X(k), Yt(t)]; };
        o += '<path class="g-fan" d="' + path([fan(0), [X(guess.km), Yt(-near)], fan(42)]) + '"/>'; $('nsTip').textContent = 'The dashed lines show when a wave from your point would arrive, at 1,050 m/s. Move the point until every gauge starts to move on the line.'; }
      else $('nsTip').textContent = F.wave ? 'A pressure wave passed along the pipe. Full width of a swing: ' + amp.toFixed(1) + ' m. Choose a fault and a place to test it.' : 'No wave travelled along the pipe in this record.';
      o += pin(T2 - 8, B2, T2 - 2); }
  } else {
    var end = now(), s0 = Math.max(S.EPOCH, end - 10800), R = [], h1 = [30, (H - 40) / 2 - 6], h2 = [(H - 40) / 2 + 36, H - 28]; for (var u = Math.ceil(s0 / 60) * 60; u <= end; u += 60) R.push(S.read(u, true));
    $('nsCap').innerHTML = 'Flow leaving the station and reaching the tank (l/s), and the pressure at one gauge (m), one reading a minute.'; $('nsTip').innerHTML = '<label>Gauge <select id="nsG">' + G.map(function (g, i) { return '<option value="' + i + '"' + (i === trend ? ' selected' : '') + '>' + (g ? g + ' km' : 'at the pumps') + '</option>'; }).join('') + '</select></label>';
    var Xt = function (t) { return M - 30 + (t - s0) / Math.max(600, end - s0) * (W - M + 18); }, ser = function (get, box, extra) { var a = []; extra.concat([get]).forEach(function (g) { R.forEach(function (r) { a.push(g(r)); }); }); var lo = Math.min.apply(null, a), hi = Math.max.apply(null, a), pd = Math.max(1, (hi - lo) * 0.12); lo -= pd; hi += pd; return { y: function (v) { return box[1] - (v - lo) / (hi - lo) * (box[1] - box[0]); }, lo: lo, hi: hi }; };
    var q0 = function (r) { return r.q[0] * 1000; }, q1 = function (r) { return r.q[1] * 1000; }, pg = function (r) { return r.p[trend]; }, pe = function (r) { return S.expected(r.t).p[trend]; }, A1 = ser(q0, h1, [q1]), A2 = ser(pg, h2, [pe]);
    [[A1, h1], [A2, h2]].forEach(function (a) { var d = a[0].hi - a[0].lo, st = [1, 2, 5, 10, 20, 50, 100].filter(function (s) { return d / s <= 5; })[0] || 100; for (var v = Math.ceil(a[0].lo / st) * st; v <= a[0].hi; v += st) o += '<line class="g-axis" x1="' + (M - 30) + '" x2="' + (W - 10) + '" y1="' + a[0].y(v) + '" y2="' + a[0].y(v) + '"/>' + tx(M - 36, a[0].y(v) + 4, v, '', 'end'); });
    var li = function (g, A, cl) { return '<path class="' + cl + '" d="' + path(R.map(function (r) { return [Xt(r.t), A.y(g(r))]; })) + '"/>'; };
    o += li(q0, A1, 'g-t1') + li(q1, A1, 'g-t2') + li(pe, A2, 'g-norm') + li(pg, A2, 'g-t1');
    o += '<text x="' + (M - 28) + '" y="18" class="lab" style="fill:var(--water);font-weight:600">Leaving the station</text><text x="' + (M + 118) + '" y="18" class="lab" style="fill:var(--air);font-weight:600">Reaching the tank</text>' + tx(M - 28, h2[0] - 10, 'Pressure ' + (G[trend] ? 'at ' + G[trend] + ' km' : 'at the pumps') + ', normal dashed', 'lab', 'start');
    for (u = Math.ceil(s0 / 3600) * 3600; u <= end; u += 3600) o += tx(Math.min(W - 34, Math.max(M - 10, Xt(u))), H - 8, hm(u), '');
    if (open) { var xa = Xt(c.start + 180); if (xa > M - 30) o += '<line class="g-pinl" stroke-dasharray="3 3" x1="' + xa + '" x2="' + xa + '" y1="' + h1[0] + '" y2="' + h2[1] + '"/>'; }
  }
  svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H); svg.innerHTML = o; if ($('nsG')) $('nsG').onchange = function () { trend = +this.value; plot(); }; W = w0; M = m0;
}

/* ---------------- the diagnosis card ---------------- */
function where() {
  var t = guess.type, b = function (l, v, on) { return '<button type="button" data-w="' + v + '" aria-pressed="' + on + '">' + l + '</button>'; }; if (!t) return '';
  if (t === 'leak') return '<fieldset><legend>Where? Drag the point on the drawing, or slide.</legend><span class="ns-km" id="nsKm">' + guess.km.toFixed(1) + ' km</span><input type="range" id="nsSl" min="0" max="42" step="0.1" value="' + guess.km + '" aria-label="Position of the leak, km"></fieldset>';
  if (t === 'valve' || t === 'air') return '<fieldset><legend>' + (t === 'valve' ? 'Which valve chamber, km?' : 'Which high point, km?') + '</legend><div class="ns-where">' + (t === 'valve' ? S.VALVE : S.HIGH).map(function (k) { return b(k.toFixed(1), k, guess.km === k); }).join('') + '</div></fieldset>';
  if (t === 'gauge') return '<fieldset><legend>Which gauge, km?</legend><div class="ns-where">' + G.map(function (g, i) { return b(g, i, guess.at === i); }).join('') + '</div></fieldset>';
  if (t === 'meter') return '<fieldset><legend>Which meter?</legend><div class="ns-where two">' + b('At the station', 0, guess.at === 0) + b('At the tank', 1, guess.at === 1) + '</div></fieldset>';
  return '<fieldset><legend>Which pump?</legend><div class="ns-where">' + 'ABCD'.split('').map(function (l, i) { return b(l, i, guess.at === i); }).join('') + '</div></fieldset>';
}
function ready() { return guess.type && (placed() ? guess.km !== null : guess.at >= 0); }
function place(c) { return c.type === 'gauge' ? (G[c.at] ? 'the gauge at ' + G[c.at] + ' km' : 'the gauge at the pumps') : c.type === 'meter' ? (c.at ? 'the meter at the tank' : 'the meter at the station') : c.type === 'pump' ? 'pump ' + 'ABCD'[c.at] : c.km.toFixed(1) + ' km'; }
function why(c) {
  var T = S.truth(c.start + 5400), lost = (T.s.qin - T.s.qout) * 1000, a = function (u, t) { return ' <a href="' + u + '">' + t + '</a>.'; };
  return { leak: 'The leak took ' + Math.round(lost) + ' l/s. The station sent more water than the tank received, and the pressure change bends at the leak. ' + (c.sudden ? 'It opened suddenly, so each gauge started to fall when the wave reached it.' : 'It grew slowly, so no wave was recorded and only the bend shows the place.') + a('surge-model-field-validation.html', 'How loggers find the place'),
    valve: 'The chamber at ' + place(c) + ' was left partly closed and cost about ' + Math.round(T.s.qin * T.s.qin * c.k) + ' m of pressure. Gauges before it went up and gauges after it went down, both meters still agreed, and the change took seconds.' + a('water-hammer-control-valve.html', 'What a closing valve does'),
    air: 'Air collected at the high point at ' + place(c) + ' and narrowed the pipe, which cost about ' + Math.round(T.s.qin * T.s.qin * c.k) + ' m. The step looks like a closed valve, but it grew over 40 minutes and sent no wave.' + a('air-valves-pipeline-safety.html', 'Why air valves matter'),
    gauge: 'Only one gauge moved, by ' + sg(c.off, 1) + ' m. Its neighbours and both flows stayed normal, and real water cannot change pressure at one place alone.' + a('transient-analysis-scada.html', 'What SCADA really records'),
    meter: 'One meter drifted by ' + sg((c.fac - 1) * 100, 1) + ' %. It looked like missing water, but a real leak would have moved the pressures too.' + a('non-revenue-water-leakage.html', 'Meter errors in the water balance'),
    pump: 'Pump ' + 'ABCD'[c.at] + ' lost ' + Math.round((1 - c.w) * 100) + ' % of its head. All pressures and both flows fell together, and its power dropped below its partner&rsquo;s.' + a('pump-life-cycle-cost.html', 'What a worn pump costs') }[c.type];
}
function hint(c) {
  var g = guess.type;
  if (g === c.type) return { leak: 'You are right that it leaks, but the ground is dry at ' + guess.km.toFixed(1) + ' km. Look again for the bend' + (c.sudden ? ', or fit the lines in the fast record.' : '.'), valve: 'That chamber is fully open. The step lies between the last gauge that went up and the first that went down.', air: 'No air came out there. The step lies between the last gauge that went up and the first that went down.', gauge: 'That gauge is right. Look for the one that moved alone.', meter: 'That meter is right. Compare each flow with its normal value.', pump: 'That pump is healthy or stopped. Compare the power of the running pumps.' }[g];
  var first = { leak: 'The crew walked the line and found no water. ', valve: 'The crew found every valve open. ', air: 'The crew opened the air valves and little came out. ', gauge: 'The crew tested the gauge and it reads correctly. ', meter: 'The crew tested both meters and they agree with the reference. ', pump: 'The crew tested the pump and it follows its curve. ' }[g];
  return first + { leak: 'Compare the two flow meters again, then the pressures.', valve: 'Some gauges went up and others went down. Check how quickly it happened.', air: 'Some gauges went up and others went down. Check how quickly it happened.', gauge: 'Count how many gauges really moved.', meter: 'The pressures are all normal. What can change without moving a single gauge?', pump: 'All the pressures fell, and both meters agree. Look at the start of the line.' }[c.type];
}
function card() {
  var n = cur(), p = phase(), c = S.caseOf(n), me = mine(n), el = $('nsCard'), o;
  if (p !== 'open') {
    o = '<h2>All normal</h2><p>' + (p === 'quiet' ? 'Case ' + n + ' will open within ' + Math.max(1, Math.ceil((c.open + 1140 - now()) / 60)) + ' minutes. Watch the readings, or solve an earlier case now.' : 'The crew has repaired the pipeline. The next case starts in the coming minutes.') + '</p>';
    var k = p === 'fixed' ? n : n - 1; if (k > 0) o += '<button type="button" class="yp-btn" data-open="' + k + '">Open case ' + k + '</button>'; el.innerHTML = o; return; }
  if (me.done) {
    var ok = me.ok, next = 0; for (var i = n - 1; i > 0 && i > n - 9; i--) if (!mine(i).done) { next = i; break; }
    o = '<p class="ns-big">' + (ok ? 'Fault found' : 'The answer') + '</p><p class="' + (ok ? 'ns-ok' : 'ns-fb') + '"><b>' + NAME[c.type] + ', ' + place(c) + '.</b> ' + why(c) + '</p>';
    if (ok) o += '<div class="ns-stat"><div><b>' + dur(me.secs) + '</b><span>your time</span></div><div><b>' + me.tries + '</b><span>' + (me.tries === 1 ? 'crew sent' : 'crews sent') + '</span></div><div><b>' + (c.type === 'leak' ? Math.round(me.err * 10) * 100 + ' m' : 'exact') + '</b><span>from the fault</span></div></div>';
    o += '<button type="button" class="yp-btn" id="nsShare">' + (ok ? 'Copy my result' : 'Copy the link to this case') + '</button><div class="ns-alt">' + (next ? '<button type="button" class="yp-link" data-open="' + next + '">Solve case ' + next + '</button>' : '<span></span>') + '<button type="button" class="yp-link" id="nsAgain">Try it again</button></div>';
  } else {
    if (!me.t) keep(n, { t: Math.round(Date.now() / 1000) }); var young = !replay && now() - c.start < 2700;
    o = '<h2>Case ' + n + '</h2><p>Something changed at ' + hm(c.start + 180) + ' UTC. Use the evidence, then send a crew.' + (young ? ' It may still be growing, so the signs can get clearer.' : '') + '</p>' + (said ? '<p class="ns-fb" role="status">' + said + '</p>' : '');
    o += '<fieldset><legend>What happened?</legend>' + S.TYPES.map(function (t) { return '<label class="ns-opt"><input type="radio" name="nsT" value="' + t + '"' + (guess.type === t ? ' checked' : '') + '>' + NAME[t] + '</label>'; }).join('') + '</fieldset>' + where();
    o += '<button type="button" class="yp-btn" id="nsSend"' + (ready() ? '' : ' disabled') + '>Send the crew</button><div class="ns-alt"><button type="button" class="yp-link" id="nsLink">Copy the link to this case</button><button type="button" class="yp-link" id="nsTell">Show the answer</button></div>';
  }
  el.innerHTML = o;
}
function send() {
  var n = cur(), c = S.caseOf(n), g = guess, right = g.type === c.type && (c.type === 'leak' ? Math.abs(g.km - c.km) <= 2 : c.km ? g.km === c.km : g.at === c.at), me = mine(n), tries = (me.tries || 0) + 1, to = placed() ? g.km : g.type === 'gauge' ? G[g.at] : g.type === 'meter' ? g.at * 42 : 0;
  $('nsSend').disabled = true; $('nsSend').textContent = 'The crew is on the way';
  var t0 = performance.now(), T = still ? 0 : 500 + to * 25, done = function () { crew = null; if (cur() !== n) return;
    if (right) { keep(n, { done: 1, ok: 1, tries: tries, err: c.type === 'leak' ? Math.abs(g.km - c.km) : 0, secs: Math.round(Date.now() / 1000) - (me.t || Math.round(Date.now() / 1000)) }); said = ''; } else { keep(n, { tries: tries }); said = hint(c); }
    if (window.gtag) window.gtag('event', 'fault_case', { result: right ? 'solved' : 'missed', fault: c.type }); all(); };
  (function step() { var f = T ? (performance.now() - t0) / T : 1; if (f >= 1) { done(); return; } crew = to * f; section(); requestAnimationFrame(step); })();
}
function cases() {
  var top = S.number(clock()) - (replay ? 0 : 1), a = [], s = store(), k = 0, sum = 0, tr = 0; if (S.caseOf(S.number(clock())).start + 180 > clock()) top = Math.min(top, S.number(clock()) - 1); for (var n = top; n > 0 && a.length < 8; n--) a.push(n);
  Object.keys(s).forEach(function (n) { if (s[n].ok) { k++; tr += s[n].tries; sum += s[n].secs; } });
  $('nsMine').textContent = k ? 'You have solved ' + k + (k === 1 ? ' case' : ' cases') + ', with ' + (tr / k).toFixed(1) + ' crews and ' + dur(sum / k) + ' for each on average. Your record stays on this device.' : 'Eight new cases a day. Past cases stay here, and everyone can still try them.';
  $('nsCases').innerHTML = a.map(function (n) { var c = S.caseOf(n), m = s[n] || {}; return '<button type="button" data-open="' + n + '"' + (replay === n ? ' class="cur"' : '') + '><b>Case ' + n + '</b>' + (m.ok ? '<span class="ok">Solved: ' + NAME[c.type].toLowerCase() + '</span>' : m.done ? NAME[c.type] : 'Not solved yet') + '<small>' + day(c.start) + ', ' + hm(c.start + 180) + ' UTC</small></button>'; }).join('') || '<p>The first case is still running.</p>';
}
function bar() { var t = now(), p = phase(), n = cur(); $('nsLive').classList.toggle('still', !!replay); $('nsMode').textContent = replay ? 'Case ' + n + ', replay' : 'Live'; $('nsClock').textContent = day(t) + ', ' + hm(t) + (replay ? '' : ':' + two(new Date(t * 1000).getUTCSeconds())) + ' UTC'; var s = $('nsState'), x = p !== 'open' ? 'Running normally' : mine(n).done ? 'Case ' + n + ' is closed for you' : 'Fault on the pipeline'; if (s.textContent !== x) s.textContent = x; s.className = p === 'open' && !mine(n).done ? 'on' : ''; $('nsBack').hidden = !replay; }
function size() { W = Math.max(320, $('nsSec').clientWidth); M = W < 600 ? 34 : 66; }
function all() { size(); bar(); section(); readings(); plot(); card(); cases(); }
function moved() { section(); plot(); if ($('nsKm')) { $('nsKm').textContent = guess.km.toFixed(1) + ' km'; $('nsSl').value = guess.km; } }
function open(n) { var top = S.number(clock()); n = Math.floor(n); if (!(n > 0) || n > top) n = 0; if (n === top && clock() >= S.caseOf(n).start + 180 && clock() < S.caseOf(n).end) n = 0; if (n === top && clock() < S.caseOf(n).end) n = 0; replay = n; guess = { type: '', km: 21, at: -1 }; said = ''; cache = {}; history.replaceState(null, '', n ? '#case=' + n : location.pathname); all(); }

/* ---------------- actions ---------------- */
function setKm(v) { v = Math.min(42, Math.max(0, v)); if (guess.type === 'leak') guess.km = Math.round(v * 10) / 10; else { var L = guess.type === 'valve' ? S.VALVE : S.HIGH, b = L[0]; L.forEach(function (k) { if (Math.abs(k - v) < Math.abs(b - v)) b = k; }); if (b === guess.km) return; guess.km = b; card(); } moved(); }
function drag(id) { var svg = $(id), on = false, at = function (e) { var r = svg.getBoundingClientRect(), w = r.width, m = id === 'nsSec' ? (w < 600 ? 34 : 66) : PM(w); return (e.clientX - r.left - m) / (w - 2 * m) * 42; };
  svg.addEventListener('pointerdown', function (e) { if (!e.target.closest('.g-grab')) return; on = true; svg.setPointerCapture(e.pointerId); e.preventDefault(); });
  svg.addEventListener('pointermove', function (e) { if (on) setKm(at(e)); }); svg.addEventListener('pointerup', function () { on = false; }); svg.addEventListener('pointercancel', function () { on = false; });
  svg.addEventListener('click', function (e) { if (!placed() || phase() !== 'open' || mine(cur()).done || e.target.closest('.g-grab') || (id === 'nsPlot' && tab === 'trd')) return; setKm(at(e)); });
  svg.addEventListener('keydown', function (e) { var d = { ArrowLeft: -1, ArrowRight: 1, ArrowDown: -1, ArrowUp: 1 }[e.key]; if (!d || !e.target.closest('.g-grab')) return; e.preventDefault(); if (guess.type === 'leak') setKm(guess.km + d * (e.shiftKey ? 1 : 0.1)); else { var L = guess.type === 'valve' ? S.VALVE : S.HIGH; setKm(L[Math.min(L.length - 1, Math.max(0, L.indexOf(guess.km) + d))]); } var g = svg.querySelector('.g-grab'); if (g) g.focus(); }); }
drag('nsSec'); drag('nsPlot');
function copy(b, t) { var o = b.textContent, ok = function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = o; }, 1600); }; navigator.clipboard.writeText(t).then(ok, function () { window.prompt('Copy this:', t); }); }
function link(n) { return 'https://abokhatwa.com/never-sleeps.html#case=' + n; }
$('nsCard').addEventListener('change', function (e) { if (e.target.name !== 'nsT') return; var t = e.target.value; guess = { type: t, km: t === 'leak' ? 21 : null, at: -1 }; card(); section(); plot(); var r = document.querySelector('input[name=nsT][value=' + t + ']'); if (r) r.focus({ preventScroll: true }); });
$('nsCard').addEventListener('input', function (e) { if (e.target.id === 'nsSl') setKm(+e.target.value); });
$('nsCard').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; var n = cur(), c = S.caseOf(n), m = mine(n);
  if (b.dataset.w !== undefined) { if (placed()) guess.km = +b.dataset.w; else guess.at = +b.dataset.w; card(); section(); plot(); }
  else if (b.id === 'nsSend') send(); else if (b.id === 'nsLink') copy(b, link(n));
  else if (b.id === 'nsTell') { if (b.dataset.sure) { keep(n, { done: 1, ok: 0, tries: m.tries || 0 }); said = ''; all(); } else { b.dataset.sure = 1; b.textContent = 'Press again to show it'; } }
  else if (b.id === 'nsAgain') { keep(n, { done: 0, ok: 0, tries: 0, t: Math.round(Date.now() / 1000) }); guess = { type: '', km: 21, at: -1 }; said = ''; all(); }
  else if (b.id === 'nsShare') copy(b, m.ok ? 'The Pipeline That Never Sleeps, case ' + n + ': fault found in ' + dur(m.secs) + ' with ' + m.tries + (m.tries === 1 ? ' crew' : ' crews') + (c.type === 'leak' ? ', ' + Math.round(m.err * 10) * 100 + ' m from the exact point' : '') + '. Can you do better? ' + link(n) : link(n)); });
document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-open]'); if (b) { open(+b.dataset.open); $('nsWork').scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'center' }); } });
$('nsBack').onclick = function () { open(0); };
document.querySelector('.ns-tabs').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; tab = b.dataset.t; document.querySelectorAll('.ns-tabs button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); plot(); });

/* ---------------- data ---------------- */
var CITE = 'Abokhatwa, M. (2026). The Pipeline That Never Sleeps: simulated pumped main with labelled faults, model ' + S.MODEL + '. https://abokhatwa.com/never-sleeps.html';
$('nsCiteText').textContent = CITE + '  (CC BY-NC 4.0)'; $('nsCite').onclick = function () { copy(this, CITE); };
$('nsCsv').onclick = function () { var b = this, o = b.textContent; b.disabled = true; b.textContent = 'Preparing'; var t1 = Math.floor(clock() / 60) * 60, t = Math.max(S.EPOCH, t1 - $('nsSpan').value * 86400), open = S.number(clock()), L = ['time_utc,pumps_running,' + G.map(function (g) { return 'pressure_' + g + 'km_m'; }).join() + ',flow_station_lps,flow_tank_lps,power_a_kw,power_b_kw,power_c_kw,power_d_kw,tank_level_m,case,fault,fault_place,fault_growth'];
  (function part() { for (var i = 0; i < 1500 && t <= t1; i++, t += 60) { var r = S.read(t, true), c = S.caseOf(S.number(t)), g = S.grow(c, t), shut = c.n < open; L.push([new Date(t * 1000).toISOString().slice(0, 16) + 'Z', r.n].concat(r.p.map(function (v) { return v.toFixed(2); }), r.q.map(function (v) { return (v * 1000).toFixed(1); }), r.kw.map(function (v) { return v.toFixed(0); }), [S.tank(t).level.toFixed(3), c.n, shut ? (g > 0 ? c.type : 'none') : 'open_case', shut && g > 0 ? (c.km !== undefined ? c.km + ' km' : c.type === 'gauge' ? G[c.at] + ' km' : c.type === 'meter' ? ['station', 'tank'][c.at] : 'ABCD'[c.at]) : '', shut ? g.toFixed(2) : '']).join()); }
    if (t <= t1) { setTimeout(part, 0); return; } var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([L.join('\n') + '\n'], { type: 'text/csv' })); a.download = 'never-sleeps-model' + S.MODEL + '-' + new Date(t1 * 1000).toISOString().slice(0, 10) + '.csv'; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000); b.disabled = false; b.textContent = o; })(); };

/* ---------------- run ---------------- */
var lastScan = 0, lastMin = 0, lastPhase = '';
function tick() { if (!replay) { bar(); var t = clock(), s = Math.floor(t / S.SCAN), m = Math.floor(t / 60), p = phase() + cur(); if (p !== lastPhase) { if (lastPhase) { said = ''; guess = { type: '', km: 21, at: -1 }; } lastPhase = p; lastScan = s; lastMin = m; all(); return; } if (s !== lastScan && !document.querySelector('.g-grab:active') && crew === null) { lastScan = s; section(); readings(); } if (m !== lastMin) { lastMin = m; var a = document.activeElement; if (!a || a.id !== 'nsG') plot(); if (p.indexOf('open') !== 0) card(); } } }
var rs; addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(function () { size(); section(); plot(); }, 120); });
function fromHash() { var m = /case=(\d+)/.exec(location.hash); open(m ? +m[1] : 0); lastPhase = phase() + cur(); }
addEventListener('hashchange', fromHash); fromHash(); setInterval(tick, 1000);
/* a wrong device clock would show another moment: use the time of the web server */
fetch('favicon-32.png', { method: 'HEAD', cache: 'no-store' }).then(function (r) { var d = Date.parse(r.headers.get('date')), age = +r.headers.get('age') || 0; if (d) { var o = (d - Date.now()) / 1000 + age; if (Math.abs(o) > 20) { off = o; fromHash(); } } }).catch(function () {});
window.NSP = { guess: function () { return guess; }, phase: phase, cur: cur, open: open, shift: function (s) { off = s; lastPhase = ''; replay = 0; all(); } };
})();
