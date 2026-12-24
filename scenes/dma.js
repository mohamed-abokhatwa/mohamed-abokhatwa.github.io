/* one metered zone: the article's daily pattern, 1,500 connections at 600 L a day, 12 L/s of leakage, N1 = 1 */
(function () {
'use strict';
var T = AS.T, PAT = [0.4, 0.3, 0.3, 0.3, 0.4, 0.7, 1.1, 1.5, 1.6, 1.4, 1.3, 1.2, 1.2, 1.2, 1.1, 1.0, 1.0, 1.1, 1.4, 1.6, 1.5, 1.2, 0.8, 0.5], M = PAT.reduce(function (a, b) { return a + b; }) / 24, AVG = 1500 * 600 / 86400, PK = Math.max.apply(null, PAT) / M;
function pat(h) { var k = Math.floor(h) % 24; return T.mix(PAT[k], PAT[(k + 1) % 24], h - Math.floor(h)) / M; }
var LEAKS = [[0.24, 0.22], [0.52, 0.14], [0.8, 0.3], [0.36, 0.5], [0.66, 0.56], [0.2, 0.78], [0.5, 0.84], [0.84, 0.8]];
function zone(x, y, w, h, leak, s, press) {
  var o = '', xs = [0, 0.34, 0.68, 1], ys = [0, 0.36, 0.7, 1], c = s.seal;
  o += T.rect(x, y, w, h, 'f-w w1');
  xs.forEach(function (v) { o += T.line([[x + v * w, y], [x + v * w, y + h]], 'l-w thin'); }); ys.forEach(function (v) { o += T.line([[x, y + v * h], [x + w, y + v * h]], 'l-w thin'); });
  [[0.34, 0, 0, -1], [0.68, 1, 0, 1], [1, 0.36, 1, 0], [1, 0.7, 1, 0]].forEach(function (b) { var bx = x + b[0] * w, by = y + b[1] * h; o += T.line([[bx, by], [bx + b[2] * 20, by + b[3] * 16]], 'l-t thin dash') + T.g(c, b[2] ? T.line([[bx + 7, by - 7], [bx + 7, by + 7]], 'l-d') : T.line([[bx - 7, by + b[3] * 7], [bx + 7, by + b[3] * 7]], 'l-d')); });
  LEAKS.forEach(function (l) { o += T.circ(x + l[0] * w, y + l[1] * h, 3 + 13 * leak, 'f-f w2') + T.circ(x + l[0] * w, y + l[1] * h, 2.6, 'f-f'); });
  var iy = y + 0.36 * h; o += T.line([[x - 58, iy], [x, iy]], 'l-w') + T.g(c, T.circ(x - 40, iy, 10, 'f-s') + '<circle cx="' + (x - 40) + '" cy="' + iy + '" r="10" class="sl l-i thin"/>' + T.text(x - 40, iy + 4.5, 'M', 'tp', 'middle') + '<path d="M' + (x - 22) + ' ' + (iy - 8) + 'v16l16 -16v16z" class="sl l-i thin" style="fill:var(--sheet)"/>');
  return o;
}
function draw(s, t, W, H, sc, small) {
  var x0 = 46, w = W - x0 - 16, ph = small ? 152 : 196, o = '', h = sc.day ? t : 12, P, leak, i, p = [], r;
  if (sc.cut) P = t; else if (sc.day === 'p') P = 22 + 18 * pat(h) / PK; else P = sc.P || 55;
  leak = sc.day === 'p' ? P / 55 : P / 55;
  var zy = s.chart > 0.5 ? 34 + ph + 66 : small ? 74 : 88, big = s.chart <= 0.5, zh = big ? (small ? 168 : 236) : H - zy - 20, zw = big ? w - 96 : (small ? 108 : 176), zx = 82;
  o += zone(zx, zy, zw, zh, leak * (sc.day === 'q' ? 1 : 1), s, P);
  if (s.chart > 0.01) {
    var b = '', g;
    if (sc.law) {
      g = T.plot(x0, 34, w, ph, [10, 60], [0, 118], [10, 20, 30, 40, 50, 60], [0, 25, 50, 75, 100], 'Average zone pressure (m)', 'Leakage (% of today) for N1 = 0.5, 1 and 1.5'); b = g.s;
      [0.5, 1, 1.5].forEach(function (n) { p = []; for (i = 10; i <= 60; i++) p.push([g.X(i), g.Y(100 * Math.pow(i / 55, n))]); b += T.line(p, n === 1 ? 'l-f' : 'l-t thin') + T.text(g.X(20), g.Y(100 * Math.pow(20.5 / 55, n)) - 7, n, n === 1 ? 'tf' : '', 'end'); b += T.circ(g.X(P), g.Y(100 * Math.pow(P / 55, n)), n === 1 ? 6 : 3.5, n === 1 ? 'f-f' : 'f-t'); });
    } else if (sc.day === 'q') {
      g = T.plot(x0, 34, w, ph, [0, 24], [0, 35], [0, 6, 12, 18, 24], [0, 10, 20, 30], 'Hour of the day', 'Flow into the zone (L/s)'); b = g.s + T.rect(x0, g.Y(12), w, g.Y(0) - g.Y(12), 'f-f w1');
      for (i = 0; i <= h + 0.001; i += 0.25) p.push([g.X(i), g.Y(AVG * pat(i) + 12)]);
      b += T.text(x0 + w - 6, g.Y(12) + 17, 'leakage, 12 L/s', 'tf', 'end') + T.line(p, 'l-w'); if (h >= 3) b += T.circ(g.X(3), g.Y(AVG * pat(3) + 12), 6, 'f-f') + T.text(g.X(3), g.Y(AVG * pat(3) + 12) - 28, '03:00', 'tf', 'middle') + T.text(g.X(3), g.Y(AVG * pat(3) + 12) - 13, '15 L/s', 'tf', 'middle');
      if (p.length) b += T.circ(p[p.length - 1][0], p[p.length - 1][1], 4.5, 'f-w');
    } else {
      g = T.plot(x0, 34, w, ph, [0, 24], [0, 70], [0, 6, 12, 18, 24], [0, 22, 40, 62], 'Hour of the day', 'Zone pressure (m)'); b = g.s;
      for (i = 0; i <= 24; i += 0.25) p.push([g.X(i), g.Y(22 + 18 * pat(i) / PK)]);
      b += T.area([[x0, g.Y(40)], [x0 + w, g.Y(40)]], p, 'f-f w1') + T.line([[x0, g.Y(62)], [x0 + w, g.Y(62)]], 'l-d thin dash') + T.text(x0 + w - 4, g.Y(62) - 6, 'no control', 'td', 'end') + T.line([[x0, g.Y(40)], [x0 + w, g.Y(40)]], 'l-t thin') + T.text(x0 + w - 4, g.Y(40) - 6, 'fixed valve', '', 'end') + T.line(p, 'l-w') + T.circ(g.X(h), g.Y(P), 6, 'f-w');
    }
    o += T.g(s.chart, b);
  }
  if (sc.day === 'q') r = [['Now entering', T.n(AVG * pat(h) + 12, 1) + ' L/s', 'tw'], ['Of that, leakage', T.n(1200 / (AVG * pat(h) + 12), 0) + ' %', 'tf']];
  else if (sc.day === 'p') r = [['Pressure now', T.n(P, 0) + ' m', 'tw'], ['Below the fixed valve', T.n(40 - P, 0) + ' m', '']];
  else r = [['Average pressure', T.n(P, 0) + ' m', 'tw'], ['Leakage left', T.n(100 * P / 55, 0) + ' %', 'tf']];
  if (sc.note) r = sc.note;
  if (big) { r.forEach(function (v, i) { o += T.read(small ? 24 : 46, 0, '', '', '') + T.read((small ? 20 : 46) + i * (small ? 168 : 230), zy + zh + 54, v[0], v[1], v[2]); }); o += T.text(24, zy + 0.36 * zh - 20, 'inlet', '') + (s.seal > 0.5 ? T.text(zx + zw, zy - 24, 'closed boundary valves', 'td', 'end') : ''); }
  else r.forEach(function (v, i) { o += T.read(zx + zw + (small ? 36 : 50), zy + 16 + i * 56, v[0], v[1], v[2]); });
  return o;
}
var clock = function (t) { var m = Math.round(t * 60) % 1440; return ('0' + Math.floor(m / 60)).slice(-2) + ':' + ('0' + m % 60).slice(-2); }, m0 = function (t) { return T.n(t, 0) + ' m'; };
AS.define({ base: { chart: 0, seal: 1 }, draw: draw, scenes: [
  { at: /Pressure is the master/, title: 'One pressure, every leak', cap: 'Bring the zone from 55 m to 38 m and all the leaks shrink together, with none of them found.', s: { seal: 0 }, cut: 1, t: [55, 38], dur: 8, fmt: m0 },
  { at: /pressure law/, title: 'How much a lower pressure saves', cap: 'With N1 = 1, a cut from 55 m to 38 m leaves 69 % of the leakage. Plastic networks fall faster, rigid holes slower.', s: { chart: 1 }, law: 1, cut: 1, t: [55, 38], dur: 8, fmt: m0 },
  { at: /The DMA: dividing/, title: 'Close the edges, meter the door', cap: 'With the boundary valves shut, all the water comes through one meter and one pressure-reducing valve.', P: 55, note: [['Ways in', 'one', 'tw'], ['Typical size', '500 to 3,000', '']] },
  { at: /Minimum night flow: measuring/, title: 'The city sleeps, the leaks do not', cap: 'At 03:00 only 3 L/s of real use is left out of 15 L/s. The other 12 L/s is leakage.', s: { chart: 1 }, day: 'q', t: [0, 24], dur: 14, fmt: clock },
  { at: /Controlling the pressure/, title: 'Let the pressure follow the demand', cap: 'A fixed valve holds 40 m all night. One that follows the flow drops toward 22 m, and the shaded gap is pressure you stop paying for.', s: { chart: 1 }, day: 'p', t: [0, 24], dur: 14, fmt: clock },
  { at: /design checklist/, title: 'The finished zone', cap: 'One inlet, one meter, one valve, and a pressure set by the weakest point.', cut: 1, hold: 38 }
] });
})();
