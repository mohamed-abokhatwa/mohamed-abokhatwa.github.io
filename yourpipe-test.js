/* yourpipe-test.js: hydrostatic test sections for the reader's pipeline. A port of specs/yourpipe/test_ref.py;
   specs/yourpipe/check_test.py requires the two to agree. Needs yourpipe-steady.js. */
(function (root) {
'use strict';
var SS = root.YPSteady || (typeof require !== 'undefined' ? require('./yourpipe-steady.js') : null);
var FT = 0.3048, IN = 0.0254, PSI_M = 0.70307, GAL = 3.78541;
function plan(P, dn, o) {
  o = o || {}; var surge = o.surge == null ? 20 : o.surge, maxLen = o.max_len || 1500, hours = o.hours || 2;
  var cs = [SS.oneCase(P, 1), SS.oneCase(P, 1, null, P.h_sump - 3), SS.oneCase(P, 1, P.eps + 1e-3), SS.oneCase(P, 2), SS.oneCase(P, 3)];
  var pr = SS.pressures(P, cs), x = pr.x, z = pr.z, bar = SS.BAR_M;
  var stp = pr.design.map(function (d) { return Math.min(1.5 * (d + surge), d + surge + 5 * bar); });
  var lim = pr.design.map(function (d) { var c = 40; for (var k = 0; k < SS.PN.length; k++) if (SS.PN[k] * bar >= d + surge) { c = SS.PN[k]; break; } return 1.5 * c * bar; });
  var secs = [], i = 0, n = x.length, A = Math.PI * (dn / 1000) * (dn / 1000) / 4;
  while (i < n - 1) {
    var lo = stp[i] + z[i], hi = lim[i] + z[i], j = i;
    while (j + 1 < n) {
      var a = Math.max(lo, stp[j + 1] + z[j + 1]), b = Math.min(hi, lim[j + 1] + z[j + 1]);
      if (a > b || x[j + 1] - x[i] > maxLen + 1e-9) break;
      lo = a; hi = b; j++;
    }
    if (j === i) { j = i + 1; lo = Math.max(stp[i] + z[i], stp[j] + z[j]); hi = Math.min(lim[i] + z[i], lim[j] + z[j]); }
    var zlo = Infinity, zhi = -Infinity, zs = 0;
    for (var k = i; k <= j; k++) { zlo = Math.min(zlo, z[k]); zhi = Math.max(zhi, z[k]); zs += z[k]; }
    var H = lo, L = x[j] - x[i], pAvg = H - zs / (j - i + 1);
    var allow = (L / FT) * (dn / 1000 / IN) * Math.sqrt(Math.max(0, pAvg) / PSI_M) / 148000 * GAL * hours;
    var sec = { a: x[i], b: x[j], H: H, ok: lo <= hi + 1e-9, p_low: H - zlo, p_high: H - zhi, vol: A * L, makeup: allow, margin: hi - lo };
    if (secs.length && !sec.ok && !secs[secs.length - 1].ok) {
      var q = secs[secs.length - 1]; q.b = sec.b; q.H = Math.max(q.H, H); q.p_low = Math.max(q.p_low, sec.p_low); q.p_high = Math.min(q.p_high, sec.p_high); q.vol += sec.vol; q.makeup += sec.makeup; q.margin = Math.min(q.margin, sec.margin);
    } else secs.push(sec);
    i = j;
  }
  return { sections: secs, stp: stp, lim: lim, x: x, z: z };
}
var api = { plan: plan };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPTest = api;
})(typeof window !== 'undefined' ? window : this);
