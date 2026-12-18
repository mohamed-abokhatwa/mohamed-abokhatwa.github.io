/* yourpipe-steady-page.js: the steady-state article about the reader's own pipeline.
   Every number comes from yourpipe-steady.js (checked against specs/yourpipe/steady_ref.py). */
(function () {
'use strict';
var YP = window.YP, SS = window.YPSteady, $ = YP.$, G = YP.G;
var n0 = YP.n0, n1 = YP.n1, n2 = YP.n2, km = YP.km, sta = YP.sta, matProse = YP.matProse, isDefault = YP.isDefault,
  toP = YP.toP, summits = YP.summits, chart = YP.chart, legend = YP.legend, T = YP.T, esc = YP.esc;
var main = YP.main(), P, C1, CS, PR, ECO, E = Object.assign({}, SS.ECON);
var ctl = { n: 1, dz: 0, age: 0 };
var GKEY = 'yp-steady-guess-v1';
function pct(v) { return n0(100 * v) + '&nbsp;%'; }
function usd(v) { return v >= 1e6 ? 'USD&nbsp;' + n1(v / 1e6) + '&nbsp;million' : 'USD&nbsp;' + n0(v / 1000) + ',000'; }
function kmx(v) { return Math.round(v / 100) / 10; }
function pnName(c) { return c == null ? 'above PN40' : 'PN' + c; }
function CASES() {
  return [
    { k: 'Duty', why: 'one pump, as entered', c: SS.oneCase(P, 1) },
    { k: 'Low sump', why: 'sump 3 m lower', c: SS.oneCase(P, 1, null, P.h_sump - 3) },
    { k: 'Pipe in service', why: 'roughness +1 mm', c: SS.oneCase(P, 1, P.eps + 1e-3) },
    { k: 'Two pumps', why: 'in parallel', c: SS.oneCase(P, 2) },
    { k: 'Three pumps', why: 'in parallel', c: SS.oneCase(P, 3) }
  ];
}

/* ---------------- where the head goes ---------------- */
function textSplit() {
  var c = C1, st = P.h_res - P.h_sump, hv = 2 * P.k_valve * c.v * c.v / (2 * G), H = c.Hp, fr = c.hf / H;
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (main.name ? esc(main.name) : 'your pipeline')) + '</strong>: ' +
    km(P.L) + '&nbsp;km of DN' + n0(main.dn) + ' ' + matProse(main) + ' from a sump at ' + n1(P.h_sump) + '&nbsp;m to a reservoir at ' + n1(P.h_res) + '&nbsp;m. ' +
    'It finds where the pump runs, how that moves when the levels, the pipe and the number of pumps change, what pressure class each length of pipe needs, what the main costs to run, and which bore would have been cheapest over its life. Change the pipeline below and all of it is worked out again.');
  T('tSplit', 'Against this main one pump settles at <strong>' + n0(c.Q * 1000) + '&nbsp;L/s</strong>, ' + n2(c.v) + '&nbsp;m/s, and delivers <strong>' + n1(H) + '&nbsp;m</strong> of head. That head goes three ways:');
  var parts = [['s-static', 'static lift', st], ['s-fric', 'friction', c.hf], ['s-valve', 'valves', hv]];
  $('ypSplit').innerHTML = '<div class="bar">' + parts.map(function (p) { var w = Math.max(0, p[2]) / H * 100; return '<div class="' + p[0] + '" style="width:' + w.toFixed(2) + '%">' + (w > 9 ? n0(w) + '&nbsp;%' : '') + '</div>'; }).join('') + '</div>' +
    '<div class="keys">' + parts.map(function (p) { return '<span><i class="' + p[0] + '"></i>' + p[1] + ', ' + n1(p[2]) + '&nbsp;m</span>'; }).join('') + '</div>';
  T('tSplit2', fr > 0.5 ? 'Friction takes ' + pct(fr) + ' of the head, so this is a <strong>friction-dominated main</strong>. Its system curve rises steeply with flow: more pumps add pressure far more than they add water, and the bore, not the pumps, decides the capacity.'
    : fr > 0.25 ? 'Friction takes ' + pct(fr) + ' of the head and the static lift ' + pct(st / H) + '. The system curve rises moderately, so a second pump adds a useful but limited amount of flow.'
    : 'The static lift takes ' + pct(st / H) + ' of the head, so this is a <strong>static-dominated main</strong>. Its system curve is flat: extra pumps add a lot of flow, and speed control saves little energy because most of the head is lift that has to be paid at any flow.');
}

