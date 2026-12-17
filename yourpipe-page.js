/* yourpipe-page.js: the article about the reader's own pipeline.
   The pipeline is kept only in this browser (localStorage). Every number in the text comes from yourpipe-solver.js. */
(function () {
'use strict';
var S = window.YPSolver, G = 9.80665, RHO = 998.2, HB = 101325 / (RHO * G), HV = S.HV;
var KEY = 'yp-main-v1', GUESS = 'yp-guess-v1';
var $ = function (id) { return document.getElementById(id); };
var NF0 = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });
function neg(s) { return s.charAt(0) === '-' ? '&minus;' + s.slice(1) : s; }
function n0(v) { return neg(NF0.format(Math.round(v)) === '-0' ? '0' : NF0.format(Math.round(v))); }
function n1(v) { var s = (Math.round(v * 10) / 10).toFixed(1); return neg(s === '-0.0' ? '0.0' : s.replace(/\B(?=(\d{3})+(?!\d))/, ',')); }
function n2(v) { return neg((Math.round(v * 100) / 100).toFixed(2)); }
function km(m) { return n1(m / 1000); }
function sta(m) { var k = Math.floor(Math.round(m) / 1000), r = Math.round(m) - 1000 * k; return 'STA&nbsp;' + k + '+' + String(r).padStart(3, '0'); }
function nb(s) { return String(s).replace(/ /g, '&nbsp;'); }
function vol(m3) { return m3 >= 1 ? n1(m3) + '&nbsp;m&sup3;' : n0(m3 * 1000) + '&nbsp;L'; }

var MATERIALS = [['di', 'Ductile iron', 1050, 'ductile iron'], ['steel', 'Steel', 1100, 'steel'], ['pccp', 'Prestressed concrete', 1000, 'prestressed concrete'],
  ['grp', 'GRP', 450, 'GRP'], ['pvc', 'PVC', 400, 'PVC'], ['pe', 'PE100', 300, 'PE100'], ['custom', 'Other', null, 'pipe']];
function matProse(m) { var r = MATERIALS.filter(function (x) { return x[0] === m.mat; })[0]; return r ? r[3] : 'pipe'; }
var DEF = { name: 'The field guide main', prof: [[0, 0], [3000, 30], [5500, 12], [8000, 38], [12000, 25]], dn: 800, mat: 'di', a: 1050,
  eps: 2.7, q: 700, hd: 80, sump: 5, res: 44.8, rpm: 1480, eff: 80, inertia: 44.02, inertiaAuto: false, allow: 136 };
var STD_DN = [50, 80, 100, 150, 200, 250, 300];

/* ---------------- the reader's main ---------------- */
var main = load();
function load() { try { var m = JSON.parse(localStorage.getItem(KEY)); if (m && m.prof && m.prof.length >= 2) return Object.assign({}, DEF, m); } catch (e) {} return JSON.parse(JSON.stringify(DEF)); }
function save() { try { localStorage.setItem(KEY, JSON.stringify(main)); } catch (e) {} }
function isDefault() { return JSON.stringify(main) === JSON.stringify(DEF); }
function matName(m) { var r = MATERIALS.filter(function (x) { return x[0] === m.mat; })[0]; return r ? r[1] : 'pipe'; }
function toP(m) {
  var D = m.dn / 1000, q = m.q / 1000, hd = m.hd;
  var p = { L: m.prof[m.prof.length - 1][0], D: D, a: m.a, eps: m.eps / 1000, prof: m.prof.map(function (r) { return [r[0], r[1]]; }),
    h_sump: m.sump, h_res: m.res, k_valve: 0.2, q_duty: q, h_duty: hd, h_shut: Math.round(12.5 * hd) / 10,
    eta: m.eff / 100, rpm: m.rpm, inertia: m.inertia };
  if (m.inertiaAuto) p.inertia = S.inertiaEstimate(RHO * G * q * hd / p.eta / 1000, m.rpm);
  return p;
}
function needAt(m) {   /* head the main needs at the duty flow */
  var D = m.dn / 1000, A = Math.PI * D * D / 4, v = m.q / 1000 / A, re = Math.max(v * D / 1.004e-6, 4000);
  var f = 0.25 / Math.pow(Math.log10(m.eps / 1000 / (3.7 * D) + 5.74 / Math.pow(re, 0.9)), 2), L = m.prof[m.prof.length - 1][0];
  return (m.res - m.sump) + f * L / D * v * v / (2 * G) + 0.4 * v * v / (2 * G);
}
function validate(m) {
  var e = [], w = [], p = m.prof, L = p[p.length - 1][0];
  if (p.length < 2) e.push('The profile needs at least two points.');
  if (p[0][0] !== 0) e.push('The first profile point must be at station 0, the pump.');
  for (var i = 1; i < p.length; i++) if (!(p[i][0] > p[i - 1][0])) { e.push('Stations must increase down the profile.'); break; }
  if (L < 300 || L > 60000) e.push('Length must be between 0.3 and 60 km.');
  if (!(m.dn >= 80 && m.dn <= 3000)) e.push('Internal diameter must be between 80 and 3,000 mm.');
  if (!(m.a >= 150 && m.a <= 1500)) e.push('Wave speed must be between 150 and 1,500 m/s.');
  if (!(m.q > 0)) e.push('Duty flow must be above zero.');
  if (!(m.hd > m.res - m.sump)) e.push('The duty head must be higher than the static lift (' + n1(m.res - m.sump) + ' m), or the pump cannot deliver.');
  if (!(m.allow > 0)) e.push('Give an allowable pressure.');
  if (!e.length) {
    try {
      var st = S.run(toP(m), { T: 1e-6 }), lo = 0;
      for (var j = 1; j < st.x.length; j++) if (st.h_steady[j] - st.z[j] < st.h_steady[lo] - st.z[lo]) lo = j;
      var pl = st.h_steady[lo] - st.z[lo];
      if (pl < 0) e.push('While running, the grade line is ' + n1(-pl) + ' m below the pipe at ' + sta(st.x[lo]).replace('&nbsp;', ' ') + ', so the main cannot run full there. Raise the duty head or check the levels.');
      else if (pl < 3) w.push('While running, the pressure at ' + sta(st.x[lo]).replace('&nbsp;', ' ') + ' is only ' + n1(pl) + ' m.');
    } catch (err) { e.push('These values do not give a working main.'); }
  }
  var v = m.q / 1000 / (Math.PI * Math.pow(m.dn / 1000, 2) / 4);
  if (v > 3) w.push('Velocity ' + n1(v) + ' m/s is high for a transmission main; the results still hold, but expect large surges.');
  if (v < 0.3) w.push('Velocity ' + n2(v) + ' m/s is low; check the duty flow and the bore.');
  if (L > 40000) w.push('Over 40 km a single-bore model with one pump station is a coarse picture of a real main.');
  return { e: e, w: w };
}
function summits(m) {   /* local high points of the profile, highest first */
  var p = m.prof, s = [];
  for (var i = 1; i < p.length - 1; i++) if (p[i][1] > p[i - 1][1] && p[i][1] >= p[i + 1][1]) s.push({ s: p[i][0], z: p[i][1] });
  return s.sort(function (a, b) { return b.z - a.z; });
}
function avSize(m) { var din = STD_DN.filter(function (d) { return d >= m.dn / 4; })[0] || 300; var dout = din / 4 <= 25 ? 25 : din / 4 <= 50 ? 50 : 80; return [din, dout]; }

/* ---------------- worker queue ---------------- */
var worker = null, wid = 0, waits = {}, cache = {};
function job(P, c) {
  var k = JSON.stringify([P, c]);
  if (cache[k]) return Promise.resolve(cache[k]);
  return new Promise(function (res, rej) {
    if (!worker) {
      try { worker = new Worker('yourpipe-worker.js?v=1'); worker.onmessage = function (e) { var w = waits[e.data.id]; delete waits[e.data.id]; if (!w) return; if (e.data.err) w[1](e.data.err); else { cache[w[2]] = e.data.r; w[0](e.data.r); } }; }
      catch (err) { worker = false; }
    }
    if (worker === false) { setTimeout(function () { try { var r = S.run(P, c); cache[k] = r; res(r); } catch (er) { rej(er); } }, 0); return; }
    var id = ++wid; waits[id] = [res, rej, k]; worker.postMessage({ id: id, P: P, c: c });
  });
}
var gen = 0;   /* bumps on every edit, so stale results are dropped */

