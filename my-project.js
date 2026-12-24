/* my-project.js: one pipeline, every result, one report. Needs yourpipe-solver.js and yourpipe-core.js.
   Everything is kept in this browser: yp-main-v1 (the pipeline), yp-project-v1 (title block),
   yp-calcs-v1 (calculations added from the calculator pages), yp-projects-v1 (all saved projects). */
(function () {
'use strict';
var Y = window.YP, $ = Y.$, S = Y.S, n0 = Y.n0, n1 = Y.n1, n2 = Y.n2, sta = Y.sta, esc = Y.esc, T = Y.T, G = Y.G, HV = Y.HV;
var BAR = Y.RHO * G / 1e5, K = { main: 'yp-main-v1', info: 'yp-project-v1', calcs: 'yp-calcs-v1', all: 'yp-projects-v1' };
var FIELDS = ['client', 'doc', 'rev', 'by', 'chk', 'date', 'notes'];
var get = function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } };
var put = function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } };
var today = function () { var d = new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); };
var newId = function () { return 'p' + Date.now().toString(36); };
var info = get(K.info, null) || { id: newId(), rev: 'A', date: today() }, calcs = get(K.calcs, []), R = {}, gen = 0, vw = null;
var bar = function (m) { return n1(m * BAR); };
var pr = function (m) { return n1(Math.max(HV, m)) + '&nbsp;m (' + bar(Math.max(HV, m)) + '&nbsp;bar)'; };