/* ---------------- guess the second pump ---------------- */
function guessKey() { return JSON.stringify(P); }
var revealed = false;
function drawGauge() {
  var g = +$('gPump').value, two = CS[3].c.Q / C1.Q * 100, X = function (v) { return ((v - 100) / 100 * 100).toFixed(2) + '%'; };
  $('vGuess').innerHTML = g + '&nbsp;% of one pump';
  $('gGauge').innerHTML = '<div class="track"></div><div class="mk g" style="left:' + X(g) + '"></div><div class="lb g" style="left:' + X(g) + '">your guess</div>' +
    (revealed ? '<div class="mk t" style="left:' + X(Math.min(200, two)) + '"></div><div class="lb t" style="left:' + X(Math.min(200, two)) + '">' + n0(two) + '&nbsp;%</div>' : '');
}
function textReveal() {
  if (!revealed) { T('tReveal', ''); return; }
  var g = +$('gPump').value, c2 = CS[3].c, two = c2.Q / C1.Q * 100, d = g - two, out = [];
  out.push('<p class="yp-score"><b>' + (Math.abs(d) < 5 ? 'Close.' : Math.abs(d) < 20 ? 'Not far.' : 'Off by a long way.') + '</b> Two pumps give <strong>' + n0(c2.Q * 1000) + '&nbsp;L/s</strong>, ' + n0(two) + '&nbsp;% of one pump; you said ' + g + '&nbsp;%.</p>');
  if (d > 10) out.push('<p>Most people expect close to double, because two pumps can each deliver the duty flow. They could, if the main asked for the same head at twice the flow. It asks for much more: friction grows with the square of the velocity, so the system curve climbs, the two pumps meet it high up their curves, and each one throttles back to ' + n0(c2.Q / 2 * 1000) + '&nbsp;L/s, ' + pct(c2.r) + ' of its best-efficiency flow. The extra pump buys ' + n0((c2.Q - C1.Q) * 1000) + '&nbsp;L/s for ' + n0((c2.p_el - C1.p_el) / 1000) + '&nbsp;kW more.</p>');
  else if (d < -10) out.push('<p>You expected less than this main gives. Its system curve is fairly flat because much of the head is static lift, so the second pump meets it lower down and the flow rises a good deal.</p>');
  else out.push('<p>You read this main well: the steeper the system curve, the less a parallel pump adds, and you judged the slope of this one.</p>');
  if (c2.r < 0.7) out.push('<p>Each pump now runs at ' + pct(c2.r) + ' of its best-efficiency flow, below the usual 70&nbsp;% limit of the preferred operating region, where recirculation, vibration and seal wear start. If two pumps must run together on this main, choose pumps for that duty, or add speed control.</p>');
  T('tReveal', out.join(''));
}

