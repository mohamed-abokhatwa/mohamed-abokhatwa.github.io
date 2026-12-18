/* yourpipe-age.js: water age and chlorine along the reader's pipeline. A port of specs/yourpipe/age_ref.py;
   specs/yourpipe/check_age.py requires the two to agree. Needs yourpipe-steady.js. */
(function (root) {
'use strict';
var SS = root.YPSteady || (typeof require !== 'undefined' ? require('./yourpipe-steady.js') : null);
function run(P, o) {
  o = o || {}; var frac = o.frac == null ? 1 : o.frac, c0 = o.c0 == null ? 1 : o.c0, kb = o.kb == null ? 0.5 : o.kb, kw = o.kw == null ? 0.1 : o.kw, stop = o.stop_h || 0, cmin = o.c_min == null ? 0.2 : o.c_min, n = o.n || 60;
  var Q1 = SS.oneCase(P, 1).Q, Q = frac * Q1, D = P.D, L = P.L, A = Math.PI * D * D / 4, k = kb + 4 * kw / D, xs = [], age = [], c = [];
  for (var i = 0; i <= n; i++) { var x = L * i / n, a = x * A / Q / 3600 + stop; xs.push(x); age.push(a); c.push(c0 * Math.exp(-k * a / 24)); }
  var tEnd = age[n], needH = 24 * Math.log(c0 / cmin) / k - stop;
  return { Q: Q, k: k, x: xs, age: age, c: c, t_end: tEnd, c_end: c[n], frac_min: needH > 0 ? (L * A / 3600 / needH) / Q1 : Infinity, dose: cmin * Math.exp(k * tEnd / 24), vol: A * L };
}
var api = { run: run };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPAge = api;
})(typeof window !== 'undefined' ? window : this);
