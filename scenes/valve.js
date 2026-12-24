/* closing a valve on the article's 2 km steel main: a = 1,000 m/s, V0 = 1.5 m/s, 8 bar static, friction left out.
   Wave solution: g is the wave leaving the valve, reflected with opposite sign at the reservoir. */
(function () {
'use strict';
var T = AS.T, L = 2000, a = 1000, DPJ = 15, P0 = 8, TC = 2 * L / a;
function F(t, tv) { return t <= 0 ? 0 : DPJ * Math.min(1, tv ? t / tv : 1); }
function g(t, tv) { var s = 0, k = 1; while (t > 0) { s += k * F(t, tv); k = -k; t -= TC; } return s; }
function p(x, t, tv) { return P0 + g(t - (L - x) / a, tv) - g(t - (L + x) / a, tv); }
var TVS = [1, 2, 4, 8, 20, 40, 80, 120];
function rise(tv) { return DPJ * Math.min(1, TC / tv); }
function draw(s, t, W, H, sc, small) {
  var x0 = 46, w = W - x0 - 16, ph = small ? 132 : 170, o = '', q = T.plot(x0, 34, w, ph, [0, 2], [0, 26], [0, 0.5, 1, 1.5, 2], [0, 5, 10, 15, 20, 25], '', 'Pressure along the main (bar)'), tv = sc.sweep ? TVS[Math.min(7, Math.floor(t))] : sc.tv, tt = sc.sweep ? 0 : t, pts = [], hi = [], i, x;
  for (i = 0; i <= 160; i++) { x = i / 160 * L; pts.push([q.X(x / 1000), q.Y(sc.still ? P0 : p(x, tt, tv))]); }
  o += q.s + T.line([[x0, q.Y(16)], [x0 + w, q.Y(16)]], 'l-d thin dash') + T.text(x0 + 6, q.Y(16) - 6, 'PN 16', 'td');
  if (!sc.sweep) o += T.area(pts, [[x0, q.Y(P0)], [x0 + w, q.Y(P0)]], 'f-f w1') + T.line([[x0, q.Y(P0)], [x0 + w, q.Y(P0)]], 'l-t thin dash') + T.line(pts, 'l-f');
  else { var top = P0 + rise(tv); o += T.rect(x0, q.Y(top), w, q.Y(0) - q.Y(top), (top <= 16 ? 'f-w' : 'f-f') + ' w1') + T.line([[x0, q.Y(top)], [x0 + w, q.Y(top)]], top <= 16 ? 'l-w' : 'l-f') + T.text(x0 + w - 4, q.Y(top) - 7, 'highest pressure', top <= 16 ? 'tw' : 'tf', 'end'); }
  /* the main itself: reservoir, pipe, gate */
  var y = 34 + ph + 64, open = sc.still ? 1 : sc.sweep ? 1 : tv ? T.clamp(1 - tt / tv, 0, 1) : (tt > 0 ? 0 : 1), gx = x0 + w - 16;
  o += T.rect(x0 - 30, y - 26, 30, 38, 'f-w w2') + T.line([[x0 - 30, y - 32], [x0 - 30, y + 12], [x0, y + 12]], 'l-i thin') + T.line([[x0, y - 12], [gx + 16, y - 12]], 'l-i') + T.line([[x0, y + 12], [gx + 16, y + 12]], 'l-i') + T.rect(x0, y - 11, w, 22, 'f-w w1');
  o += T.rect(gx - 4, y - 11, 8, 22 * (1 - open) + 1, 'f-i') + T.line([[gx, y - 12], [gx, y - 28]], 'l-i') + T.line([[gx - 10, y - 28], [gx + 10, y - 28]], 'l-i');
  if (!sc.still && !sc.sweep && tt > 0) { var c = (tt % TC) / TC, fx = c < 0.5 ? L - c * 2 * L : (c - 0.5) * 2 * L; o += T.circ(x0 + fx / L * w, y, 5, 'f-f') + T.text(T.clamp(x0 + fx / L * w, 70, W - 90), y + 30, c < 0.5 ? 'wave going up' : 'relief coming back', 'tf', 'middle'); }
  else o += T.text(x0, y + 30, 'reservoir') + T.text(x0 + w, y + 30, 'valve', '', 'end');
  var y2 = y + 52;
  if (s.chart > 0.01) {
    var h2 = H - y2 - 52, z = T.plot(x0, y2 + 14, w, h2, [0, 40], [0, 16], [0, 10, 20, 30, 40], [0, 5, 10, 15], 'Closing time (s)', 'Added pressure (bar)'), c2 = [], b;
    for (i = 0.5; i <= 40; i += 0.5) c2.push([z.X(i), z.Y(rise(i))]);
    b = z.s + T.line(c2, 'l-a') + T.line([[z.X(TC), y2 + 14], [z.X(TC), y2 + 14 + h2]], 'l-t thin dash') + T.text(z.X(TC) + 6, y2 + 14 + h2 - 8, '2L/a = 4 s') + (tv <= 40 ? T.circ(z.X(tv), z.Y(rise(tv)), 6, 'f-f') : '');
    b += T.text(x0 + w, y2 + 34, 'close in ' + tv + ' s', 'tk', 'end') + T.text(x0 + w, y2 + 60, '+' + T.n(rise(tv), rise(tv) % 1 ? (rise(tv) < 1 ? 2 : 1) : 0) + ' bar', 'tb ' + (P0 + rise(tv) <= 16 ? 'tw' : 'tf'), 'end');
    o += T.g(s.chart, b);
  }
  if (s.chart < 0.99) {
    var r = sc.still ? [['Static pressure', '8.0 bar', ''], ['Velocity', '1.5 m/s', '']] : [['Pressure at the valve', T.n(p(L, tt, tv), 1) + ' bar', 'tf'], ['Added by the closure', '+' + T.n(Math.max(0, p(L, tt, tv) - P0), 1) + ' bar', ''], ['Valve open', T.n(open * 100, 0) + ' %', ''], ['Highest added', '+' + T.n(rise(tv || 0.01), 1) + ' bar', '']];
    o += T.g(1 - s.chart, r.map(function (v, i) { return T.read(x0 + (i % 2) * (small ? 150 : 220), y2 + 22 + Math.floor(i / 2) * 58, v[0], v[1], v[2]); }).join(''));
  }
  return o;
}
var f1 = function (t) { return T.n(t, 1) + ' s'; };
AS.define({ base: { chart: 0 }, draw: draw, scenes: [
  { at: /^\s*1\. Introduction/, title: 'Water moving at 1.5 m/s', cap: 'The article’s example: 2 km of steel main, 8 bar, and a valve at the far end.', still: 1 },
  { at: /Physics of Water Hammer/, title: 'Shut the valve at once', cap: 'The water stops layer by layer. The pressure step runs to the reservoir and a relief wave comes back.', tv: 0, t: [0, 3.95], dur: 9, fmt: f1 },
  { at: /Critical Time/, title: 'The 4 seconds that matter', cap: 'Close in exactly 2L/a and the relief wave arrives just as the valve shuts. Until then the pressure climbs all the way.', tv: 4, t: [0, 4], dur: 9, fmt: f1 },
  { at: /Slow-Closure/, title: 'Close in 20 seconds instead', cap: 'Relief waves keep arriving while the valve is still moving, so the rise stops at 3 bar instead of 15.', tv: 20, t: [0, 20], dur: 14, fmt: f1 },
  { at: /Numerical Example/, title: 'Eight closing times, one pipe', cap: 'Everything up to 4 s gives the full 15 bar. After that, doubling the time halves the rise.', s: { chart: 1 }, sweep: 1, t: [0, 7.999], dur: 11, fmt: function (t) { return TVS[Math.min(7, Math.floor(t))] + ' s'; } },
  { at: /Practical Design/, title: 'A safe first choice: five times 2L/a', cap: '20 s on this main keeps it at 11 bar, inside PN 16. Check it with the real valve curve.', s: { chart: 1 }, sweep: 1, hold: 4 }
] });
})();