/* ---------------- operating point ---------------- */
function drawOp() {
  var eps = P.eps + ctl.age / 1000, sump = P.h_sump + ctl.dz, c = SS.oneCase(P, ctl.n, eps, sump);
  var qmax = Math.max(SS.opPoint(P, 3, null, P.h_sump + 5), P.q_duty) * 1.25, N = 60, xs = [];
  for (var i = 0; i <= N; i++) xs.push(qmax * i / N);
  var sys = xs.map(function (q) { return SS.systemHead(P, q, null, null, sump); }), sysA = xs.map(function (q) { return SS.systemHead(P, q, null, eps, sump); });
  var series = [];
  [1, 2, 3].forEach(function (n) { var x = [], y = []; xs.forEach(function (q) { var h = SS.pumpHead(P, q, n); if (h >= 0) { x.push(q * 1000); y.push(h); } }); series.push({ x: x, y: y, cls: n === ctl.n ? 'yc-pc1' : 'yc-pc2' }); });
  var y1 = Math.ceil(P.h_shut * 1.1 / 10) * 10, y0 = Math.min(0, Math.floor((P.h_res - P.h_sump - 5) / 10) * 10);
  var cut = function (ys) { var x = [], y = []; for (var k = 0; k < xs.length; k++) { x.push(xs[k] * 1000); y.push(ys[k]); if (ys[k] > y1) break; } return { x: x, y: y }; };
  var s1 = cut(sys); series.push({ x: s1.x, y: s1.y, cls: ctl.age > 0 ? 'yc-sys2' : 'yc-sys' });
  if (ctl.age > 0) { var s2 = cut(sysA); series.push({ x: s2.x, y: s2.y, cls: 'yc-sys' }); }
  var cc = chart($('cOp'), { x0: 0, x1: qmax * 1000, y0: y0, y1: y1, xlab: 'Flow, L/s', ylab: 'Head, m', series: series,
    marks: c.Q > 0 ? [{ x: c.Q * 1000, y: c.Hp, cls: 'yc-op', r: 6 }] : [] });
  /* preferred operating region on the selected pump curve */
  var a = 0.7 * P.q_duty * ctl.n, b = Math.min(qmax, 1.2 * P.q_duty * ctl.n), pts = [];
  for (var j = 0; j <= 20; j++) { var q = a + (b - a) * j / 20; pts.push(cc.X(q * 1000).toFixed(1) + ',' + cc.Y(Math.max(y0, Math.min(y1, SS.pumpHead(P, q, ctl.n)))).toFixed(1)); }
  $('cOp').insertAdjacentHTML('afterbegin', '<polyline points="' + pts.join(' ') + '" fill="none" stroke="var(--success)" stroke-width="12" stroke-linecap="round" opacity=".18"/>');
  legend($('lOp'), [['lg-pc', 'pump curves, 1, 2 and 3 in parallel'], ['lg-sys', 'system curve' + (ctl.age > 0 ? ', in service' : '')]].concat(ctl.age > 0 ? [['lg-sys2', 'system curve, as entered']] : []));
  var por = c.r >= 0.7 && c.r <= 1.2;
  $('rOp').innerHTML = [['Flow', n0(c.Q * 1000), 'L/s'], ['Velocity', n2(c.v), 'm/s'], ['Head', n1(c.Hp), 'm'], ['Each pump', n0(100 * c.r), '% BEP', por ? '' : 'warn'],
    ['Efficiency', n0(100 * c.eta), '%'], ['Power', n0(c.p_el / 1000), 'kW'], ['Energy', n2(c.kwh_m3), 'kWh/m³']]
    .map(function (r) { return '<div><span>' + r[0] + '</span><b class="' + (r[3] || '') + '">' + r[1] + '<small>' + r[2] + '</small></b></div>'; }).join('');
  $('vSump').innerHTML = (ctl.dz > 0 ? '+' : '') + n1(ctl.dz) + '&nbsp;m'; $('vAge').innerHTML = '+' + n1(ctl.age) + '&nbsp;mm';
  T('tOp', c.Q <= 0 ? 'At this sump level the pumps cannot lift water to the reservoir at all: the static lift is above the shut-off head.' :
    (ctl.n === 1 && ctl.dz === 0 && ctl.age === 0 ? 'One pump runs at ' + n0(c.Q * 1000) + '&nbsp;L/s and ' + n1(c.Hp) + '&nbsp;m, at ' + pct(c.r) + ' of its best-efficiency flow. Add roughness to see the main age: the system curve steepens and the flow falls, which is why a main is checked at its in-service roughness as well as new.'
      : 'With ' + ctl.n + (ctl.n === 1 ? ' pump' : ' pumps') + ', the sump ' + (ctl.dz === 0 ? 'as entered' : n1(Math.abs(ctl.dz)) + '&nbsp;m ' + (ctl.dz > 0 ? 'higher' : 'lower')) + (ctl.age > 0 ? ' and the pipe ' + n1(ctl.age) + '&nbsp;mm rougher' : '') +
        ', the main carries ' + n0(c.Q * 1000) + '&nbsp;L/s, ' + (c.Q >= C1.Q ? '+' : '&minus;') + pct(Math.abs(c.Q / C1.Q - 1)) + ' against the duty case, and each pump runs at ' + pct(c.r) + ' of its best-efficiency flow' + (por ? ', inside its preferred region.' : ', <strong>outside</strong> its preferred region of 70 to 120&nbsp;%.')));
}
function tableCases() {
  var rows = CS.map(function (r) { var c = r.c, por = c.r >= 0.7 && c.r <= 1.2;
    return '<tr><td>' + r.k + '<small>' + r.why + '</small></td><td class="num">' + n0(c.Q * 1000) + '</td><td class="num">' + n2(c.v) + '</td><td class="num">' + n1(c.Hp) + '</td><td class="num' + (por ? '' : ' flag') + '">' + n0(100 * c.r) + '</td><td class="num">' + n0(c.p_el / 1000) + '</td><td class="num">' + n2(c.kwh_m3) + '</td></tr>'; });
  T('tCases', '<caption>Operating cases</caption><thead><tr><th>Case</th><th class="num">Flow (L/s)</th><th class="num">Velocity (m/s)</th><th class="num">Head (m)</th><th class="num">Each pump (% BEP)</th><th class="num">Power (kW)</th><th class="num">kWh/m&sup3;</th></tr></thead><tbody>' + rows.join('') + '</tbody>');
  var out = CS.filter(function (r) { return r.c.r < 0.7 || r.c.r > 1.2; }).map(function (r) { return r.k.toLowerCase(); });
  var vmax = Math.max.apply(null, CS.map(function (r) { return r.c.v; })), age = CS[2].c;
  T('tCases2', 'With the pipe 1&nbsp;mm rougher in service, one pump falls to ' + n0(age.Q * 1000) + '&nbsp;L/s, ' + pct(1 - age.Q / C1.Q) + ' below the duty flow' + (age.Q < 0.97 * P.q_duty ? ': if the duty flow is a firm requirement, the pump selection needs that margin.' : '.') + ' ' +
    (out.length ? 'Outside the preferred region of 70 to 120&nbsp;% (flagged): ' + out.join(', ') + '. ' : 'Every case keeps the pumps inside their preferred region. ') +
    'The highest velocity is ' + n2(vmax) + '&nbsp;m/s' + (vmax > 2.5 ? ', above the 2.5&nbsp;m/s that most transmission mains are kept under for wear and surge.' : vmax < 0.6 ? '; below about 0.6&nbsp;m/s sediment and air can settle in a main.' : ', inside the usual band for a transmission main.'));
}

