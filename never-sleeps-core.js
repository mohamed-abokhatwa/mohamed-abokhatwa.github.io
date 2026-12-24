/* The Pipeline That Never Sleeps: one invented pumped main, computed from the clock.
   No server: the same second gives the same readings to every visitor.
   MODEL 1 is frozen once published. Any change to the numbers needs a new model number, or old cases and downloaded data stop matching. */
(function (root) {
'use strict';
var MODEL = 1, EPOCH = Date.UTC(2026, 11, 24) / 1000, WIN = 10800, DAY = 86400, G = 9.81, SEED = 0x51A7E;
var L = 42000, N = 210, DX = 200, D = 0.88, AR = Math.PI * D * D / 4, EPS = 1e-4, NU = 1e-6, A = 1050;
var SUMP = 12, HOUT = 121, H0 = 205, KP = 500, SCAN = 5, LEVEL0 = 3, TANK = 2400;
var PROF = [[0, 8], [3, 14], [5, 22], [8.6, 58], [11, 38], [13.6, 78], [17, 52], [20, 30], [23, 24], [26, 60], [29, 84], [33, 108], [36, 92], [39, 101], [42, 118]];
var GAUGE = [0, 5, 11, 17, 23, 29, 35, 41], VALVE = [2.6, 9.8, 15.2, 20.4, 26.2, 31, 38.4], HIGH = [8.6, 13.6, 33];
var TYPES = ['leak', 'valve', 'air', 'gauge', 'meter', 'pump'];

/* ---------- repeatable random numbers ---------- */
function hash(a, b, c) { var h = (SEED ^ Math.imul(a | 0, 0x9E3779B1)) >>> 0; h = Math.imul(h ^ (h >>> 15), 0x85EBCA6B) >>> 0; h = (h ^ Math.imul(b | 0, 0xC2B2AE35)) >>> 0; h = Math.imul(h ^ (h >>> 13), 0x27D4EB2F) >>> 0; h = (h ^ Math.imul(c | 0, 0x165667B1)) >>> 0; h = Math.imul(h ^ (h >>> 16), 0x9E3779B1) >>> 0; h = Math.imul(h ^ (h >>> 15), 0x85EBCA6B) >>> 0; return ((h ^ (h >>> 13)) >>> 0) / 4294967296; }
function noise(a, b, c) { return (hash(a, b, c) + hash(a, b, c + 101) + hash(a, b, c + 211) - 1.5) * 2; }   /* close to normal, spread 1 */
function lerp(tab, x) { for (var i = 1; i < tab.length; i++) if (x <= tab[i][0]) { var p = tab[i - 1], q = tab[i]; return p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]); } return tab[tab.length - 1][1]; }
function ground(km) { return lerp(PROF, km); }

