/* yourpipe-thrust.js: thrust at the bends and the end valve of the reader's pipeline. A port of specs/yourpipe/thrust_ref.py;
   specs/yourpipe/check_thrust.py requires the two to agree. Needs yourpipe-steady.js. */
(function (root) {
'use strict';
var SS = root.YPSteady || (typeof require !== 'undefined' ? require('./yourpipe-steady.js') : null);
var G = 9.80665, RHO = 998.2;
function od(dn) { return (1.03 * dn + 18) / 1000; }
function bends(prof) {
  var out = [];
  for (var i = 1; i < prof.length - 1; i++) {
    var a = prof[i - 1], b = prof[i], c = prof[i + 1];
    var th = Math.atan2(c[1] - b[1], c[0] - b[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]);
    if (Math.abs(th) > 1e-9) out.push({ s: b[0], z: b[1], th: th, kind: th < 0 ? 'crest' : 'sag' });
  }
  return out;
}
function at(pr, s) { var xs = pr.x, k = 0; for (var i = 1; i < xs.length; i++) if (Math.abs(xs[i] - s) < Math.abs(xs[k] - s)) k = i; return pr.design[k]; }
function thrust(P, dn, o) {
  o = o || {}; var surge = o.surge == null ? 20 : o.surge, sigma = o.sigma || 150, fs = o.fs || 1.5, wet = !!o.wet, extra = o.extra || [];
  var cs = [SS.oneCase(P, 1), SS.oneCase(P, 1, null, P.h_sump - 3), SS.oneCase(P, 1, P.eps + 1e-3), SS.oneCase(P, 2), SS.oneCase(P, 3)];
  var pr = SS.pressures(P, cs), A = Math.PI * od(dn) * od(dn) / 4, gc = wet ? 14 : 24, bar = SS.BAR_M;
  var stp = function (m) { return Math.min(1.5 * m, m + 5 * bar); }, rows = [];
  bends(P.prof).forEach(function (b) {
    var mdp = at(pr, b.s) + surge, t = stp(mdp), sn = Math.sin(Math.abs(b.th) / 2);
    var r = { s: b.s, z: b.z, th: b.th, kind: b.kind, mdp: mdp, stp: t, T: 2 * RHO * G * t * A * sn / 1000, T_run: 2 * RHO * G * at(pr, b.s) * A * sn / 1000, deg: Math.abs(b.th) * 180 / Math.PI };
    if (b.kind === 'crest') r.vol = fs * r.T / gc; else r.area = fs * r.T / sigma;
    rows.push(r);
  });
  extra.forEach(function (e) {
    var mdp = at(pr, e[0]) + surge, t = stp(mdp), T = 2 * RHO * G * t * A * Math.sin(e[1] * Math.PI / 360) / 1000;
    rows.push({ s: e[0], kind: 'horizontal', deg: e[1], mdp: mdp, stp: t, T: T, T_run: null, area: fs * T / sigma });
  });
  var L = P.L, mdp = at(pr, L) + surge, t = stp(mdp), T = RHO * G * t * A / 1000;
  rows.push({ s: L, kind: 'end', deg: null, mdp: mdp, stp: t, T: T, T_run: RHO * G * at(pr, L) * A / 1000, area: fs * T / sigma });
  return { A: A, od: od(dn), rows: rows, pr: pr };
}
var api = { od: od, bends: bends, thrust: thrust };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPThrust = api;
})(typeof window !== 'undefined' ? window : this);
