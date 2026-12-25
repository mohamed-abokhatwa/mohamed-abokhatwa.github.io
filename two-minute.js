/* two-minute.js: the switch between the short version and the full article, and the small drawings of the short version.
   The formulas are the ones of each article; TMF is also read by scripts/test_two_minute.py. */
(function (root) {
'use strict';
var f = function (v, d) { return Number(v).toLocaleString('en-US', { minimumFractionDigits: d || 0, maximumFractionDigits: d || 0 }); };
var TMF = {
  leak: function (p, n) { return Math.pow(p / 55, n); },
  duty: function (s) { var q = Math.sqrt((68 - s) / 1.97e-5); return { q: q, h: 68 - 1.27e-5 * q * q, b: q / 1152 }; },
  ili: function (c) { var u = (18 * 250 + .8 * 20000) * 45 / 1000; return { u: u, i: c / u }; },
  hw: function (q, L) { return 10.67 * L * Math.pow(q / 1000, 1.852) / (Math.pow(130, 1.852) * Math.pow(.3, 4.87)); },
  sheet: function (q) { var t = 410 / 430, h = 60 * t * t - 8e-6 * q * q, p = (70 * t * t * t + .0975 * t * t * q) * (1 + .15 * (1 - t)); return { h: h, p: p, e: .002725 * q * h / p, n: 2 + 2e-6 * q * q }; },
  clash: function (v) { return 1000 * v / (2 * 9.81); }
};
if (typeof module !== 'undefined' && module.exports) { module.exports = TMF; return; }
function bar(name, v, max, txt, c) { return '<div class="tm-bar ' + (c || '') + '"><span>' + name + '</span><i style="width:' + Math.max(0, Math.min(100, v / max * 100)).toFixed(1) + '%"></i><b>' + txt + '</b></div>'; }
var PW = 640;
/* a plain chart: curves [[fn, colour, name, name at x]], a marked point */
function plot(x1, y1, xn, yn, cv, pt, xs, ys) {
  var W = Math.max(260, Math.min(640, PW)), H = W < 420 ? 230 : 270, l = 36, r = 14, t = 28, b = 40, xw = W < 420 ? xs * 2 : xs, X = function (x) { return l + (W - l - r) * x / x1; }, Y = function (y) { return H - b - (H - t - b) * y / y1; }, s = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + yn + ' against ' + xn + '">', i;
  for (i = 0; i <= y1; i += ys) s += '<path d="M' + l + ' ' + Y(i) + 'H' + (W - r) + '" stroke="var(--border)"/><text x="' + (l - 8) + '" y="' + (Y(i) + 4) + '" text-anchor="end">' + i + '</text>'; for (i = 0; i <= x1; i += xw) s += '<text x="' + X(i) + '" y="' + (H - b + 18) + '" text-anchor="middle">' + f(i) + '</text>';
  s += '<text x="' + (W - r) + '" y="' + (H - 3) + '" text-anchor="end">' + xn + '</text><text x="0" y="12">' + yn + '</text>';
  cv.forEach(function (c) { var d = '', k, y; for (k = 0; k <= 80; k++) { y = c[0](x1 * k / 80); if (y >= 0 && y <= y1) d += (d ? 'L' : 'M') + X(x1 * k / 80).toFixed(1) + ' ' + Y(y).toFixed(1); } s += '<path d="' + d + '" fill="none" stroke="' + c[1] + '" stroke-width="3"/><text x="' + X(c[3]) + '" y="' + (Y(c[0](c[3])) + (c[4] || -9)) + '" style="fill:' + c[1] + '">' + c[2] + '</text>'; });
  s += '<path d="M' + X(pt[0]) + ' ' + Y(pt[1]) + 'V' + (H - b) + '" stroke="var(--text-tertiary)" stroke-dasharray="4 4"/><circle cx="' + X(pt[0]) + '" cy="' + Y(pt[1]) + '" r="7" fill="var(--fire)" stroke="var(--sheet)" stroke-width="2"/>'; return s + '</svg>';
}
var FIG = {
  dma: { l: 'Average pressure after the valve', a: 14, b: 55, s: 1, v: 38, u: ' m', d: function (v) { var g = function (n) { return TMF.leak(v, n) * 100; }; return bar('Today, at 55 m', 100, 100, '100 %', 'g') + bar('Metal pipes, N1 = 0.5', g(.5), 100, f(g(.5)) + ' %') + bar('Mixed network, N1 = 1', g(1), 100, f(g(1)) + ' %') + bar('Plastic and small leaks, N1 = 1.5', g(1.5), 100, f(g(1.5)) + ' %') + '<p class="tm-say">In a mixed network ' + (v < 55 ? f(100 - g(1)) + ' % of the leakage is gone.' : 'nothing has changed yet. Move the slider.') + ' Keep at least 14 m at the lowest point.</p>'; } },
  duty: { l: 'Static lift', a: 30, b: 60, s: 1, v: 45, u: ' m', d: function (v) { var q = TMF.duty(v); return plot(1600, 80, 'Flow, m³/h', 'Head, m', [[function (x) { return 68 - 1.27e-5 * x * x; }, 'var(--water)', 'Pump', 120, -10], [function (x) { return v + 7e-6 * x * x; }, 'var(--text-secondary)', 'Pipe system', 120, 22]], [q.q, q.h], 400, 20) + '<p class="tm-say">They meet at <b>' + f(Math.round(q.q / 10) * 10) + ' m³/h and ' + f(q.h) + ' m</b>, ' + f(q.b * 100) + ' % of the best efficiency flow. ' + (q.b < .7 ? 'That is too far left: the pump will wear.' : q.b > 1.2 ? 'That is too far right: check the motor and the suction.' : 'That is a healthy place to run.') + '</p>'; } },
  ili: { l: 'Water lost in leaks each day', a: 1000, b: 12000, s: 100, v: 4000, u: ' m³', d: function (v) { var r = TMF.ili(v); return bar('Your leaks', v, 12000, f(v) + ' m³', 'b') + bar('Lowest possible', r.u, 12000, f(r.u) + ' m³') + '<p class="tm-say">Your network leaks <b>' + f(r.i, 1) + ' times</b> the lowest level possible for 250 km of mains, 20,000 connections and 45 m of pressure. That number is the ILI.</p>'; } },
  loop: { l: 'Flow needed at the far point', a: 40, b: 140, s: 5, v: 100, u: ' L/s', d: function (v) { var d = TMF.hw(v, 2000), l = TMF.hw(v / 2, 1000), m = TMF.hw(140, 2000); return bar('Dead end', d, m, f(d, 1) + ' m', 'b') + bar('Loop', l, m, f(l, 1) + ' m') + '<p class="tm-say">The head lost on the way is <b>' + f(d / l, 1) + ' times</b> larger in the dead end, at any flow. DN300, C = 130, 2 km as a dead end or two sides of 1 km.</p>'; } },
  sheet: { l: 'Flow', a: 300, b: 1700, s: 10, v: 1000, u: ' m³/h', d: function (v) { var r = TMF.sheet(v), b = v / 1060; return plot(2000, 60, 'Flow, m³/h', 'Head, m', [[function (x) { return TMF.sheet(x).h; }, 'var(--water)', '410 mm impeller', 80, -9]], [v, r.h], 400, 20) + '<div class="tm-vals"><span>Head<b>' + f(r.h, 1) + ' m</b></span><span>Efficiency<b>' + f(r.e * 100, 1) + ' %</b></span><span>Power<b>' + f(r.p) + ' kW</b></span><span>NPSH needed<b>' + f(r.n, 1) + ' m</b></span></div><p class="tm-say">' + f(b * 100) + ' % of the best efficiency flow. ' + (b < .7 ? 'Too far left for steady running.' : b > 1.2 ? 'Too far right for steady running.' : 'Inside the preferred range.') + '</p>'; } },
  clash: { l: 'Speed at which the two columns meet', a: .1, b: 3, s: .1, v: 1, u: ' m/s', n: 1, d: function (v) { var h = TMF.clash(v); return bar('Extra head when they meet', h, TMF.clash(3), f(h) + ' m', 'b') + '<p class="tm-say">That is <b>' + f(h / 10.2, 1) + ' bar</b> on top of the pressure already there. A smaller outflow orifice lowers the speed, and the surge falls with it. Two equal columns, wave speed 1,000 m/s: extra head = a &times; speed / 2g.</p>'; } },
  steps: { d: function () { return '<ol class="tm-steps">' + [['Reduce the model', 'to an equivalent skeleton'], ['Set the pump to shut down', 'in its Transient section'], ['Enter inertia and specific speed', 'in the pump definition'], ['Give every pipe a wave speed', 'with the calculator in Tools'], ['Set duration and report points', 'and generate animation data'], ['Start with the pump on', 'at a sensible time step'], ['Define the profile', 'along the main'], ['Validate, then compute', 'and read the envelope']].map(function (x) { return '<li><b>' + x[0] + '</b>' + x[1] + '</li>'; }).join('') + '</ol>'; } }
};
[].forEach.call(document.querySelectorAll('.tm-fig'), function (e) {
  var g = FIG[e.dataset.fig]; if (!g) return; if (!g.l) { e.innerHTML = g.d(); return; }
  e.innerHTML = '<div class="tm-in"><label for="tm-x">' + g.l + '</label><b></b><input type="range" id="tm-x" min="' + g.a + '" max="' + g.b + '" step="' + g.s + '" value="' + g.v + '"></div><div></div>';
  var i = e.querySelector('input'), go = function () { PW = e.lastChild.clientWidth || 640; e.querySelector('.tm-in b').textContent = f(i.value, g.n) + g.u; i.setAttribute('aria-valuetext', f(i.value, g.n) + g.u); e.lastChild.innerHTML = g.d(+i.value); }; i.oninput = go; go(); var pw = PW; addEventListener('resize', function () { if (e.lastChild.clientWidth !== pw) { go(); pw = PW; } });
});
var rest = document.getElementById('tm-rest'), sw = document.querySelectorAll('.tm-sw button'); if (!rest) return;
function mark() { var c = rest.classList.contains('tm-clip'); sw[0].setAttribute('aria-pressed', c); sw[1].setAttribute('aria-pressed', !c); }
function open(why) { if (!rest.classList.contains('tm-clip')) return; rest.classList.remove('tm-clip'); rest.scrollTop = 0; mark(); try { sessionStorage.setItem('tm-full', '1'); } catch (e) {} root.dispatchEvent(new Event('resize')); if (root.gtag) gtag('event', 'read_full', { how: why }); }
function shut() { rest.classList.add('tm-clip'); mark(); try { sessionStorage.removeItem('tm-full'); } catch (e) {} }
document.addEventListener('click', function (e) {
  var b = e.target.closest('[data-tm]'); if (b) { if (b.dataset.tm === 'short') shut(); else { var y = b.closest('.tm-more') ? 0 : 1; open('button'); if (y) rest.scrollIntoView({ block: 'start' }); } return; }
  var a = e.target.closest('a[href^="#"]'), t = a && a.hash.length > 1 && document.getElementById(decodeURIComponent(a.hash.slice(1))); if (t && rest.contains(t)) open('link');
}, true);
/* anything that leads the reader inside the folded part opens it: find in page, a text link, the keyboard */
rest.addEventListener('scroll', function () { if (rest.scrollTop > 0) { var y = rest.scrollTop; open('find'); root.scrollBy(0, y); } });
rest.addEventListener('focusin', function (e) { if (!e.target.closest('.tm-more')) open('keyboard'); }); addEventListener('hashchange', function () { var t = document.getElementById(location.hash.slice(1)); if (t && rest.contains(t)) { open('link'); t.scrollIntoView(); } });
mark();
})(typeof window !== 'undefined' ? window : this);
