/* yourpipe-vsd.js: throttle, variable-speed drive or on/off at part flow on the reader's main. A port of
   specs/yourpipe/vsd_ref.py; specs/yourpipe/check_vsd.py requires the two to agree. Needs yourpipe-steady.js. */
(function (root) {
'use strict';
var SS = root.YPSteady || (typeof require !== 'undefined' ? require('./yourpipe-steady.js') : null);
var G = 9.80665, RHO = 998.2, ETA_M = 0.95, ETA_D = 0.97;
function strategies(P, frac) {
  var c1 = SS.oneCase(P, 1), Q1 = c1.Q, Qt = frac * Q1, K = (P.h_shut - P.h_duty) / (P.q_duty * P.q_duty), H0 = P.h_shut, hs = SS.systemHead(P, Qt);
  var Hp = H0 - K * Qt * Qt, et = SS.eff(P, Qt);
  var thr = { H: Hp, eta: et, kwh: RHO * G * Qt * Hp / et / ETA_M / (Qt * 3.6e6), burnt: Hp - hs };
  var r = Math.sqrt((hs + K * Qt * Qt) / H0), ed = SS.eff(P, Qt / r);
  var drv = { r: r, rpm: r * (P.rpm || 1480), eta: ed, H: hs, kwh: RHO * G * Qt * hs / ed / ETA_M / ETA_D / (Qt * 3.6e6) };
  return { Q1: Q1, Qt: Qt, throttle: thr, drive: drv, onoff: { kwh: c1.kwh_m3, share: frac }, r_min: Math.sqrt((P.h_res - P.h_sump) / H0) };
}
var api = { strategies: strategies, ETA_D: ETA_D };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPVsd = api;
})(typeof window !== 'undefined' ? window : this);
