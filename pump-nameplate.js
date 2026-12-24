/* pump-nameplate.js: the page of the Living Nameplate. Needs pump-nameplate-core.js and stamp.js. The plate travels in the link; readings stay in this browser. */
(function () {
'use strict';
var N = window.Plate, $ = function (i) { return document.getElementById(i); }, LOG = 'yp-plate-v1', P = null, last = null;
var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
var f = function (x, d) { return (+x.toFixed(d) || 0).toLocaleString('en-GB', { maximumFractionDigits: d }); }, val = function (i) { var v = $(i).value.trim().replace(',', '.'); return v === '' ? null : +v; };
var U = { ls: ['L/s', 1000], m3h: ['m³/h', 3600] }, flow = function (q, p) { var x = q * U[p.u][1]; return f(x, x < 10 ? 2 : x < 100 ? 1 : 0) + ' ' + U[p.u][0]; };
var all = function () { try { return JSON.parse(localStorage.getItem(LOG)) || {}; } catch (e) { return {}; } }, id = function (p) { return [p.tag, p.place, p.q, p.h, p.n].join('|'); };
var EX = { tag: 'P-101', place: 'Pump room, example', q: 0.1, h: 60, n: 1480, eff: 82, hs: 74, em: 95, ds: 0.3, dd: 0.25, dz: 0.4, u: 'ls', maker: '', sn: '' };

/* ---------------- the plate ---------------- */
function plate(p) {
  var c = function (k, v) { return '<div><dt>' + k + '</dt><dd>' + v + '</dd></div>'; };
  return '<div class="np-tag"><b>' + esc(p.tag) + '</b><span>' + esc(p.place) + '</span></div><dl>' + c('Flow', flow(p.q, p)) + c('Head', f(p.h, 1) + ' m') + c('Speed', f(p.n, 0) + ' rpm') + (p.eff ? c('Efficiency', f(p.eff, 1) + ' %') : '') + c('Head at zero flow', p.hs ? f(p.hs, 1) + ' m' : 'not given') + (p.maker ? c('Maker', esc(p.maker)) : '') + (p.sn ? c('Serial no.', esc(p.sn)) : '') + '</dl>';
}
function chart(p, o, r) {
  var W = Math.max(280, $('npChart').clientWidth - 24), H = Math.min(380, Math.max(250, W * 0.62)), l = 46, b = 36, t = 14, q1 = p.q * 1.45, h1 = N.shut(p) * Math.max(1, r * r) * 1.12; if (o && o.q > q1) q1 = o.q * 1.08; if (o && o.H > h1) h1 = o.H * 1.08;
  var X = function (q) { return l + (W - l - 12) * q / q1; }, Y = function (h) { return t + (H - t - b) * (1 - h / h1); }, path = function (rr) { var d = ''; for (var i = 0; i <= 50; i++) { var q = q1 * i / 50, h = N.curve(p, q, rr); if (h < 0) break; d += (i ? 'L' : 'M') + X(q).toFixed(1) + ' ' + Y(h).toFixed(1); } return d; };
  var nice = function (m) { var s = Math.pow(10, Math.floor(Math.log10(m))), k = m / s; return (k < 1.5 ? 1 : k < 3.5 ? 2 : k < 7.5 ? 5 : 10) * s; }, g = '', s = nice(h1 / 5), v, su = nice(q1 * U[p.u][1] / 5) / U[p.u][1];
  for (v = 0; v < h1; v += s) g += '<line class="gr" x1="' + l + '" x2="' + (W - 12) + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/><text x="' + (l - 7) + '" y="' + (Y(v) + 4) + '" text-anchor="end">' + f(v, s < 1 ? 1 : 0) + '</text>';
  for (v = 0; v < q1 * 0.97; v += su) g += '<text x="' + X(v) + '" y="' + (H - 13) + '" text-anchor="' + (v ? 'middle' : 'start') + '">' + f(v * U[p.u][1], su * U[p.u][1] < 1 ? 2 : 0) + '</text>';
  var pt = ''; if (o && o.want) { var x = X(o.q), y = Y(o.H), w = Y(o.want), right = x > W * 0.66; pt = '<line class="gap ' + o.level + '" x1="' + x + '" x2="' + x + '" y1="' + w + '" y2="' + y + '"/><circle class="new" cx="' + x + '" cy="' + w + '" r="5"/><circle class="now ' + o.level + '" cx="' + x + '" cy="' + y + '" r="7"/><text class="lab" x="' + (x + (right ? -13 : 13)) + '" y="' + (y + (o.H < o.want ? 19 : -9)) + '" text-anchor="' + (right ? 'end' : 'start') + '">today, ' + f(o.H, 1) + ' m</text>'; }
  $('npChart').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img" aria-label="Pump curve with today’s reading">' + g + '<path class="cv" d="' + path(r) + '"/><circle class="duty" cx="' + X(p.q) + '" cy="' + Y(p.h) + '" r="4.5"/><text class="lab dim" x="' + (X(p.q) + 9) + '" y="' + (Y(p.h) - 9) + '">duty</text>' + pt + '</svg><p>Head in m against flow in ' + U[p.u][0] + '. ' + (p.hs ? 'The curve is drawn through the zero flow and duty points.' : 'The head at zero flow is not on this plate, so the curve is an estimate.') + '</p>';
}
function show(p, scroll) {
  P = p; last = null; $('npView').hidden = false; $('npPlate').innerHTML = plate(p); $('npQU').textContent = U[p.u][0]; $('npRes').hidden = true; $('npN').placeholder = f(p.n, 0); chart(p, null, 1); hist();
  $('npStick').innerHTML = '<div class="np-qr">' + window.YPStamp.svg(link(p), 'QR code that opens this pump') + '</div><div class="np-st"><b>' + esc(p.tag) + '</b><span>' + esc(p.place) + '</span><i>' + flow(p.q, p) + ' at ' + f(p.h, 1) + ' m</i><i>' + f(p.n, 0) + ' rpm' + (p.eff ? ', ' + f(p.eff, 1) + ' %' : '') + '</i><em>Scan to check this pump</em></div>';
  if (scroll) $('npView').scrollIntoView({ block: 'start' });
}
function link(p) { return (/^(localhost|127\.)/.test(location.hostname) ? 'https://abokhatwa.com/pump-nameplate.html' : location.origin + location.pathname) + N.pack(p); }

/* ---------------- today's reading ---------------- */
$('npRead').onsubmit = function (e) {
  e.preventDefault(); var closed = $('npClosed').checked, m = { ps: val('npPs'), pd: val('npPd'), q: closed ? 0 : val('npQ'), kw: closed ? null : val('npKw'), n: val('npN'), hours: val('npHrs'), price: val('npPr') }, bad = Object.keys(m).some(function (k) { return m[k] != null && !isFinite(m[k]); });
  if (bad || m.ps == null || m.pd == null) { $('npRMsg').textContent = 'Enter both gauges, in bar. Suction can be negative.'; return; } $('npRMsg').textContent = '';
  if (m.q) m.q /= U[P.u][1]; if (m.q != null && m.q < 0) m.q = null; var o = N.judge(P, m); last = { m: m, o: o }; result(o, m); chart(P, o, o.r); if (window.gtag) gtag('event', 'plate_check', { result: o.level });
};
function result(o, m) {
  var row = function (a, b) { return '<div><dt>' + a + '</dt><dd>' + b + '</dd></div>'; }, d = row('Head today', f(o.H, 1) + ' m');
  if (o.want) d += row('Head when new', f(o.want, 1) + ' m') + row('Lost', f(Math.max(0, o.loss), 1) + ' %'); if (o.qNew != null) d += row('A new pump would flow', flow(o.qNew, P));
  if (o.now && !o.badPower) d += row('Efficiency today', f(100 * o.now, 1) + ' %') + (o.neu ? row('Efficiency when new', f(100 * o.neu, 1) + ' %') : ''); if (o.extra > 0) d += row('Extra power', f(o.extra, 1) + ' kW'); if (o.kwh) d += row('Extra energy a year', f(o.kwh, 0) + ' kWh'); if (o.cost) d += row('Extra cost a year', f(o.cost, 0));
  $('npRes').hidden = false; $('npRes').className = 'np-res ' + o.level; $('npRes').innerHTML = '<h3>' + esc(o.title) + '</h3><p>' + esc(o.text) + (o.note ? ' ' + esc(o.note) : '') + (o.now && !o.badPower && !P.em ? ' The motor is taken as 95 % efficient.' : '') + '</p><dl>' + d + '</dl>' + (o.loss != null ? '<div class="ip-act"><button type="button" class="ip-btn" id="npSave">Save this reading</button>' + (o.level === 'fix' || o.level === 'look' ? '<a href="signed-check.html" id="npAsk">Have Mohamed look at it</a>' : '') + '</div>' : '');
  if ($('npSave')) $('npSave').onclick = function () { var a = all(), k = id(P); (a[k] = a[k] || []).push({ t: new Date().toISOString(), ps: m.ps, pd: m.pd, q: m.q, kw: m.kw, n: m.n, H: +o.H.toFixed(2), loss: +o.loss.toFixed(2) }); try { localStorage.setItem(LOG, JSON.stringify(a)); this.textContent = 'Saved on this device'; this.disabled = true; } catch (e) { this.textContent = 'This browser did not save it'; } hist(); };
  if ($('npAsk')) $('npAsk').onclick = function () { try { sessionStorage.setItem('yp-check-v1', JSON.stringify({ kind: 'pump', from: 'Living Nameplate', text: 'Pump ' + P.tag + (P.place ? ', ' + P.place : '') + '\nDuty: ' + flow(P.q, P) + ' at ' + f(P.h, 1) + ' m, ' + f(P.n, 0) + ' rpm\nToday: suction ' + m.ps + ' bar, discharge ' + m.pd + ' bar, ' + (m.q ? 'flow ' + flow(m.q, P) : 'valve closed') + (m.kw ? ', ' + m.kw + ' kW' : '') + '\nHead ' + f(o.H, 1) + ' m against ' + f(o.want, 1) + ' m when new, ' + f(o.loss, 1) + ' % lost' })); } catch (e) {} };
}
function hist() {
  var a = all()[id(P)] || []; $('npHist').hidden = !a.length; if (!a.length) return; var W = Math.max(280, ($('npTrend').clientWidth || 624) - 24), H = 130, hi = Math.max(12, Math.max.apply(null, a.map(function (r) { return r.loss; })) * 1.15), lo = Math.min(0, Math.min.apply(null, a.map(function (r) { return r.loss; }))), X = function (i) { return a.length < 2 ? W / 2 : 40 + (W - 60) * i / (a.length - 1); }, Y = function (v) { return 10 + (H - 24) * (v - lo) / (hi - lo); };
  $('npTrend').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '" role="img" aria-label="Head lost at each reading">' + [0, 3, 10].map(function (v) { return '<line class="' + (v === 10 ? 'l10' : v ? 'l3' : 'gr') + '" x1="34" x2="' + W + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/><text x="28" y="' + (Y(v) + 4) + '" text-anchor="end">' + v + '%</text>'; }).join('') + '<path class="cv" d="' + a.map(function (r, i) { return (i ? 'L' : 'M') + X(i) + ' ' + Y(r.loss); }).join('') + '"/>' + a.map(function (r, i) { return '<circle class="now ' + (r.loss > 10 ? 'fix' : r.loss > 3 ? 'look' : 'ok') + '" cx="' + X(i) + '" cy="' + Y(r.loss) + '" r="5"/>'; }).join('') + '</svg>';
  $('npRows').innerHTML = a.map(function (r, i) { return '<tr><td>' + r.t.slice(0, 10) + '</td><td>' + (r.q ? flow(r.q, P) : 'closed') + '</td><td>' + f(r.H, 1) + ' m</td><td>' + f(r.loss, 1) + ' %</td><td><button type="button" data-i="' + i + '" aria-label="Delete the reading of ' + r.t.slice(0, 10) + '">Delete</button></td></tr>'; }).reverse().join('');
}
$('npRows').onclick = function (e) { var b = e.target.closest('button'); if (!b) return; var a = all(), k = id(P); a[k].splice(+b.dataset.i, 1); if (!a[k].length) delete a[k]; localStorage.setItem(LOG, JSON.stringify(a)); hist(); };
$('npCsv').onclick = function () { var a = all()[id(P)] || [], s = 'tag,time,suction_bar,discharge_bar,flow_m3_s,power_kW,speed_rpm,head_m,head_lost_percent\n' + a.map(function (r) { return ['"' + P.tag.replace(/^[=+@-]/, "'$&").replace(/"/g, '""') + '"', r.t, r.ps, r.pd, r.q, r.kw, r.n || P.n, r.H, r.loss].map(function (x) { return x == null ? '' : x; }).join(','); }).join('\n'), l = document.createElement('a'); l.href = URL.createObjectURL(new Blob([s], { type: 'text/csv' })); l.download = 'pump-' + P.tag.replace(/[^\w-]+/g, '-') + '.csv'; l.click(); };
$('npClosed').onchange = function () { $('npQ').disabled = $('npKw').disabled = this.checked; $('npWarn').hidden = !this.checked; };

/* ---------------- making a plate ---------------- */
var FORM = { tag: 'nfTag', place: 'nfPlace', maker: 'nfMaker', sn: 'nfSn' };
function form() { var p = { u: $('nfU').value }, mm = function (i) { var v = val(i); return v == null ? null : v / 1000; }, k; for (k in FORM) p[k] = $(FORM[k]).value.trim(); p.q = val('nfQ'); if (p.q != null) p.q = +(p.q / U[p.u][1]).toPrecision(7); p.h = val('nfH'); p.n = val('nfN'); p.eff = val('nfE'); p.hs = val('nfHs'); p.em = val('nfEm'); p.ds = mm('nfDs'); p.dd = mm('nfDd'); p.dz = val('nfDz'); return p; }
function fill(p) { for (var k in FORM) $(FORM[k]).value = p[k] || ''; var s = function (i, v) { $(i).value = v == null ? '' : +(+v).toPrecision(7); }; $('nfU').value = p.u; s('nfQ', p.q * U[p.u][1]); s('nfH', p.h); s('nfN', p.n); s('nfE', p.eff); s('nfHs', p.hs); s('nfEm', p.em); s('nfDs', p.ds && p.ds * 1000); s('nfDd', p.dd && p.dd * 1000); s('nfDz', p.dz); }
$('npMake').onsubmit = function (e) { e.preventDefault(); var p = form(), bad = N.problem(p); $('nfMsg').textContent = bad; if (bad) return; history.replaceState(null, '', location.pathname + N.pack(p)); mode(false); show(p, true); if (window.gtag) gtag('event', 'plate_make'); };
$('npPrint').onclick = function () { window.print(); };
$('npCopy').onclick = function () { var b = this; navigator.clipboard.writeText(link(P)).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy the link'; }, 1600); }, function () { b.textContent = 'Copy it from the address bar'; }); };
$('npEdit').onclick = function () { fill(P); $('npForm').open = true; $('npForm').scrollIntoView({ block: 'start' }); $('nfTag').focus(); };
$('npEx').onclick = function () { mode(true); show(EX, true); $('npPs').value = 0.4; $('npPd').value = 5.4; $('npQ').value = 96; $('npKw').value = 71; $('npHrs').value = 6000; $('npPr').value = 0.2; $('npClosed').checked = false; $('npClosed').onchange(); $('npRead').requestSubmit(); };
function mode(ex) { $('npExNote').hidden = !ex; }
function start() { var p = N.unpack(location.hash); if (p) { document.body.classList.add('scanned'); fill(p); show(p); $('npForm').open = false; } else if (/^#p1=/.test(location.hash)) $('nfMsg').textContent = 'This link is damaged. Fill in the plate again.'; }
window.addEventListener('hashchange', start); var tm; window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(function () { if (P) { chart(P, last && last.o, last ? last.o.r : 1); hist(); } }, 150); });
start();
})();
