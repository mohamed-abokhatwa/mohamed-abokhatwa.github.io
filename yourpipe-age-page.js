/* yourpipe-age-page.js: the water-age article about the reader's own pipeline. Numbers from yourpipe-age.js (checked against specs/yourpipe/age_ref.py). */
(function () {
'use strict';
var YP = window.YP, AG = window.YPAge, $ = YP.$;
var n0 = YP.n0, n1 = YP.n1, n2 = YP.n2, km = YP.km, sta = YP.sta, matProse = YP.matProse, isDefault = YP.isDefault, toP = YP.toP, chart = YP.chart, legend = YP.legend, T = YP.T, esc = YP.esc;
var main = YP.main(), P, opt = { frac: 0.25, stop_h: 8, kb: 0.5, kw: 0.1, c0: 1.0, c_min: 0.2 }, guess = null;
var BINS = [['under 6 h', 0, 6], ['6 to 12 h', 6, 12], ['12 to 24 h', 12, 24], ['1 to 3 days', 24, 72], ['over 3 days', 72, 1e9]];
function hrs(h) { return h < 48 ? n1(h) + '&nbsp;hours' : n1(h / 24) + '&nbsp;days'; }
function R(o) { return AG.run(P, Object.assign({}, opt, o || {})); }
function lead() {
  var r1 = R({ frac: 1, stop_h: 0 });
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (main.name ? esc(main.name) : 'your pipeline')) + '</strong>: ' + km(P.L) + '&nbsp;km of DN' + n0(main.dn) + ' ' + matProse(main) + ', ' + n0(r1.vol) + '&nbsp;m&sup3; that the duty flow replaces every ' + hrs(r1.t_end) + '. It follows the water through the main at the flows it will really carry, finds how old it is when it arrives and how much chlorine is left, and the lowest flow the main can run at before the residual fails. Change the pipeline below and all of it is worked out again.');
}
function drawGuess() {
  var r = R({ frac: 0.25, stop_h: 8 }), ans = BINS.findIndex(function (b) { return r.t_end >= b[1] && r.t_end < b[2]; });
  T('tGuessQ', 'In its first years your main carries a quarter of its duty flow, ' + n0(r.Q * 1000) + '&nbsp;L/s, and the pumps stand for 8 hours a night. <strong>How old is the oldest water when it reaches the reservoir?</strong>');
  $('gAge').innerHTML = BINS.map(function (b, i) { var c = guess == null ? '' : i === ans ? ' class="right"' : i === guess ? ' class="pick"' : '';
    return '<button type="button" data-i="' + i + '"' + c + (guess != null ? ' disabled' : '') + '>' + b[0] + '</button>'; }).join('');
  if (guess == null) { T('tReveal', ''); return; }
  var r1 = R({ frac: 1, stop_h: 0 });
  T('tReveal', '<p class="yp-score"><b>' + (guess === ans ? 'Right.' : guess < ans ? 'Older than that.' : 'Younger than that.') + '</b> <strong>' + hrs(r.t_end) + '</strong>: ' + hrs(r.t_end - 8) + ' of travel at a quarter flow, plus the 8 hours it stood. At duty flow the same trip takes ' + hrs(r1.t_end) + '.</p>' +
    '<p>Travel time scales with the inverse of the flow, so a main that runs at a quarter of its design holds its water four times as long, and the night stop adds the same hours to it whatever the flow. Here the chlorine falls from ' + n2(opt.c0) + ' to ' + n2(r.c_end) + '&nbsp;mg/L on the way' + (r.c_end < opt.c_min ? ', below the ' + n2(opt.c_min) + '&nbsp;mg/L the reservoir needs.' : '.') + '</p>' +
    '<p><button type="button" class="yp-btn ghost" id="bAgainG">Guess again</button></p>');
  $('bAgainG').onclick = function () { guess = null; drawGuess(); };
}
function drawChart() {
  var a = R({ frac: 1, stop_h: 0 }), b = R(), ymax = Math.max(opt.c0 * 1.1, 0.4);
  var c = chart($('cAge'), { x0: 0, x1: P.L, y0: 0, y1: Math.ceil(ymax * 10) / 10, xlab: 'Station, km', ylab: 'Free chlorine, mg/L', xfmt: function (v) { return Math.round(v / 100) / 10; },
    series: [{ x: a.x, y: a.c, cls: 'yc-cl1' }, { x: b.x, y: b.c, cls: 'yc-cl2' }] });
  $('cAge').insertAdjacentHTML('beforeend', '<line class="yc-cmin" x1="' + c.X(0).toFixed(1) + '" x2="' + c.X(P.L).toFixed(1) + '" y1="' + c.Y(opt.c_min).toFixed(1) + '" y2="' + c.Y(opt.c_min).toFixed(1) + '"/>');
  legend($('lAge'), [['lg-cl1', 'duty flow, no stop'], ['lg-cl2', 'your flow and stop'], ['lg-cmin', 'residual needed at the reservoir']]);
}
function texts() {
  var r = R(), cmin = opt.c_min;
  $('vFrac').innerHTML = n0(opt.frac * 100) + '&nbsp;%, ' + n0(r.Q * 1000) + '&nbsp;L/s'; $('vStop').innerHTML = n0(opt.stop_h) + '&nbsp;h';
  $('vKb').innerHTML = n1(opt.kb) + '&nbsp;/day'; $('vKw').innerHTML = n2(opt.kw) + '&nbsp;m/day';
  $('rAge').innerHTML = [['Water age', r.t_end < 48 ? n1(r.t_end) : n1(r.t_end / 24), r.t_end < 48 ? 'h' : 'days'], ['At the end', n2(r.c_end), 'mg/L'], ['Decay k', n2(r.k), '/day'], ['Dose for ' + n2(cmin), n2(r.dose), 'mg/L'], ['Lowest flow', isFinite(r.frac_min) ? n0(100 * r.frac_min) : 'none', isFinite(r.frac_min) ? '%' : '']]
    .map(function (q, i) { return '<div><span>' + q[0] + '</span><b' + (i === 1 && r.c_end < cmin ? ' class="bad"' : '') + '>' + q[1] + '<small>' + q[2] + '</small></b></div>'; }).join('');
  var wall = 4 * opt.kw / P.D;
  T('tAge', 'At ' + n0(opt.frac * 100) + '&nbsp;% flow with ' + n0(opt.stop_h) + ' hours standing, the water reaches the reservoir after <strong>' + hrs(r.t_end) + '</strong> with <strong>' + n2(r.c_end) + '&nbsp;mg/L</strong> of free chlorine' + (r.c_end < cmin ? ', short of the ' + n2(cmin) + '&nbsp;mg/L it needs.' : '.') + ' ' +
    'Of the decay rate, ' + n0(100 * wall / r.k) + '&nbsp;% is the pipe wall: ' + (wall / r.k > 0.6 ? 'on this bore the wall does most of the damage, so lining and cleaning matter more than the water itself.' : wall / r.k < 0.4 ? 'on a bore this size the wall matters less than the water, so the bulk rate, and the temperature that drives it, sets the residual.' : 'the wall and the water share the decay about equally, so both the lining and the temperature of the water count.') + ' ' +
    (isFinite(r.frac_min) ? 'With these rates and stops, the residual holds down to <strong>' + n0(100 * r.frac_min) + '&nbsp;%</strong> of the duty flow; below that, the reservoir receives less than ' + n2(cmin) + '&nbsp;mg/L.' : 'With these rates, the standing time alone uses up the residual: no flow is fast enough.'));
  T('tAgeTbl', '<caption>Water age and chlorine at the reservoir</caption><thead><tr><th>Flow</th><th class="num">L/s</th><th class="num">Age, no stop</th><th class="num">Age, with ' + n0(opt.stop_h) + '&nbsp;h stop</th><th class="num">Chlorine (mg/L)</th><th class="num">Dose for ' + n2(cmin) + '</th></tr></thead><tbody>' +
    [1, 0.5, 0.25, 0.1].map(function (f) { var a = R({ frac: f, stop_h: 0 }), b = R({ frac: f }); return '<tr' + (b.c_end < cmin ? ' class="flagrow"' : '') + '><td>' + n0(f * 100) + '&nbsp;%</td><td class="num">' + n0(b.Q * 1000) + '</td><td class="num">' + n1(a.t_end) + '&nbsp;h</td><td class="num">' + n1(b.t_end) + '&nbsp;h</td><td class="num">' + n2(b.c_end) + '</td><td class="num">' + n2(b.dose) + '</td></tr>'; }).join('') + '</tbody>');
  T('tDo', (r.c_end < cmin ? 'Your main fails the residual at this flow. The fixes, from the cheapest: ' : 'Your main holds the residual at this flow. If the demand or the water changes, the fixes, from the cheapest, are: ') +
    'raise the dose at the pump, to ' + n2(r.dose) + '&nbsp;mg/L here, as long as the first customers do not get more than the taste limit; run the pumps for more hours at a lower rate instead of fewer hours at duty, so less water stands; add a chlorine booster at the reservoir inlet; or, at the design stage, build the main in two parallel bores, one now and one when the demand comes, so the first one runs near its own duty.');
  T('tTip', '<span class="lbl">Design note</span>Check water age at the opening-year demand, not only the design-year one. The hydraulic design is set by the largest flow the main will ever carry; the water-quality design is set by the smallest.');
}
function sheet() {
  var m = main, today = new Date().toISOString().slice(0, 10);
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Water age and chlorine</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Basis</h3><table><tr><th>Main</th><td>DN' + n0(m.dn) + ' ' + matProse(m) + ', ' + km(P.L) + ' km</td></tr><tr><th>Chlorine</th><td>' + n2(opt.c0) + ' mg/L at the pump, kb ' + n1(opt.kb) + ' /day, kw ' + n2(opt.kw) + ' m/day, ' + n0(opt.stop_h) + ' h standing a day, ' + n2(opt.c_min) + ' mg/L needed</td></tr></table>' +
    '<h3>At the reservoir</h3><table>' + [1, 0.5, 0.25, 0.1].map(function (f) { var b = R({ frac: f }); return '<tr><th>' + n0(f * 100) + ' % flow</th><td>age ' + n1(b.t_end) + ' h, chlorine ' + n2(b.c_end) + ' mg/L, dose for target ' + n2(b.dose) + ' mg/L</td></tr>'; }).join('') + '</table>' +
    '<div class="sh-chart">' + $('cAge').outerHTML.replace('id="cAge"', '') + '</div>' +
    '<p class="sh-note">Plug-flow screening with first-order chlorine decay; calibrate the rates on your own water. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  YP.printSheet();
}
function redraw() { drawChart(); texts(); }
function refresh() { P = toP(main); YP.cardSummary(); lead(); drawGuess(); redraw(); }
function init() {
  YP.onChange(function (m) { main = m; guess = null; refresh(); });
  YP.bindEditor();
  $('gAge').onclick = function (e) { var b = e.target.closest('[data-i]'); if (!b || guess != null) return; guess = +b.getAttribute('data-i'); drawGuess(); };
  [['sFrac', 'frac', 0.01], ['sStop', 'stop_h', 1], ['sKb', 'kb', 1], ['sKw', 'kw', 1]].forEach(function (s) { $(s[0]).addEventListener('input', function () { opt[s[1]] = +this.value * s[2]; redraw(); }); });
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { YP.profSketch($('ypCardSketch'), main); drawChart(); }, 150); });
  refresh();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
