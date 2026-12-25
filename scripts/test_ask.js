#!/usr/bin/env node
/* Questions a visitor would type, and what must come back. node scripts/test_ask.js [-v] */
const path = require('path'), A = require('../ask-core.js'), I = A.build(require('../ask-index.json')), v = process.argv.includes('-v');
const T = [ /* question, kind, address that must be in the first n of that kind, n, values filled */
  ['do I need a surge vessel?', 'a', 'surge-vessel.html', 3], ['surge vessel size', 'c', 'surge-vessel-sizing-calculator.html', 1], ['pump power for 500 m3/h at 60 m head', 'c', 'pump-power-calculator.html', 1, 'pp-Q=500 pp-H=60'],
  ['what size pipe for 120 l/s', 'c', 'economic-pipe', 1], ['head loss in DN400 3 km long 500 m3/h', 'c', '#head|darcy|hazen|friction', 1, '=500 =400 =3000'], ['why does a check valve slam', 'a', 'check-valve-hammer.html', 1], ['check valve slam', 'p', '#osb-13', 1],
  ['wave speed in ductile iron', 'a', 'wave-speed|your-pipeline-materials', 3], ['wave speed', 'c', 'wave', 1], ['npsh', 'c', 'npsh', 1], ['pre-charge pressure of a bladder vessel', 'a', 'pre-charge-pressure.html', 1], ['non revenue water', 'a', 'non-revenue-water|nrw', 1],
  ['leakage', 'a', 'non-revenue-water', 2], ['pump trip water column separation', 'p', '#osb-(07|14|12)', 2], ['booster station trips', 'p', '#osb-16', 1], ['fire pump tall building', 'a', 'firefighting', 3], ['chilled water riser megatall', 'a', 'chilled', 1], ['stack effect', 'a', 'stack-effect', 1],
  ['HAMMER model check', 't', 'hammer-doctor.html', 1], ['surge corse', 't', 'surge-course.html', 1], ['excel', 't', 'excel-functions.html', 1], ['joukovsky', 'c', 'joukowsky|surge|hammer', 1], ['sruge vesel', 'c', 'surge-vessel-sizing', 1], ['thrust block', 'c', 'thrust', 1], ['manning', 'c', 'manning|gravity|channel', 1],
  ['reservoir for 50,000 people', 'c', '#reservoir|storage|demand', 2], ['air valve sizing', 'c', 'air-valve', 1], ['cost of pumping electricity', 'c', 'energy|cost', 1], ['الطرق المائي', 'a', 'water-hammer|surge|your-pipeline|transient', 1], ['حجم وعاء الضغط', 'c', 'surge-vessel', 1], ['قدرة المضخة 500 m3/h', 'c', 'pump-power', 1, 'pp-Q=500'],
  ['pump curve', 'a', 'pump-curve|system-head', 2], ['prv fails open', 'p', '#osb-24', 1], ['long pipelines in saudi arabia', 't', 'water-atlas.html', 1], ['one way tank', 'a', 'one-way', 2], ['chlorine dose', 'c', 'chlor', 1], ['pipe size for 200 m3/h', 'c', 'economic-pipe', 1], ['velocity in a pipe', 'c', 'reynolds-number', 1], ['how big should the surge vessel be for a 12 km main with 2500 m3/h', 'c', 'surge-vessel-sizing', 1, 'sv-Q=2500 sv-L=12000'], ['pressure rise when a valve closes', 'c', 'joukowsky|michaud', 2], ['convert bar to metres', 'c', 'pressure-head', 1], ['power for 150 l/s', 'c', 'pump-power', 2], ['test my surge program', 't', 'surge-benchmark', 1], ['will my empty tank float', 'c', 'flot|tank', 1], ['pump station 3D', 'm', 'pump-station', 2]
];
let bad = 0;
for (const [q, k, want, n, vals] of T) {
  const r = I.find(q), L = r ? r[k] : [], ok = L.slice(0, n).some(h => new RegExp(want.replace(/^#(?!osb)/, '')).test(h.r.u)); let e = ok ? '' : 'wanted ' + want;
  if (vals) { const f = L[0] ? L[0].fill.map(x => x.id + '=' + x.v).join(' ') : ''; for (const x of vals.split(' ')) if (!(' ' + f + ' ').includes(x + ' ')) e += ' missing ' + x + ' in ' + f; }
  if (e) bad++; if (e || v) console.log((e ? 'FAIL ' : 'ok   ') + q + '  [' + e + ']\n     ' + (r ? 'lead ' + r.lead.r.u + ' | ' + 'camtp'.split('').map(x => x + ': ' + r[x].map(h => h.r.u.replace('.html', '') + ' ' + h.s.toFixed(2)).join(', ')).join(' | ') : 'nothing'));
}
for (const q of ['asdfgh qwerty', 'the of and', '']) if (I.find(q)) { bad++; console.log('FAIL should find nothing: ' + q); }
if (bad) { console.log('test_ask: ' + bad + ' of ' + T.length + ' questions fail'); process.exit(1); } console.log('test_ask: ' + T.length + ' questions find the right page');