/* ---------- the cases: eight a day, one every three hours ---------- */
function bag(day) { var b = ['leak', 'leak', 'leak', 'valve', 'air', 'gauge', 'meter', 'pump']; for (var i = 7; i > 0; i--) { var j = Math.floor(hash(day, i, 7) * (i + 1)), t = b[i]; b[i] = b[j]; b[j] = t; } return b; }
function caseOf(n) {   /* n = 1, 2, 3 ... */
  var w = n - 1, day = Math.floor(w / 8), type = bag(day)[w % 8], r = function (k) { return hash(w, k, 31); }, t0 = EPOCH + w * WIN;
  var c = { n: n, type: type, open: t0, start: t0 + 240 + Math.floor(r(1) * 720), end: t0 + WIN - 360, close: t0 + WIN, ramp: 0 };
  if (type === 'leak') { do { c.km = Math.round((2 + 32 * r(2 + (c.k = (c.k || 0) + 1) * 10)) * 5) / 5; } while (GAUGE.some(function (g) { return Math.abs(g - c.km) < 0.5; })); delete c.k;
    c.frac = 0.025 + 0.085 * r(3) * r(3); c.sudden = r(4) < 0.7; c.ramp = c.sudden ? 0.5 : 1500; c.cda = c.frac * 0.6 / Math.sqrt(2 * G * Math.max(15, normalHead(c.km) - ground(c.km))); }
  if (type === 'valve') { c.km = VALVE[Math.floor(r(2) * VALVE.length)]; c.loss = 5 + 11 * r(3); c.k = c.loss / 0.36; c.sudden = true; c.ramp = 8; }
  if (type === 'air') { c.km = HIGH[Math.floor(r(2) * HIGH.length)]; c.loss = 3.5 + 5.5 * r(3); c.k = c.loss / 0.36; c.sudden = false; c.ramp = 2400; }
  if (type === 'gauge') { c.at = Math.floor(r(2) * GAUGE.length); c.off = (r(3) < 0.65 ? -1 : 1) * (2.5 + 5 * r(5)); c.sudden = r(4) < 0.5; c.ramp = c.sudden ? 0.5 : 1500; }
  if (type === 'meter') { c.at = r(2) < 0.5 ? 0 : 1; c.fac = 1 + (r(3) < 0.7 ? -1 : 1) * (0.03 + 0.04 * r(5)); c.sudden = false; c.ramp = 900; }
  if (type === 'pump') { c.at = order(w)[0]; c.w = 0.955 - 0.045 * r(3); c.sudden = false; c.ramp = 1200; }
  return c;
}
function number(t) { return Math.floor((t - EPOCH) / WIN) + 1; }
function grow(c, t) { return t < c.start || t >= c.end ? 0 : Math.min(1, (t - c.start) / c.ramp); }
function order(w) { var o = [0, 1, 2, 3], s = ((w % 4) + 4) % 4; return o.slice(s).concat(o.slice(0, s)); }   /* four pumps take turns */
function running(t) { var d = Math.floor((t - EPOCH) / DAY), h = (t - EPOCH - d * DAY) / 3600, j = function (k) { return (hash(d, k, 53) - 0.5) * 0.6; };
  return (h > 5 + j(1) && h < 9.5 + j(2)) || (h > 16.5 + j(3) && h < 21 + j(4)) ? 3 : 2; }

/* ---------- hydraulics ---------- */
function fr(q) { var re = Math.max(Math.abs(q) / AR * D / NU, 4000), l = Math.log10(EPS / (3.7 * D) + 5.74 / Math.pow(re, 0.9)); return 0.25 / (l * l); }
function slope(q) { return fr(q) * q * Math.abs(q) / (2 * G * D * AR * AR); }   /* m of head per m of pipe */
function one(h, w) { var a = (w * H0 - h) / KP; return a > 0 ? Math.sqrt(a) : 0; }
function flows(h, ws) { return ws.map(function (w) { return one(h, w); }); }
function sum(a) { return a.reduce(function (s, v) { return s + v; }, 0); }
/* f = { cda, k, km } as it stands now; ws = condition of each running pump (1 = as new) */
function steady(ws, f) {
  var x = f && f.km ? f.km * 1000 : L, z = f && f.cda ? ground(f.km) : 0, q1, q2, hx;
  function miss(h) { q1 = sum(flows(h, ws)); hx = SUMP + h - slope(q1) * x; q2 = q1; if (f && f.cda) q2 = q1 - f.cda * Math.sqrt(2 * G * Math.max(0, hx - z)); var hd = hx - (f && f.k ? f.k * q1 * Math.abs(q1) : 0); return hd - slope(q2) * (L - x) - HOUT; }
  var lo = 0, hi = H0; for (var i = 0; i < 48; i++) { var m = (lo + hi) / 2; if (miss(m) > 0) hi = m; else lo = m; } miss((lo + hi) / 2);
  var h0 = SUMP + (lo + hi) / 2, s1 = slope(q1), s2 = slope(q2);
  return { h: h0, qin: q1, qout: q2, x: x, q: flows(h0 - SUMP, ws), head: function (km) { var X = km * 1000; return X <= x ? h0 - s1 * X : HOUT + s2 * (L - X); } };
}
var normal = {}; function norm(n) { return normal[n] || (normal[n] = steady(n === 3 ? [1, 1, 1] : [1, 1])); }
function normalHead(km) { return norm(2).head(km); }
function truth(t) { var c = caseOf(number(t)), g = grow(c, t), n = running(t), o = order(c.n - 1).slice(0, n), ws = o.map(function (p) { return c.type === 'pump' && p === c.at ? 1 - (1 - c.w) * g : 1; });
  var f = g > 0 && (c.cda || c.k) ? { km: c.km, cda: c.cda ? c.cda * g : 0, k: c.k ? c.k * g : 0 } : null, plain = !f && !(c.type === 'pump' && g > 0);
  return { s: plain ? norm(n) : steady(ws, f), n: n, order: o, ws: ws, c: c, g: g }; }