/* ---------------- pressure and class ---------------- */
function drawPr() {
  var pr = PR, x = pr.x, ymax = Math.max.apply(null, pr.design), y1 = Math.ceil(ymax * 1.08 / 20) * 20, y0 = Math.min(-10, Math.floor(Math.min.apply(null, pr.pmin) / 10) * 10);
  var band = x.map(function (s, i) { return pr.pmax[i]; }).concat(x.slice().reverse().map(function (s, k) { return pr.pmin[x.length - 1 - k]; }));
  var c = chart($('cPr'), { x0: 0, x1: P.L, y0: y0, y1: y1, h: undefined, xlab: 'Station, km', ylab: 'Pressure head, m', xfmt: kmx,
    hlines: SS.PN.filter(function (pn) { return pn * SS.BAR_M < y1; }).map(function (pn) { return { y: pn * SS.BAR_M, cls: 'yc-zero', label: 'PN' + pn }; }),
    series: [{ x: x, y: pr.design, cls: 'yc-design' }, { x: x, y: pr.shut, cls: 'yc-shut' }, { x: x, y: pr.stand, cls: 'yc-stand' }] });
  var pts = x.map(function (s, i) { return c.X(s).toFixed(1) + ',' + c.Y(pr.pmax[i]).toFixed(1); }).concat(x.slice().reverse().map(function (s, k) { var i = x.length - 1 - k; return c.X(s).toFixed(1) + ',' + c.Y(Math.max(y0, pr.pmin[i])).toFixed(1); }));
  var zy = c.H - c.mb + 22, strip = pr.zones.map(function (z) { var xa = c.X(z[0]), xb = c.X(Math.min(P.L, z[1] + (P.L / (x.length - 1)))), w = Math.max(1, xb - xa);
    return '<rect class="yc-pn ' + (z[2] == null ? 'pnx' : 'pn' + z[2]) + '" x="' + xa.toFixed(1) + '" y="' + zy + '" width="' + w.toFixed(1) + '" height="16"/>' + (w > 46 ? '<text class="yc-pnt" x="' + (xa + w / 2).toFixed(1) + '" y="' + (zy + 12) + '" text-anchor="middle">' + pnName(z[2]) + '</text>' : ''); }).join('');
  var svg = $('cPr'); svg.insertAdjacentHTML('afterbegin', '<polygon class="yc-run-f" points="' + pts.join(' ') + '"/>');
  svg.setAttribute('viewBox', '0 0 ' + c.W + ' ' + (c.H + 30));
  /* move the axis label below the strip */
  [].forEach.call(svg.querySelectorAll('.yc-lab'), function (t) { if (!t.getAttribute('transform')) t.setAttribute('y', c.H + 26); });
  svg.insertAdjacentHTML('beforeend', strip);
  legend($('lPr'), [['lg-run', 'running, range of the five cases'], ['lg-shut', 'dead-headed'], ['lg-stand', 'standing'], ['lg-design', 'design pressure']]);
}
function textPr() {
  var pr = PR, i = 0, j = 0, k = 0;
  for (var q = 1; q < pr.x.length; q++) { if (pr.design[q] > pr.design[i]) i = q; if (pr.pmin[q] < pr.pmin[j]) j = q; }
  var gov = pr.shut[i] >= pr.pmax[i] && pr.shut[i] >= pr.stand[i] ? 'the dead-headed pumps' : pr.stand[i] >= pr.pmax[i] ? 'the standing reservoir' : 'running';
  var cls = pr.zones.map(function (z) { return z[2]; }), hi = cls.indexOf(null) >= 0 ? null : Math.max.apply(null, cls), lo = Math.min.apply(null, cls.filter(function (c) { return c != null; }));
  var lenHi = pr.zones.filter(function (z) { return z[2] === hi; }).reduce(function (a, z) { return a + z[1] - z[0]; }, 0);
  T('tPr', 'The design pressure peaks at <strong>' + n0(pr.design[i]) + '&nbsp;m</strong> (' + n1(pr.design[i] / SS.BAR_M) + '&nbsp;bar) at ' + sta(pr.x[i]) + ', set by ' + gov + '. ' +
    (pr.zones.length === 1 ? 'One class, ' + pnName(cls[0]) + ', carries the whole main.' :
      'The main needs <strong>' + pnName(hi) + '</strong> over ' + km(lenHi) + '&nbsp;km and can step down to ' + pnName(lo) + ' where the ground is higher or the grade line lower: ' + pr.zones.length + ' zones in all.') + ' ' +
    'While running, the lowest pressure is ' + n1(pr.pmin[j]) + '&nbsp;m, at ' + sta(pr.x[j]) +
    (pr.pmin[j] < 0 ? ', <strong>below atmospheric</strong>: in that case the line would draw air in through any air valve or joint there. Raise the grade line or lower the pipe.' :
      pr.pmin[j] < 5 ? ', close to atmospheric. Air valves there will be working near their closing pressure; check their minimum sealing pressure.' : '.'));
  var rows = pr.zones.map(function (z) { var mx = 0; pr.x.forEach(function (s, q) { if (s >= z[0] - 1e-6 && s <= z[1] + 1e-6) mx = Math.max(mx, pr.design[q]); });
    return '<tr><td>' + sta(z[0]) + '</td><td>' + sta(z[1]) + '</td><td class="num">' + km(z[1] - z[0]) + '</td><td class="num">' + n0(mx) + '</td><td>' + pnName(z[2]) + '</td></tr>'; });
  T('tZones', '<caption>Pressure class zones, steady</caption><thead><tr><th>From</th><th>To</th><th class="num">Length (km)</th><th class="num">Highest design pressure (m)</th><th>Class</th></tr></thead><tbody>' + rows.join('') + '</tbody>');
  var allow = main.allow, margin = allow - pr.design[i];
  T('tSurge', '<span class="lbl">Surge comes on top</span>These classes carry the steady pressure only. ' + (margin > 0 ? 'Your allowable of ' + n0(allow) + '&nbsp;m leaves ' + n0(margin) + '&nbsp;m above the steady design pressure for surge.' : 'Your allowable of ' + n0(allow) + '&nbsp;m is already exceeded by the steady design pressure.') +
    ' The <a href="your-pipeline-pump-trip.html">trip article</a> runs the power failure on this same main and shows how much of that margin the upsurge uses.');
}

