/* yourpipe-air.js: where the reader's pipeline needs air valves and how big. A port of specs/yourpipe/air_ref.py;
   specs/yourpipe/check_air.py requires the two to agree. Needs yourpipe-steady.js (friction). */
(function (root) {
'use strict';
var SS = root.YPSteady || (typeof require !== 'undefined' ? require('./yourpipe-steady.js') : null);
var G = 9.80665, PA = 101325, RA = 287.1, TA = 293.15, CD = 0.6, SIZES = [25, 50, 80, 100, 150, 200, 250, 300];
function mdot1(pu, pd) { var r = pd / pu; if (r > 0.528) return pu * Math.sqrt(7 / (RA * TA) * (Math.pow(r, 1.4286) - Math.pow(r, 1.714))); return 0.686 * pu / Math.sqrt(RA * TA); }
function orifice(q, pu, pd) { if (q <= 0) return 0; var m = pu / (RA * TA) * q, A = m / (CD * mdot1(pu, pd)); return Math.sqrt(4 * A / Math.PI); }
function drainQ(D, eps, s) { if (s <= 0) return 0; var A = Math.PI * D * D / 4, v = 1; for (var k = 0; k < 60; k++) v = Math.sqrt(2 * G * D * s / SS.fric(v * A, D, eps)); return v * A; }
function valves(P, o) {
  o = o || {}; var vf = o.v_fill == null ? 0.3 : o.v_fill, dpIn = o.dp_in == null ? 0.35 : o.dp_in, dpOut = o.dp_out == null ? 0.14 : o.dp_out, iv = o.interval || 800;
  var prof = P.prof, D = P.D, eps = P.eps, legs = [], slope = [], pts, i;
  for (i = 0; i < prof.length - 1; i++) { legs.push([prof[i], prof[i + 1]]); slope.push((prof[i + 1][1] - prof[i][1]) / (prof[i + 1][0] - prof[i][0])); }
  pts = [{ s: 0, z: prof[0][1], why: 'pump discharge', fall: slope[0] < 0 ? [slope[0]] : [] }];
  for (i = 1; i < prof.length - 1; i++) {
    var s0 = slope[i - 1], s1 = slope[i];
    if ((s0 > 0 && s1 <= 0) || (s0 >= 0 && s1 < 0)) pts.push({ s: prof[i][0], z: prof[i][1], why: 'summit', fall: s0 > 0 ? [s0].concat(s1 < 0 ? [s1] : []) : [s1] });
    else if (s1 < s0) pts.push({ s: prof[i][0], z: prof[i][1], why: 'change of gradient', fall: s1 < 0 ? [s1] : [s0] });
  }
  legs.forEach(function (l, j) {
    var x0 = l[0][0], z0 = l[0][1], x1 = l[1][0], z1 = l[1][1], n = Math.ceil((x1 - x0) / iv - 1e-9);
    for (var k = 1; k < n; k++) pts.push({ s: x0 + (x1 - x0) * k / n, z: z0 + (z1 - z0) * k / n, why: 'long ' + (slope[j] > 0 ? 'ascent' : slope[j] < 0 ? 'descent' : 'level run'), fall: slope[j] !== 0 ? [slope[j]] : [] });
  });
  pts.sort(function (a, b) { return a.s - b.s; });
  var A = Math.PI * D * D / 4, qf = vf * A, dpi = dpIn * 1e5, dpo = dpOut * 1e5;
  pts.forEach(function (p) {
    p.q_in = p.fall.reduce(function (a, s) { return a + drainQ(D, eps, Math.abs(s)); }, 0); p.q_out = qf;
    p.d_in = orifice(p.q_in, PA, PA - dpi); p.d_out = orifice(qf, PA + dpo, PA);
    var need = Math.max(p.d_in, p.d_out) * 1000; p.dn = null; for (var k = 0; k < SIZES.length; k++) if (SIZES[k] >= need) { p.dn = SIZES[k]; break; }
    delete p.fall;
  });
  var vol = A * P.L;
  return { valves: pts, q_fill: qf, fill_h: vol / qf / 3600, vol: vol };
}
var api = { valves: valves, drainQ: drainQ, orifice: orifice, SIZES: SIZES };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPAir = api;
})(typeof window !== 'undefined' ? window : this);