/* ---------------- small SVG chart ---------------- */
function chart(el, o) {
  var bw = Math.round(el.getBoundingClientRect().width) - 16, W = Math.max(300, bw > 0 ? bw : 720), H = o.h || Math.round(Math.min(340, Math.max(250, W * 0.46))), ml = W < 500 ? 44 : 54, mr = 14, mt = 14, mb = 44;
  var X = function (v) { return ml + (W - ml - mr) * (v - o.x0) / (o.x1 - o.x0); };
  var Y = function (v) { return mt + (H - mt - mb) * (1 - (v - o.y0) / (o.y1 - o.y0)); };
  var s = [];
  var step = function (a, b, n) { var r = (b - a) / n, mag = Math.pow(10, Math.floor(Math.log10(r))), f = r / mag; return (f < 1.5 ? 1 : f < 3.5 ? 2 : f < 7.5 ? 5 : 10) * mag; };
  var dy = step(o.y0, o.y1, W < 500 ? 5 : 6), dx = step(o.x0, o.x1, W < 500 ? 5 : 8);
  for (var y = Math.ceil(o.y0 / dy) * dy; y <= o.y1 + 1e-9; y += dy) { s.push('<line class="yc-grid" x1="' + ml + '" x2="' + (W - mr) + '" y1="' + Y(y).toFixed(1) + '" y2="' + Y(y).toFixed(1) + '"/><text class="yc-tick" x="' + (ml - 6) + '" y="' + (Y(y) + 3.5).toFixed(1) + '" text-anchor="end">' + neg(String(Math.round(y * 100) / 100)) + '</text>'); }
  for (var x = Math.ceil(o.x0 / dx) * dx; x <= o.x1 + 1e-9; x += dx) { s.push('<text class="yc-tick" x="' + X(x).toFixed(1) + '" y="' + (H - mb + 16) + '" text-anchor="middle">' + (o.xfmt ? o.xfmt(x) : Math.round(x * 100) / 100) + '</text>'); }
  s.push('<text class="yc-lab" x="' + ((ml + W - mr) / 2) + '" y="' + (H - 6) + '" text-anchor="middle">' + o.xlab + '</text>');
  s.push('<text class="yc-lab" transform="translate(13 ' + ((mt + H - mb) / 2) + ') rotate(-90)" text-anchor="middle">' + o.ylab + '</text>');
  (o.bands || []).forEach(function (b) { s.push('<rect class="' + b.cls + '" x="' + ml + '" width="' + (W - ml - mr) + '" y="' + Y(b.y1).toFixed(1) + '" height="' + (Y(b.y0) - Y(b.y1)).toFixed(1) + '"/>'); });
  (o.hlines || []).forEach(function (h) { if (h.y < o.y0 || h.y > o.y1) return; s.push('<line class="' + h.cls + '" x1="' + ml + '" x2="' + (W - mr) + '" y1="' + Y(h.y).toFixed(1) + '" y2="' + Y(h.y).toFixed(1) + '"/><text class="yc-hl" x="' + (W - mr - 4) + '" y="' + (Y(h.y) + (h.below ? 12 : -4)).toFixed(1) + '" text-anchor="end">' + h.label + '</text>'); });
  (o.series || []).forEach(function (r) {
    var pts = []; for (var i = 0; i < r.x.length; i++) pts.push(X(r.x[i]).toFixed(1) + ',' + Y(Math.max(o.y0, Math.min(o.y1, r.y[i]))).toFixed(1));
    if (r.fill != null) s.push('<polygon class="' + r.cls + '-f" points="' + X(r.x[0]).toFixed(1) + ',' + Y(r.fill).toFixed(1) + ' ' + pts.join(' ') + ' ' + X(r.x[r.x.length - 1]).toFixed(1) + ',' + Y(r.fill).toFixed(1) + '"/>');
    s.push('<polyline class="' + r.cls + '" points="' + pts.join(' ') + '"/>');
  });
  (o.marks || []).forEach(function (m) { s.push('<circle class="' + m.cls + '" cx="' + X(m.x).toFixed(1) + '" cy="' + Y(m.y).toFixed(1) + '" r="' + (m.r || 4) + '"/>' + (m.label ? '<text class="yc-mk" x="' + X(m.x).toFixed(1) + '" y="' + (Y(m.y) - 9).toFixed(1) + '" text-anchor="middle">' + m.label + '</text>' : '')); });
  if (o.legend) s.push('');
  el.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
  el.innerHTML = s.join('') + (o.extra || '');
  return { X: X, Y: Y, W: W, H: H, ml: ml, mr: mr, mt: mt, mb: mb, iy: function (py) { return o.y0 + (o.y1 - o.y0) * (1 - (py - mt) / (H - mt - mb)); } };
}
function legend(el, items) { el.innerHTML = items.map(function (i) { return '<span><i class="' + i[0] + '"></i>' + i[1] + '</span>'; }).join(''); }

/* ---------------- state of the analysis ---------------- */
var P, ST, R = {};   /* P solver input, ST steady (instant), R results by name */
function steadyNow() {
  P = toP(main);
  ST = S.run(P, { T: 1e-6 });
  var x = ST.x, z = ST.z, ps = ST.h_steady.map(function (h, i) { return h - z[i]; });
  ST.ps = ps;
  var im = 0; for (var i = 1; i < ps.length; i++) if (ps[i] < ps[im]) im = i;
  ST.pminS = ps[im]; ST.pminS_at = x[im];
  ST.A = Math.PI * P.D * P.D / 4; ST.dHj = P.a * ST.v0 / G; ST.tw = 2 * P.L / P.a;
  ST.hf = ST.f0 * P.L / P.D * ST.v0 * ST.v0 / (2 * G);
  ST.P0 = RHO * G * ST.q0 * (ST.h_m0 - P.h_sump) / P.eta;
  ST.Tm = P.inertia * Math.pow(P.rpm * 2 * Math.PI / 60, 2) / ST.P0;
  ST.dx = P.L / S.nReaches(P.L);
  var sm = summits(main); ST.summits = sm;
  ST.watch = [0].concat(sm.length ? [Math.round(sm[0].s / ST.dx)] : []);
  ST.T = Math.min(600, Math.max(300, Math.ceil(8 * ST.tw / 10) * 10));
  ST.pre = Math.max(2, 0.4 * (ST.h_m0 - ST.z[0] + HB) - HB);
  ST.av = avSize(main);
}
function pAt(arr, s) { var i = Math.min(arr.length - 1, Math.max(0, Math.round(s / ST.dx))); return arr[i]; }

/* ---------------- the pipeline card ---------------- */
function cardSummary() {
  var L = P.L, sm = ST.summits;
  $('ypName').textContent = main.name || 'Your pipeline';
  $('ypChips').innerHTML = [
    [km(L) + ' km', 'length'], ['DN' + n0(main.dn), matName(main)], [n0(ST.q0 * 1000) + ' L/s', 'running flow'],
    [n0(main.a) + ' m/s', 'wave speed'], [sm.length + (sm.length === 1 ? ' summit' : ' summits'), sm.length ? 'highest ' + sta(sm[0].s) : 'rising throughout'],
    [n0(main.allow) + ' m', 'allowable']
  ].map(function (c) { return '<div><b>' + c[0] + '</b><span>' + c[1] + '</span></div>'; }).join('');
  $('ypOwn').hidden = isDefault();
  if ($('ypEdit').hidden) $('ypEditBtn').textContent = editLabel();
  profSketch($('ypCardSketch'), main);
}
function profSketch(el, m) {
  var p = m.prof, L = p[p.length - 1][0], zs = p.map(function (r) { return r[1]; }).concat([m.sump, m.res]);
  var z0 = Math.min.apply(null, zs), z1 = Math.max.apply(null, zs); if (z1 - z0 < 10) z1 = z0 + 10;
  var W = Math.max(200, Math.round(el.getBoundingClientRect().width) || 300), H = Math.max(70, Math.round(el.getBoundingClientRect().height) || 90), X = function (s) { return 10 + (W - 20) * s / L; }, Y = function (z) { return 10 + (H - 20) * (1 - (z - z0) / (z1 - z0)); };
  el.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
  el.innerHTML = '<polyline class="yc-pipe" points="' + p.map(function (r) { return X(r[0]).toFixed(1) + ',' + Y(r[1]).toFixed(1); }).join(' ') + '"/>' +
    summits(m).map(function (s) { return '<circle class="yc-sum" cx="' + X(s.s).toFixed(1) + '" cy="' + Y(s.z).toFixed(1) + '" r="3"/>'; }).join('');
}

