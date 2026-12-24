/* node benchmark/test_checker.js: feeds the checker every known mistake, the right answers, wrong units, a late start and wrong text, and looks that it says the right thing */
const O = require('../surge-benchmark-core.js'), fs = require('fs'), path = require('path'), D = path.join(__dirname, 'data'); let bad = 0, n = 0; const fail = t => { bad++; console.log('  BAD ' + t); };
let seed = 7; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647 - .5; const near = (a, b, e) => Math.abs(a - b) <= e;
for (let id = 1; id <= 24; id++) {
  const f = 'osb-' + String(id).padStart(2, '0'), d = JSON.parse(fs.readFileSync(path.join(D, f + '.json'))), M = JSON.parse(fs.readFileSync(path.join(D, f + '-mistakes.json'))), g = d.gauges[0], sw = g.hi[0] - g.lo[0], T = d.T, N = 1500;
  const t = Array.from({ length: N + 1 }, (_, i) => i / N * T), h = t.map(x => O.at(g.t, g.h, x)); O.check.unit = 1;
  const run = (t, h, u) => { const r = O.check(g, T, d.period, t, h, M); n++; return r; };
  let r = run(t, h); if (r.level !== 'ok') fail(`${id} the right answer is marked ${r.level} ${r.eHi} ${r.eLo} ${r.eShape}`);
  r = run(t, h.map(v => v + rnd() * .004 * sw)); if (r.level !== 'ok') fail(`${id} the right answer with a little noise is marked ${r.level}`);
  const off = .083 * T; r = run([0, off - 1e-3, ...t.map(x => x + off)], [g.start, g.start, ...h]); if (r.level !== 'ok' || !r.shift || !near(r.shift, off, .02 * d.period + T / 1500)) fail(`${id} a start ${off.toFixed(2)} s late is read as ${r.shift}, ${r.level}, ${[r.eHi, r.eLo, r.eShape].map(x => x.toFixed(1))}`);
  r = run(t, h.map(v => v + 10.33)); if (sw < 1033 && (!r.cause || !/atmospheric/.test(r.cause.fix))) fail(`${id} absolute pressure is not recognised: ${r.level} ${JSON.stringify(r.cause && r.cause.l)}`);
  r = run(t, h.map(v => v / O.UNITS.bar)); if (!r.cause || !/in bar/.test(r.cause.fix)) fail(`${id} bar is not recognised: ${r.cause && r.cause.l}`);
  for (const m of M) { const tm = m.h.map((_, i) => i / (m.h.length - 1) * T); r = run(tm, m.h.map(v => v + rnd() * .01 * sw)); const c = r.cause; if (r.level === 'ok') fail(`${id} the mistake "${m.l}" passes`); else if (!c || (c.l !== m.l && !(c.second && c.second.l === m.l))) fail(`${id} "${m.l}" is read as "${c && c.l}"${r.shift ? ' with a shift of ' + r.shift.toFixed(2) : ''}`); }
}
const P = [['t;p\n0;1,5\n1;2,5\n2;3\n3;4\n4;5', 1.5, 1], ['Time (s),Head (m),Flow\n0,1.5,2\n1,2,2\n2,2,2\n3,2,2\n4,2,2', 1.5, 2], ['0 1.5\n1 2\n2 3\n3 4\n4 5e0', 1.5, 1], ['"a"\t"b"\n0,0\t1,5\n1,0\t2\n2,0\t2\n3,0\t2\n4,0\t2', 1.5, 1], ['0, 1.5\n1, 2\n2, 2\n3, 2\n4, 2', 1.5, 1], ['\uFEFF0,0 1,5\n1,0 2,5\n2,0 3,5\n3,0 4,5\n4,0 5,5', 1.5, 1]];
P.forEach(([s, v, k], i) => { const r = O.read(s); n++; if (r.error || r.rows.length !== 5 || r.rows[0][1] !== v || r.names.length !== k) fail('text ' + i + ' is read as ' + JSON.stringify(r)); }); if (!O.read('hello').error || !O.read('').error) fail('empty text gives no message');
if (bad) { console.log(bad + ' of ' + n + ' checks failed'); process.exit(1); } console.log('benchmark: the checker names the right cause in ' + n + ' tests');
