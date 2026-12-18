/* yourpipe-mat.js: the reader's main in five materials. A port of specs/yourpipe/mat_ref.py;
   specs/yourpipe/check_mat.py requires the two to agree. Needs yourpipe-steady.js. */
(function (root) {
'use strict';
var SS = root.YPSteady || (typeof require !== 'undefined' ? require('./yourpipe-steady.js') : null);
var G = 9.80665, RHO = 998.2;
var MATS = [['di', 'Ductile iron, cement lined', 1050, 0.1, 1], ['steel', 'Steel, epoxy lined', 1000, 0.05, 1], ['grp', 'GRP', 450, 0.03, 1], ['pvco', 'PVC-O', 350, 0.01, 0.93], ['pe', 'PE100 SDR17', 300, 0.01, 0.882]];
function compare(P, dn, o) {
  o = o || {}; var age = o.age || 0, tariff = o.tariff == null ? 0.08 : o.tariff, hours = o.hours == null ? 6000 : o.hours, match = !!o.match;
  var Q = P.q_duty, st = P.h_res - P.h_sump;
  return MATS.map(function (m) {
    var D = dn / 1000 * (match ? 1 : m[4]), A = Math.PI * D * D / 4, v = Q / A, e = (m[3] + age) / 1000, f = SS.fric(Q, D, e);
    var hf = f * P.L / D * v * v / (2 * G), hv = 2 * P.k_valve * v * v / (2 * G), H = st + hf + hv, kw = RHO * G * Q * H / (P.eta * SS.ETA_M) / 1000;
    return { key: m[0], name: m[1], a: m[2], D: D, v: v, hf: hf, H: H, dH: m[2] * v / G, kw: kw, kwh: kw / (Q * 3.6), cost: kw * hours * tariff };
  });
}
var api = { compare: compare, MATS: MATS };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPMat = api;
})(typeof window !== 'undefined' ? window : this);
