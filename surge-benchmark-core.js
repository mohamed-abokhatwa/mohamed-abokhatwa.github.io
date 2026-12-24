/* surge-benchmark-core.js: reads a result from any program and compares it with the reference curve. Runs in the browser and in node. */
(function (root) {
'use strict';
var UNITS = { m: 1, bar: 10.19716, kPa: .1019716, MPa: 101.9716, psi: .7030696, ft: .3048 };
/* the text of a table: columns split by tab, semicolon, comma or spaces; decimal commas are understood when the columns are split by something else */
function read(text) {
  var lines = String(text).replace(/^\uFEFF/, '').split(/\r?\n/).filter(function (l) { return l.trim(); }); if (!lines.length) return { error: 'There is nothing to read yet.' };
  var body = lines.slice(0, 60).join('\n'), sep = body.indexOf('\t') >= 0 ? /\t/ : body.indexOf(';') >= 0 ? /;/ : /\d,\d+[ ]+-?\d/.test(body) && !/,[ ]/.test(body) ? /\s+/ : body.indexOf(',') >= 0 ? /,/ : /\s+/, comma = String(sep) !== '/,/', head = null, rows = [];
  function num(c) { c = c.trim().replace(/^"|"$/g, ''); if (comma) c = c.replace(/^(-?\d+),(\d+(?:e[+-]?\d+)?)$/i, '$1.$2'); return /^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(c) ? +c : NaN; }
  lines.forEach(function (l) { var c = l.trim().split(sep), v = c.map(num); if (v.length > 1 && isFinite(v[0]) && v.slice(1).some(isFinite)) rows.push(v); else if (!rows.length && c.length > 1) head = c.map(function (x) { return x.trim().replace(/^"|"$/g, ''); }); });
  if (rows.length < 5) return { error: 'I need at least five rows, each with a time and a pressure.' };
  var n = Math.min.apply(0, rows.map(function (r) { return r.length; })), names = []; for (var i = 1; i < n; i++) names.push(head && head[i] ? head[i] : 'Column ' + (i + 1));
  rows.sort(function (a, b) { return a[0] - b[0]; }); return { rows: rows, names: names, cols: n };
}
function at(t, h, x) { var n = t.length; if (x <= t[0]) return h[0]; if (x >= t[n - 1]) return h[n - 1]; var a = 0, b = n - 1; while (b - a > 1) { var m = (a + b) >> 1; if (t[m] <= x) a = m; else b = m; } return t[b] === t[a] ? h[b] : h[a] + (h[b] - h[a]) * (x - t[a]) / (t[b] - t[a]); }
/* lowest and highest value of the reference within a short time either side */
function band(r, x, w) { var lo = at(r.t, r.h, x - w), hi = lo, v = at(r.t, r.h, x + w); lo = Math.min(lo, v); hi = Math.max(hi, v); var a = 0, b = r.t.length; while (a < b) { var m = (a + b) >> 1; if (r.t[m] < x - w) a = m + 1; else b = m; } for (; a < r.t.length && r.t[a] <= x + w; a++) { if (r.h[a] < lo) lo = r.h[a]; if (r.h[a] > hi) hi = r.h[a]; } return [lo, hi]; }
/* how far a curve is from the reference: typical and worst distance outside the band, highest and lowest */
function measure(r, t, h, T, w) {
  var d = [], N = 1200, x0 = Math.max(0, t[0]), x1 = Math.min(T, t[t.length - 1]), hi = -1e9, lo = 1e9, th = 0, tl = 0, i; for (i = 0; i <= N; i++) { var x = x0 + (x1 - x0) * i / N, v = at(t, h, x), b = band(r, x, w); d.push(v < b[0] ? b[0] - v : v > b[1] ? v - b[1] : 0); }
  for (i = 0; i < t.length; i++) if (t[i] >= -w && t[i] <= T + 1e-9) { if (h[i] > hi) { hi = h[i]; th = t[i]; } if (h[i] < lo) { lo = h[i]; tl = t[i]; } }
  var s = d.reduce(function (a, b) { return a + b * b; }, 0); d.sort(function (a, b) { return a - b; }); return { rms: Math.sqrt(s / d.length), p95: d[Math.floor(.95 * (d.length - 1))], hi: hi, lo: lo, th: th, tl: tl };
}
function rmsTo(t, h, m, T, k) { var s = 0, n = 0, e = Math.min(T, t[t.length - 1]); for (var i = 1; i < m.length; i++) { var x = i / (m.length - 1) * T; if (x > e) break; var d = at(t, h, x) - m[i]; s += d * d; n++; } return Math.sqrt(s / Math.max(1, n)); }
/* ref: {t,h,hi,lo} T: length of the problem, period: 4L/a or the slow swing, mist: [{l,fix,h}] */
function check(ref, T, period, t, h, mist) {
  var swing = ref.hi[0] - ref.lo[0], w = .015 * period, out = { notes: [] }, base = measure(ref, t, h, T, w), best = base, bt = t, i;
  /* the event may start later in the user's file */
  var h0 = ref.start === undefined ? ref.h[0] : ref.start;
  if (base.rms > .01 * swing && Math.abs(h[0] - h0) < .1 * swing) {
    var s0 = onset(t, h, swing) - onset(ref.t, ref.h, swing, h0); if (s0 > .04 * period && s0 < .7 * t[t.length - 1]) {
      var q = function (z) { return quick(ref, t.map(function (x) { return x - z; }), h, T, w); }, c = s0, v = q(c), st = period / 40; for (i = 0; i < 9; i++) { [c - st, c + st].forEach(function (z) { var m = q(z); if (m < v) { v = m; c = z; } }); st /= 2; }
      if (Math.abs(c - s0) > .06 * period) c = s0; if (q(c) < .8 * q(0)) { bt = t.map(function (x) { return x - c; }); best = measure(ref, bt, h, T, w); out.shift = c; } } }
  out.t = bt; out.h = h; out.m = best; out.swing = swing; out.dHi = best.hi - ref.hi[0]; out.dLo = best.lo - ref.lo[0]; out.eHi = Math.abs(out.dHi) / swing * 100; out.eLo = Math.abs(out.dLo) / swing * 100; out.eShape = best.p95 / swing * 100; out.short = bt[bt.length - 1] < T * .98;
  var e = Math.max(out.eHi, out.eLo, out.eShape / 2); out.level = e <= 1 ? 'ok' : e <= 5 ? 'near' : 'off';
  if (out.level !== 'ok') {
    var r0 = best.rms, c2 = [];
    [['The unit looks wrong', 'These numbers fit if they are in kPa. Change the unit.', UNITS.kPa], ['The unit looks wrong', 'These numbers fit if they are in bar. Change the unit.', UNITS.bar], ['The unit looks wrong', 'These numbers fit if they are in psi. Change the unit.', UNITS.psi], ['The unit looks wrong', 'These numbers fit if they are in feet. Change the unit.', UNITS.ft], ['The unit looks wrong', 'These numbers fit if they are in metres of water. Change the unit.', 1]].forEach(function (u) { if (out.unit && Math.abs(u[2] - out.unit) < 1e-9) return; var k = u[2] / (check.unit || 1); if (Math.abs(k - 1) < 1e-6) return; var m = measure(ref, bt, h.map(function (v) { return v * k; }), T, w); if (m.rms < .03 * swing) c2.push([m.rms, u[0], u[1]]); });
    var L = (mist || []).map(function (m) { return { m: m, d: rmsTo(bt, h, m.h, T) }; }).sort(function (a, b) { return a.d - b.d; }), dif = 0, n = 0; for (i = 1; i <= 300; i++) { var x = i / 300 * Math.min(T, bt[bt.length - 1]); dif += at(bt, h, x) - at(ref.t, ref.h, x); n++; } dif /= n; var mo = measure(ref, bt, h.map(function (v) { return v - dif; }), T, w);
    if (Math.abs(dif) > .01 * swing && mo.rms < .012 * swing && !(L.length && L[0].d < .6 * rmsTo(bt, h.map(function (v) { return v - dif; }), refAt(ref, T, L[0].m.h.length), T))) c2.push([mo.rms, 'Every value is ' + Math.abs(dif).toFixed(1) + ' m too ' + (dif > 0 ? 'high' : 'low'), Math.abs(dif - 10.33) < .4 ? 'This is atmospheric pressure. The answers here are gauge heads, so use gauge pressure.' : 'The shape is right. Check the reservoir level, the datum, or whether your program gives pressure where the answer here is head above the datum.']);
    c2.sort(function (a, b) { return a[0] - b[0]; }); if (c2.length) out.cause = { l: c2[0][1], fix: c2[0][2], sure: true };
    else if (mist) { var own = rmsTo(bt, h, refAt(ref, T, mist.length ? mist[0].h.length : 301), T); if (L.length && L[0].d < .6 * own) out.cause = { l: L[0].m.l, fix: L[0].m.fix, sure: L[0].d < .25 * own, h: L[0].m.h, second: L[1] && L[1].d < 1.3 * L[0].d && L[1].d < .6 * own ? L[1].m : null }; }
  }
  return out;
}
/* the moment a curve first leaves its starting value by 2 % of the swing */
function onset(t, h, sw, h0) { if (h0 === undefined) h0 = h[0]; if (Math.abs(h[0] - h0) > .02 * sw) return t[0]; for (var i = 1; i < t.length; i++) if (Math.abs(h[i] - h0) > .02 * sw) { var a = Math.abs(h[i - 1] - h0), b = Math.abs(h[i] - h0); return t[i - 1] + (t[i] - t[i - 1]) * (.02 * sw - a) / (b - a || 1); } return 0; }
function refAt(r, T, n) { var o = []; for (var i = 0; i < n; i++) o.push(at(r.t, r.h, i / (n - 1) * T)); return o; }
function quick(r, t, h, T, w) { var s = 0, n = 0, e = Math.min(T, t[t.length - 1]); if (e < T * .25) return 1e9; for (var i = 0; i <= 240; i++) { var x = e * i / 240, v = at(t, h, x), b = band(r, x, w), d = v < b[0] ? b[0] - v : v > b[1] ? v - b[1] : 0; s += d * d; n++; } return Math.sqrt(s / n); }
/* only the highest and the lowest value */
function two(ref, hi, lo) { var s = ref.hi[0] - ref.lo[0], a = Math.abs(hi - ref.hi[0]) / s * 100, b = Math.abs(lo - ref.lo[0]) / s * 100, e = Math.max(a, b); return { dHi: hi - ref.hi[0], dLo: lo - ref.lo[0], eHi: a, eLo: b, swing: s, level: e <= 1 ? 'ok' : e <= 5 ? 'near' : 'off' }; }
var X = { read: read, check: check, two: two, at: at, UNITS: UNITS, measure: measure }; if (typeof module !== 'undefined' && module.exports) module.exports = X; else root.OSB = X;
})(typeof window !== 'undefined' ? window : this);