/* ---------------- saving ---------------- */
function snapshot() {
  put(K.info, info);
  if (Y.isDefault() && !calcs.length && !info.client) return;
  var all = get(K.all, {}); all[info.id] = { name: Y.main().name || 'Untitled pipeline', main: Y.main(), info: info, calcs: calcs, at: new Date().toISOString() };
  if (!put(K.all, all)) T('mpMsg', 'This browser did not save the project. Download the project file to keep it.');
  list();
}
function list() {
  var all = get(K.all, {}), ids = Object.keys(all).sort(function (a, b) { return all[a].at < all[b].at ? 1 : -1; });
  $('mpListWrap').hidden = ids.length < 1;
  $('mpList').innerHTML = ids.map(function (id) { var p = all[id], cur = id === info.id;
    return '<li' + (cur ? ' class="on"' : '') + '><div><b>' + esc(p.name) + '</b><span>' + [p.info.client, 'rev ' + (p.info.rev || 'A'), p.at.slice(0, 10)].filter(Boolean).map(esc).join(' &middot; ') + '</span></div>' +
      (cur ? '<em>open</em>' : '<button type="button" class="yp-link" data-open="' + id + '">Open</button><button type="button" class="yp-link" data-del="' + id + '">Delete</button>') + '</li>'; }).join('');
}
function adopt(p) { put(K.main, p.main); put(K.info, p.info); put(K.calcs, p.calcs || []); location.reload(); }
function clean(o) {   /* accept only a well-formed project file */
  if (!o || o.kind !== 'abokhatwa-project' || !o.main || !Array.isArray(o.main.prof)) return null;
  var m = Object.assign({}, Y.DEF), k; for (k in Y.DEF) if (k in o.main && typeof o.main[k] === typeof Y.DEF[k]) m[k] = o.main[k];
  m.prof = o.main.prof.map(function (r) { return [+r[0], +r[1]]; }).filter(function (r) { return isFinite(r[0]) && isFinite(r[1]); });
  if (m.prof.length < 2 || Y.validate(m).e.length) return null;
  var i = { id: newId() }; FIELDS.forEach(function (f) { if (o.info && typeof o.info[f] === 'string') i[f] = o.info[f].slice(0, 600); });
  var c = (Array.isArray(o.calcs) ? o.calcs : []).slice(0, 60).map(function (x) { var s = function (v) { return String(v == null ? '' : v).slice(0, 300); }, a = function (v) { return (Array.isArray(v) ? v : []).slice(0, 40).map(s); };
    return { id: s(x.id), title: s(x.title), url: /^[a-z0-9-]+\.html(#.*)?$/.test(x.url) ? x.url.slice(0, 900) : 'calculators.html', inputs: a(x.inputs), results: a(x.results), at: s(x.at) }; });
  return { main: m, info: i, calcs: c };
}

/* ---------------- the analysis ---------------- */
function analyse() {
  var g = ++gen, m = Y.main(), P = Y.toP(m); R = { P: P, m: m }; snapshot();
  var st = S.run(P, { T: 1e-6 }), k, hi = 0, lo = 0; R.st = st;
  st.x.forEach(function (x, i) { var p = st.h_steady[i] - st.z[i]; if (p > st.h_steady[hi] - st.z[hi]) hi = i; if (p < st.h_steady[lo] - st.z[lo]) lo = i; });
  R.hi = { p: st.h_steady[hi] - st.z[hi], x: st.x[hi] }; R.lo = { p: st.h_steady[lo] - st.z[lo], x: st.x[lo] };
  R.sf = st.f0 * P.L / P.D * st.v0 * st.v0 / (2 * G); R.lift = P.h_res - P.h_sump;
  R.H = P.h_shut - (P.h_shut - P.h_duty) / (P.q_duty * P.q_duty) * st.q0 * st.q0;
  R.shaft = Y.RHO * G * st.q0 * R.H / P.eta / 1000; R.elec = R.shaft / 0.95; R.spec = R.elec / (st.q0 * 3600);
  R.jouk = P.a * st.v0 / G; R.Tc = 2 * P.L / P.a;
  R.sm = Y.summits(m); R.av = Y.avSize(m);
  R.T = Math.min(300, Math.max(60, 14 * P.L / P.a)); show();
  Y.job(P, { T: R.T, watch: [0] }).then(function (r) { if (g !== gen) return; R.trip = r; show();
    if (r.min >= 3 && r.max <= m.allow) { R.ves = { none: true }; show(); return; }
    if (vw) vw.terminate(); vw = new Worker('vessel-worker.js?v=2');
    vw.onmessage = function (e) { if (g !== gen) return; R.ves = e.data.r; show(); };
    vw.onerror = function () { if (g !== gen) return; R.ves = { error: 'The vessel simulation could not start.' }; show(); };
    vw.postMessage({ id: g, i: { P: P, pmin: 3, pmax: m.allow } });
  });
}
function groups() {
  var m = R.m, P = R.P, st = R.st, r = R.trip, v = R.ves, sm = R.sm, wait = '<span class="mp-wait">running&hellip;</span>';
  var ok = function (b, t) { return '<span class="badge ' + (b ? 'good' : 'bad') + '">' + t + '</span>'; };
  var vm = st.v0, g = [
    ['Running condition', [
      ['Flow', n0(st.q0 * 1000) + '&nbsp;L/s (' + n0(st.q0 * 3600) + '&nbsp;m&sup3;/h)', ''],
      ['Velocity', n2(vm) + '&nbsp;m/s', vm > 3 ? ok(0, 'high') : vm < 0.3 ? ok(0, 'low') : ok(1, 'usual range')],
      ['Static lift', n1(R.lift) + '&nbsp;m', ''], ['Friction loss', n1(R.sf) + '&nbsp;m (' + n2(R.sf / P.L * 1000) + '&nbsp;m/km), f&nbsp;=&nbsp;' + st.f0.toFixed(4), ''],
      ['Pump head', n1(R.H) + '&nbsp;m', ''],
      ['Highest working pressure', pr(R.hi.p) + ' at ' + sta(R.hi.x), R.hi.p <= m.allow ? ok(1, 'within allowable') : ok(0, 'over allowable')],
      ['Lowest working pressure', pr(R.lo.p) + ' at ' + sta(R.lo.x), R.lo.p >= 3 ? ok(1, 'above 3 m') : ok(0, 'below 3 m')]]],
    ['Power and energy', [
      ['Shaft power', n0(R.shaft) + '&nbsp;kW', ''], ['Electrical input, motor at 95&nbsp;%', n0(R.elec) + '&nbsp;kW', ''],
      ['Energy per cubic metre', R.spec.toFixed(3) + '&nbsp;kWh/m&sup3;', ''], ['Energy per year, running all day', n0(R.elec * 8.76) + '&nbsp;MWh', '']]],
    ['Pump trip without protection', [
      ['Critical time, 2L/a', n1(R.Tc) + '&nbsp;s', ''], ['Full stop surge, aV/g', n0(R.jouk) + '&nbsp;m (' + bar(R.jouk) + '&nbsp;bar)', ''],
      ['Lowest pressure', r ? (r.cav > 1e-3 ? 'vapour' : pr(r.min)) + ' at ' + sta(r.min_at) : wait, r ? (r.min >= 3 ? ok(1, 'holds') : ok(0, r.cav > 1e-3 ? 'column separates' : 'below 3 m')) : ''],
      ['Highest pressure', r ? pr(r.max) + ' at ' + sta(r.max_at) : wait, r ? (r.max <= m.allow ? ok(1, 'within allowable') : ok(0, 'over allowable')) : '']]]
  ];
  var p = [];
  if (!v) p.push(['Surge vessel at the pump', wait, '']);
  else if (v.none) p.push(['Surge vessel at the pump', 'not needed for these limits', ok(1, 'holds')]);
  else if (v.error) p.push(['Surge vessel at the pump', esc(v.error), ok(0, 'no solution')]);
  else if (v.fail) p.push(['Surge vessel at the pump', 'up to 1,000&nbsp;m&sup3; is not enough on its own; the line needs protection at its high points as well', ok(0, 'not enough')]);
  else p.push(['Surge vessel at the pump', '<b>' + (v.V < 10 ? n2(v.V) : n0(v.V)) + '&nbsp;m&sup3;</b> with a 20&nbsp;% margin (smallest that passes: ' + (v.Vmin < 10 ? n2(v.Vmin) : n0(v.Vmin)) + '&nbsp;m&sup3;)', ok(1, 'holds')],
    ['Pre-charge, vessel empty', pr(v.pre), ''], ['Gas volume', n1(v.gas0) + '&nbsp;m&sup3; while pumping, ' + n1(v.gasMax) + '&nbsp;m&sup3; at its largest', ''],
    ['Pressure range with the vessel', pr(v.min) + ' to ' + pr(v.max), '']);
  p.push(['Air valves', sm.length ? 'DN' + R.av[0] + ' inlet at ' + sm.map(function (s) { return sta(s.s); }).join(', ') : 'no intermediate high point', '']);
  g.push(['Protection', p]);
  return g;
}
function table(gs) { return gs.map(function (g) { return '<tbody><tr class="mp-g"><th colspan="3">' + g[0] + '</th></tr>' + g[1].map(function (r) { return '<tr><td>' + r[0] + '</td><td>' + r[1] + '</td><td>' + r[2] + '</td></tr>'; }).join('') + '</tbody>'; }).join(''); }
function envelope(el) {
  var r = R.trip, st = R.st, v = R.ves, m = R.m, head = function (p, z, lowCap) { return p.map(function (q, i) { return (lowCap ? Math.max(HV, q) : q) + z[i]; }); };
  if (!r) return;
  var ys = r.pmax.map(function (p, i) { return p + r.z[i]; }).concat(r.z.map(function (z) { return z + HV; }), [m.res, m.sump]);
  if (v && v.pmax) ys = ys.concat(head(v.pmax, v.z));
  var y0 = Math.floor(Math.min.apply(null, ys) / 10) * 10, y1 = Math.ceil(Math.max.apply(null, ys) / 10) * 10 + 5;
  var km = function (x) { return x.map(function (q) { return q / 1000; }); };
  var ser = [{ x: km(st.x), y: Array.from(st.z), cls: 'yc-pipe' }, { x: km(st.x), y: Array.from(st.h_steady), cls: 'yc-steady' },
    { x: km(r.x), y: head(r.pmax, r.z), cls: 'yc-max' }, { x: km(r.x), y: head(r.pmin, r.z, 1), cls: 'yc-min' }];
  if (v && v.pmin) ser.push({ x: km(v.x), y: head(v.pmin, v.z), cls: 'yc-cap' });
  Y.chart(el, { x0: 0, x1: R.P.L / 1000, y0: y0, y1: y1, xlab: 'Distance from the pump, km', ylab: 'Level and head, m', series: ser });
}
var LEG = [['lg-pipe', 'pipe'], ['lg-steady', 'grade line while running'], ['lg-max', 'highest after a pump trip'], ['lg-min', 'lowest after a pump trip']];
function show() {
  $('mpTable').innerHTML = table(groups()); envelope($('mpEnv')); Y.legend($('mpLeg'), LEG.concat(R.ves && R.ves.pmin ? [['lg-cap', 'lowest with the vessel']] : []));
  $('mpEx').hidden = !Y.isDefault(); $('mpPrint').disabled = !(R.trip && R.ves);
  $('mpPrint').textContent = R.trip && R.ves ? 'Print or save the report as PDF' : 'Preparing the report…';
}

/* ---------------- calculations added from the calculators ---------------- */
function calcList() {
  $('mpCalcs').innerHTML = calcs.length ? calcs.map(function (c, i) {
    return '<li><div><b><a href="' + esc(c.url) + '">' + esc(c.title) + '</a></b><span>' + esc(c.results.slice(0, 2).join(' · ')) + '</span></div><button type="button" class="yp-link" data-rm="' + i + '" aria-label="Remove ' + esc(c.title) + '">Remove</button></li>'; }).join('')
    : '<li class="mp-none">Nothing added yet. Open a calculator below, press &ldquo;Use my project&rdquo; to fill it with this pipeline, then &ldquo;Add to my project&rdquo;.</li>';
}

/* ---------------- the report ---------------- */
function stamp(c) { return window.YPStamp ? YPStamp.svg('https://abokhatwa.com/' + c.url + (c.main ? '&p=' + c.at + '&r=' + encodeURIComponent(c.main) : '')) : ''; }
function report() {
  var m = R.m, P = R.P, i = info, row = function (a, b) { return '<tr><th>' + a + '</th><td>' + b + '</td></tr>'; };
  var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); svg.setAttribute('class', 'yc'); envelope(svg);
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>' + esc(m.name || 'Pipeline') + '</b>Pumped main: calculation report</div><div>' +
    [i.doc && 'Document ' + esc(i.doc), 'Revision ' + esc(i.rev || 'A'), esc(i.date || today())].filter(Boolean).join('<br>') + '</div></div>' +
    '<table>' + (i.client ? row('Project', esc(i.client)) : '') + row('Prepared by', esc(i.by || '')) + row('Checked by', esc(i.chk || '')) + '</table>' +
    '<h3>1. Input</h3><table>' + row('Pipe', 'DN' + n0(m.dn) + ' (inside), ' + Y.matProse(m) + ', ' + n0(P.L) + ' m, roughness ' + m.eps + ' mm, wave speed ' + n0(m.a) + ' m/s') +
    row('Pump', n0(m.q) + ' L/s at ' + n1(m.hd) + ' m, ' + n0(m.rpm) + ' rpm, efficiency ' + n0(m.eff) + ' %, inertia ' + n1(P.inertia) + ' kg&middot;m&sup2;' + (m.inertiaAuto ? ' (estimated)' : '')) +
    row('Levels', 'suction ' + n1(m.sump) + ' m, delivery ' + n1(m.res) + ' m') + row('Allowable pressure', n0(m.allow) + ' m (' + bar(m.allow) + ' bar)') +
    row('Profile', m.prof.map(function (q) { return sta(q[0]) + ' at ' + n1(q[1]) + ' m'; }).join('; ')) + '</table>' +
    '<h3>2. Results</h3><table class="sh-res">' + table(groups()) + '</table><h3>3. Pressure envelope after a pump trip</h3><div class="sh-fig"></div>' +
    '<p class="sh-note">Upper line: highest. Lower line: lowest. Dashed: running grade line. Heavy line: the pipe' + (R.ves && R.ves.pmin ? '. Dotted: lowest with the vessel' : '') + '.</p>' +
    (calcs.length ? '<h3>4. Supporting calculations</h3>' + calcs.map(function (c) { return '<div class="sh-calc"><b>' + esc(c.title) + '</b><div><span>' + c.inputs.map(esc).join('<br>') + '</span><span>' + c.results.map(esc).join('<br>') + '</span>' + stamp(c) + '</div></div>'; }).join('') + (window.YPStamp ? '<p class="sh-note">Scan a code to open that calculation with the same inputs and work the result out again.</p>' : '') : '') +
    (i.notes ? '<h3>Notes</h3><p>' + esc(i.notes).replace(/\n/g, '<br>') + '</p>' : '') +
    '<p class="sh-note">Method: Darcy-Weisbach friction (Swamee-Jain); pump trip by the method of characteristics with vapour cavities, all pumps failing together; vessel gas pV<sup>1.2</sup> constant. The lowest pressure accepted is 3 m. Feasibility-stage results, to be confirmed with the surveyed profile, the manufacturers&rsquo; data and a full surge study before ordering or construction. Prepared with abokhatwa.com/my-project.html</p>';
  $('ypSheet').querySelector('.sh-fig').appendChild(svg);
}

/* ---------------- start ---------------- */
FIELDS.forEach(function (f) { var e = $('mp-' + f); e.value = info[f] || ''; e.addEventListener('input', function () { info[f] = e.value; snapshot(); }); });
Y.onChange(function () { Y.cardSummary(); analyse(); });
Y.bindEditor(); Y.cardSummary(); $('ypOwn').hidden = true; calcList(); list(); analyse();
var card = Y.cardSummary; $('ypForm').addEventListener('submit', function () { $('ypOwn').hidden = true; });
$('mpCheck').onclick = function () { if (!R.st) return; var h = document.createElement('div'), tx = function (s) { h.innerHTML = s; return h.textContent.replace(/\u00a0/g, ' ').trim(); }, m = R.m; try { sessionStorage.setItem('yp-check-v1', JSON.stringify({ kind: 'pipeline', from: 'My Project', text: (m.name || 'Pipeline') + '\nLength ' + n0(R.P.L) + ' m, DN' + m.dn + ', wave speed ' + m.a + ' m/s, allowable ' + m.allow + ' m\n' + groups().map(function (g) { return g[0] + '\n' + g[1].map(function (r) { return '- ' + tx(r[0]) + ': ' + tx(r[1]) + (r[2] ? ' (' + tx(r[2]) + ')' : ''); }).join('\n'); }).join('\n') })); } catch (e) {} };
$('mpPrint').onclick = function () { report(); if (window.gtag) gtag('event', 'project_report', { calcs: calcs.length }); Y.printSheet(); };
$('mpDown').onclick = function () {
  var b = new Blob([JSON.stringify({ kind: 'abokhatwa-project', version: 1, main: Y.main(), info: info, calcs: calcs }, null, 1)], { type: 'application/json' }), a = document.createElement('a');
  a.href = URL.createObjectURL(b); a.download = ((Y.main().name || 'pipeline').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'pipeline') + '.project.json'; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 5000);
};
$('mpUp').onchange = function () { var f = this.files[0]; if (!f) return; var r = new FileReader(); this.value = '';
  r.onload = function () { var p = null; try { p = clean(JSON.parse(r.result)); } catch (e) {} if (!p) { T('mpMsg', 'That file is not a project saved from this page.'); return; } adopt(p); }; r.readAsText(f); };
$('mpNew').onclick = function () { snapshot(); adopt({ main: Object.assign({}, Y.DEF), info: { id: newId(), rev: 'A', date: today() }, calcs: [] }); };
$('mpList').onclick = function (e) { var o = e.target.getAttribute('data-open'), d = e.target.getAttribute('data-del'), all = get(K.all, {});
  if (o && all[o]) { snapshot(); adopt(all[o]); }
  if (d && all[d] && confirm('Delete "' + all[d].name + '" from this browser? This cannot be undone.')) { delete all[d]; put(K.all, all); list(); } };
$('mpCalcs').onclick = function (e) { var i = e.target.getAttribute('data-rm'); if (i == null) return; calcs.splice(+i, 1); put(K.calcs, calcs); calcList(); snapshot(); };
var rs; window.addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(function () { envelope($('mpEnv')); }, 200); });
})();