/* editor */
function openEditor() {
  var m = main, f = $('ypForm');
  f.name.value = m.name || ''; f.dn.value = m.dn; f.mat.value = m.mat; f.a.value = m.a; f.eps.value = m.eps; f.q.value = m.q; f.hd.value = m.hd;
  f.sump.value = m.sump; f.res.value = m.res; f.rpm.value = m.rpm; f.eff.value = m.eff; f.inertia.value = m.inertiaAuto ? '' : m.inertia; f.allow.value = m.allow;
  profRows(m.prof); $('ypEdit').hidden = false; $('ypEditBtn').setAttribute('aria-expanded', 'true'); $('ypEditBtn').textContent = 'Close'; editorLive();
  f.dn.focus();
}
function editLabel() { return isDefault() ? 'Describe your pipeline' : 'Edit your pipeline'; }
function closeEditor() { $('ypEdit').hidden = true; $('ypEditBtn').setAttribute('aria-expanded', 'false'); $('ypEditBtn').textContent = editLabel(); }
function profRows(prof) {
  $('ypProf').innerHTML = prof.map(function (r, i) {
    return '<tr><td><input name="ps" inputmode="decimal" value="' + r[0] + '" aria-label="Station of point ' + (i + 1) + ', m"></td><td><input name="pz" inputmode="decimal" value="' + r[1] + '" aria-label="Pipe level of point ' + (i + 1) + ', m"></td><td>' +
      (prof.length > 2 ? '<button type="button" class="yp-x" data-del="' + i + '" aria-label="Remove point ' + (i + 1) + '">&times;</button>' : '') + '</td></tr>';
  }).join('');
}
function parseSta(t) { t = String(t).trim().replace(/,/g, ''); var m = /^(\d+)\+(\d+(?:\.\d+)?)$/.exec(t); if (m) return 1000 * +m[1] + +m[2]; return t === '' ? NaN : +t; }
function readEditor() {
  var f = $('ypForm'), m = Object.assign({}, main);
  var num = function (k) { return parseFloat(String(f[k].value).replace(/,/g, '')); };
  m.name = f.name.value.trim(); m.dn = num('dn'); m.mat = f.mat.value; m.a = num('a'); m.eps = num('eps'); m.q = num('q'); m.hd = num('hd');
  m.sump = num('sump'); m.res = num('res'); m.rpm = num('rpm'); m.eff = num('eff'); m.allow = num('allow');
  var iv = String(f.inertia.value).trim(); m.inertiaAuto = iv === ''; m.inertia = m.inertiaAuto ? 0 : parseFloat(iv);
  var ss = [].map.call(f.querySelectorAll('[name=ps]'), function (i) { return parseSta(i.value); }), zz = [].map.call(f.querySelectorAll('[name=pz]'), function (i) { return parseFloat(i.value); });
  m.prof = ss.map(function (s, i) { return [s, zz[i]]; }).filter(function (r) { return isFinite(r[0]) && isFinite(r[1]); });
  return m;
}
function editorLive() {
  var m = readEditor(), v = validate(m), f = $('ypForm');
  if (m.prof.length >= 2) profSketch($('ypSketch'), m);
  var need = (isFinite(m.q) && m.prof.length >= 2 && m.dn > 0) ? needAt(m) : NaN;
  $('ypNeed').innerHTML = isFinite(need) ? 'At ' + n0(m.q) + ' L/s this main needs ' + n1(need) + ' m. <button type="button" class="yp-link" id="ypFit">Use ' + n0(Math.ceil(need + 2)) + ' m</button>' : '';
  var inEst = (m.q > 0 && m.hd > 0) ? S.inertiaEstimate(RHO * G * m.q / 1000 * m.hd / (m.eff / 100) / 1000, m.rpm) : NaN;
  $('ypInEst').textContent = isFinite(inEst) ? 'Leave empty to estimate it from the power and speed: ' + n1(inEst) + ' kg·m² for pump and motor.' : '';
  $('ypErr').innerHTML = v.e.concat(v.w).map(function (s, i) { return '<li class="' + (i < v.e.length ? 'e' : 'w') + '">' + s + '</li>'; }).join('');
  $('ypSave').disabled = v.e.length > 0;
  var fit = $('ypFit'); if (fit) fit.onclick = function () { f.hd.value = Math.ceil(need + 2); editorLive(); };
}
function bindEditor() {
  var f = $('ypForm');
  $('ypEditBtn').onclick = function () { if ($('ypEdit').hidden) openEditor(); else closeEditor(); };
  $('ypCancel').onclick = closeEditor;
  $('ypReset').onclick = function () { main = JSON.parse(JSON.stringify(DEF)); save(); closeEditor(); refresh(); };
  $('ypOwn').onclick = function () { $('ypReset').click(); };
  f.mat.onchange = function () { var r = MATERIALS.filter(function (x) { return x[0] === f.mat.value; })[0]; if (r && r[2]) f.a.value = r[2]; editorLive(); };
  f.addEventListener('input', editorLive);
  $('ypAddPt').onclick = function () { var m = readEditor(), p = m.prof, l = p[p.length - 1]; p.push([l[0] + 1000, l[1]]); profRows(p); editorLive(); };
  $('ypProf').onclick = function (e) { var d = e.target.getAttribute('data-del'); if (d == null) return; var m = readEditor(); m.prof.splice(+d, 1); profRows(m.prof); editorLive(); };
  $('ypPaste').addEventListener('input', function () {
    var rows = this.value.split(/\r?\n/).map(function (l) { var c = l.trim().split(/[\t;]+|\s{2,}|,\s*(?=[-\d])|\s+/).filter(Boolean); return c.length >= 2 ? [parseSta(c[0]), parseFloat(c[1])] : null; })
      .filter(function (r) { return r && isFinite(r[0]) && isFinite(r[1]); });
    if (rows.length >= 2) { var s0 = rows[0][0]; rows = rows.map(function (r) { return [Math.round((r[0] - s0) * 10) / 10, r[1]]; }); profRows(rows); editorLive(); $('ypPasteMsg').textContent = rows.length + ' points read; station 0 set at the first row.'; }
    else $('ypPasteMsg').textContent = '';
  });
  f.onsubmit = function (e) { e.preventDefault(); var m = readEditor(); if (validate(m).e.length) return; if (m.inertiaAuto) m.inertia = 0; main = m; save(); closeEditor(); refresh(); $('yp-start').scrollIntoView({ behavior: 'smooth' }); };
  var sel = f.mat; sel.innerHTML = MATERIALS.map(function (r) { return '<option value="' + r[0] + '">' + r[1] + (r[2] ? ' (' + r[2] + ' m/s)' : '') + '</option>'; }).join('');
}

