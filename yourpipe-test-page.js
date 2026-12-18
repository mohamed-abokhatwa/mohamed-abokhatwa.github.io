/* yourpipe-test-page.js: the hydrostatic test article about the reader's own pipeline. Numbers from yourpipe-test.js (checked against specs/yourpipe/test_ref.py). */
(function () {
'use strict';
var YP = window.YP, TP = window.YPTest, $ = YP.$;
var n0 = YP.n0, n1 = YP.n1, km = YP.km, sta = YP.sta, matProse = YP.matProse, isDefault = YP.isDefault, toP = YP.toP, chart = YP.chart, legend = YP.legend, T = YP.T, esc = YP.esc;
var main = YP.main(), P, R, opt = { surge: 20, max_len: 1500, hours: 2 }, guess = null, OPTS = [10, 100, 1000, 10000];
function bar(m) { return n1(m / 10.2) + '&nbsp;bar'; }
function compute() { P = toP(main); R = TP.plan(P, main.dn, opt); }
function lead() {
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (main.name ? esc(main.name) : 'your pipeline')) + '</strong>: ' + km(P.L) + '&nbsp;km of DN' + n0(main.dn) + ' ' + matProse(main) + '. It splits the line into test sections, sets the test level for each, gives the gauge reading at both ends and the water each section may take while it holds. Change the pipeline below and all of it is worked out again.');
}
function drawGuess() {
  var s = R.sections[0], ans = OPTS.reduce(function (a, b) { return Math.abs(Math.log(b / s.makeup)) < Math.abs(Math.log(a / s.makeup)) ? b : a; });
  T('tGuessQ', 'The first section is ' + km(s.b - s.a) + '&nbsp;km of DN' + n0(main.dn) + ', ' + n0(s.vol) + '&nbsp;m&sup3; of water, held at about ' + bar(s.p_low) + ' for ' + opt.hours + (opt.hours === 1 ? ' hour' : ' hours') + '. <strong>Roughly how much make-up water may it take and still pass?</strong>');
  $('gLoss').innerHTML = OPTS.map(function (v, i) { var c = guess == null ? '' : v === ans ? ' class="right"' : i === guess ? ' class="pick"' : '';
    return '<button type="button" data-i="' + i + '"' + c + (guess != null ? ' disabled' : '') + '>' + n0(v) + '&nbsp;L</button>'; }).join('');
  if (guess == null) { T('tReveal', ''); return; }
  var g = OPTS[guess];
  T('tReveal', '<p class="yp-score"><b>' + (g === ans ? 'Right.' : g > ans ? 'Far less than that.' : 'A little more than that.') + '</b> The allowance is <strong>' + n0(s.makeup) + '&nbsp;litres</strong>, ' + n0(s.makeup / s.vol * 100) + ' litres for every hundred cubic metres in the section.</p>' +
    '<p>A bucket or two, from a section that holds ' + n0(s.vol) + '&nbsp;m&sup3;. The allowance grows with the length, the diameter and the square root of the pressure, because it stands for the small weep at each joint, and a line of sound joints takes almost nothing. A section that takes more than this has a leak, an open valve or trapped air, and the air is the usual culprit: it compresses, so the pump keeps putting water in while the gauge drifts.</p>' +
    '<p><button type="button" class="yp-btn ghost" id="bAgainG">Guess again</button></p>');
  $('bAgainG').onclick = function () { guess = null; drawGuess(); };
}
function drawChart() {
  var x = R.x, z = R.z, lo = x.map(function (s, i) { return R.stp[i] + z[i]; }), hi = x.map(function (s, i) { return R.lim[i] + z[i]; });
  var y0 = Math.floor((Math.min.apply(null, z) - 20) / 20) * 20, y1 = Math.ceil(Math.max.apply(null, hi) * 1.05 / 20) * 20;
  var c = chart($('cTest'), { x0: 0, x1: P.L, y0: y0, y1: y1, xlab: 'Station, km', ylab: 'Level, m', xfmt: function (v) { return Math.round(v / 100) / 10; },
    series: [{ x: main.prof.map(function (p) { return p[0]; }), y: main.prof.map(function (p) { return p[1]; }), cls: 'yc-pipe' }, { x: x, y: lo, cls: 'yc-stp' }, { x: x, y: hi, cls: 'yc-lim' }] });
  var band = '<polygon class="yc-band" points="' + x.map(function (s, i) { return c.X(s).toFixed(1) + ',' + c.Y(hi[i]).toFixed(1); }).concat(x.slice().reverse().map(function (s, k) { var i = x.length - 1 - k; return c.X(s).toFixed(1) + ',' + c.Y(lo[i]).toFixed(1); })).join(' ') + '"/>';
  var svg = R.sections.map(function (s, k) { return '<line class="yc-sec" x1="' + c.X(s.a).toFixed(1) + '" x2="' + c.X(s.a).toFixed(1) + '" y1="' + c.Y(y1).toFixed(1) + '" y2="' + c.Y(y0).toFixed(1) + '"/><line class="yc-tgl' + (s.ok ? '' : ' bad') + '" x1="' + c.X(s.a).toFixed(1) + '" x2="' + c.X(s.b).toFixed(1) + '" y1="' + c.Y(s.H).toFixed(1) + '" y2="' + c.Y(s.H).toFixed(1) + '"/>' +
    ((c.X(s.b) - c.X(s.a)) > 26 ? '<text class="yc-tl" x="' + ((c.X(s.a) + c.X(s.b)) / 2).toFixed(1) + '" y="' + (c.Y(s.H) - 6).toFixed(1) + '" text-anchor="middle">' + (k + 1) + '</text>' : ''); }).join('');
  $('cTest').insertAdjacentHTML('afterbegin', band); $('cTest').insertAdjacentHTML('beforeend', svg);
  legend($('lTest'), [['lg-tgl', 'test level of each section'], ['lg-stp', 'minimum: system test pressure'], ['lg-lim', 'maximum: 1.5 &times; class rating']]);
}
function texts() {
  var S = R.sections, bad = S.filter(function (s) { return !s.ok; }), tot = S.reduce(function (a, s) { return a + s.makeup; }, 0), vol = S.reduce(function (a, s) { return a + s.vol; }, 0);
  var tight = S.reduce(function (a, s) { return s.margin < a.margin ? s : a; });
  $('vLen').innerHTML = km(opt.max_len) + '&nbsp;km'; $('vSurge').innerHTML = n0(opt.surge) + '&nbsp;m';
  $('rTest').innerHTML = [['Sections', S.length, ''], ['Water', n0(vol), 'm³'], ['Highest gauge', n1(Math.max.apply(null, S.map(function (s) { return s.p_low; })) / 10.2), 'bar'], ['Make-up, all', n0(tot), 'L'], ['Not testable', bad.length, '']]
    .map(function (r, i) { return '<div><span>' + r[0] + '</span><b' + (i === 4 && bad.length ? ' class="bad"' : '') + '>' + r[1] + '<small>' + r[2] + '</small></b></div>'; }).join('');
  T('tSec', 'Your main tests in <strong>' + S.length + ' sections</strong>. ' + (bad.length ? '<strong>' + bad.length + (bad.length === 1 ? ' stretch' : ' stretches') + ' cannot be tested in one go</strong>: there, the minimum test head at the high point is above the maximum the pipe may take at the low point, so no single level line fits. Shorten the section, test from both ends, or move that length up a class. ' : 'Every section fits between the limits. ') +
    'The tightest is section ' + (S.indexOf(tight) + 1) + ', ' + sta(tight.a) + ' to ' + sta(tight.b) + ', with ' + n0(Math.max(0, tight.margin)) + '&nbsp;m between the level it needs and the level it may take' + (tight.margin < 10 && tight.ok ? ': hold the pump pressure carefully there.' : '.') + ' Longer sections mean fewer end caps, fewer temporary blocks and fewer test days, until the elevation range or the length a crew can walk and check ends them.');
  T('tTest', '<caption>Test plan</caption><thead><tr><th>Section</th><th>From</th><th>To</th><th class="num">Test level (m)</th><th class="num">Gauge, low end</th><th class="num">Gauge, high end</th><th class="num">Water (m&sup3;)</th><th class="num">Make-up (L)</th></tr></thead><tbody>' +
    S.map(function (s, k) { return '<tr' + (s.ok ? '' : ' class="flagrow"') + '><td>' + (k + 1) + (s.ok ? '' : ' <small>not in one go</small>') + '</td><td>' + sta(s.a) + '</td><td>' + sta(s.b) + '</td><td class="num">' + n1(s.H) + '</td><td class="num">' + bar(s.p_low) + '</td><td class="num">' + bar(s.p_high) + '</td><td class="num">' + n0(s.vol) + '</td><td class="num">' + n0(s.makeup) + '</td></tr>'; }).join('') + '</tbody>');
  var fill = vol / (0.3 * Math.PI * Math.pow(main.dn / 1000, 2) / 4) / 3600;
  T('tDay', 'Fill each section slowly from its low end, at about 0.3&nbsp;m/s, with the air valves open; at that rate the whole main takes ' + n1(fill) + ' hours of filling. Let it stand at working pressure for a day so the lining absorbs what it will and the air comes out. Then pump to the test level, close the pump off, and hold for ' + opt.hours + (opt.hours === 1 ? ' hour' : ' hours') + ', topping up to the test pressure and measuring every litre. The gauge goes at the low end, where the pressure is highest, so the limit is never passed unseen; the high end must still reach the minimum, which the table shows.');
  T('tTip', '<span class="lbl">On site</span>Test before backfilling the joints if the contract allows, so a weep can be seen and fixed. Leave every thrust block at least a week to cure first, and never test against a closed line valve: the seat is not designed for the full test pressure from one side.');
}
function sheet() {
  var m = main, today = new Date().toISOString().slice(0, 10);
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Hydrostatic test plan</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Basis</h3><table><tr><th>Pipe</th><td>DN' + n0(m.dn) + ' ' + matProse(m) + ', ' + km(P.L) + ' km</td></tr><tr><th>Limits</th><td>minimum EN 805 STP with ' + n0(opt.surge) + ' m surge; maximum 1.5 × class rating; sections up to ' + km(opt.max_len) + ' km; ' + opt.hours + ' h test</td></tr></table>' +
    '<h3>Sections</h3><table>' + R.sections.map(function (s, k) { return '<tr><th>' + (k + 1) + ': ' + sta(s.a) + ' to ' + sta(s.b) + '</th><td>level ' + n1(s.H) + ' m, gauge ' + n1(s.p_low / 10.2) + ' bar low end, ' + n1(s.p_high / 10.2) + ' bar high end, ' + n0(s.vol) + ' m³, make-up ' + n0(s.makeup) + ' L' + (s.ok ? '' : ', NOT IN ONE GO') + '</td></tr>'; }).join('') + '</table>' +
    '<div class="sh-chart">' + $('cTest').outerHTML.replace('id="cTest"', '') + '</div>' +
    '<p class="sh-note">A screening of test sections and pressures; the test procedure and acceptance follow the contract and its standard. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  YP.printSheet();
}
function redraw() { compute(); drawChart(); texts(); if (guess != null) drawGuess(); }
function refresh() { compute(); YP.cardSummary(); lead(); drawGuess(); drawChart(); texts(); }
function init() {
  YP.onChange(function (m) { main = m; guess = null; refresh(); });
  YP.bindEditor();
  $('gLoss').onclick = function (e) { var b = e.target.closest('[data-i]'); if (!b || guess != null) return; guess = +b.getAttribute('data-i'); drawGuess(); };
  $('sLen').addEventListener('input', function () { opt.max_len = +this.value; redraw(); });
  $('sSurge').addEventListener('input', function () { opt.surge = +this.value; redraw(); });
  $('sHrs').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; opt.hours = +b.getAttribute('data-v'); [].forEach.call(this.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b); }); guess = null; redraw(); drawGuess(); };
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { YP.profSketch($('ypCardSketch'), main); drawChart(); }, 150); });
  refresh();
  window.__ypx = { R: function () { return R; } };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
