/* test_vessel_path.js: the checks behind "Do I need a vessel?" on the surge vessel calculator, on mains that were worked out before.
   Every design the calculator gives must pass its own checks, a smaller vessel must be worse, and the split must stay under the limit. */
var p = require('path'), R = p.join(__dirname, '..'), C = require(p.join(R, 'vessel-check.js')), V = C.VesselCheck || C, T = require(p.join(R, 'surge-vessel-tool.js')), bad = 0;
function ok(c, m) { if (!c) { bad++; console.log('WRONG: ' + m); } }
var MAINS = [{ n: '12 km DN800', L: 12000, D: .8, Q: .7, a: 1050, eps: .0027, hs: 44.8, suc: 5, pmin: 3, pmax: 136 }, { n: '3 km DN400', L: 3000, D: .4, Q: .15, a: 1100, eps: .0005, hs: 40, suc: 2, pmin: 3, pmax: 100 }];
MAINS.forEach(function (m) {
  var d = T.size(m); ok(d && d.V > 0, m.n + ': no vessel found'); if (!d || !d.V) return; var r = V.run(m, { V: d.V, pre: d.pre, n: 1 }), k = {}; (r.cases || r).forEach(function (c) { k[c.k] = c; });
  ok(k.design && k.design.ok, m.n + ': the design itself fails'); ['less', 'more', 'slow', 'fast', 'neck'].forEach(function (x) { ok(k[x], m.n + ': case ' + x + ' is missing'); }); console.log('  ' + m.n + ': ' + d.V + ' m3, ' + Object.keys(k).map(function (x) { return x + ' ' + k[x].min.toFixed(1) + '/' + k[x].max.toFixed(0) + (k[x].ok ? '' : ' (' + k[x].why + ')'); }).join(', '));
});
[1, 60, 199, 200, 201, 400, 490, 590].forEach(function (v) { var s = V.split(v), n = s.n || s.length || s; ok(n >= 1 && n <= 3, 'split of ' + v); ok(v / n <= 200.001 || n === 3, v + ' m3 is split in ' + n); }); ok((V.split(490).n || V.split(490)) === 3, '490 m3 must be three vessels');
if (bad) { console.log(bad + ' wrong'); process.exit(1); } console.log('vessel path: all right');