/* ---------------- bound text ---------------- */
function T(id, html) { var e = $(id); if (e) e.innerHTML = html; }
function textSteady() {
  var m = main, sm = ST.summits, lowS = ST.pminS, v = ST.v0;
  T('tLead', 'This article is written about <strong>' + (isDefault() ? 'the one pipeline of the <a href="pipeline-checklist.html">field guide</a>' : (m.name ? esc(m.name) : 'your pipeline')) + '</strong>: ' +
    km(P.L) + '&nbsp;km of DN' + n0(m.dn) + ' ' + matProse(m) + ', lifting ' + n0(ST.q0 * 1000) + '&nbsp;L/s from a sump at ' + n1(m.sump) + '&nbsp;m to a reservoir at ' + n1(m.res) + '&nbsp;m. ' +
    'When the power fails, the pump stops, and a pressure wave crosses the main every ' + n1(ST.tw / 2) + '&nbsp;s. Change the pipeline below and every number, chart and conclusion on this page is worked out again for your main.');
  T('tSteady', 'Against this main the pump settles at <strong>' + n0(ST.q0 * 1000) + '&nbsp;L/s</strong>' + (Math.abs(ST.q0 * 1000 - m.q) > 0.5 ? ', ' + (ST.q0 * 1000 > m.q ? 'above' : 'below') + ' its ' + n0(m.q) + '&nbsp;L/s duty point' : '') +
    ', a velocity of ' + n2(v) + '&nbsp;m/s. The pump adds ' + n1(ST.h_m0 - m.sump) + '&nbsp;m to the sump level, so the grade line leaves the station at ' + n1(ST.h_m0) + '&nbsp;m, and friction takes ' + n1(ST.hf) + '&nbsp;m of it over the ' + km(P.L) + '&nbsp;km. ' +
    'The grade line falls steadily, and the gap between it and the pipe, the pressure head, is smallest at ' + sta(ST.pminS_at) + ': ' + n1(lowS) + '&nbsp;m. ' +
    (sm.length ? (Math.abs(sm[0].s - ST.pminS_at) > ST.dx ? 'At the highest summit, ' + sta(sm[0].s) + ', it is ' + n1(pAt(ST.ps, sm[0].s)) + '&nbsp;m. ' : 'That is the highest summit. ') +
      'High points are where a main is most exposed when the pressure falls, because they start with the least.' : 'The profile has no summit, so the line is most exposed near its far end.'));
  var rows = m.prof.map(function (r) { var pp = pAt(ST.ps, r[0]); return '<tr><td>' + sta(r[0]) + '</td><td class="num">' + n1(r[1]) + '</td><td class="num">' + n1(pAt(ST.h_steady, r[0])) + '</td><td class="num">' + n1(pp) + '</td></tr>'; });
  T('tSteadyTbl', '<caption>Running, steady state</caption><thead><tr><th>Point</th><th class="num">Pipe level (m)</th><th class="num">Head (m)</th><th class="num">Pressure head (m)</th></tr></thead><tbody>' + rows.join('') + '</tbody>');
  var lowS2 = sm.length ? pAt(ST.ps, sm[0].s) : lowS;
  T('tJouk', 'If the flow at the pump stopped at once, the pressure there would fall by <strong>aV/g = ' + n0(m.a) + ' &times; ' + n2(v) + ' / 9.81 = ' + n0(ST.dHj) + '&nbsp;m</strong>. ' +
    (ST.dHj > lowS2 + 10 ? 'That is ' + (lowS2 > 1 ? n1(ST.dHj / lowS2) + ' times' : 'far more than') + ' the ' + n1(lowS2) + '&nbsp;m of pressure that the ' + (sm.length ? 'summit' : 'weakest point') + ' has to spare. Water cannot go below vapour pressure, about ' + n1(HV) + '&nbsp;m, so where the drop is larger than the pressure available the column breaks.'
      : 'The ' + (sm.length ? 'summit' : 'weakest point') + ' has ' + n1(lowS2) + '&nbsp;m to spare, more than the drop, so the line may stay above vapour pressure.'));
  T('tStop', 'Whether the full ' + n0(ST.dHj) + '&nbsp;m arrives depends on how fast the pump stops compared with the time the wave needs to go to the reservoir and back, <strong>2L/a = ' + n1(ST.tw) + '&nbsp;s</strong>. ' +
    'The rotating parts (' + n1(P.inertia) + '&nbsp;kg&middot;m&sup2;' + (main.inertiaAuto ? ', estimated from the ' + n0(ST.P0 / 1000) + '&nbsp;kW and ' + n0(m.rpm) + '&nbsp;rpm' : '') + ') slow the pump down at a rate set by its time constant, I&omega;&sup2;/P: with the torque it needs at duty and nothing else, it would stop in <strong>' + n1(ST.Tm) + '&nbsp;s</strong>. ' +
    (ST.Tm < 0.25 * ST.tw ? 'The pump has stopped long before any reflection comes back, so the main sees close to the full drop.' :
      ST.Tm < ST.tw ? 'That softens the first drop a little, but most of it still arrives before the reflection.' : 'That is longer than 2L/a, so the rundown itself softens the wave, and the pump inertia is already a form of protection.'));
}
function drawProfile() {
  var zs = ST.z, hs = ST.h_steady, lo = Math.min(Math.min.apply(null, zs), main.sump), hi = Math.max(Math.max.apply(null, hs), main.res);
  var pad = Math.max(5, 0.08 * (hi - lo)), y0 = Math.floor((lo - pad) / 10) * 10, y1 = Math.ceil((hi + pad) / 10) * 10;
  chart($('cProf'), { x0: 0, x1: P.L, y0: y0, y1: y1, xlab: 'Station, km', ylab: 'Level, m', xfmt: function (v) { return Math.round(v / 100) / 10; },
    series: [{ x: ST.x, y: zs, cls: 'yc-ground', fill: y0 }, { x: ST.x, y: hs, cls: 'yc-hgl' }],
    marks: ST.summits.map(function (s) { return { x: s.s, y: s.z, cls: 'yc-sum2', r: 4, label: sta(s.s) }; }).map(function (m) { m.label = '<tspan class="yc-mk2">' + m.label + '</tspan>'; return m; }) });
  legend($('lProf'), [['lg-pipe', 'pipe'], ['lg-hgl', 'hydraulic grade line, running']]);
}
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