/* ---------------- energy and economics ---------------- */
function textEnergy() {
  var c = C1, kwh = c.p_el / 1000 * E.hours, vol = c.Q * 3600 * E.hours, aged = CS[2].c;
  T('tEnergy', 'At the duty point the station draws <strong>' + n0(c.p_el / 1000) + '&nbsp;kW</strong> from the grid, ' + n2(c.kwh_m3) + '&nbsp;kWh for every cubic metre delivered (pump ' + n0(100 * c.eta) + '&nbsp;%, motor 95&nbsp;%). ' +
    'Over ' + n0(E.hours) + ' hours a year that is ' + n1(kwh / 1e6) + '&nbsp;GWh and ' + usd(kwh * E.tariff) + ' at ' + E.tariff + '&nbsp;USD/kWh, for ' + n1(vol / 1e6) + '&nbsp;million m&sup3;. ' +
    'Of the head, ' + pct(c.hf / c.Hp) + ' is friction: ' + usd(c.hf / c.Hp * kwh * E.tariff) + ' a year spent overcoming the pipe wall. In service, at +1&nbsp;mm roughness, each cubic metre costs ' + n1(100 * (aged.kwh_m3 / c.kwh_m3 - 1)) + '&nbsp;% more energy (' + aged.kwh_m3.toFixed(3) + ' against ' + c.kwh_m3.toFixed(3) + '&nbsp;kWh/m&sup3;).');
}
function readEco() {
  var f = function (id, d) { var v = parseFloat(String($(id).value).replace(/,/g, '')); return isFinite(v) && v > 0 ? v : d; };
  E = { tariff: f('eTar', 0.08), hours: Math.min(8760, f('eHrs', 6000)), years: f('eYrs', 30), rate: f('eRate', 6) / 100, c1000: f('eC', 1400), b: f('eB', 1.4), ckw: f('eKw', 1000) };
}
function drawEco() {
  ECO = SS.economics(P, E);
  var best = ECO.rows.filter(function (r) { return r.dn === ECO.best; })[0], rows = ECO.rows.filter(function (r) { return r.total <= 2.6 * best.total && r.v >= 0.3 && r.v <= 5; });
  if (rows.length < 3) rows = ECO.rows;
  var Dm = P.D, Qd = P.q_duty, Hm = SS.systemHead(P, Qd), pel = 998.2 * G * Qd * Hm / (P.eta * SS.ETA_M);
  var yours = { dn: main.dn, energy: pel / 1000 * E.hours * E.tariff * ECO.pvf, pipe: P.L * E.c1000 * Math.pow(Dm, E.b), pumps: E.ckw * pel / 1000 };
  yours.total = yours.energy + yours.pipe + yours.pumps;
  var x0 = rows[0].dn, x1 = rows[rows.length - 1].dn, ymax = Math.max.apply(null, rows.map(function (r) { return r.total; }).concat([yours.total])) / 1e6;
  var xs = rows.map(function (r) { return r.dn; }), M = function (k) { return rows.map(function (r) { return r[k] / 1e6; }); };
  chart($('cEco'), { x0: Math.min(x0, main.dn), x1: Math.max(x1, main.dn), y0: 0, y1: Math.ceil(ymax * 1.1), xlab: 'Internal diameter, mm', ylab: 'Present value, USD million',
    series: [{ x: xs, y: M('pipe'), cls: 'yc-cap' }, { x: xs, y: M('pumps'), cls: 'yc-pst' }, { x: xs, y: M('energy'), cls: 'yc-en' }, { x: xs, y: M('total'), cls: 'yc-tot' }],
    marks: [{ x: best.dn, y: best.total / 1e6, cls: 'yc-best', r: 6, label: 'DN' + best.dn }, { x: main.dn, y: yours.total / 1e6, cls: 'yc-yours', r: 6 }] });
  legend($('lEco'), [['lg-tot', 'total'], ['lg-cap', 'pipe, installed'], ['lg-en', 'energy, present value'], ['lg-pst', 'pumping plant']]);
  var save = yours.total - best.total, near = ECO.rows.filter(function (r) { return r.total <= best.total * 1.03; }).map(function (r) { return 'DN' + r.dn; });
  T('tEco', 'At ' + E.tariff + '&nbsp;USD/kWh over ' + n0(E.years) + ' years at ' + n1(E.rate * 100) + '&nbsp;%, the cheapest bore for ' + n0(P.q_duty * 1000) + '&nbsp;L/s is <strong>DN' + best.dn + '</strong>, at ' + n2(best.v) + '&nbsp;m/s and ' + usd(best.total) + ' over its life. ' +
    (Math.abs(main.dn - best.dn) < 1 ? 'That is the bore you entered.' : 'Your DN' + n0(main.dn) + ' costs ' + usd(yours.total) + ', ' + (save > 0 ? usd(save) + ' more' : usd(-save) + ' less, because it sits between standard sizes') + '.') + ' ' +
    'The total curve is flat near its minimum: ' + near.join(', ') + (near.length > 1 ? ' are all within 3&nbsp;%' : ' is the only bore within 3&nbsp;%') + ', so round towards the larger bore if the flow may grow, and towards the smaller if power is cheap. Double the power price and see how far the optimum moves.');
  T('tEcoTbl', '<caption>Life-cycle cost by bore</caption><thead><tr><th class="num">DN</th><th class="num">Velocity (m/s)</th><th class="num">Head (m)</th><th class="num">Power (kW)</th><th class="num">Pipe</th><th class="num">Energy</th><th class="num">Total (USD m)</th></tr></thead><tbody>' +
    rows.map(function (r) { return '<tr' + (r.dn === best.dn ? ' class="best"' : '') + '><td class="num">' + r.dn + '</td><td class="num">' + n2(r.v) + '</td><td class="num">' + n1(r.H) + '</td><td class="num">' + n0(r.kw) + '</td><td class="num">' + n1(r.pipe / 1e6) + '</td><td class="num">' + n1(r.energy / 1e6) + '</td><td class="num"><b>' + n1(r.total / 1e6) + '</b></td></tr>'; }).join('') + '</tbody>');
}

