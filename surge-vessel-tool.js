/* surge-vessel-tool.js: sizes an air vessel at the pump by simulating the pump trip.
   Uses yourpipe-solver.js (method of characteristics). Runs in a page, in vessel-worker.js and in Node (scripts/test_calcs.py).
   YPVessel.size({Q m3/s, D m, L m, a m/s, eps m, hs m, suc m, zp m, xp m, pmin m, pmax m}) with levels measured from the pump. */
(function (root) {
'use strict';
var S = root.YPSolver || (typeof require !== 'undefined' ? require('./yourpipe-solver.js') : null);
var G = 9.80665, HB = 101325 / (998.2 * G);
/* gas volume while running, as a share of the vessel: low shares hold more water, high shares give a softer spring */
var FRACS = [0.2, 0.17, 0.25, 0.15, 0.3, 0.12, 0.4, 0.5], VMAX = 1000, MARGIN = 1.2;

function roundUp(V) { var s = V < 1 ? 0.1 : V < 5 ? 0.25 : V < 10 ? 0.5 : V < 30 ? 1 : V < 100 ? 5 : 10; return Math.round(Math.ceil(V / s - 1e-9) * s * 100) / 100; }

function params(i) {
  if (i.P) {   /* a full pipeline from the reader's project: its own profile, pump curve and inertia */
    var p = i.P, Ap = Math.PI * p.D * p.D / 4, vp = p.q_duty / Ap, lp = Math.log10(p.eps / (3.7 * p.D) + 5.74 / Math.pow(vp * p.D / 1.004e-6, 0.9));
    return { P: p, v: vp, f: 0.25 / (lp * lp), hf: p.h_duty - (p.h_res - p.h_sump), hd: p.h_duty, A: Ap };
  }
  var A = Math.PI * i.D * i.D / 4, v = i.Q / A, re = v * i.D / 1.004e-6;
  var l = Math.log10(i.eps / (3.7 * i.D) + 5.74 / Math.pow(re, 0.9)), f = 0.25 / (l * l), K = 0.2;
  var suc = i.suc || 0, hd = i.hs - suc + (f * i.L / i.D + 2 * K) * v * v / (2 * G);
  var prof = i.zp > 0 && i.xp > 0 && i.xp < i.L ? [[0, 0], [i.xp, i.zp], [i.L, Math.min(0, i.hs)]] : [[0, 0], [i.L, 0]];
  /* the pump stops at once: a very small inertia, no help from the flywheel effect */
  return { P: { L: i.L, D: i.D, a: i.a, eps: i.eps, prof: prof, h_sump: suc, h_res: i.hs, k_valve: K, q_duty: i.Q, h_duty: hd, h_shut: 1.25 * hd, eta: 0.8, rpm: 1480, inertia: 0.02 * i.Q * hd },
    v: v, f: f, hf: hd - (i.hs - suc), hd: hd, A: A };
}
/* one full swing of the column on the gas spring, with a margin */
/* tmax: a longer run for mains above 60 km */
function duration(i, m, Vgas) { var Habs = m.hd + (i.suc || 0) - m.P.prof[0][1] + HB, T = 2 * Math.PI * Math.sqrt(i.L * Vgas / (G * m.A * 1.2 * Habs)); return Math.min(i.tmax || 600, Math.max(20, 6 * i.L / i.a, 1.3 * T) + 1); }

function size(i, opt) {
  opt = opt || {};
  if (i.P) i = { P: i.P, Q: i.P.q_duty, D: i.P.D, L: i.P.L, a: i.P.a, eps: i.P.eps, suc: i.P.h_sump, hs: i.P.h_res, pmin: i.pmin, pmax: i.pmax, tmax: i.tmax };
  if (!i.P && !(i.Q > 0 && i.D > 0 && i.L > 0 && i.a > 0 && i.eps > 0 && i.hs > 0)) return { error: 'Enter a positive flow, diameter, length, wave speed and delivery level.' };
  if ((i.suc || 0) >= i.hs) return { error: 'The delivery level must be above the suction level.' };
  if (i.zp > 0 && !(i.xp > 0 && i.xp < i.L)) return { error: 'Put the high point between the pump and the end of the main.' };
  var m = params(i), P = m.P, N = opt.N || Math.min(120, S.nReaches(i.L)), runs = 0;
  var conn = Math.max(0.1, 0.5 * i.D);
  var run = function (c) { runs++; c.N = N; c.hist_dt = 5; return S.run(P, c); };
  var free = run({ T: Math.min(300, Math.max(20, 12 * i.L / i.a)) });
  var o = { v: m.v, hf: m.hf, hd: m.hd, Tc: 2 * i.L / i.a, jouk: i.a * m.v / G, bare: { min: Math.max(free.min, S.HV), max: free.max, cav: free.cav, min_at: free.min_at }, steady: free.h_m0 };
  /* the main must be able to pass while running, or no vessel can help */
  o.x = free.x; o.z = free.z; o.bareMin = free.pmin; o.bareMax = free.pmax;
  var z0 = free.z[0], top = Math.max(free.h_m0, i.hs) - z0, lowSteady = Infinity, k;
  for (k = 0; k < free.x.length; k++) lowSteady = Math.min(lowSteady, free.h_steady[k] - free.z[k], i.hs - free.z[k]);
  if (top > i.pmax) { o.error = 'The working pressure at the pump (' + top.toFixed(0) + ' m) is already above the allowable pressure.'; return o; }
  if (lowSteady < i.pmin) { o.error = 'With the pump stopped, the high point sits at ' + lowSteady.toFixed(1) + ' m, below the minimum you asked for. No vessel at the pump can lift it.'; return o; }
  if (free.min >= i.pmin && free.max <= i.pmax) { o.none = true; o.runs = runs; return o; }
  var HM = free.h_m0 - z0, best = null;
  var test = function (V, fr) {
    var pre = Math.max(0.5, fr * (HM + HB) - HB), r = run({ T: duration(i, m, 0.6 * V), vessel: [V, pre], vessel_conn: conn });
    r.pre = pre; r.V = V; r.pass = r.min >= i.pmin && r.max <= i.pmax && !r.vessel.emptied && r.vessel.maxGas <= 0.85 * V; return r;
  };
  FRACS.forEach(function (fr) {
    var lo = 0, hi = null, V, r, n;
    if (best) { r = test(0.92 * best.V, fr); if (!r.pass) return; hi = r.V; best = r; V = hi / 1.6; }
    else V = Math.max(0.05, Math.min(200, i.Q * Math.max(8, i.L / i.a)));
    if (hi === null) { r = test(V, fr); while (!r.pass && V < VMAX) { lo = V; V = Math.min(VMAX, V * 2.2); r = test(V, fr); } if (!r.pass) return; hi = V; best = r; V = hi / 2.2; }
    while (!lo) { r = test(V, fr); if (r.pass) { hi = V; best = r; V /= 2.2; if (V < 0.02) lo = V; } else lo = V; }
    for (n = 0; n < 6 && hi / lo > 1.02; n++) { V = Math.sqrt(lo * hi); r = test(V, fr); if (r.pass) { hi = V; best = r; } else lo = V; }
  });
  if (!best) { o.fail = true; o.runs = runs; return o; }
  /* 20 % margin, rounded up to a size that can be bought, and that vessel is run again */
  var fr = (best.pre + HB) / (HM + HB), Vr = roundUp(MARGIN * best.V), fin = test(Vr, fr);
  for (k = 0; k < 4 && !fin.pass; k++) { Vr = roundUp(Vr * 1.04 + 1e-6); fin = test(Vr, fr); }
  if (!fin.pass) fin = best;
  o.V = fin.V; o.Vmin = best.V; o.pre = fin.pre; o.gas0 = fin.vessel.gas0; o.gasMax = fin.vessel.maxGas; o.gasMin = fin.vessel.minGas;
  o.pmin = fin.pmin; o.pmax = fin.pmax; o.min = fin.min; o.min_at = fin.min_at; o.max = fin.max; o.max_at = fin.max_at; o.runs = runs;
  return o;
}
var api = { size: size, MARGIN: MARGIN, params: params, HB: HB };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPVessel = api;
})(typeof window !== 'undefined' ? window : (typeof self !== 'undefined' ? self : this));