/* ---------------- predict, then reveal ---------------- */
var guess = null, revealed = false, drag = -1, PC;
function guessKey() { return JSON.stringify(main.prof) + main.dn + main.a + main.q; }
function loadGuess() {
  try { var g = JSON.parse(localStorage.getItem(GUESS)); if (g && g.k === guessKey()) { guess = g.y; revealed = g.rev; return; } } catch (e) {}
  guess = main.prof.map(function (r) { return Math.round(pAt(ST.ps, r[0])); }); revealed = false;
}
function saveGuess() { try { localStorage.setItem(GUESS, JSON.stringify({ k: guessKey(), y: guess, rev: revealed })); } catch (e) {} }
function predYRange() { var top = Math.max.apply(null, ST.ps) + 15; return [-20, Math.ceil(top / 10) * 10]; }
function drawPredict() {
  var yr = predYRange(), base = R.trip;
  var series = [{ x: ST.x, y: ST.ps, cls: 'yc-steady' }];
  if (revealed && base) series.push({ x: base.x, y: base.pmin.map(function (p) { return Math.max(p, HV); }), cls: 'yc-min', fill: yr[0] });
  series.push({ x: main.prof.map(function (r) { return r[0]; }), y: guess, cls: 'yc-guess' });
  PC = chart($('cPredict'), { x0: 0, x1: P.L, y0: yr[0], y1: yr[1], xlab: 'Station, km', ylab: 'Lowest pressure head, m', xfmt: function (v) { return Math.round(v / 100) / 10; },
    hlines: [{ y: 0, cls: 'yc-zero', label: 'atmospheric' }, { y: HV, cls: 'yc-vap', label: 'vapour', below: true }], series: series });
  var hs = main.prof.map(function (r, i) {
    var cx = PC.X(r[0]), cy = PC.Y(Math.max(yr[0], Math.min(yr[1], guess[i])));
    return '<g class="yc-h" data-i="' + i + '" tabindex="0" role="slider" aria-label="Your guess at ' + sta(r[0]).replace('&nbsp;', ' ') + '" aria-valuenow="' + Math.round(guess[i]) + '" aria-valuemin="' + yr[0] + '" aria-valuemax="' + yr[1] + '"><circle cx="' + cx.toFixed(1) + '" cy="' + cy.toFixed(1) + '" r="13" class="yc-hit"/><circle cx="' + cx.toFixed(1) + '" cy="' + cy.toFixed(1) + '" r="6" class="yc-dot"/></g>';
  }).join('');
  $('cPredict').insertAdjacentHTML('beforeend', revealed ? hs.replace(/class="yc-h"/g, 'class="yc-h done"') : hs);
  legend($('lPredict'), [['lg-steady', 'pressure head while running'], ['lg-guess', 'your guess']].concat(revealed ? [['lg-min', 'lowest pressure, computed']] : []));
}
function bindPredict() {
  var svg = $('cPredict');
  var pt = function (e) { var r = svg.getBoundingClientRect(), sc = PC.H / r.height; return ((e.touches ? e.touches[0].clientY : e.clientY) - r.top) * sc; };
  var set = function (i, y) { var yr = predYRange(); guess[i] = Math.round(Math.max(yr[0], Math.min(yr[1], y))); drawPredict(); };
  svg.addEventListener('pointerdown', function (e) { if (revealed) return; var g = e.target.closest('.yc-h'); if (!g) return; drag = +g.getAttribute('data-i'); svg.setPointerCapture(e.pointerId); e.preventDefault(); });
  svg.addEventListener('pointermove', function (e) { if (drag < 0) return; set(drag, PC.iy(pt(e))); });
  var end = function () { if (drag >= 0) { drag = -1; saveGuess(); } };
  svg.addEventListener('pointerup', end); svg.addEventListener('pointercancel', end);
  svg.addEventListener('keydown', function (e) { var g = e.target.closest('.yc-h'); if (!g || revealed) return; var i = +g.getAttribute('data-i'), d = e.key === 'ArrowUp' ? 2 : e.key === 'ArrowDown' ? -2 : 0; if (!d) return; e.preventDefault(); set(i, guess[i] + d); saveGuess(); var n = svg.querySelector('.yc-h[data-i="' + i + '"]'); if (n) n.focus(); });
  $('bReveal').onclick = function () { if (!R.trip) return; revealed = true; saveGuess(); drawPredict(); textReveal(); $('bReveal').hidden = true; $('bAgain').hidden = false; };
  $('bAgain').onclick = function () { revealed = false; guess = main.prof.map(function (r) { return Math.round(pAt(ST.ps, r[0])); }); saveGuess(); drawPredict(); T('tReveal', ''); $('bReveal').hidden = false; $('bAgain').hidden = true; };
}
function textReveal() {
  var r = R.trip; if (!r || !revealed) { T('tReveal', ''); return; }
  var pr = main.prof, tru = pr.map(function (q) { return Math.max(HV, pAt(r.pmin, q[0])); });
  var d = guess.map(function (g, i) { return g - tru[i]; }), bias = d.reduce(function (a, b) { return a + b; }, 0) / d.length;
  var mae = d.reduce(function (a, b) { return a + Math.abs(b); }, 0) / d.length;
  var gi = 0, ti = 0; for (var i = 1; i < pr.length; i++) { if (guess[i] < guess[gi]) gi = i; if (tru[i] < tru[ti]) ti = i; }
  var vap = pr.map(function (q, i) { return tru[i] <= HV + 0.05; }), vapPts = vap.filter(Boolean).length;
  var kept = pr.filter(function (q, i) { return vap[i] && guess[i] >= 0; }).length;
  var worstSet = pr.map(function (q, i) { return tru[i] <= tru[ti] + 0.5; });
  var out = [];
  out.push('<p class="yp-score"><b>' + (mae < 5 ? 'Close.' : mae < 15 ? 'Not far.' : 'Off by a long way.') + '</b> Your line was ' + n1(mae) + '&nbsp;m from the computed one on average, and ' + (bias > 0 ? 'above it' : 'below it') + ' by ' + n1(Math.abs(bias)) + '&nbsp;m overall.</p>');
  if (bias > 8) out.push('<p>You expected the line to hold up better than it does, which is the usual first guess. The steady pressure looks generous, but the drop the stopping column makes is aV/g, ' + n0(ST.dHj) + '&nbsp;m on this main, and the pressure head is only what is left after it. The pressure a pump trip removes has nothing to do with how much pressure the line had while running.</p>');
  if (bias < -8) out.push('<p>You expected more than happens. The full aV/g of ' + n0(ST.dHj) + '&nbsp;m only arrives where the flow stops at once. Away from the pump the wave is met by the reflection from the reservoir, which returns after ' + n1(ST.tw) + '&nbsp;s at the far end and much sooner near it, and the pump&rsquo;s ' + n1(ST.Tm) + '&nbsp;s rundown takes the edge off the first drop.</p>');
  if (!worstSet[gi]) out.push('<p>You put the worst point at ' + sta(pr[gi][0]) + '; the computed worst is at ' + pr.filter(function (q, i) { return worstSet[i]; }).map(function (q) { return sta(q[0]); }).join(' and ') + '. Pressure head is the head less the pipe level, so the same drop in head bites hardest where the pipe is highest: on a downsurge a main fails first at its summits.</p>');
  if (kept) out.push('<p>At ' + vapPts + ' of the ' + pr.length + ' points the line reaches vapour pressure, and your line kept ' + (kept === vapPts ? (kept === 1 ? 'it' : 'all of them') : kept) + ' at or above atmospheric. Below ' + n1(HV) + '&nbsp;m water boils at ambient temperature: the column separates and a vapour cavity opens. The danger comes later, when the columns rejoin.</p>');
  if (out.length === 1) out.push('<p>You read this main well. The rest of the page tells you what that downsurge does when the columns come back together.</p>');
  T('tReveal', out.join(''));
}

/* ---------------- what happens ---------------- */
function peakText(r) { return r.peak2 && Math.abs(r.peak2 - r.max) > 0.5 ? n0(Math.min(r.max, r.peak2)) + '&ndash;' + n0(Math.max(r.max, r.peak2)) + '&nbsp;m' : n0(r.max) + '&nbsp;m'; }
function hiOf(r) { return r.peak2 ? Math.max(r.max, r.peak2) : r.max; }
function verdict(r) {
  var low = r.min, hi = hiOf(r), A = main.allow;
  var cav = r.cav > 1e-3;
  var lowOk = low >= 3 - 1e-9, hiOk = hi <= A;
  return { cav: cav, lowOk: lowOk, hiOk: hiOk, ok: lowOk && hiOk && !(r.vessel && r.vessel.emptied), cls: (lowOk && hiOk) ? 'good' : (cav || !hiOk) ? 'bad' : 'warn' };
}
function textResult() {
  var r = R.trip; if (!r) return;
  var v = verdict(r), sm = ST.summits, low = Math.max(HV, r.min);
  var tot = r.cav_sum, at = r.cav_at;
  T('tResult', (v.cav
    ? 'After the trip the pressure at the pump falls to ' + n1(Math.max(HV, r.pmin[0])) + '&nbsp;m, and the line reaches <strong>vapour pressure</strong>. The largest cavity opens at ' + sta(at) + ' and grows to <strong>' + vol(r.cav) + '</strong>; the cavities along the line hold ' + vol(tot) + ' together. ' +
      'When the reflected wave pushes the columns back together, they meet at speed, and the highest pressure on the line reaches <strong>' + peakText(r) + '</strong> at ' + sta(r.max_at) + '. ' +
      (r.peak2 ? (Math.abs(r.peak2 - r.max) > 0.5 ? 'The collapse peak is given as a range: it comes from two grids, ' + S.nReaches(P.L) + ' and ' + 2 * S.nReaches(P.L) + ' reaches, and a vapour-cavity model is sensitive to the grid. Read the order of size, not the last metre.' : 'Two grids, ' + S.nReaches(P.L) + ' and ' + 2 * S.nReaches(P.L) + ' reaches, give the same peak to within half a metre, so it is a property of the main rather than of the grid.') : '')
    : 'After the trip the lowest pressure on the line is <strong>' + n1(low) + '&nbsp;m</strong>, at ' + sta(r.min_at) + ', and the line stays above vapour pressure. The highest pressure is <strong>' + n0(r.max) + '&nbsp;m</strong>, at ' + sta(r.max_at) + '.'));
  var items = [];
  items.push((v.lowOk ? '<b class="ok">Holds</b>' : '<b class="no">Fails</b>') + ' the lowest-pressure test: ' + n1(low) + '&nbsp;m against +3&nbsp;m.');
  items.push((v.hiOk ? '<b class="ok">Holds</b>' : '<b class="no">Fails</b>') + ' the allowable pressure: ' + (r.peak2 ? 'up to ' + n0(hiOf(r)) : n0(r.max)) + '&nbsp;m against ' + n0(main.allow) + '&nbsp;m.');
  T('tVerdict', '<span class="lbl">Unprotected, your main ' + (v.ok ? 'passes' : 'needs protection') + '</span><ul>' + items.map(function (i) { return '<li>' + i + '</li>'; }).join('') + '</ul>');
  $('tVerdict').className = 'callout ' + (v.ok ? 'green' : v.cls === 'bad' ? 'warn' : 'key');
  var y0 = -20, y1 = Math.ceil(Math.max(main.allow, hiOf(r), Math.max.apply(null, ST.ps)) / 20) * 20 + 10;
  chart($('cEnv'), { x0: 0, x1: P.L, y0: y0, y1: y1, xlab: 'Station, km', ylab: 'Pressure head, m', xfmt: function (x) { return Math.round(x / 100) / 10; },
    hlines: [{ y: main.allow, cls: 'yc-allow', label: 'allowable ' + n0(main.allow) + ' m' }, { y: 0, cls: 'yc-zero', label: 'atmospheric' }, { y: HV, cls: 'yc-vap', label: 'vapour', below: true }],
    series: [{ x: r.x, y: r.pmax, cls: 'yc-max' }, { x: ST.x, y: ST.ps, cls: 'yc-steady' }, { x: r.x, y: r.pmin.map(function (p) { return Math.max(p, HV); }), cls: 'yc-min', fill: y0 }],
    marks: v.cav ? [{ x: at, y: HV, cls: 'yc-cav', r: 5, label: 'largest cavity' }] : [] });
  legend($('lEnv'), [['lg-max', 'highest pressure'], ['lg-steady', 'running'], ['lg-min', 'lowest pressure']]);
}

