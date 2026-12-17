/* yourpipe-steady.js: steady state of the reader's pipeline. A line-by-line port of specs/yourpipe/steady_ref.py;
   specs/yourpipe/check_steady.py runs both on the field guide main and on random mains and requires them to agree. */
(function (root) {
'use strict';
var G = 9.80665, RHO = 998.2, NU = 1.004e-6, ETA_M = 0.95, BAR_M = 1e5 / (RHO * G);
var PN = [6, 10, 16, 25, 40];
var DN_STD = [200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1400, 1600, 1800, 2000];
var ECON = { tariff: 0.08, hours: 6000, years: 30, rate: 0.06, c1000: 1400, b: 1.4, ckw: 1000 };

function fric(q, D, eps) {
  var A = Math.PI * D * D / 4, re = Math.max(Math.abs(q) / A * D / NU, 4000);
  var l = Math.log10(eps / (3.7 * D) + 5.74 / Math.pow(re, 0.9)); return 0.25 / (l * l);
}
function systemHead(P, Q, D, eps, sump) {
  D = D == null ? P.D : D; eps = eps == null ? P.eps : eps; sump = sump == null ? P.h_sump : sump;
  var A = Math.PI * D * D / 4, v = Q / A;
  return (P.h_res - sump) + (fric(Q, D, eps) * P.L / D + 2 * P.k_valve) * v * v / (2 * G);
}
function pumpHead(P, Q, n) { n = n || 1; var K = (P.h_shut - P.h_duty) / (P.q_duty * P.q_duty); return P.h_shut - K * (Q / n) * (Q / n); }
function opPoint(P, n, eps, sump) {
  n = n || 1; sump = sump == null ? P.h_sump : sump;
  var K = (P.h_shut - P.h_duty) / (P.q_duty * P.q_duty);
  if (P.h_shut <= P.h_res - sump) return 0;
  var lo = 0, hi = n * Math.sqrt(P.h_shut / K);
  for (var k = 0; k < 200; k++) { var q = 0.5 * (lo + hi); if (pumpHead(P, q, n) > systemHead(P, q, null, eps, sump)) lo = q; else hi = q; }
  return 0.5 * (lo + hi);
}
function eff(P, qEach) { var r = qEach / P.q_duty; return Math.max(0.05, P.eta * (2 * r - r * r)); }
function oneCase(P, n, eps, sump) {
  n = n || 1; eps = eps == null ? P.eps : eps; sump = sump == null ? P.h_sump : sump;
  var Q = opPoint(P, n, eps, sump), D = P.D, L = P.L, A = Math.PI * D * D / 4, v = Q / A;
  var Hp = Q > 0 ? pumpHead(P, Q, n) : P.h_shut, f = fric(Q, D, eps);
  var h0 = sump + Hp - P.k_valve * v * v / (2 * G), hf = f * L / D * v * v / (2 * G);
  var e = Q > 0 ? eff(P, Q / n) : 0, pel = Q > 0 ? RHO * G * Q * Hp / e / ETA_M : 0;
  return { n: n, eps: eps, sump: sump, Q: Q, v: v, Hp: Hp, f: f, h0: h0, hf: hf, eta: e, r: Q / n / P.q_duty, p_el: pel, kwh_m3: Q > 0 ? pel / (Q * 3.6e6) : Infinity };
}
function grade(P, c, xs) { return xs.map(function (x) { return c.h0 - c.f * x / P.D * c.v * c.v / (2 * G); }); }
function pyRound(v) { var f = Math.floor(v), d = v - f; if (Math.abs(d - 0.5) < 1e-12) return (f % 2 === 0) ? f : f + 1; return Math.round(v); }
function stations(P) {
  var L = P.L, n = Math.min(400, Math.max(60, pyRound(L / 50))), dx = L / n, xs = [], zs = [];
  var ps = P.prof.map(function (p) { return p[0]; }), zz = P.prof.map(function (p) { return p[1]; });
  for (var i = 0; i <= n; i++) {
    var x = i * dx, z = zz[zz.length - 1];
    for (var j = 0; j < ps.length - 1; j++) if (x <= ps[j + 1]) { z = zz[j] + (zz[j + 1] - zz[j]) * (x - ps[j]) / (ps[j + 1] - ps[j]); break; }
    xs.push(x); zs.push(z);
  }
  return [xs, zs];
}
function pressures(P, cases) {
  var s = stations(P), xs = s[0], zs = s[1];
  var run = cases.filter(function (c) { return c.Q > 0; }).map(function (c) { return grade(P, c, xs).map(function (h, i) { return h - zs[i]; }); });
  var pmin = xs.map(function (x, i) { return Math.min.apply(null, run.map(function (r) { return r[i]; })); });
  var pmax = xs.map(function (x, i) { return Math.max.apply(null, run.map(function (r) { return r[i]; })); });
  var shut = zs.map(function (z) { return P.h_sump + P.h_shut - z; }), stand = zs.map(function (z) { return P.h_res - z; });
  var design = pmax.map(function (a, i) { return Math.max(a, shut[i], stand[i]); });
  var cls = design.map(function (d) { var c = PN.filter(function (pn) { return pn * BAR_M >= d; })[0]; return c == null ? null : c; });
  var zones = [];
  xs.forEach(function (x, i) { if (zones.length && zones[zones.length - 1][2] === cls[i]) zones[zones.length - 1][1] = x; else zones.push([x, x, cls[i]]); });
  return { x: xs, z: zs, pmin: pmin, pmax: pmax, shut: shut, stand: stand, design: design, zones: zones };
}
function economics(P, E) {
  E = E || ECON;
  var pvf = (1 - Math.pow(1 + E.rate, -E.years)) / E.rate, rows = DN_STD.map(function (dn) {
    var D = dn / 1000, Q = P.q_duty, H = systemHead(P, Q, D), pel = RHO * G * Q * H / (P.eta * ETA_M);
    var energy = pel / 1000 * E.hours * E.tariff * pvf, pipe = P.L * E.c1000 * Math.pow(D, E.b), pumps = E.ckw * pel / 1000;
    return { dn: dn, v: Q / (Math.PI * D * D / 4), H: H, kw: pel / 1000, energy: energy, pipe: pipe, pumps: pumps, total: energy + pipe + pumps };
  });
  var best = rows.reduce(function (a, b) { return b.total < a.total ? b : a; });
  return { rows: rows, best: best.dn, pvf: pvf };
}
var api = { fric: fric, systemHead: systemHead, pumpHead: pumpHead, opPoint: opPoint, eff: eff, oneCase: oneCase, grade: grade,
  stations: stations, pressures: pressures, economics: economics, PN: PN, BAR_M: BAR_M, DN_STD: DN_STD, ECON: ECON, ETA_M: ETA_M };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPSteady = api;
})(typeof window !== 'undefined' ? window : this);