function power(q, h, w) { var e = 0.84 * (1 - 0.8 * Math.pow(q / 0.3 - 1, 2)) * w; return q > 0 ? 9.81 * q * h / Math.max(0.3, e) / 0.95 : 0; }

/* ---------- what the instruments show ---------- */
function read(t, avg) {   /* avg: a one-minute mean is steadier than one scan */
  var T = truth(t), k = Math.floor((t - EPOCH) / (avg ? 60 : SCAN)), m = avg ? 0.3 : 1, c = T.c, s = T.s;
  var p = GAUGE.map(function (km, i) { return s.head(km) - ground(km) + 0.16 * m * noise(k, i, avg ? 1 : 2) + (c.type === 'gauge' && c.at === i ? c.off * T.g : 0); });
  var q = [s.qin, s.qout].map(function (v, i) { return v * (1 + 0.005 * m * noise(k, 20 + i, avg ? 1 : 2)) * (c.type === 'meter' && c.at === i ? 1 + (c.fac - 1) * T.g : 1); });
  var kw = [0, 0, 0, 0]; T.order.forEach(function (o, i) { kw[o] = power(s.q[i], s.h - SUMP, T.ws[i]) * (1 + 0.004 * m * noise(k, 30 + o, avg ? 1 : 2)); });
  return { t: t, n: T.n, p: p, q: q, kw: kw };
}
function expected(t) { var n = running(t), s = norm(n); return { n: n, p: GAUGE.map(function (km) { return s.head(km) - ground(km); }), q: [s.qin, s.qout], kw: power(s.q[0], s.h - SUMP, 1), head: s.head }; }

/* ---------- the tank: the town's demand of each day is set so that the level returns to 3.0 m at midnight UTC ---------- */
var days = {};
function pattern(h, d) { return 1 + 0.32 * Math.sin((h - 9) / 24 * 2 * Math.PI) + 0.17 * Math.sin((h - 4) / 12 * 2 * Math.PI) + 0.05 * noise(d, Math.floor(h * 4), 77); }
function dayOf(d) { if (days[d]) return days[d]; var qi = [], qd = [], a = 0, b = 0; for (var i = 0; i < 1440; i++) { var t = EPOCH + d * DAY + i * 60 + 30; qi.push(truth(t).s.qout); qd.push(pattern((i + 0.5) / 60, d)); a += qi[i]; b += qd[i]; }
  var lev = [LEVEL0], v = LEVEL0; for (i = 0; i < 1440; i++) { v += (qi[i] - qd[i] * a / b) * 60 / TANK; lev.push(v); } var ks = Object.keys(days); if (ks.length > 40) days = {}; return (days[d] = { level: lev, demand: qd.map(function (x) { return x * a / b; }) }); }
function tank(t) { var d = Math.floor((t - EPOCH) / DAY), m = (t - EPOCH - d * DAY) / 60, i = Math.min(1439, Math.floor(m)), o = dayOf(d); return { level: o.level[i] + (o.level[i + 1] - o.level[i]) * (m - i), demand: o.demand[i] }; }

