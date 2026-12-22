/* yourpipe-core.js: the reader's pipeline, shared by the "your pipeline" articles.
   Kept only in this browser (localStorage key yp-main-v1); nothing is sent anywhere.
   Needs yourpipe-solver.js first. A page sets YP.onChange(fn) and calls YP.bindEditor() and YP.cardSummary(). */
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

/* ---------------- the pipeline card ---------------- */
function cardSummary() {
  var L = main.prof[main.prof.length - 1][0], sm = summits(main), q0 = S.run(toP(main), { T: 1e-6 }).q0;
  $('ypName').textContent = main.name || 'Your pipeline';
  $('ypChips').innerHTML = [
    [km(L) + ' km', 'length'], ['DN' + n0(main.dn), matName(main)], [n0(q0 * 1000) + ' L/s', 'running flow'],
    [n0(main.a) + ' m/s', 'wave speed'], [sm.length + (sm.length === 1 ? ' summit' : ' summits'), sm.length ? 'highest ' + sta(sm[0].s) : 'rising throughout'],
    [n0(main.allow) + ' m', 'allowable']
  ].map(function (c) { return '<div><b>' + c[0] + '</b><span>' + c[1] + '</span></div>'; }).join('');
  $('ypOwn').hidden = isDefault();
  if (!$('ypProjLink') && !$('mpTable')) { var pl = document.createElement('a'); pl.id = 'ypProjLink'; pl.className = 'yp-link'; pl.href = 'my-project.html'; pl.textContent = 'My Project: full report'; document.querySelector('.yp-card-btns').appendChild(pl); }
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
  $('ypReset').onclick = function () { main = JSON.parse(JSON.stringify(DEF)); save(); closeEditor(); onChange(main); };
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
  f.onsubmit = function (e) { e.preventDefault(); var m = readEditor(); if (validate(m).e.length) return; if (m.inertiaAuto) m.inertia = 0; main = m; save(); closeEditor(); onChange(main); $('yp-start').scrollIntoView({ behavior: 'smooth' }); };
  var sel = f.mat; sel.innerHTML = MATERIALS.map(function (r) { return '<option value="' + r[0] + '">' + r[1] + (r[2] ? ' (' + r[2] + ' m/s)' : '') + '</option>'; }).join('');
}

function T(id, html) { var e = $(id); if (e) e.innerHTML = html; }
function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
var onChange = function () {};
function printSheet() { var h = document.documentElement; h.classList.add('yp-sheet-mode'); window.addEventListener('afterprint', function off() { h.classList.remove('yp-sheet-mode'); window.removeEventListener('afterprint', off); }); window.print(); }
window.YP = { printSheet: printSheet, $: $, S: S, main: function () { return main; }, save: save, onChange: function (f) { onChange = f; },
  G: G,
  RHO: RHO,
  HB: HB,
  HV: HV,
  KEY: KEY,
  neg: neg,
  n0: n0,
  n1: n1,
  n2: n2,
  km: km,
  sta: sta,
  nb: nb,
  vol: vol,
  MATERIALS: MATERIALS,
  matProse: matProse,
  DEF: DEF,
  STD_DN: STD_DN,
  isDefault: isDefault,
  matName: matName,
  toP: toP,
  needAt: needAt,
  validate: validate,
  summits: summits,
  avSize: avSize,
  job: job,
  chart: chart,
  legend: legend,
  cardSummary: cardSummary,
  profSketch: profSketch,
  openEditor: openEditor,
  closeEditor: closeEditor,
  editLabel: editLabel,
  parseSta: parseSta,
  bindEditor: bindEditor,
  T: T,
  esc: esc
};
})();