/* ---------------- sheet ---------------- */
function sheet() {
  var m = main, today = new Date().toISOString().slice(0, 10), tbl = function (a) { return '<table>' + a.map(function (q) { return '<tr><th>' + q[0] + '</th><td>' + q[1] + '</td></tr>'; }).join('') + '</table>'; };
  var best = ECO.best;
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Steady-state check</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Pipeline</h3>' + tbl([['Profile', m.prof.map(function (q) { return sta(q[0]) + ': ' + n1(q[1]) + ' m'; }).join('; ')], ['Pipe', 'DN' + n0(m.dn) + ' ' + matProse(m) + ', roughness ' + m.eps + ' mm'],
      ['Pump', 'duty ' + n0(m.q) + ' L/s at ' + n1(m.hd) + ' m, ' + n0(m.eff) + ' % at best efficiency'], ['Levels', 'sump ' + n1(m.sump) + ' m, delivery ' + n1(m.res) + ' m']]) +
    '<h3>Operating cases</h3>' + tbl(CS.map(function (r) { return [r.k, n0(r.c.Q * 1000) + ' L/s, ' + n2(r.c.v) + ' m/s, ' + n1(r.c.Hp) + ' m, ' + n0(100 * r.c.r) + ' % BEP, ' + n0(r.c.p_el / 1000) + ' kW, ' + n2(r.c.kwh_m3) + ' kWh/m³']; })) +
    '<h3>Pressure classes (steady)</h3>' + tbl(PR.zones.map(function (z) { return [sta(z[0]) + ' to ' + sta(z[1]), pnName(z[2])]; })) +
    '<h3>Economic bore</h3>' + tbl([['Cheapest over life', 'DN' + best + ' at ' + E.tariff + ' USD/kWh, ' + n0(E.hours) + ' h/yr, ' + n0(E.years) + ' years, ' + n1(E.rate * 100) + ' %']]) +
    '<div class="sh-chart">' + $('cPr').outerHTML.replace('id="cPr"', '') + '</div>' +
    '<p class="sh-note">A screening on a single-bore model with identical pumps on a parabolic curve, Swamee-Jain friction and steady pressures only; surge comes on top. Use the pump supplier&rsquo;s curves and real pipe prices for design. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  YP.printSheet();
}