/* ---------- the fast recorder: the pressure wave a sudden fault sends along the pipe (method of characteristics) ---------- */
function fast(c, opt) {
  opt = opt || {}; var from = -20, to = opt.to || 100, dt = DX / A, t0 = c.start, n = running(t0), T0 = norm(n), B = A / (G * AR), every = 1;
  var out = { dt: dt, t: [], p: GAUGE.map(function () { return []; }), wave: !!(c.sudden && c.km), q: [] }, kf = c.km ? Math.round(c.km * 5) : -1, i, j;
  var H = [], Hd = [], Q = []; for (i = 0; i <= N; i++) { H[i] = Hd[i] = T0.head(i * DX / 1000); Q[i] = T0.qin; } var Qd = Q.slice(), z = ground(c.km || 0), gk = GAUGE.map(function (g) { return Math.round(g * 5); });
  var ws = n === 3 ? [1, 1, 1] : [1, 1], steps = Math.round((to - from) / dt), st0 = Math.round(-from / dt);
  for (var s = 0; s <= steps; s++) { var time = (s - st0) * dt;
    if (s > 0 && out.wave && time > 0) { var P = [], Pd = [], q = [], qd = [], rise = Math.min(1, time / c.ramp);
      for (i = 0; i <= N; i++) {
        var cp = i ? Hd[i - 1] + B * Qd[i - 1] - slope(Qd[i - 1]) * DX : 0, cm = i < N ? H[i + 1] - B * Q[i + 1] + slope(Q[i + 1]) * DX : 0;
        if (!i) { var lo = -50, hi = H0; for (j = 0; j < 40; j++) { var m = (lo + hi) / 2; if (sum(flows(m, ws)) - (SUMP + m - cm) / B > 0) lo = m; else hi = m; } P[0] = Pd[0] = SUMP + lo; q[0] = qd[0] = (P[0] - cm) / B; }
        else if (i === N) { P[N] = Pd[N] = HOUT; q[N] = qd[N] = (cp - HOUT) / B; }
        else if (i === kf && c.cda) { var b = B * c.cda * rise * Math.sqrt(2 * G) / 2, e = (cp + cm) / 2 - z, y = e > 0 ? (-b + Math.sqrt(b * b + 4 * e)) / 2 : 0; P[i] = Pd[i] = e > 0 ? z + y * y : z + e; q[i] = (cp - P[i]) / B; qd[i] = (P[i] - cm) / B; }
        else if (i === kf && c.k) { var kv = c.k * rise, dd = cp - cm, v = kv > 0 ? Math.sign(dd) * (-2 * B + Math.sqrt(4 * B * B + 4 * kv * Math.abs(dd))) / (2 * kv) : dd / (2 * B); q[i] = qd[i] = v; P[i] = cp - B * v; Pd[i] = cm + B * v; }
        else { P[i] = Pd[i] = (cp + cm) / 2; q[i] = qd[i] = (cp - cm) / (2 * B); }
      } H = P; Hd = Pd; Q = q; Qd = qd; }
    if (s % every === 0) { out.t.push(time); out.q.push([Q[0], Qd[N]]); for (j = 0; j < GAUGE.length; j++) out.p[j].push(H[gk[j]] - ground(GAUGE[j]) + (opt.clean ? 0 : 0.07 * noise(c.n * 1000 + s, j, 401)) + (c.type === 'gauge' && c.at === j && c.sudden && time > 0 ? c.off : 0)); }
  }
  return out;
}
var api = { MODEL: MODEL, EPOCH: EPOCH, WIN: WIN, DAY: DAY, SCAN: SCAN, L: L, D: D, A: A, SUMP: SUMP, HOUT: HOUT, PROF: PROF, GAUGE: GAUGE, VALVE: VALVE, HIGH: HIGH, TYPES: TYPES, ground: ground, caseOf: caseOf, number: number, grow: grow, running: running, order: order, truth: truth, read: read, expected: expected, tank: tank, fast: fast, steady: steady, slope: slope, bag: bag };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.NS = api;
})(typeof self !== 'undefined' ? self : this);