/* ---------------- hear it ---------------- */
var actx = null, playing = null;
function drawHist(tPlay) {
  var r = R.trip; if (!r) return;
  var h = r.hist, w = ST.watch, ser = [{ x: h.t, y: h.p[0].map(function (p) { return Math.max(p, HV); }), cls: 'yc-pump' }];
  if (w.length > 1) ser.push({ x: h.t, y: h.p[1].map(function (p) { return Math.max(p, HV); }), cls: 'yc-sumline' });
  var all = h.p[0].concat(h.p[1] || []), y1 = Math.ceil(Math.max.apply(null, all) / 20) * 20 + 10;
  var extra = '';
  var c = chart($('cHist'), { x0: 0, x1: h.t[h.t.length - 1], y0: -20, y1: y1, xlab: 'Time after the trip, s', ylab: 'Pressure head, m', hlines: [{ y: HV, cls: 'yc-vap', label: 'vapour', below: true }], series: ser });
  if (tPlay != null) { var X = c.X(tPlay); $('cHist').insertAdjacentHTML('beforeend', '<line class="yc-play" x1="' + X.toFixed(1) + '" x2="' + X.toFixed(1) + '" y1="' + c.mt + '" y2="' + (c.H - c.mb) + '"/>'); }
  legend($('lHist'), [['lg-pump', 'at the pump']].concat(w.length > 1 ? [['lg-sum', 'at the summit, ' + sta(ST.summits[0].s).replace('&nbsp;', ' ')]] : []));
}
function sound() {
  var r = R.trip; if (!r) return;
  if (playing) { playing.stop(); return; }
  actx = actx || new (window.AudioContext || window.webkitAudioContext)();
  var h = r.hist, n = h.t.length, dur = 10, sr = actx.sampleRate, len = Math.round(dur * sr);
  var buf = actx.createBuffer(1, len, sr), d = buf.getChannelData(0);
  var pk = h.p[h.p.length > 1 ? 1 : 0], pmn = HV, pmx = Math.max.apply(null, h.p[0].concat(pk));
  var cs = h.cav, cmax = Math.max.apply(null, cs) || 1;
  var bursts = [];
  for (var i = 1; i < n; i++) if (cs[i - 1] > 0.02 * cmax && cs[i] < 0.5 * cs[i - 1]) bursts.push({ k: i, a: Math.min(1, (cs[i - 1] - cs[i]) / cmax * 3 + 0.25) });
  var ph = 0, seed = 7;
  var rnd = function () { seed = (seed * 16807) % 2147483647; return seed / 2147483647 * 2 - 1; };
  for (var s = 0; s < len; s++) {
    var u = s / len * (n - 1), k = Math.floor(u), f = u - k, k2 = Math.min(n - 1, k + 1);
    var p = Math.max(pmn, pk[k] + (pk[k2] - pk[k]) * f), q0 = Math.max(pmn, h.p[0][k] + (h.p[0][k2] - h.p[0][k]) * f);
    var x = (p - pmn) / Math.max(1, pmx - pmn), fr = 70 * Math.pow(6, x);
    ph += 2 * Math.PI * fr / sr;
    var amp = 0.16 + 0.22 * Math.min(1, Math.abs(q0 - pmn) / Math.max(1, pmx - pmn));
    d[s] = amp * Math.sin(ph) + 0.05 * Math.sin(2 * ph);
    if (s < 0.05 * sr) d[s] *= s / (0.05 * sr);
    if (len - s < 0.2 * sr) d[s] *= (len - s) / (0.2 * sr);
  }
  bursts.forEach(function (b) { var s0 = Math.round(b.k / (n - 1) * len), L = Math.round(0.18 * sr); for (var j = 0; j < L && s0 + j < len; j++) { var e = Math.exp(-j / (0.025 * sr)); d[s0 + j] += 0.9 * b.a * e * (rnd() * 0.75 + 0.25 * Math.sin(j / sr * 2 * Math.PI * 55)); } });
  for (var z = 0; z < len; z++) d[z] = Math.max(-1, Math.min(1, d[z]));
  var src = actx.createBufferSource(); src.buffer = buf; src.connect(actx.destination);
  var t0 = actx.currentTime, Tend = h.t[n - 1], raf;
  var tick = function () { var e = (actx.currentTime - t0) / dur; if (e >= 1) return; drawHist(e * Tend); raf = requestAnimationFrame(tick); };
  src.onended = function () { cancelAnimationFrame(raf); playing = null; $('bHear').textContent = 'Play your main'; drawHist(null); };
  src.start(); playing = src; $('bHear').textContent = 'Stop'; tick();
  T('tHear', 'Played ' + n0(Tend / dur) + ' times faster than real time. The tone follows the pressure ' + (ST.watch.length > 1 ? 'at the summit' : 'at the pump') + ': it drops as the wave arrives and rises as the line refills. ' +
    (bursts.length ? 'Each crack is a vapour cavity collapsing: you should hear ' + bursts.length + '.' : 'No cracks: no cavity collapses on this main.'));
}

/* ---------------- protection ---------------- */
function vesselCase(V, pre, extra) { return Object.assign({ T: ST.T, watch: ST.watch, vessel: [V, pre] }, extra || {}); }
function airCase(extra) { var d = ST.av; return Object.assign({ T: ST.T, watch: ST.watch, air: ST.summits.map(function (s) { return [s.s, d[0] / 1000, d[1] / 1000]; }) }, extra || {}); }
function findVessel(g, withAir) {
  /* smallest bladder vessel that keeps every point at +3 m or more, the gas below 85 % and the peak under the allowable;
     tried with the gas filling 40 %, 30 % and 50 % of the vessel while running, keeping the smallest */
  var VMAX = 600, HM = ST.h_m0 - ST.z[0];
  var ok = function (r, V) { return r.min >= 3 && !r.vessel.emptied && r.vessel.maxGas <= 0.85 * V && r.max <= main.allow; };
  var preOf = function (fr) { return Math.max(1, fr * (HM + HB) - HB); };
  var best = null;
  var tryFrac = function (fr) {
    var pre = preOf(fr), hiV = best ? 0.85 * best.V : VMAX;
    if (hiV < 2) return Promise.resolve();
    var vc = function (V) { var c = vesselCase(V, pre); if (withAir) c.air = airCase().air; return c; };
    return job(P, vc(hiV)).then(function (r) {
      if (g !== gen || !ok(r, hiV)) return;
      var lo = Math.log(2), hi = Math.log(hiV), bestV = hiV, bestR = r, i = 0;
      var step = function () {
        if (g !== gen) return;
        if (i++ >= 6) { var V = Math.ceil(bestV / 5) * 5; return job(P, vc(V)).then(function (rr) { if (g !== gen) return; best = ok(rr, V) ? { V: V, pre: pre, fr: fr, r: rr } : { V: bestV, pre: pre, fr: fr, r: bestR }; }); }
        var V = Math.exp(0.5 * (lo + hi));
        return job(P, vc(V)).then(function (rr) { if (ok(rr, V)) { hi = Math.log(V); bestV = V; bestR = rr; } else lo = Math.log(V); return step(); });
      };
      return step();
    });
  };
  return tryFrac(0.4).then(function () { return tryFrac(0.3); }).then(function () { return tryFrac(0.5); }).then(function () {
    if (g !== gen) return null;
    return best || { none: true };
  });
}
function textProtect() {
  var vf = R.vessel, ar = R.air, sm = ST.summits, d = ST.av, out = [];
  if (vf) {
    if (vf.none) out.push('<p><strong>A vessel alone is not practical here.</strong> Even 600&nbsp;m&sup3; at the pump, at any of the three pre-charges, does not keep every point at +3&nbsp;m or more with the gas below 85&nbsp;% and the peak under the allowable. The downsurge has to be met along the line as well.</p>');
    else out.push('<p><strong>A vessel at the pump: about ' + n0(vf.V) + '&nbsp;m&sup3;.</strong> That is the smallest bladder vessel that keeps every point at or above +3&nbsp;m, keeps the gas below 85&nbsp;% of the vessel and stays under the allowable pressure, with the pre-charge chosen from three: ' + n0(vf.pre) + '&nbsp;m, so that gas fills ' + n0(100 * vf.fr) + '&nbsp;% of the vessel while the pump runs. The lowest pressure is then ' + n1(vf.r.min) + '&nbsp;m, at ' + sta(vf.r.min_at) + ', and the gas grows to ' + n0(vf.r.vessel.maxGas) + '&nbsp;m&sup3;.</p>');
  } else out.push('<p class="yp-wait">Sizing a vessel for your main&hellip;</p>');
  if (sm.length) {
    if (ar) { var va = verdict(ar);
      out.push('<p><strong>Air valves alone</strong>, double-acting, DN' + d[0] + ' in and DN' + d[1] + ' out, at ' + (sm.length === 1 ? 'the summit' : 'the ' + sm.length + ' summits') + ': the lowest pressure is ' + n1(Math.max(HV, ar.min)) + '&nbsp;m and the highest ' + peakText(ar) + '. ' +
        (va.ok ? 'That passes both tests on its own.' : va.cav ? 'They hold the summits near atmospheric, but the line between still reaches vapour, so they are a partner to a vessel rather than a replacement.' : 'They help, but do not pass both tests on their own.') + '</p>'); }
    else out.push('<p class="yp-wait">Running air valves at the summits&hellip;</p>');
  } else out.push('<p>Your main has no summit, so air valves have nowhere useful to go; the protection has to come from the pump end.</p>');
  var vb = R.vesselAir;
  if (vb) out.push(vb.none ? '<p><strong>Both together</strong> still fall short: even 600&nbsp;m&sup3; with air valves at every summit leaves part of the line below +3&nbsp;m or over the allowable. A main like this needs a one-way surge tank at the summit, a different route, or a full study of the options.</p>'
    : '<p><strong>Both together: a vessel of about ' + n0(vb.V) + '&nbsp;m&sup3;</strong>, pre-charged to ' + n0(vb.pre) + '&nbsp;m, with the air valves at the summits. The air valves hold the high points, the vessel holds the rest, and the lowest pressure is ' + n1(vb.r.min) + '&nbsp;m.' + (vb.r.cav > 1e-3 ? ' A small cavity of ' + vol(vb.r.cav) + ' still forms.' : '') + '</p>');
  T('tProtect', out.join(''));
}

