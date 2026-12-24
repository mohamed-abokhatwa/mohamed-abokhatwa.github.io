/* hammer-doctor-sample.json: a made-up main for the Model Doctor, with mistakes planted on purpose. The pressures come from yourpipe-solver.js.
   node scripts/doctor_sample.js [--check] */
var S = require('../yourpipe-solver.js'), fs = require('fs'), path = require('path'), F = path.join(__dirname, '..', 'hammer-doctor-sample.json');
var P = Object.assign({}, S.DEFAULT), r = S.run(P, { T: 45 }), kW = 998.2 * 9.80665 * P.q_duty * P.h_duty / P.eta / 1000, r1 = function (x) { return Math.round(x * 10) / 10; };
var X = [0, 8, 1000, 2000, 3000, 4000, 5500, 6500, 8000, 9000, 10000, 11000, 12000], M = { name: 'Power failure, no protection', source: 'log', dt: 0.02, time: 45, vapour: -10.1, pipes: [], nodes: {}, valves: [], vessels: [], warnings: [], steady: {}, results: { points: [], pockets: [] },
  pumps: [{ label: 'PMP-1', I: r1(P.inertia), rpm: P.rpm, Q: P.q_duty, H: P.h_duty, delay: 0, close: 1e9 }] };
var at = function (x) { var i = 0; r.x.forEach(function (v, k) { if (Math.abs(v - x) < Math.abs(r.x[i] - x)) i = k; }); return i; }, name = function (k) { return k === 0 ? 'PMP-1' : k === X.length - 1 ? 'R-1' : 'J-' + k; };
X.forEach(function (x, k) { var i = at(x); M.nodes[name(k)] = { z: r1(r.z[i]), type: k ? k === X.length - 1 ? 'reservoir' : 'junction' : 'pump' }; M.steady[name(k)] = r1(r.h_steady[i]); if (!k) return;
  M.pipes.push({ label: 'P-' + k, from: name(k - 1), to: name(k), L: x - X[k - 1], D: P.D, c: P.a, mat: k === 7 ? 'HDPE' : 'Ductile Iron', cv: k === 1, v: Math.round(r.v0 * 100) / 100 });
  [k - 1, k].forEach(function (n) { var j = at(X[n]); M.results.points.push({ pipe: 'P-' + k, at: name(n), pmax: r1(r.pmax[j]), pmin: r1(r.pmin[j]), hmax: r1(r.z[j] + r.pmax[j]), hmin: r1(r.z[j] + r.pmin[j]) }); }); });
var t = JSON.stringify([M]);
if (process.argv[2] === '--check') { if (fs.readFileSync(F, 'utf8') !== t) { console.error('doctor sample: out of date, run node scripts/doctor_sample.js'); process.exit(1); } console.log('doctor sample: up to date'); } else { fs.writeFileSync(F, t); console.log('doctor sample:', t.length, 'bytes'); }