/* ---------------- refresh ---------------- */
function refresh() {
  P = toP(main); C1 = SS.oneCase(P, 1); CS = CASES(); PR = SS.pressures(P, CS.map(function (r) { return r.c; }));
  YP.cardSummary();
  try { var g = JSON.parse(localStorage.getItem(GKEY)); revealed = !!(g && g.k === guessKey() && g.rev); if (g && g.k === guessKey()) $('gPump').value = g.v; } catch (e) { revealed = false; }
  $('bReveal').hidden = revealed; $('bAgain').hidden = !revealed;
  textSplit(); drawGauge(); textReveal(); drawOp(); tableCases(); drawPr(); textPr(); readEco(); textEnergy(); drawEco();
}
function saveGuess() { try { localStorage.setItem(GKEY, JSON.stringify({ k: guessKey(), v: +$('gPump').value, rev: revealed })); } catch (e) {} }
function init() {
  YP.onChange(function (m) { main = m; ctl = { n: 1, dz: 0, age: 0 }; $('sSump').value = 0; $('sAge').value = 0; [].forEach.call(document.querySelectorAll('#sPumps button'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-n') === '1'); }); refresh(); });
  YP.bindEditor();
  $('gPump').addEventListener('input', function () { if (revealed) return; drawGauge(); saveGuess(); });
  $('bReveal').onclick = function () { revealed = true; saveGuess(); drawGauge(); textReveal(); $('bReveal').hidden = true; $('bAgain').hidden = false; $('gPump').disabled = true; };
  $('bAgain').onclick = function () { revealed = false; saveGuess(); drawGauge(); textReveal(); $('bReveal').hidden = false; $('bAgain').hidden = true; $('gPump').disabled = false; };
  $('sPumps').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; ctl.n = +b.getAttribute('data-n'); [].forEach.call(this.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b); }); drawOp(); };
  $('sSump').addEventListener('input', function () { ctl.dz = +this.value; drawOp(); });
  $('sAge').addEventListener('input', function () { ctl.age = +this.value; drawOp(); });
  ['eTar', 'eHrs', 'eYrs', 'eRate', 'eC', 'eB', 'eKw'].forEach(function (id) { $(id).addEventListener('input', function () { readEco(); textEnergy(); drawEco(); }); });
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { YP.profSketch($('ypCardSketch'), main); drawOp(); drawPr(); drawEco(); }, 150); });
  refresh();
  if (revealed) $('gPump').disabled = true;
  window.__yps = { P: function () { return P; }, CS: function () { return CS; }, PR: function () { return PR; }, ECO: function () { return ECO; }, main: function () { return main; } };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
