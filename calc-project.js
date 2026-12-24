/* calc-project.js: ties every calculator to the reader's project (my-project.html).
   "Use my project" fills the inputs from the pipeline in yp-main-v1; "Add to my project" keeps the result in yp-calcs-v1. */
(function () {
'use strict';
var get = function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } };
var G9 = 9.80665, BAR = 998.2 * G9 / 1e5;
function project() {
  var m = get('yp-main-v1', null); if (!m || !Array.isArray(m.prof) || m.prof.length < 2) return null;
  var D = m.dn / 1000, A = Math.PI * D * D / 4, q = m.q / 1000, v = q / A, L = m.prof[m.prof.length - 1][0], z0 = m.prof[0][1], re = v * D / 1.004e-6;
  var l = Math.log10(m.eps / 1000 / (3.7 * D) + 5.74 / Math.pow(re, 0.9)), f = 0.25 / (l * l), top = [0, z0];
  m.prof.slice(1, -1).forEach(function (r) { if (r[1] > top[1]) top = r; });
  return { name: m.name || 'my pipeline', Q: m.q * 3.6, D: m.dn, L: L, a: m.a, eps: m.eps, H: m.hd, eff: m.eff, rpm: m.rpm, lift: m.res - m.sump, suc: m.sump - z0, del: m.res - z0,
    v: v, re: re, f: f, hf: f * L / D * v * v / (2 * G9), p0: (m.sump + m.hd - z0) * BAR, allow: m.allow * BAR, top: top, z0: z0, P: 998.2 * G9 * q * m.hd / (m.eff / 100) / 1000 };
}
/* inputs in SI, as the calculators hold them */
var MAP = {
  'calc-pp': function (p) { return { 'pp-Q': p.Q, 'pp-H': p.H, 'pp-ep': p.eff }; },
  'calc-sys': function (p) { return { 'sys-Hs': p.lift, 'sys-H0': 1.25 * p.H, 'sys-Qr': p.Q, 'sys-Hr': p.H, 'sys-hf': p.hf, 'sys-Qd': p.Q }; },
  'calc-pe': function (p) { return { 'pe-Q': p.Q, 'pe-H': p.H, 'pe-ep': p.eff }; },
  'calc-aff': function (p) { return { 'aff-Q1': p.Q, 'aff-H1': p.H, 'aff-P1': p.P, 'aff-N1': p.rpm }; },
  'calc-ns': function (p) { return { 'ns-N': p.rpm, 'ns-Q': p.Q, 'ns-H': p.H }; },
  'calc-hw': function (p) { return { 'hw-Q': p.Q, 'hw-D': p.D, 'hw-L': p.L }; },
  'calc-re': function (p) { return { 're-Q': p.Q, 're-D': p.D }; },
  'calc-ml': function (p) { return { 'ml-V': p.v }; },
  'calc-dw': function (p) { return { 'dw-Q': p.Q, 'dw-D': p.D, 'dw-L': p.L, 'dw-eps': p.eps }; },
  'calc-cw': function (p) { return { 'cw-Re': p.re, 'cw-D': p.D, 'cw-epsv': p.eps }; },
  'calc-th': function (p) { return { 'th-P': p.allow, 'th-D': p.D }; },
  'calc-wh': function (p) { return { 'wh-Q': p.Q, 'wh-D': p.D, 'wh-a': p.a, 'wh-L': p.L, 'wh-p0': p.p0 }; },
  'calc-sv': function (p) { return { 'sv-Q': p.Q, 'sv-D': p.D, 'sv-L': p.L, 'sv-a': p.a, 'sv-eps': p.eps, 'sv-suc': p.suc, 'sv-hs': p.del, 'sv-pmax': p.allow, 'sv-zp': Math.max(0, p.top[1] - p.z0), 'sv-xp': p.top[0] }; },
  'calc-pc': function (p) { return { 'pc-L': p.L, 'pc-a': p.a }; },
  'calc-mi': function (p) { return { 'mi-L': p.L, 'mi-V': p.v, 'mi-a': p.a }; },
  'calc-av': function (p) { return { 'av-D': p.D }; },
  'calc-pn': function (p) { return { 'pn-pw': p.p0, 'pn-ps': p.a * p.v / G9 * BAR }; },
  'calc-epd': function (p) { return { 'epd-Q': p.Q, 'epd-f': p.f, 'epd-eta': p.eff }; }
};
var h0 = 'u=si';
var tidy = function (v) { return +v.toPrecision(4) === 0 ? 0 : +v.toPrecision(5); };
/* a list has fixed values: take the one closest to the project's */
function nearest(e, x) { var best = 0, gap = Infinity; [].forEach.call(e.options, function (o, i) { var y = parseFloat(o.value), g = y > 0 && x > 0 ? Math.abs(Math.log(y / x)) : Infinity; if (g < gap) { gap = g; best = i; } }); e.selectedIndex = best; }
function fill(card) {
  var p = project(); if (!p) { location.href = 'my-project.html'; return; }
  var v = MAP[card.id](p), first = null;
  Object.keys(v).forEach(function (id) { var e = document.getElementById(id); if (!e) return;
    if (e.tagName === 'SELECT') { nearest(e, v[id]); return; }
    var d = typeof UDEF === 'function' ? UDEF(e.dataset.udim) : null, x = tidy(v[id]);
    e.dataset.si = String(x); e.value = d && SYS === 'us' ? tidy(x * d.f) : x; first = first || e; });
  if (first) first.dispatchEvent(new Event('input', { bubbles: true }));
  say(card, 'Filled from “' + p.name + '”. Lists take the nearest value, and fields the project does not cover keep theirs.');
}
function say(card, html) { var s = card.querySelector('.cp-msg'); s.textContent = html; s.hidden = false; }
function add(card, btn) {
  h0 = 'u=' + (typeof SYS === 'string' ? SYS : 'si');
  var txt = function (e) { return e.textContent.replace(/\s+/g, ' ').trim(); }, ins = [], res = [], h = [h0], main = '';
  card.querySelectorAll('.field').forEach(function (f) { var l = f.querySelector('label'), i = f.querySelector('input,select'), u = f.querySelector('.unit'); if (!l || !i || !f.offsetParent) return;
    ins.push(txt(l) + ': ' + (i.tagName === 'SELECT' ? i.options[i.selectedIndex].text : i.value) + (u ? ' ' + txt(u) : '')); });
  card.querySelectorAll('.ml-qty').forEach(function (q) { if (+q.value > 0) ins.push(txt(q.closest('tr').cells[0]) + ': ' + q.value); });
  card.querySelectorAll('.result-box').forEach(function (b) { var p = b.querySelector('.result-primary'), u = p && p.querySelector('.result-unit'), lab = p && p.nextElementSibling;
    if (p) { var n = u ? p.textContent.slice(0, p.textContent.length - u.textContent.length).trim() + ' ' + txt(u) : txt(p); main = main || n.replace(/\s+/g, ' ').trim(); res.push((lab && txt(lab) ? txt(lab) + ': ' : '') + n.trim()); }
    b.querySelectorAll('.result-secondaries span').forEach(function (s) { var t = txt(s); if (t && !/–\s*$/.test(t)) res.push(t); }); });
  card.querySelectorAll('input[id],select[id]').forEach(function (e) { h.push(encodeURIComponent(e.id) + '=' + encodeURIComponent(e.value)); });
  var fit = card.querySelectorAll('.ml-qty'); if (fit.length) h.push('ml=' + [].map.call(fit, function (q) { return parseInt(q.value) || 0; }).join('.'));
  var own = card.querySelector('.calc-own'), url = own ? own.getAttribute('href') : location.pathname.split('/').pop();
  var all = get('yp-calcs-v1', []); if (all.length >= 60) { say(card, 'The project already holds 60 calculations. Remove some on the My Project page.'); return; }
  all.push({ id: card.id, title: txt(card.querySelector('h2')), url: url + '#' + h.join('&'), inputs: ins, results: res, main: main, at: new Date().toISOString().slice(0, 10) });
  try { localStorage.setItem('yp-calcs-v1', JSON.stringify(all)); } catch (e) { say(card, 'This browser is not saving data, so the calculation was not added.'); return; }
  var s = card.querySelector('.cp-msg'); s.innerHTML = 'Added. <a href="my-project.html#calculations">Open My Project</a> (' + all.length + (all.length === 1 ? ' calculation' : ' calculations') + ')'; s.hidden = false;
  if (window.gtag) gtag('event', 'project_add', { calculator_id: card.id });
}
function init() {
  document.querySelectorAll('.calc-card').forEach(function (card) {
    var bar = card.querySelector('.calc-actions'); if (!bar) return;
    var mk = function (t, fn) { var b = document.createElement('button'); b.type = 'button'; b.className = 'calc-act act-proj'; b.textContent = t; b.addEventListener('click', function () { fn(card, b); }); bar.appendChild(b); };
    if (MAP[card.id]) mk('Use my project', fill);
    mk('Add to my project', add);
    var s = document.createElement('p'); s.className = 'cp-msg'; s.hidden = true; s.setAttribute('role', 'status'); bar.parentNode.insertBefore(s, bar.nextSibling);
  });
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
