/* yourpipe-vsd-page.js: the part-flow article about the reader's own pipeline. Numbers from yourpipe-vsd.js (checked against specs/yourpipe/vsd_ref.py). */
(function () {
'use strict';
var YP = window.YP, V = window.YPVsd, $ = YP.$;
var n0 = YP.n0, n1 = YP.n1, n2 = YP.n2, km = YP.km, matProse = YP.matProse, isDefault = YP.isDefault, toP = YP.toP, chart = YP.chart, legend = YP.legend, T = YP.T, esc = YP.esc;
var main = YP.main(), P, frac = 0.6, guess = null, E = { tariff: 0.08, hours: 8000, drv: 150 };
var WAYS = [['throttle', 'Throttle', 'full speed, a valve takes the surplus'], ['drive', 'Slow the pump', 'a variable-speed drive'], ['onoff', 'Switch off', 'run at duty, stop when storage is full']];
function pct(v) { return n0(100 * v) + '&nbsp;%'; }
function usd(v) { return v >= 1e6 ? 'USD&nbsp;' + n2(v / 1e6) + '&nbsp;million' : 'USD&nbsp;' + n0(Math.round(v / 1000)) + ',000'; }
function best(s) { return WAYS.map(function (w) { return w[0]; }).reduce(function (a, b) { return s[b].kwh < s[a].kwh ? b : a; }); }
function lead() {
  var s1 = V.strategies(P, 1);
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (main.name ? esc(main.name) : 'your pipeline')) + '</strong>: ' + km(P.L) + '&nbsp;km of DN' + n0(main.dn) + ' ' + matProse(main) + ', one pump at ' + n0(s1.Q1 * 1000) + '&nbsp;L/s. It compares three ways of running it below that flow, at every flow from 30&nbsp;% up, and what each costs over a year. Change the pipeline below and all of it is worked out again.');
}
function drawGuess() {
  var s = V.strategies(P, 0.6), b = best(s);
  T('tGuessQ', 'Your main has to deliver <strong>60&nbsp;%</strong> of its duty flow, ' + n0(s.Qt * 1000) + '&nbsp;L/s, on average. <strong>Which way uses the least energy for each cubic metre?</strong>');
  $('gWay').innerHTML = WAYS.map(function (w, i) { var cls = guess == null ? '' : w[0] === b ? ' right' : i === guess ? ' pick' : '';
    return '<button type="button" class="yp-scen' + cls + '" data-i="' + i + '"' + (guess != null ? ' disabled' : '') + '><b>' + w[1] + '</b><span>' + w[2] + '</span></button>'; }).join('');
  if (guess == null) { T('tReveal', ''); return; }
  var g = WAYS[guess][0], out = [];
  out.push('<p class="yp-score"><b>' + (g === b ? 'Right.' : 'Not on this main.') + '</b> At 60&nbsp;%: throttling ' + n2(s.throttle.kwh) + ', the drive ' + n2(s.drive.kwh) + ', on/off ' + n2(s.onoff.kwh) + '&nbsp;kWh/m&sup3;.</p>');
  if (b === 'drive') out.push('<p>The drive wins because ' + pct(1 - (P.h_res - P.h_sump) / V.strategies(P, 1).drive.H) + ' of this main&rsquo;s head at duty is friction, and friction falls with the square of the flow. At 60&nbsp;% the main asks for only ' + n1(s.drive.H) + '&nbsp;m, so the pump can slow to ' + pct(s.drive.r) + ' speed and still run near its best efficiency (' + pct(s.drive.eta) + '). Throttling does the opposite: the pump climbs to ' + n1(s.throttle.H) + '&nbsp;m and the valve burns ' + n1(s.throttle.burnt) + '&nbsp;m of it.</p>');
  else if (b === 'onoff') out.push('<p>On/off wins because most of this main&rsquo;s head is static lift, and lift has to be paid at any flow. Slowing the pump saves little head, while it pushes the pump away from its best efficiency (' + pct(s.drive.eta) + ' at 60&nbsp;%) and adds the drive&rsquo;s own losses. Running at duty for ' + pct(0.6) + ' of the time keeps every cubic metre at the best-efficiency price.</p>');
  else out.push('<p>Throttling rarely wins; here the drive and on/off both lose more than the valve does, which only happens when the pump curve is very flat.</p>');
  out.push('<p><button type="button" class="yp-btn ghost" id="bAgainG">Guess again</button></p>');
  T('tReveal', out.join(''));
  $('bAgainG').onclick = function () { guess = null; drawGuess(); };
}
function drawChart() {
  var F = [], thr = [], drv = [], onf = [];
  for (var f = 30; f <= 100; f += 1) { var s = V.strategies(P, f / 100); F.push(f); thr.push(s.throttle.kwh); drv.push(s.drive.kwh); onf.push(s.onoff.kwh); }
  var ymax = Math.max.apply(null, thr.concat(drv, onf)), ymin = Math.min.apply(null, thr.concat(drv, onf));
  var y1 = Math.ceil(ymax * 1.08 * 20) / 20, y0 = Math.max(0, Math.floor(ymin * 0.85 * 20) / 20);
  var c = chart($('cV'), { x0: 30, x1: 100, y0: y0, y1: y1, xlab: 'Flow, % of duty', ylab: 'kWh per m³', series: [{ x: F, y: onf, cls: 'yc-onf' }, { x: F, y: thr, cls: 'yc-thr' }, { x: F, y: drv, cls: 'yc-drv' }] });
  var x = c.X(frac * 100), s0 = V.strategies(P, frac);
  $('cV').insertAdjacentHTML('beforeend', '<line class="yc-now" x1="' + x.toFixed(1) + '" x2="' + x.toFixed(1) + '" y1="' + c.Y(y1).toFixed(1) + '" y2="' + c.Y(y0).toFixed(1) + '"/>' +
    [['throttle', 'var(--fire)'], ['drive', 'var(--water)'], ['onoff', 'var(--text-tertiary)']].map(function (k) { return '<circle cx="' + x.toFixed(1) + '" cy="' + c.Y(s0[k[0]].kwh).toFixed(1) + '" r="5" fill="var(--sheet)" stroke="' + k[1] + '" stroke-width="2.5"/>'; }).join(''));
  legend($('lV'), [['lg-thr', 'throttle'], ['lg-drv', 'variable speed'], ['lg-onf', 'on/off with storage']]);
}
function texts() {
  var s = V.strategies(P, frac), b = best(s), vol = s.Qt * 3600 * E.hours;
  $('vFrac').innerHTML = n0(frac * 100) + '&nbsp;%, ' + n0(s.Qt * 1000) + '&nbsp;L/s';
  $('rV').innerHTML = [['Speed', n0(100 * s.drive.r), '%'], ['Shaft', n0(s.drive.rpm), 'rpm'], ['Pump eff.', n0(100 * s.drive.eta), '%'], ['Throttle', n2(s.throttle.kwh), 'kWh/m³'], ['Drive', n2(s.drive.kwh), 'kWh/m³'], ['On/off', n2(s.onoff.kwh), 'kWh/m³']]
    .map(function (r) { return '<div><span>' + r[0] + '</span><b>' + r[1] + '<small>' + r[2] + '</small></b></div>'; }).join('');
  var cross = null; for (var f = 99; f >= 30; f--) { var q = V.strategies(P, f / 100); if ((q.drive.kwh < q.onoff.kwh) !== (s.drive.kwh < s.onoff.kwh) && f / 100 < frac) { cross = f; break; } }
  T('tV', 'At ' + pct(frac) + ' of duty the drive runs the pump at ' + pct(s.drive.r) + ' speed, ' + n0(s.drive.rpm) + '&nbsp;rpm, against ' + n1(s.drive.H) + '&nbsp;m, while a throttled pump would make ' + n1(s.throttle.H) + '&nbsp;m and burn ' + n1(s.throttle.burnt) + '&nbsp;m in the valve. ' +
    'At this flow the cheapest is <strong>' + { throttle: 'throttling', drive: 'the variable-speed drive', onoff: 'on/off running' }[b] + '</strong>. ' +
    'Below ' + pct(s.r_min) + ' speed the pump cannot lift the static ' + n1(P.h_res - P.h_sump) + '&nbsp;m at all, which is why the drive curve flattens and then turns up at low flow: the pump spends its head on lift while its efficiency falls away.');
  var e = { throttle: s.throttle.kwh * vol, drive: s.drive.kwh * vol, onoff: s.onoff.kwh * vol }, kw = P.q_duty * P.h_duty * 9.80665 * 998.2 / (P.eta * 0.95) / 1000;
  var cap = E.drv * kw, sav = (e.throttle - e.drive) * E.tariff, sav2 = (e.onoff - e.drive) * E.tariff;
  T('tMoney', 'Over ' + n0(E.hours) + ' hours at ' + pct(frac) + ' the main delivers ' + n1(vol / 1e6) + '&nbsp;million m&sup3;. Against throttling, the drive saves ' + n0((e.throttle - e.drive) / 1000) + '&nbsp;MWh, ' + usd(Math.max(0, sav)) + ' a year' +
    (sav > 0 ? ', and a drive for a ' + n0(kw) + '&nbsp;kW motor at USD&nbsp;' + n0(E.drv) + '/kW, ' + usd(cap) + ', pays for itself in <strong>' + n1(cap / sav) + ' years</strong>' : '') + '. ' +
    (sav2 > 0 ? 'Against on/off it saves ' + usd(sav2) + ' a year, so it pays in ' + n1(cap / sav2) + ' years even where storage would allow switching.' : 'Against on/off it saves nothing here: with storage, switching is the cheaper way to run this main at this flow, and the drive earns its place only by what storage costs.'));
  T('tV2', '<caption>A year at ' + n0(frac * 100) + '&nbsp;% flow</caption><thead><tr><th>Way</th><th class="num">kWh/m&sup3;</th><th class="num">MWh a year</th><th class="num">USD a year</th></tr></thead><tbody>' +
    WAYS.map(function (w) { return '<tr' + (w[0] === b ? ' class="best"' : '') + '><td>' + w[1] + '</td><td class="num">' + n2(s[w[0]].kwh) + '</td><td class="num">' + n0(e[w[0]] / 1000) + '</td><td class="num">' + n0(e[w[0]] * E.tariff) + '</td></tr>'; }).join('') + '</tbody>');
  T('tTip', '<span class="lbl">In practice</span>Many stations combine the last two: one pump on a drive trims the flow, the others run fixed at duty and switch in and out. Then each pump spends most of its life near its best efficiency, and the drive covers the gaps between whole pumps.');
}
function readE() { var f = function (id, d) { var v = parseFloat(String($(id).value).replace(/,/g, '')); return isFinite(v) && v > 0 ? v : d; }; E = { tariff: f('eTar', 0.08), hours: Math.min(8760, f('eHrs', 8000)), drv: f('eDrv', 150) }; }
function sheet() {
  var m = main, today = new Date().toISOString().slice(0, 10), rows = [100, 80, 60, 40].map(function (f) { var s = V.strategies(P, f / 100); return '<tr><th>' + f + ' % (' + n0(s.Qt * 1000) + ' L/s)</th><td>throttle ' + n2(s.throttle.kwh) + ', drive ' + n2(s.drive.kwh) + ' at ' + n0(100 * s.drive.r) + ' % speed, on/off ' + n2(s.onoff.kwh) + ' kWh/m³</td></tr>'; }).join('');
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Part-flow energy</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Pump and main</h3><table><tr><th>Duty</th><td>' + n0(m.q) + ' L/s at ' + n1(m.hd) + ' m, ' + n0(m.eff) + ' %</td></tr><tr><th>Main</th><td>DN' + n0(m.dn) + ' ' + matProse(m) + ', ' + km(P.L) + ' km, static ' + n1(P.h_res - P.h_sump) + ' m</td></tr></table>' +
    '<h3>Energy per m³</h3><table>' + rows + '</table><div class="sh-chart">' + $('cV').outerHTML.replace('id="cV"', '') + '</div>' +
    '<p class="sh-note">Affinity-law screening with a parabolic pump curve; check against the pump supplier&rsquo;s curves at reduced speed. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  YP.printSheet();
}
function refresh() { P = toP(main); YP.cardSummary(); lead(); drawGuess(); drawChart(); readE(); texts(); }
function init() {
  YP.onChange(function (m) { main = m; guess = null; refresh(); });
  YP.bindEditor();
  $('gWay').onclick = function (e) { var b = e.target.closest('[data-i]'); if (!b || guess != null) return; guess = +b.getAttribute('data-i'); drawGuess(); };
  $('sFrac').addEventListener('input', function () { frac = +this.value / 100; drawChart(); texts(); });
  ['eTar', 'eHrs', 'eDrv'].forEach(function (id) { $(id).addEventListener('input', function () { readE(); texts(); }); });
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { YP.profSketch($('ypCardSketch'), main); drawChart(); }, 150); });
  refresh();
  window.__ypv = { P: function () { return P; } };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
