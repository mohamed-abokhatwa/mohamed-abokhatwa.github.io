/* yourpipe-mat-page.js: the material comparison about the reader's own pipeline. Numbers from yourpipe-mat.js (checked against specs/yourpipe/mat_ref.py). */
(function () {
'use strict';
var YP = window.YP, MT = window.YPMat, $ = YP.$;
var n0 = YP.n0, n1 = YP.n1, n2 = YP.n2, km = YP.km, matProse = YP.matProse, isDefault = YP.isDefault, toP = YP.toP, chart = YP.chart, T = YP.T, esc = YP.esc;
var main = YP.main(), P, opt = { age: 0.25, match: false }, guess = null;
var COL = { di: 'var(--text-primary)', steel: 'var(--air)', grp: 'var(--water)', pvco: 'var(--fire)', pe: 'var(--danger)' };
function rows(o) { return MT.compare(P, main.dn, Object.assign({}, opt, o || {})); }
function usd(v) { return 'USD&nbsp;' + n0(Math.round(v / 1000)) + ',000'; }
function lead() {
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (main.name ? esc(main.name) : 'your pipeline')) + '</strong>: ' + km(P.L) + '&nbsp;km of DN' + n0(main.dn) + ', at present ' + matProse(main) + ', carrying ' + n0(P.q_duty * 1000) + '&nbsp;L/s. It rebuilds the same main in five materials and compares the surge each would see, the bore it would really have, and what it would cost to pump through. Change the pipeline below and all of it is worked out again.');
}
function drawGuess() {
  var r = rows({ match: false, age: 0.25 }), best = r.reduce(function (a, b) { return b.dH < a.dH ? b : a; });
  T('tGuessQ', 'The same DN' + n0(main.dn) + ' main, the same ' + n0(P.q_duty * 1000) + '&nbsp;L/s, and the pump stops dead. <strong>In which material is the pressure rise smallest?</strong>');
  $('gMat').innerHTML = r.map(function (m, i) { var c = guess == null ? '' : m === best ? ' right' : i === guess ? ' pick' : '';
    return '<button type="button" class="yp-scen' + c + '" data-i="' + i + '"' + (guess != null ? ' disabled' : '') + '><b>' + m.name + '</b><span>wave speed about ' + n0(m.a) + '&nbsp;m/s</span></button>'; }).join('');
  if (guess == null) { T('tReveal', ''); return; }
  var di = r[0], grp = r[2];
  T('tReveal', '<p class="yp-score"><b>' + (r[guess] === best ? 'Right.' : 'Not quite.') + '</b> ' + best.name + ': <strong>' + n0(best.dH) + '&nbsp;m</strong>, against ' + n0(di.dH) + '&nbsp;m in ductile iron.</p>' +
    '<p>The lowest wave speed wins, but by less than the wave speeds suggest. ' + best.name + ' has ' + n0(100 * best.a / di.a) + '&nbsp;% of the wave speed of iron, but its thicker wall leaves a ' + n0(best.D * 1000) + '&nbsp;mm bore, so the water moves at ' + n2(best.v) + '&nbsp;m/s instead of ' + n2(di.v) + ', and the surge is ' + n0(100 * best.dH / di.dH) + '&nbsp;% of iron&rsquo;s. ' +
    (best.key !== 'grp' ? 'GRP, with almost the same benefit and a full bore, gives ' + n0(grp.dH) + '&nbsp;m. ' : '') + 'The same thicker wall costs energy every hour; the chart below shows how much.</p>' +
    '<p><button type="button" class="yp-btn ghost" id="bAgainG">Guess again</button></p>');
  $('bAgainG').onclick = function () { guess = null; drawGuess(); };
}
function drawChart() {
  var r = rows(), xs = r.map(function (m) { return m.dH; }), ys = r.map(function (m) { return m.cost / 1000; });
  var x1 = Math.ceil(Math.max.apply(null, xs) * 1.15 / 20) * 20, y0 = Math.floor(Math.min.apply(null, ys) * 0.85 / 20) * 20, y1 = Math.ceil(Math.max.apply(null, ys) * 1.1 / 20) * 20;
  var c = chart($('cMat'), { x0: 0, x1: x1, y0: y0, y1: y1, xlab: 'Surge from a sudden stop, a v / g, m', ylab: 'Energy, USD 1,000 a year', series: [] });
  var placed = [];
  $('cMat').insertAdjacentHTML('beforeend', r.map(function (m) { var x = c.X(m.dH), y = c.Y(m.cost / 1000), right = x < c.X(x1 * 0.7), ly = y + 4;
    placed.forEach(function (q) { if (Math.abs(q[0] - x) < 90 && Math.abs(q[1] - ly) < 16) ly = q[1] + (ly >= q[1] ? 16 : -16); });
    placed.push([x, ly]);
    return '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="8" fill="' + COL[m.key] + '" stroke="var(--sheet)" stroke-width="2"/><text class="yc-tl" x="' + (right ? x + 12 : x - 12).toFixed(1) + '" y="' + ly.toFixed(1) + '" text-anchor="' + (right ? 'start' : 'end') + '">' + m.name.split(',')[0] + '</text>'; }).join(''));
}
function texts() {
  var r = rows(), di = r[0], cheap = r.reduce(function (a, b) { return b.cost < a.cost ? b : a; }), dear = r.reduce(function (a, b) { return b.cost > a.cost ? b : a; }), low = r.reduce(function (a, b) { return b.dH < a.dH ? b : a; });
  $('vAge').innerHTML = '+' + n2(opt.age) + '&nbsp;mm';
  T('tCmp', (opt.match ? 'With every material given the same ' + n0(main.dn) + '&nbsp;mm bore, ' : 'At the same nominal size, ') + 'the cheapest to run is <strong>' + cheap.name + '</strong>, ' + usd(cheap.cost) + ' a year; the dearest is ' + dear.name + ', ' + usd(dear.cost) + ', ' + usd(dear.cost - cheap.cost) + ' more, every year of the main&rsquo;s life. ' +
    'The smallest surge is in ' + low.name + ', ' + n0(low.dH) + '&nbsp;m, against ' + n0(di.dH) + '&nbsp;m in ductile iron.' + (opt.match ? ' Matching the bore takes away the plastics&rsquo; friction penalty and lowers their surge further, at the price of a larger, dearer pipe.' : ' Tick &ldquo;same bore&rdquo; to see the plastics one outside size up.'));
  T('tMat', '<caption>Your main in five materials</caption><thead><tr><th>Material</th><th class="num">Bore (mm)</th><th class="num">Velocity (m/s)</th><th class="num">Friction (m)</th><th class="num">Pump head (m)</th><th class="num">a&nbsp;v&nbsp;/&nbsp;g (m)</th><th class="num">Power (kW)</th><th class="num">USD a year</th></tr></thead><tbody>' +
    r.map(function (m) { return '<tr' + (m === cheap ? ' class="best"' : '') + '><td>' + m.name + '</td><td class="num">' + n0(m.D * 1000) + '</td><td class="num">' + n2(m.v) + '</td><td class="num">' + n1(m.hf) + '</td><td class="num">' + n1(m.H) + '</td><td class="num">' + n0(m.dH) + '</td><td class="num">' + n0(m.kw) + '</td><td class="num">' + n0(m.cost) + '</td></tr>'; }).join('') + '</tbody>');
  var st = P.h_res - P.h_sump;
  T('tChoose', 'On your main the surge from a sudden stop in iron or steel, ' + n0(di.dH) + '&nbsp;m, is ' + n1(di.dH / st) + ' times the static lift of ' + n1(st) + '&nbsp;m' + (di.dH > st ? ', so the down-surge can reach vapour at the summits and the up-surge can pass the rating: a stiff pipe here needs protection.' : ', small enough that protection may be modest.') +
    ' A flexible pipe trades that for friction, unless it is bought one size up. Which way to go is a question of price: the extra friction is paid every year, protection is paid once, and a larger plastic pipe is paid once too. Put the three numbers side by side with real quotes.');
  T('tTip', '<span class="lbl">Watch for</span>Plastic pipes lose pressure rating as the water warms, and fatigue under repeated surges: a PE100 pipe that sees a pump start and stop several times a day is often derated for it. Iron and steel do not derate this way but need their linings and coatings protected.');
}
function sheet() {
  var m = main, today = new Date().toISOString().slice(0, 10);
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Pipe material comparison</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Basis</h3><table><tr><th>Main</th><td>DN' + n0(m.dn) + ', ' + km(P.L) + ' km, ' + n0(P.q_duty * 1000) + ' L/s, static ' + n1(P.h_res - P.h_sump) + ' m</td></tr><tr><th>Assumptions</th><td>roughness in service +' + n2(opt.age) + ' mm; ' + (opt.match ? 'same bore for all' : 'nominal size for all') + '; 6,000 h a year at USD 0.08/kWh</td></tr></table>' +
    '<h3>Materials</h3><table>' + rows().map(function (r) { return '<tr><th>' + r.name + '</th><td>bore ' + n0(r.D * 1000) + ' mm, ' + n2(r.v) + ' m/s, friction ' + n1(r.hf) + ' m, a v/g ' + n0(r.dH) + ' m, ' + n0(r.kw) + ' kW, USD ' + n0(r.cost) + ' a year</td></tr>'; }).join('') + '</table>' +
    '<div class="sh-chart">' + $('cMat').outerHTML.replace('id="cMat"', '') + '</div>' +
    '<p class="sh-note">Screening with typical wave speeds, roughness and bores; check against the pipe you would buy. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  YP.printSheet();
}
function redraw() { drawChart(); texts(); }
function refresh() { P = toP(main); YP.cardSummary(); lead(); drawGuess(); redraw(); }
function init() {
  YP.onChange(function (m) { main = m; guess = null; refresh(); });
  YP.bindEditor();
  $('gMat').onclick = function (e) { var b = e.target.closest('[data-i]'); if (!b || guess != null) return; guess = +b.getAttribute('data-i'); drawGuess(); };
  $('sAge').addEventListener('input', function () { opt.age = +this.value; redraw(); });
  $('sMatch').onchange = function () { opt.match = this.checked; redraw(); };
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { YP.profSketch($('ypCardSketch'), main); drawChart(); }, 150); });
  refresh();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
