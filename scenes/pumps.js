/* the article's pump H = 60 - 8e-6 Q^2 on its two systems: 30 + 4e-6 Q^2 (parallel) and 95 + 5e-6 Q^2 (series) */
(function () {
'use strict';
var T = AS.T, AP = 8e-6, H0 = 60;
function duty(n, ser) { var hs = ser ? 95 : 30, k = ser ? 5e-6 : 4e-6, d = ser ? n * H0 - hs : H0 - hs; if (d <= 0) return null; var q = Math.sqrt(d / (ser ? k + n * AP : k + AP / (n * n))); return { q: q, h: hs + k * q * q }; }
function steps(t) { var k = Math.floor(t), f = T.clamp((t - k - 0.55) / 0.45, 0, 1); return k + T.ease(f); }
function pump(x, y, r, on) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" class="' + (on ? 'f-w w2' : 'f-s') + '"/><circle cx="' + x + '" cy="' + y + '" r="' + r + '" class="sl ' + (on ? 'l-w' : 'l-t thin dash') + '"/>' + T.line([[x - r * 0.45, y - r * 0.5], [x + r * 0.6, y], [x - r * 0.45, y + r * 0.5]], on ? 'l-w thin' : 'l-t thin'); }
function draw(s, t, W, H, sc, small) {
  var ser = s.ser > 0.5, nf = sc.t ? steps(Math.min(t, 3)) : sc.n, n = Math.round(nf), x0 = 46, w = W - x0 - 16, ph = small ? 200 : 262, i, o = '', qx = ser ? 3000 : 5000, top = ser ? 200 : 80;
  var g = T.plot(x0, 34, w, ph, [0, qx], [0, top], ser ? [0, 1000, 2000, 3000] : [0, 1000, 2000, 3000, 4000, 5000].filter(function (v, i) { return !small || i % 2 === 0; }), ser ? [0, 60, 95, 120, 180] : [0, 20, 30, 40, 60, 80], 'Flow (m³/h)', 'Head (m)');
  o += '<clipPath id="pp' + (small ? 's' : 'b') + '"><rect x="' + x0 + '" y="31" width="' + w + '" height="' + (ph + 3) + '"/></clipPath>' + g.s + '<g clip-path="url(#pp' + (small ? 's' : 'b') + ')">';
  function curve(m) { var p = [], h, q; if (ser) for (q = 0; q <= qx; q += 50) { h = m * (H0 - AP * q * q); if (h < 0) break; p.push([g.X(q), g.Y(h)]); } else for (h = H0; h >= 0; h -= 1) p.push([g.X(m * Math.sqrt((H0 - h) / AP)), g.Y(h)]); return p; }
  for (i = 1; i < nf - 0.02; i++) o += T.line(curve(i), 'l-t thin');
  o += T.line(curve(nf), 'l-w');
  var sys = []; for (i = 0; i <= qx; i += 50) sys.push([g.X(i), g.Y((ser ? 95 : 30) + (ser ? 5e-6 : 4e-6) * i * i)]);
  o += T.line(sys, 'l-f') + '</g>';
  o += ser ? T.text(g.X(60), g.Y(95) + 17, 'the pipeline', 'tf') : T.text(g.X(80), g.Y(30) + 17, 'the pipeline', 'tf');
  var d = duty(nf, ser), one = duty(1, false), D = duty(n, ser);
  if (d) o += T.line([[g.X(d.q), g.Y(0)], [g.X(d.q), g.Y(d.h)]], 'l-t thin dot') + T.circ(g.X(d.q), g.Y(d.h), 6.5, 'f-f');
  if (s.ideal > 0.01) o += T.g(s.ideal, T.line([[g.X(n * one.q), g.Y(0)], [g.X(n * one.q), g.Y(top * 0.93)]], 'l-a thin dash') + T.text(g.X(n * one.q) + (n > 2 ? -6 : 6), g.Y(top * 0.93) + (small ? -8 : 6), n > 1 ? n + ' × one pump' : '', 'ta', n > 2 ? 'end' : ''));
  /* the station */
  var y = 34 + ph + 62, bw = small ? 128 : 190, r = small ? 13 : 16, st = sc.standby;
  if (ser) { o += T.line([[18, y + 34], [bw + 8, y + 34]], 'l-w'); for (i = 0; i < 3; i++) o += '<circle cx="' + (18 + r + i * (bw / 3) + 6) + '" cy="' + (y + 34) + '" r="' + r + '" class="f-s"/>' + pump(18 + r + i * (bw / 3) + 6, y + 34, r, i < n); o += T.text(18, y + 82, n + ' in series'); }
  else { o += T.line([[22, y - 10], [22, y + 84]], 'l-w') + T.line([[bw - 22, y - 10], [bw - 22, y + 84]], 'l-w') + T.line([[bw - 22, y + 34], [bw + 8, y + 34]], 'l-w'); for (i = 0; i < 3; i++) { var yy = y - 4 + i * 38, on = i < n && !(st && i === 2); o += T.line([[22, yy], [bw - 22, yy]], on ? 'l-w' : 'l-t thin dash') + '<circle cx="' + (bw / 2) + '" cy="' + yy + '" r="' + r + '" class="f-s"/>' + pump(bw / 2, yy, r, on); if (st && i === 2) o += T.text(bw / 2, yy + r + 15, 'standby', 'tk', 'middle'); } }
  var rx = bw + (small ? 26 : 44), dx = small ? 104 : 140, rd;
  if (sc.reads) rd = sc.reads; else rd = [['Total flow', D ? T.n(D.q, 0) + (small ? '' : ' m³/h') : 'none', D ? 'tw' : 'td'], ['Head', D ? T.n(D.h, ser ? 0 : 1) + ' m' : 'too low', ''], ser ? ['Shut-off head', T.n(n * 60, 0) + ' m', ''] : ['Each pump', T.n(D.q / n, 0) + (small ? '' : ' m³/h'), ''], ser ? ['Lift needed', '95 m', 'tf'] : ['Gain', '× ' + T.n(D.q / one.q, 2), 'tf']];
  rd.forEach(function (v, i) { o += T.read(rx + (i % 2) * dx, y + Math.floor(i / 2) * 56, v[0], v[1], v[2]); });
  return o;
}
var pf = function (t) { return Math.round(steps(Math.min(t, 3))) + ' of 3'; };
AS.define({ base: { ser: 0, ideal: 0 }, draw: draw, scenes: [
  { at: /Two ways to combine/, title: 'One pump on one pipeline', cap: 'The pump curve falls, the pipeline curve rises. The station can only work where they cross.', n: 1 },
  { at: /Parallel operation, and/, title: 'Add pumps and the point climbs', cap: 'More flow means more friction, so the crossing moves up as well as right. The dashed line is the flow you hoped for.', s: { ideal: 1 }, t: [1, 3.5], dur: 10, fmt: pf },
  { at: /Worked example: parallel/, title: 'Three pumps, 1.57 times the flow', cap: 'One pump gives 1,581 m³/h, two give 2,236 and three give 2,477.', t: [1, 3.5], dur: 10, fmt: pf },
  { at: /Series operation/, title: 'When the lift is higher than the pump', cap: 'This system starts at 95 m. One pump stops at 60 m, so the curves never meet and no water moves.', s: { ser: 1 }, n: 1 },
  { at: /Worked example: series/, title: 'Stack the heads', cap: 'The same flow passes through each pump. Two of them clear the 95 m lift, a third adds flow and head.', s: { ser: 1 }, t: [1, 3.5], dur: 10, fmt: pf },
  { at: /Staging logic/, title: 'The standby is there to wait', cap: 'Two duty pumps carry the peak. The third takes over when one is out, and counts for nothing in the capacity.', n: 2, standby: 1 }
] });
})();
