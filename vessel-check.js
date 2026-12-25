/* vessel-check.js: takes the vessel that surge-vessel-tool.js sized and tries it on bad days. Same solver, one trip per case.
   VesselCheck.bladder(r) -> the shell and pre-charge of the same duty as a bladder vessel (pre-charge-pressure.html, surge-vessel-type-selection.html)
   VesselCheck.run(i, {V, pre}) -> { cases: [{k, min, max, gas, ok, why}], lo, hi } ; lo and hi are the gas window as a share of the design gas. */
if (typeof importScripts === 'function') importScripts('yourpipe-solver.js?v=3', 'surge-vessel-tool.js?v=3');
(function (root) {
'use strict';
var node = typeof module !== 'undefined' && module.exports;
var S = root.YPSolver || (node ? require('./yourpipe-solver.js') : null), T = root.YPVessel || (node ? require('./surge-vessel-tool.js') : null), HB = 101325 / (998.2 * 9.80665), F = .9;
function up(V) { var s = V < 1 ? 0.1 : V < 5 ? 0.25 : V < 10 ? 0.5 : V < 30 ? 1 : V < 100 ? 5 : 10; return Math.round(Math.ceil(V / s - 1e-9) * s * 100) / 100; }
/* pre-charge at 0.9 of the lowest absolute gas pressure of the trip, at the temperature of the setting; never below atmospheric */
function bladder(r) {
  var p0 = (r.pre + HB) * r.V / r.gas0, low = p0 * Math.pow(r.gas0 / r.gasMax, 1.2), want = Math.max(HB, F * low), V = Math.max(r.V, up(r.gas0 * p0 / want));
  return { V: V, pre: r.gas0 * p0 / V - HB, gas0: r.gas0, low: low - HB, p0: p0 - HB };
}
function trip(i, V, pre, conn, eps) {
  var m = T.params(i), P = m.P; if (eps) { P = Object.assign({}, P, { eps: eps }); }
  var A = m.A, H = m.hd + (i.suc || 0) + HB, len = Math.min(600, Math.max(20, 6 * i.L / P.a, 1.3 * 2 * Math.PI * Math.sqrt(i.L * .6 * V / (9.80665 * A * 1.2 * H))) + 1);
  return S.run(P, { N: Math.min(120, S.nReaches(i.L)), hist_dt: 5, T: len, vessel: [V, pre], vessel_conn: conn });
}
function judge(i, V, r) { var g = r.vessel.maxGas / V, why = r.vessel.emptied ? 'empty' : r.min < i.pmin - .005 ? 'low' : r.max > i.pmax + .005 ? 'high' : g > .9 ? 'water' : ''; return { min: r.min, max: r.max, gas: g, ok: !why, why: why }; }
function run(i, v) {
  var c0 = Math.max(0.1, 0.5 * i.D), V = v.V, gas = function (k) { return k * (v.pre + HB) - HB; }, with_ = function (o) { return Object.assign({}, i, o); }, out = [];
  function add(k, r) { var q = judge(i, V, r); q.k = k; out.push(q); }
  add('design', trip(i, V, v.pre, c0));
  add('less', trip(i, V, gas(.85), c0)); add('more', trip(i, V, gas(1.15), c0));
  add('slow', trip(with_({ a: i.a * .8 }), V, v.pre, c0)); add('fast', trip(with_({ a: i.a * 1.2 }), V, v.pre, c0));
  add('smooth', trip(i, V, v.pre, c0, Math.min(i.eps, Math.max(3e-5, i.eps / 10))));
  add('neck', trip(i, V, v.pre, .7 * c0));
  if (v.n > 1) { var V1 = V * (v.n - 1) / v.n, q1 = judge(i, V1, trip(i, V1, v.pre, c0)); q1.k = 'out'; out.push(q1); }
  /* how far the gas may drift before a limit is broken */
  var ok = function (k) { return judge(i, V, trip(i, V, gas(k), c0)).ok; }, n, a, b, lo = 1, hi = 1;
  if (out[0].ok) { a = .3; b = 1; if (ok(a)) lo = a; else { for (n = 0; n < 6; n++) { var m = (a + b) / 2; if (ok(m)) b = m; else a = m; } lo = b; } a = 1; b = 2; if (ok(b)) hi = b; else { for (n = 0; n < 6; n++) { m = (a + b) / 2; if (ok(m)) a = m; else b = m; } hi = a; } }
  return { cases: out, lo: lo, hi: hi };
}
var api = { run: run, bladder: bladder, HB: HB, F: F, split: function (V) { return Math.min(3, Math.max(1, Math.ceil(V / 200 - 1e-9))); } };
if (node) module.exports = api; else root.VesselCheck = api;
if (typeof importScripts === 'function') root.onmessage = function (e) { try { root.postMessage({ id: e.data.id, r: run(e.data.i, e.data.v) }); } catch (x) { root.postMessage({ id: e.data.id, r: null }); } };
})(typeof window !== 'undefined' ? window : (typeof self !== 'undefined' ? self : this));