/* your design */
var design = null;
function designCase(extra) {
  var c = { T: ST.T, watch: ST.watch };
  if (design.V > 0) c.vessel = [design.V, design.pre];
  if (design.air && ST.summits.length) c.air = ST.summits.map(function (s) { return [s.s, ST.av[0] / 1000, ST.av[1] / 1000]; });
  return Object.assign(c, extra || {});
}
function designDefaults() {
  var vf = R.vessel && !R.vessel.none ? R.vessel : (R.vesselAir && !R.vesselAir.none ? R.vesselAir : null);
  design = { V: vf ? Math.min(800, Math.ceil(vf.V * 1.2 / 5) * 5) : 200, pre: Math.round(vf ? vf.pre : ST.pre), air: !!(R.vessel && R.vessel.none && ST.summits.length) };
  $('dV').value = design.V; $('dPre').value = design.pre; $('dAir').checked = design.air; $('dAir').disabled = !ST.summits.length;
  $('dPre').max = Math.max(20, Math.round(ST.h_m0 - ST.z[0])); labelsDesign();
}
function labelsDesign() { scenButtons(); $('vV').innerHTML = design.V ? n0(design.V) + '&nbsp;m&sup3;' : 'none'; $('vPre').innerHTML = n0(design.pre) + '&nbsp;m'; }
function runDesign() {
  var g = gen; T('tDesign', '<span class="yp-wait">Running&hellip;</span>');
  job(P, designCase()).then(function (r) { if (g !== gen) return; R.design = r; var v = verdict(r);
    T('tDesign', '<b class="' + (v.ok ? 'ok' : 'no') + '">' + (v.ok ? 'Passes' : 'Fails') + '</b> Lowest ' + n1(Math.max(HV, r.min)) + '&nbsp;m at ' + sta(r.min_at) + ', highest ' + peakText(r) + (r.vessel ? ', gas ' + n0(r.vessel.gas0) + ' to ' + n0(r.vessel.maxGas) + '&nbsp;m&sup3;' + (r.vessel.emptied ? ' (the bladder empties)' : '') : '') + (r.cav > 1e-3 ? ', cavity ' + vol(r.cav) : '') + '.');
  });
}

/* ---------------- break it ---------------- */
var SCEN = [
  { id: 'trip', name: 'Power failure', why: 'every pump trips at once', c: function () { return designCase(); } },
  { id: 'iso', name: 'Power failure, vessel isolated', why: 'it is out for inspection', c: function () { var c = designCase(); delete c.vessel; return c; } },
  { id: 'gas', name: 'Power failure, half the pre-charge lost', why: 'nobody topped it up', c: function () { var c = designCase(); if (c.vessel) c.vessel = [c.vessel[0], (c.vessel[1] + HB) / 2 - HB]; return c; } },
  { id: 'stuck', name: 'Power failure, top air valve stuck shut', why: 'its isolating valve was left closed', c: function () { var c = designCase(); if (c.air) c.air = c.air.slice(1); if (c.air && !c.air.length) delete c.air; return c; } },
  { id: 'slam', name: 'End valve shut in 15 s', why: 'pump running, actuator fault', c: function () { return designCase({ pump: 'run', valve: 15 }); } },
  { id: 'ramp', name: 'Drive stops over 20 s', why: 'a short soft-stop ramp', c: function () { return designCase({ pump: 'ramp', ramp_T: 20 }); } }
];
var tried = {};
function applies(s) { if (!design) return false; if (s.id === 'iso' || s.id === 'gas') return design.V > 0; if (s.id === 'stuck') return design.air && ST.summits.length > 0; return true; }
function scenButtons() { SCEN.forEach(function (s) { var b = document.querySelector('[data-scen="' + s.id + '"]'); if (b) { b.disabled = !applies(s); b.title = b.disabled ? 'Your design has no ' + (s.id === 'stuck' ? 'air valves' : 'vessel') : ''; } }); }
function sev(r) { /* metres outside the limits, plus 10 per m3 of vapour */ return Math.max(0, 3 - Math.max(HV, r.min)) + Math.max(0, hiOf(r) - main.allow) + (r.vessel && r.vessel.emptied ? 20 : 0) + 10 * r.cav; }
function runScen(s) {
  var g = gen, btn = document.querySelector('[data-scen="' + s.id + '"]'); if (btn) btn.classList.add('run');
  return job(P, s.c()).then(function (r) { if (g !== gen) return; if (btn) btn.classList.remove('run'); tried[s.id] = r; tableBreak(); });
}
function tableBreak() {
  var ids = Object.keys(tried); if (!ids.length) { T('tBreak', ''); return; }
  var worst = ids.slice().sort(function (a, b) { return sev(tried[b]) - sev(tried[a]); })[0];
  var rows = SCEN.filter(function (s) { return tried[s.id]; }).map(function (s) { var r = tried[s.id], v = verdict(r);
    return '<tr' + (s.id === worst && !v.ok ? ' class="worst"' : '') + '><td>' + s.name + '<small>' + s.why + '</small></td><td class="num">' + n1(Math.max(HV, r.min)) + '</td><td class="num">' + peakText(r).replace('&nbsp;m', '') + '</td><td class="num">' + (r.cav > 1e-3 ? vol(r.cav) : '&ndash;') + '</td><td><span class="badge ' + (v.ok ? 'good' : 'bad') + '">' + (v.ok ? 'holds' : 'fails') + '</span></td></tr>'; });
  T('tBreak', '<table><caption>Your design against the scenarios you have tried</caption><thead><tr><th>Scenario</th><th class="num">Lowest (m)</th><th class="num">Highest (m)</th><th class="num">Cavity</th><th>Result</th></tr></thead><tbody>' + rows.join('') + '</tbody></table>');
  var w = tried[worst], vw = verdict(w), s = SCEN.filter(function (x) { return x.id === worst; })[0];
  T('tWorst', vw.ok ? 'Your design held every scenario you tried. Try the others, or make the design smaller until something gives.' :
    'The worst you have found: <strong>' + s.name.toLowerCase() + '</strong> (' + s.why + '). ' + (w.cav > 1e-3 ? 'The line reaches vapour and ' : '') + 'the result is ' + n1(Math.max(HV, w.min)) + '&nbsp;m lowest and ' + peakText(w) + ' highest. A surge study that ran only the design case would not have shown it.');
}

