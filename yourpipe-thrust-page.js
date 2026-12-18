/* yourpipe-thrust-page.js: the thrust article about the reader's own pipeline. Numbers from yourpipe-thrust.js (checked against specs/yourpipe/thrust_ref.py). */
(function () {
'use strict';
var YP = window.YP, TH = window.YPThrust, $ = YP.$;
var n0 = YP.n0, n1 = YP.n1, n2 = YP.n2, km = YP.km, sta = YP.sta, matProse = YP.matProse, isDefault = YP.isDefault, toP = YP.toP, chart = YP.chart, legend = YP.legend, T = YP.T, esc = YP.esc;
var main = YP.main(), P, R, opt = { surge: 20, sigma: 150, wet: false }, guess = null, BKEY = 'yp-thrust-v1';
var SOIL = { 75: 'soft clay', 150: 'firm ground', 300: 'dense sand', 600: 'rock' };
function key() { return JSON.stringify([main.prof, main.dn, main.sump, main.res, main.q, main.hd]); }
function loadBends() { try { var b = JSON.parse(localStorage.getItem(BKEY)); return b && b.k === key() ? b.list : []; } catch (e) { return []; } }
function saveBends(list) { try { localStorage.setItem(BKEY, JSON.stringify({ k: key(), list: list })); } catch (e) {} }
var extra = [];
function name(r) { return r.kind === 'end' ? 'End valve, closed, ' + sta(r.s) : r.kind === 'horizontal' ? String(r.deg) + '&deg; horizontal bend, ' + sta(r.s) : (r.kind === 'crest' ? 'Crest' : 'Sag') + ' bend, ' + n2(r.deg) + '&deg;, ' + sta(r.s); }
function block(r) { return r.vol != null ? n1(r.vol) + '&nbsp;m&sup3; gravity block' : n2(r.area) + '&nbsp;m&sup2; bearing face'; }
function kN(v) { return v >= 1000 ? n2(v / 1000) + '&nbsp;MN' : n0(v) + '&nbsp;kN'; }
function tonnes(v) { return n0(v / 9.80665) + '&nbsp;tonnes'; }

function compute() { P = toP(main); R = TH.thrust(P, main.dn, { surge: opt.surge, sigma: opt.sigma, wet: opt.wet, extra: extra }); }
function lead() {
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (main.name ? esc(main.name) : 'your pipeline')) + '</strong>: ' +
    km(P.L) + '&nbsp;km of DN' + n0(main.dn) + ' ' + matProse(main) + ', outside diameter about ' + n0(R.od * 1000) + '&nbsp;mm. It finds the force at every bend and at the closed end valve, at the pressure each one will meet, and the thrust block that holds it. Change the pipeline below, or add the bends from your drawings, and all of it is worked out again.');
}
/* guess: vertical bends and the end valve only, fixed before the reader adds bends */
function guessRows() { return R.rows.filter(function (r) { return r.kind !== 'horizontal'; }); }
function drawGuess() {
  var rows = guessRows(), best = rows.reduce(function (a, b) { return b.T > a.T ? b : a; });
  T('tGuessQ', 'Your main has ' + (rows.length - 1) + (rows.length === 2 ? ' vertical bend' : ' vertical bends') + ' and a valve at the reservoir end. On the day of the pressure test, with that valve shut, <strong>which of them pushes hardest on the ground?</strong> Pick one.');
  $('gFit').innerHTML = rows.map(function (r, i) { var cls = guess == null ? '' : (r === best ? ' right' : (i === guess ? ' pick' : ''));
    return '<button type="button" class="yp-scen' + cls + '" data-i="' + i + '"' + (guess != null ? ' disabled' : '') + '><b>' + name(r) + '</b><span>' + (r.kind === 'end' ? 'the line ends here' : r.kind === 'crest' ? 'the line goes over a summit' : 'the line dips through a low point') + '</span></button>'; }).join('');
  if (guess == null) { T('tReveal', ''); return; }
  var g = rows[guess], ratio = best.T / Math.max(1e-9, rows.filter(function (r) { return r.kind !== 'end'; }).reduce(function (a, b) { return Math.max(a, b.T); }, 0));
  var out = ['<p class="yp-score"><b>' + (g === best ? 'Right.' : 'Not this time.') + '</b> The ' + (best.kind === 'end' ? 'closed end valve' : 'bend at ' + sta(best.s)) + ' pushes with <strong>' + kN(best.T) + '</strong>, the weight of ' + tonnes(best.T) + '.</p>'];
  if (best.kind === 'end' && rows.length > 1) out.push('<p>Most people pick the sharpest bend. But vertical bends on a long section turn the line by a degree or two, and sin(&theta;/2) keeps their force small: the largest of them here is ' + kN(best.T / ratio) + '. A closed valve has no angle to reduce it: it carries the full p&nbsp;&times;&nbsp;A, ' + n0(ratio) + ' times as much. The same is true of a blank flange at a test end, a reducer on a large main and a tee whose branch is shut.</p>');
  else if (best.kind !== 'end') out.push('<p>Here a bend beats the end valve because it turns the line sharply enough: at ' + n1(best.deg) + '&deg; sin(&theta;/2) is ' + n2(Math.sin(best.deg * Math.PI / 360)) + ', so twice that already takes ' + n0(200 * Math.sin(best.deg * Math.PI / 360)) + '&nbsp;% of the dead-end force.</p>');
  out.push('<p><button type="button" class="yp-btn ghost" id="bAgainG">Guess again</button></p>');
  T('tReveal', out.join(''));
  $('bAgainG').onclick = function () { guess = null; drawGuess(); };
}
function drawChart() {
  var prof = main.prof, xs = prof.map(function (p) { return p[0]; }), zs = prof.map(function (p) { return p[1]; });
  var z0 = Math.min.apply(null, zs.concat([main.sump])), z1 = Math.max.apply(null, zs.concat([main.res])), pad = Math.max(15, (z1 - z0) * 0.6);
  var c = chart($('cTh'), { x0: 0, x1: P.L * 1.1, y0: Math.floor((z0 - pad) / 10) * 10, y1: Math.ceil((z1 + pad) / 10) * 10, xlab: 'Station, km', ylab: 'Level, m', xfmt: function (v) { return Math.round(v / 100) / 10; },
    series: [{ x: xs, y: zs, cls: 'yc-pipe' }] });
  var Tmax = Math.max.apply(null, R.rows.map(function (r) { return r.T; })), Lmax = Math.min(90, c.H * 0.28), svg = '';
  R.rows.forEach(function (r) {
    var zb = r.kind === 'end' ? zs[zs.length - 1] : r.kind === 'horizontal' ? interp(r.s) : r.z, x = c.X(r.s), y = c.Y(zb), len = 14 + Lmax * Math.sqrt(r.T / Tmax);
    var dx = r.kind === 'end' ? 1 : 0, dy = r.kind === 'crest' ? -1 : r.kind === 'sag' ? 1 : r.kind === 'horizontal' ? -1 : 0;
    if (r.kind === 'end') x -= 4;
    var x2 = x + dx * len, y2 = y + dy * len, ax = dx ? x2 : x2, ay = y2;
    var head = dx ? (ax + 8) + ',' + ay + ' ' + ax + ',' + (ay - 5) + ' ' + ax + ',' + (ay + 5) : ax + ',' + (ay + dy * 8) + ' ' + (ax - 5) + ',' + ay + ' ' + (ax + 5) + ',' + ay;
    svg += '<line class="yc-arr ' + r.kind + '" x1="' + x.toFixed(1) + '" y1="' + y.toFixed(1) + '" x2="' + x2.toFixed(1) + '" y2="' + y2.toFixed(1) + '"' + (r.kind === 'horizontal' ? ' stroke-dasharray="4 3"' : '') + '/><polygon class="yc-ah ' + r.kind + '" points="' + head + '"/>' +
      '<text class="yc-tl" x="' + (dx ? x2 - 4 : x2 + 7).toFixed(1) + '" y="' + (dx ? y2 - 10 : y2 + (dy > 0 ? 14 : -4)).toFixed(1) + '" text-anchor="' + (dx ? 'end' : 'start') + '">' + kN(r.T).replace('&nbsp;', ' ') + '</text>';
  });
  $('cTh').insertAdjacentHTML('beforeend', svg);
  legend($('lTh'), [['lg-crest', 'crest: thrust up'], ['lg-sag', 'sag: thrust down'], ['lg-endv', 'end valve and horizontal bends']]);
}
function interp(s) { var p = main.prof; for (var i = 0; i < p.length - 1; i++) if (s <= p[i + 1][0]) return p[i][1] + (p[i + 1][1] - p[i][1]) * (s - p[i][0]) / (p[i + 1][0] - p[i][0]); return p[p.length - 1][1]; }
function texts() {
  var rows = R.rows, end = rows[rows.length - 1], tot = rows.reduce(function (a, r) { return a + r.T; }, 0), maxStp = Math.max.apply(null, rows.map(function (r) { return r.stp; }));
  $('vSurge').innerHTML = n0(opt.surge) + '&nbsp;m';
  $('rTh').innerHTML = [['Outside dia.', n0(R.od * 1000), 'mm'], ['Area', n2(R.A), 'm²'], ['Test pressure', n0(maxStp), 'm'], ['End valve', n0(end.T), 'kN'], ['Fittings', rows.length, '']]
    .map(function (r) { return '<div><span>' + r[0] + '</span><b>' + r[1] + '<small>' + r[2] + '</small></b></div>'; }).join('');
  T('tTh', 'With a surge allowance of ' + n0(opt.surge) + '&nbsp;m, the test pressure reaches ' + n0(maxStp) + '&nbsp;m (' + n1(maxStp / 10.2) + '&nbsp;bar). Against ' + SOIL[opt.sigma] + ' at ' + opt.sigma + '&nbsp;kPa, the closed end valve needs a bearing face of <strong>' + n1(end.area) + '&nbsp;m&sup2;</strong>, about ' + n1(Math.sqrt(end.area)) + '&nbsp;m square, behind the valve and its dismantling joint. ' +
    (rows.some(function (r) { return r.kind === 'crest'; }) ? 'At the crests the thrust lifts the pipe, so soil bearing does not help: the block has to be heavy enough to hold it down' + (opt.wet ? ', and below the water table concrete loses 10&nbsp;kN of every 24 to buoyancy.' : '.') : ''));
  T('tFit', '<caption>Thrust schedule</caption><thead><tr><th>Fitting</th><th class="num">MDP (m)</th><th class="num">Test (m)</th><th class="num">Thrust at design (kN)</th><th class="num">Thrust at test (kN)</th><th>Block</th></tr></thead><tbody>' +
    rows.map(function (r, i) { return '<tr><td>' + name(r) + (r.kind === 'horizontal' ? '<button type="button" class="yp-x" data-del="' + extra.indexOf(r._e) + '" aria-label="Remove this bend">&times;</button>' : '') + '</td><td class="num">' + n0(r.mdp) + '</td><td class="num">' + n0(r.stp) + '</td><td class="num">' + (r.T_run == null ? '&ndash;' : n1(r.T_run)) + '</td><td class="num"><b>' + n1(r.T) + '</b></td><td>' + block(r) + '</td></tr>'; }).join('') + '</tbody>');
  var hz = rows.filter(function (r) { return r.kind === 'horizontal'; });
  T('tBends', hz.length ? 'You have added ' + hz.length + (hz.length === 1 ? ' bend' : ' bends') + '. Together with the rest, the fittings on this main push with ' + kN(tot) + ' at test, ' + tonnes(tot) + '. The largest horizontal bend, ' + name(hz.reduce(function (a, b) { return b.T > a.T ? b : a; })) + ', needs ' + block(hz.reduce(function (a, b) { return b.T > a.T ? b : a; })) + '.' :
    'No horizontal bends yet. A 45&deg; bend on this main would push with about ' + kN(2 * end.T * Math.sin(Math.PI / 8)) + ' at the end-valve pressure, and a 90&deg; bend with ' + kN(2 * end.T * Math.sin(Math.PI / 4)) + ', more than the closed valve itself.');
  var run = rows.filter(function (r) { return r.T_run != null; }), ratio = run.reduce(function (a, r) { return Math.max(a, r.T / r.T_run); }, 0);
  T('tTest', 'In service, the highest pressure a fitting meets is its steady design pressure, with surge on top for a few seconds. On test day the line is pumped up to the test pressure with the end closed and held there for hours, and every fitting carries up to <strong>' + n1(ratio) + ' times</strong> its thrust at the steady design pressure. Blocks are therefore sized for the test, and they must have cured before it: concrete reaches its strength in about 7 days with rapid-hardening cement, 28 with ordinary cement. The test end itself, a blank flange or a closed valve, carries the full p&nbsp;&times;&nbsp;A, and a temporary test block there is sized exactly like the end-valve block above.');
  T('tTip', '<span class="lbl">On site</span>Pour every block against undisturbed ground, never against backfill: loose fill compresses before it carries load, and the joint moves first. Keep the concrete clear of the joints and bolts so they can be reached, and wrap the pipe in plastic sheet where it passes through the block.');
}
function sheet() {
  var m = main, today = new Date().toISOString().slice(0, 10);
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Thrust schedule</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Basis</h3><table><tr><th>Pipe</th><td>DN' + n0(m.dn) + ' ' + matProse(m) + ', OD ' + n0(R.od * 1000) + ' mm, area ' + n2(R.A) + ' m²</td></tr><tr><th>Pressures</th><td>steady design + ' + n0(opt.surge) + ' m surge; test = min(1.5 MDP, MDP + 5 bar)</td></tr><tr><th>Ground</th><td>' + SOIL[opt.sigma] + ', ' + opt.sigma + ' kPa' + (opt.wet ? ', below the water table' : '') + '; factor of safety 1.5</td></tr></table>' +
    '<h3>Fittings</h3><table>' + R.rows.map(function (r) { return '<tr><th>' + name(r).replace(/&deg;/g, '°') + '</th><td>test ' + n0(r.stp) + ' m, thrust ' + n1(r.T) + ' kN, ' + block(r).replace(/&nbsp;/g, ' ').replace('&sup3;', '³').replace('&sup2;', '²') + '</td></tr>'; }).join('') + '</table>' +
    '<div class="sh-chart">' + $('cTh').outerHTML.replace('id="cTh"', '') + '</div>' +
    '<p class="sh-note">A screening of thrust and block size from steady pressures, a surge allowance and the EN 805 test pressure; the bearing value and the block design are for the engineer of record. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  YP.printSheet();
}
function refresh() {
  extra = loadBends();
  compute();
  var ei = 0; R.rows.forEach(function (r) { if (r.kind === 'horizontal') r._e = extra[ei++]; });
  YP.cardSummary(); lead(); drawGuess(); drawChart(); texts();
}
function redraw() { compute(); var ei = 0; R.rows.forEach(function (r) { if (r.kind === 'horizontal') r._e = extra[ei++]; }); drawChart(); texts(); }
function init() {
  YP.onChange(function (m) { main = m; guess = null; refresh(); });
  YP.bindEditor();
  $('gFit').onclick = function (e) { var b = e.target.closest('[data-i]'); if (!b || guess != null) return; guess = +b.getAttribute('data-i'); drawGuess(); };
  $('sSurge').addEventListener('input', function () { opt.surge = +this.value; redraw(); });
  $('sSoil').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; opt.sigma = +b.getAttribute('data-v'); [].forEach.call(this.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b); }); redraw(); };
  $('sWet').onchange = function () { opt.wet = this.checked; redraw(); };
  $('bAdd').onclick = function () {
    var s = YP.parseSta($('bSta').value), d = +$('bDeg').value;
    if (!isFinite(s) || s < 0 || s > P.L) { $('bMsg').textContent = 'Give a station between 0+000 and ' + sta(P.L) + ', for example 1+500.'; return; }
    extra.push([s, d]); saveBends(extra); $('bSta').value = ''; $('bMsg').textContent = 'Added a ' + d + '° bend at ' + sta(s) + '.'; redraw();
  };
  $('tFit').onclick = function (e) { var d = e.target.getAttribute('data-del'); if (d == null) return; extra.splice(+d, 1); saveBends(extra); redraw(); };
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { YP.profSketch($('ypCardSketch'), main); drawChart(); }, 150); });
  refresh();
  window.__ypt = { R: function () { return R; }, opt: opt };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
