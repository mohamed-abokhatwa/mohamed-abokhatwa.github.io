/* yourpipe-air-page.js: the air valve article about the reader's own pipeline. Numbers from yourpipe-air.js (checked against specs/yourpipe/air_ref.py). */
(function () {
'use strict';
var YP = window.YP, AV = window.YPAir, $ = YP.$;
var n0 = YP.n0, n1 = YP.n1, n2 = YP.n2, km = YP.km, sta = YP.sta, matProse = YP.matProse, isDefault = YP.isDefault, toP = YP.toP, chart = YP.chart, legend = YP.legend, T = YP.T, esc = YP.esc;
var main = YP.main(), P, R, opt = { v_fill: 0.3, dp_in: 0.35, dp_out: 0.14, interval: 800 }, guess = null;
var GUESS = [50, 80, 100, 150, 200, 250, 300];
function compute() { P = toP(main); R = AV.valves(P, opt); }
function big(v) { return v.why === 'summit' || v.why === 'change of gradient'; }
function top() { var s = R.valves.filter(function (v) { return v.why === 'summit'; }); if (!s.length) s = R.valves.filter(big); if (!s.length) s = R.valves; return s.reduce(function (a, b) { return b.z > a.z ? b : a; }); }
function dnTxt(d) { return d == null ? 'above DN300: two valves' : 'DN' + d; }
function lead() {
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (main.name ? esc(main.name) : 'your pipeline')) + '</strong>: ' + km(P.L) + '&nbsp;km of DN' + n0(main.dn) + ' ' + matProse(main) + ' holding ' + n0(R.vol) + '&nbsp;m&sup3; of water. It places the air valves along it, sizes each one for filling and for draining, and finds the low points that need washouts. Change the pipeline below and all of it is worked out again.');
}
function drawGuess() {
  var t = top(), ans = t.dn;
  T('tGuessQ', 'Your highest summit is at ' + sta(t.s) + ', ' + n1(t.z) + '&nbsp;m. The main is DN' + n0(main.dn) + '. <strong>Which size of air valve does it need?</strong>');
  $('gDN').innerHTML = GUESS.map(function (d, i) { var c = guess == null ? '' : d === ans || (ans == null && d === 300) ? ' class="right"' : i === guess ? ' class="pick"' : '';
    return '<button type="button" data-i="' + i + '"' + c + (guess != null ? ' disabled' : '') + '>DN' + d + '</button>'; }).join('');
  if (guess == null) { T('tReveal', ''); return; }
  var g = GUESS[guess], fillOnly = R.valves[0].d_out * 1000, out = [];
  out.push('<p class="yp-score"><b>' + (g === ans ? 'Right.' : g < (ans || 400) ? 'Too small.' : 'Bigger than it needs.') + '</b> The summit needs <strong>' + dnTxt(ans) + '</strong>: an orifice of ' + n0(t.d_in * 1000) + '&nbsp;mm to let in ' + n0(t.q_in * 1000) + '&nbsp;L/s of air with no more than ' + n2(opt.dp_in) + '&nbsp;bar of vacuum.</p>');
  out.push('<p>' + (g < (ans || 400) ? 'Most people size an air valve for filling, and for filling a ' + n0(fillOnly) + '&nbsp;mm orifice is enough here. ' : '') + 'But the size is set by the day the line empties. After a burst at a low point, the water on both sides of this summit runs downhill at full bore, ' + n0(t.q_in * 1000) + '&nbsp;L/s, ' + n1(t.q_in / R.q_fill) + ' times the filling rate, and the same volume of air has to get in through the valve. A valve that is too small lets the summit go to vacuum, and a DN' + n0(main.dn) + ' pipe can buckle or draw dirty water in through its joints.</p>');
  out.push('<p><button type="button" class="yp-btn ghost" id="bAgainG">Guess again</button></p>');
  T('tReveal', out.join(''));
  $('bAgainG').onclick = function () { guess = null; drawGuess(); };
}
function sags() { var p = main.prof, out = []; for (var i = 1; i < p.length - 1; i++) { var s0 = (p[i][1] - p[i - 1][1]) / (p[i][0] - p[i - 1][0]), s1 = (p[i + 1][1] - p[i][1]) / (p[i + 1][0] - p[i][0]); if (s0 < 0 && s1 > 0) out.push({ s: p[i][0], z: p[i][1] }); } return out; }
function drawChart() {
  var xs = main.prof.map(function (p) { return p[0]; }), zs = main.prof.map(function (p) { return p[1]; });
  var z0 = Math.min.apply(null, zs), z1 = Math.max.apply(null, zs), pad = Math.max(10, (z1 - z0) * 0.45);
  var c = chart($('cAir'), { x0: 0, x1: P.L, y0: Math.floor((z0 - pad) / 10) * 10, y1: Math.ceil((z1 + pad) / 10) * 10, xlab: 'Station, km', ylab: 'Level, m', xfmt: function (v) { return Math.round(v / 100) / 10; }, series: [{ x: xs, y: zs, cls: 'yc-pipe' }] });
  var svg = '', narrow = c.W < 520;
  R.valves.forEach(function (v) { var x = c.X(v.s), y = c.Y(v.z), b = big(v), cls = v.why === 'pump discharge' ? 'start' : b ? 'big' : 'small', r = b || cls === 'start' ? 7 : 4.5;
    svg += '<line x1="' + x.toFixed(1) + '" y1="' + y.toFixed(1) + '" x2="' + x.toFixed(1) + '" y2="' + (y - (b ? 22 : 14)).toFixed(1) + '" stroke="var(--text-tertiary)" stroke-width="1"/><circle class="yc-av ' + cls + '" cx="' + x.toFixed(1) + '" cy="' + (y - (b ? 22 : 14)).toFixed(1) + '" r="' + r + '"/>';
    if (b || cls === 'start' || !narrow) svg += '<text class="yc-tl" x="' + x.toFixed(1) + '" y="' + (y - (b ? 34 : 24)).toFixed(1) + '" text-anchor="middle"' + (b ? '' : ' opacity=".7"') + '>' + (v.dn ? v.dn : '>300') + '</text>'; });
  sags().forEach(function (s) { var x = c.X(s.s), y = c.Y(s.z); svg += '<path class="yc-wo" d="M' + (x - 6).toFixed(1) + ' ' + (y + 6).toFixed(1) + ' l6 10 l6 -10"/>'; });
  $('cAir').insertAdjacentHTML('beforeend', svg);
  legend($('lAir'), [['lg-avb', 'summit or change of gradient'], ['lg-avs', 'regular spacing'], ['lg-wo', 'washout at a low point']]);
}
function texts() {
  var V = R.valves, nb = V.filter(big).length, maxV = V.reduce(function (a, b) { return (b.dn || 999) > (a.dn || 999) ? b : a; });
  $('vFill').innerHTML = n2(opt.v_fill) + '&nbsp;m/s';
  $('rAir').innerHTML = [['Air valves', V.length, ''], ['At summits', V.filter(function (v) { return v.why === 'summit'; }).length, ''], ['Largest', maxV.dn ? 'DN' + maxV.dn : '>300', ''], ['Fill rate', n0(R.q_fill * 1000), 'L/s'], ['Fill time', n1(R.fill_h), 'h']]
    .map(function (r) { return '<div><span>' + r[0] + '</span><b>' + r[1] + '<small>' + r[2] + '</small></b></div>'; }).join('');
  var counts = {}; V.forEach(function (v) { var k = dnTxt(v.dn); counts[k] = (counts[k] || 0) + 1; });
  T('tWhere', 'Your main needs <strong>' + V.length + ' air valves</strong>: one at the pump discharge, ' + nb + ' at summits and changes of gradient, and ' + (V.length - nb - 1) + ' on long legs at no more than ' + n0(opt.interval) + '&nbsp;m apart. By size: ' + Object.keys(counts).sort(function (a, b) { return (parseInt(a.slice(2), 10) || 999) - (parseInt(b.slice(2), 10) || 999); }).map(function (k) { return counts[k] + ' &times; ' + k; }).join(', ') + '. ' +
    'On the legs, the size follows the slope: the steeper the leg, the faster it drains and the more air it needs. ' + (maxV.dn == null ? 'Where one valve is not enough, fit two side by side or a larger kinetic valve with a maker&rsquo;s curve to prove it.' : ''));
  T('tAir', '<caption>Air valve schedule</caption><thead><tr><th>Station</th><th>Why</th><th class="num">Drains at (L/s)</th><th class="num">Orifice, in (mm)</th><th class="num">Orifice, out (mm)</th><th>Size</th></tr></thead><tbody>' +
    V.map(function (v) { return '<tr' + (big(v) ? ' class="best"' : '') + '><td>' + sta(v.s) + '</td><td>' + v.why + '</td><td class="num">' + n0(v.q_in * 1000) + '</td><td class="num">' + n0(v.d_in * 1000) + '</td><td class="num">' + n0(v.d_out * 1000) + '</td><td><b>' + dnTxt(v.dn) + '</b></td></tr>'; }).join('') + '</tbody>');
  var hrs = R.fill_h, vel = opt.v_fill;
  T('tFill', 'At ' + n2(vel) + '&nbsp;m/s the line takes ' + n0(R.q_fill * 1000) + '&nbsp;L/s and fills in <strong>' + n1(hrs) + ' hours</strong> (' + n0(R.vol) + '&nbsp;m&sup3;). Each large orifice pushes out the same ' + n0(R.q_fill * 1000) + '&nbsp;L/s of air, through ' + n0(V[0].d_out * 1000) + '&nbsp;mm at ' + n2(opt.dp_out) + '&nbsp;bar. ' +
    (vel > 0.3 ? 'Faster than about 0.3&nbsp;m/s, the water column arrives at each high point with enough speed that the float shuts hard and the column stops at once: a small water hammer at every valve. Fill slower, or use valves with an anti-slam stage.' : vel <= 0.1 ? 'That is slow and gentle, and the air has time to collect at the high points, but it ties up a pump and a crew for a long time; many specifications settle on 0.3&nbsp;m/s.' : 'That is a common choice: fast enough to clear the air, slow enough that the floats close without slamming.'));
  var sg = sags(), dn = main.dn, wo = dn <= 300 ? 100 : dn <= 600 ? 150 : dn <= 1000 ? 200 : 300;
  T('tLow', (sg.length ? 'The long section has ' + sg.length + (sg.length === 1 ? ' low point' : ' low points') + ', at ' + sg.map(function (s) { return sta(s.s); }).join(', ') + '. Each needs a washout, a branch with a valve to a chamber or a channel, so the line can be drained and flushed; DN' + wo + ' is a usual size for a DN' + n0(dn) + ' main. ' : 'The long section has no low points between its ends, so the line drains back to the pump station or forward to the reservoir. ') +
    'While running, every combination valve also bleeds off dissolved air through its small orifice. The air comes out of solution where the pressure is lowest, which on this main is near the summits, the same places that already carry the largest valves.');
  T('tTip', '<span class="lbl">On site</span>Put every air valve in a chamber that drains and is vented above flood level: a valve that sits in water will draw that water into the main the first time it lets air in. Fit an isolating valve under each one so it can be serviced without draining the line.');
}
function sheet() {
  var m = main, today = new Date().toISOString().slice(0, 10);
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Air valve schedule</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Basis</h3><table><tr><th>Pipe</th><td>DN' + n0(m.dn) + ' ' + matProse(m) + ', ' + km(P.L) + ' km, ' + n0(R.vol) + ' m³</td></tr><tr><th>Filling</th><td>' + n2(opt.v_fill) + ' m/s, ' + n0(R.q_fill * 1000) + ' L/s, ' + n1(R.fill_h) + ' h, outflow at ' + n2(opt.dp_out) + ' bar</td></tr><tr><th>Draining</th><td>full-bore gravity flow, inflow at ' + n2(opt.dp_in) + ' bar vacuum; spacing ' + n0(opt.interval) + ' m</td></tr></table>' +
    '<h3>Valves</h3><table>' + R.valves.map(function (v) { return '<tr><th>' + sta(v.s) + ', ' + v.why + '</th><td>' + dnTxt(v.dn) + ' (in ' + n0(v.d_in * 1000) + ' mm, out ' + n0(v.d_out * 1000) + ' mm)</td></tr>'; }).join('') + '</table>' +
    '<div class="sh-chart">' + $('cAir').outerHTML.replace('id="cAir"', '') + '</div>' +
    '<p class="sh-note">A screening of air valve positions and large-orifice sizes for filling and gravity draining; confirm sizes against the valve maker&rsquo;s curves. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  YP.printSheet();
}
function redraw() { compute(); drawChart(); texts(); }
function refresh() { compute(); YP.cardSummary(); lead(); drawGuess(); drawChart(); texts(); }
function seg(id, k) { $(id).onclick = function (e) { var b = e.target.closest('button'); if (!b) return; opt[k] = +b.getAttribute('data-v'); [].forEach.call(this.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b); }); redraw(); if (k === 'dp_in' && guess != null) drawGuess(); }; }
function init() {
  YP.onChange(function (m) { main = m; guess = null; refresh(); });
  YP.bindEditor();
  $('gDN').onclick = function (e) { var b = e.target.closest('[data-i]'); if (!b || guess != null) return; guess = +b.getAttribute('data-i'); drawGuess(); };
  $('sFill').addEventListener('input', function () { opt.v_fill = +this.value; redraw(); });
  seg('sVac', 'dp_in'); seg('sInt', 'interval');
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { YP.profSketch($('ypCardSketch'), main); drawChart(); }, 150); });
  refresh();
  window.__ypa = { R: function () { return R; }, opt: opt };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