/* ---------------- the screening sheet ---------------- */
function sheet() {
  var m = main, r = R.trip, v = r ? verdict(r) : null, vf = R.vessel, today = new Date().toISOString().slice(0, 10);
  var rows = [['Profile', m.prof.map(function (q) { return sta(q[0]) + ': ' + n1(q[1]) + ' m'; }).join('; ')], ['Pipe', 'DN' + n0(m.dn) + ' ' + matProse(m) + ', wave speed ' + n0(m.a) + ' m/s, roughness ' + m.eps + ' mm'],
    ['Pump', 'duty ' + n0(m.q) + ' L/s at ' + n1(m.hd) + ' m, ' + n0(m.rpm) + ' rpm, ' + n0(m.eff) + ' %, inertia ' + n1(P.inertia) + ' kg·m²'], ['Levels', 'sump ' + n1(m.sump) + ' m, delivery ' + n1(m.res) + ' m'], ['Allowable', n0(m.allow) + ' m']];
  var res = [['Running flow', n0(ST.q0 * 1000) + ' L/s, ' + n2(ST.v0) + ' m/s'], ['aV/g and 2L/a', n0(ST.dHj) + ' m, ' + n1(ST.tw) + ' s']];
  if (r) res.push(['Unprotected trip', 'lowest ' + n1(Math.max(HV, r.min)) + ' m at ' + sta(r.min_at) + ', highest ' + peakText(r) + (r.cav > 1e-3 ? ', largest cavity ' + vol(r.cav) + ' at ' + sta(r.cav_at) : '')]);
  if (vf) res.push(['Vessel alone', vf.none ? 'not practical up to 600 m³' : 'about ' + n0(vf.V) + ' m³, pre-charge ' + n0(vf.pre) + ' m']);
  if (R.vesselAir) res.push(['Vessel with air valves', R.vesselAir.none ? 'not enough up to 600 m³' : 'about ' + n0(R.vesselAir.V) + ' m³, pre-charge ' + n0(R.vesselAir.pre) + ' m']);
  if (R.air) res.push(['Air valves alone', 'lowest ' + n1(Math.max(HV, R.air.min)) + ' m, highest ' + peakText(R.air)]);
  var ids = Object.keys(tried); if (ids.length) { var worst = ids.sort(function (a, b) { return sev(tried[b]) - sev(tried[a]); })[0]; var s = SCEN.filter(function (x) { return x.id === worst; })[0]; res.push(['Worst scenario found', s.name + ': lowest ' + n1(Math.max(HV, tried[worst].min)) + ' m, highest ' + peakText(tried[worst])]); }
  var tbl = function (a) { return '<table>' + a.map(function (q) { return '<tr><th>' + q[0] + '</th><td>' + q[1] + '</td></tr>'; }).join('') + '</table>'; };
  $('ypSheet').innerHTML = '<div class="sh-head"><div><b>Surge screening</b><span>' + esc(m.name || 'Pipeline') + '</span></div><div>abokhatwa.com &middot; ' + today + '</div></div>' +
    '<h3>Pipeline</h3>' + tbl(rows) + '<h3>Results</h3>' + tbl(res) + '<div class="sh-chart">' + $('cEnv').outerHTML.replace('id="cEnv"', '') + '</div>' +
    '<p class="sh-verdict">' + (v ? (v.ok ? 'Unprotected, the main passes both tests.' : 'Unprotected, the main needs surge protection.') : '') + '</p>' +
    '<p class="sh-note">A screening on a single-bore model with one pump station, quasi-steady friction, an ideal check valve and discrete vapour cavities. It shows whether a main needs a surge study and what kind of protection it points to. It is not a design: a full study with the real pump data, valves, branches and operating cases must follow. Computed in the reader&rsquo;s browser; nothing was sent anywhere.</p>';
  window.print();
}

/* ---------------- refresh everything ---------------- */
function progress(msg) { var e = $('ypRun'); e.hidden = !msg; e.textContent = msg || ''; }
function refresh() {
  gen++; var g = gen; R = {}; tried = {};
  steadyNow(); cardSummary(); textSteady(); drawProfile(); loadGuess(); drawPredict();
  T('tResult', '<span class="yp-wait">Running the power failure&hellip;</span>'); T('tVerdict', ''); T('tReveal', ''); T('tProtect', ''); T('tBreak', ''); T('tWorst', ''); T('tHear', '');
  $('bReveal').hidden = revealed; $('bAgain').hidden = !revealed; $('bReveal').disabled = true;
  progress('Running the power failure');
  var base = { T: ST.T, watch: ST.watch };
  job(P, base).then(function (r) {
    if (g !== gen) return;
    R.trip = r; $('bReveal').disabled = false;
    if (revealed) { drawPredict(); textReveal(); }
    drawHist(null); textResult();
    if (r.cav > 1e-3) { progress('Checking the collapse peak on a finer grid'); return job(P, Object.assign({}, base, { N: 2 * S.nReaches(P.L) })).then(function (r2) { if (g !== gen) return; r.peak2 = r2.max; textResult(); }); }
  }).then(function () {
    if (g !== gen) return; progress('Sizing a vessel'); textProtect();
    return findVessel(g).then(function (vf) { if (g !== gen || !vf) return; R.vessel = vf; textProtect();
      if (vf.none && ST.summits.length) { progress('Sizing a vessel with air valves at the summits'); return findVessel(g, true).then(function (vb) { if (g !== gen || !vb) return; R.vesselAir = vb; textProtect(); }); } });
  }).then(function () {
    if (g !== gen) return;
    if (!ST.summits.length) return;
    progress('Running air valves at the summits');
    return job(P, airCase()).then(function (r) { if (g !== gen) return; R.air = r;
      if (r.cav > 1e-3) return job(P, airCase({ N: 2 * S.nReaches(P.L) })).then(function (r2) { if (g !== gen) return; r.peak2 = r2.max; });
    }).then(function () { if (g === gen) textProtect(); });
  }).then(function () {
    if (g !== gen) return; designDefaults(); runDesign(); progress('');
  }).catch(function (e) { progress('Something went wrong: ' + e); });
}

/* ---------------- wiring ---------------- */
function init() {
  bindEditor(); bindPredict();
  $('bHear').onclick = sound;
  ['dV', 'dPre'].forEach(function (id) { $(id).addEventListener('input', function () { design.V = +$('dV').value; design.pre = +$('dPre').value; labelsDesign(); }); $(id).addEventListener('change', function () { tried = {}; tableBreak(); runDesign(); }); });
  $('dAir').onchange = function () { design.air = this.checked; tried = {}; tableBreak(); runDesign(); };
  $('ypScen').innerHTML = SCEN.map(function (s) { return '<button type="button" class="yp-scen" data-scen="' + s.id + '"><b>' + s.name + '</b><span>' + s.why + '</span></button>'; }).join('') + '<button type="button" class="yp-scen all" data-scen="all"><b>Run them all</b><span>and find the worst</span></button>';
  $('ypScen').onclick = function (e) { var b = e.target.closest('[data-scen]'); if (!b || !design) return; var id = b.getAttribute('data-scen');
    if (id === 'all') { SCEN.filter(applies).reduce(function (p, s) { return p.then(function () { return runScen(s); }); }, Promise.resolve()); } else runScen(SCEN.filter(function (s) { return s.id === id; })[0]); };
  $('bSheet').onclick = sheet;
  var rz, lastW = innerWidth; window.addEventListener('resize', function () { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rz); rz = setTimeout(function () { profSketch($('ypCardSketch'), main); if (!ST) return; drawProfile(); drawPredict(); if (R.trip) { textResult(); drawHist(null); } }, 150); });
  refresh();
  window.__yp = { R: function () { return R; }, ST: function () { return ST; }, P: function () { return P; }, main: function () { return main; } };
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
