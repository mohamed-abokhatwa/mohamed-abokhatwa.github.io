/* the 12 km reference main: grade line, vessel and pressure trace, all from the model results in main12-data.js */
(function () {
'use strict';
var T = AS.T, D = window.M12, N = 41, HB = 10.33;
var km = function (i) { return i * 0.3; };
function cum(F, max) { var c = [F[0].slice()]; for (var k = 1; k < F.length; k++) c.push(F[k].map(function (v, i) { return max ? Math.max(v, c[k - 1][i]) : Math.min(v, c[k - 1][i]); })); return c; }
D.u.H[0] = D.steady; D.p.H[0] = D.steady;
var U = { dt: D.u.dt, H: D.u.H, lo: cum(D.u.H), hi: cum(D.u.H, 1) }, P = { dt: D.p.dt, H: D.p.H, lo: cum(D.p.H), hi: cum(D.p.H, 1) };
function at(S, key, t) { var x = T.clamp(t / S.dt, 0, S.H.length - 1), k = Math.min(S.H.length - 2, Math.floor(x)); return S[key][k].map(function (v, i) { return T.mix(v, S[key][k + 1][i], x - k); }); }
function gas(t) { var x = T.clamp(t, 0, 150), k = Math.min(149, Math.floor(x)); return T.mix(D.p.V[k], D.p.V[k + 1], x - k); }
var VMAX = Math.max.apply(null, D.p.V), TV = D.p.V.indexOf(VMAX);
function vessel(x, y, w, h, V, tag) {   /* 20 m3 shell: gas above, water below */
  var lv = y + 8 + (h - 16) * V / 20, id = 'c' + Math.round(x) + w;
  return '<clipPath id="' + id + '"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + w / 2.4 + '"/></clipPath><g clip-path="url(#' + id + ')">' + T.rect(x, y, w, h, 'f-a w1') + T.rect(x, lv, w, y + h - lv, 'f-w w2') + T.line([[x, lv], [x + w, lv]], 'l-w') + '</g><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + w / 2.4 + '" class="sl l-i"/>' + (tag ? T.text(x + w / 2, (y + lv) / 2 + 4, 'gas', 'ta', 'middle') + (h * (1 - V / 20) > 26 ? T.text(x + w / 2, (lv + y + h) / 2 + 4, 'water', 'tw', 'middle') : '') : '');
}
function draw(s, t, W, H, sc, small) {
  var prot = s.p > 0.5, S = prot ? P : U, x0 = 46, w = W - x0 - 14, ph = small ? 176 : 232, y0 = 34, o = '', h = at(S, 'H', t), lo = at(S, 'lo', t), hi = at(S, 'hi', t), V = gas(t), run = sc.sweep;
  if (sc.vmax) { V = gas(t); }
  var pts = function (a) { return a.map(function (v, i) { return [g.X(km(i)), g.Y(v)]; }); };
  var yt = s.top < 60 ? [-10, 0, 10, 20] : [0, 50, 100, 150, 200], g = T.plot(x0, y0, w, ph, [0, 12], [s.low, s.top], small ? [0, 6, 12] : [0, 3, 6, 9, 12], yt, 'Station (km)', 'Pressure head (m)');
  var a = '<clipPath id="pl' + (small ? 's' : 'b') + '"><rect x="' + x0 + '" y="' + (y0 - 3) + '" width="' + w + '" height="' + (ph + 6) + '"/></clipPath>' + g.s + '<g clip-path="url(#pl' + (small ? 's' : 'b') + ')">';
  if (s.top > 136) a += T.line([[x0, g.Y(136)], [x0 + w, g.Y(136)]], 'l-d thin dash') + T.text(x0 + w * 0.94, g.Y(136) + 15, 'allowable 136 m', 'td', 'end');
  a += T.line([[x0, g.Y(3)], [x0 + w, g.Y(3)]], 'l-d thin dash') + (s.top < 60 || s.lim > 0.5 ? T.text(x0 + w - 4, g.Y(3) + 15, 'limit +3 m', 'td', 'end') : '');
  if (s.ghost > 0.02) a += T.g(s.ghost, T.line(pts(D.umax), 'l-d thin') + T.line(pts(D.umin), 'l-d thin') + T.text(g.X(6), g.Y(D.umax[20]) - 7, 'without a vessel', 'td', 'middle'));
  if (run) {
    var vs = ['2', '2.5', '3', '3.5'], n = Math.min(3, Math.floor(t)), key = Object.keys(D.env).filter(function (q) { return +q === +vs[n]; })[0], e = D.env[key];
    vs.slice(0, n).forEach(function (v) { var q = Object.keys(D.env).filter(function (z) { return +z === +v; })[0]; a += T.line(pts(D.env[q].min), 'l-t thin'); });
    a += T.line(pts(e.min), e.lo >= 3 ? 'l-w' : 'l-f');
  } else {
    a += T.g(s.env, T.area(pts(hi), pts(lo), (prot ? 'f-w' : 'f-f') + ' w1') + T.line(pts(hi), (prot ? 'l-w' : 'l-f') + ' thin') + T.line(pts(lo), (prot ? 'l-w' : 'l-f') + ' thin'));
    a += T.line(pts(D.steady), 'l-t thin dash') + T.line(pts(h), prot ? 'l-w' : 'l-f');
  }
  a += '</g>'; o += T.g(1 - s.gas, a);
  if (s.gas > 0.01) {   /* the gas law: every state of the vessel is on this one line */
    var q = T.plot(x0, y0, w, ph, [0, 20], [0, 220], small ? [0, 10, 20] : [0, 5, 10, 15, 20], [0, 50, 100, 150, 200], 'Gas volume (m³)', 'Absolute pressure head (m)'), c = [], v, Hv = function (v) { return 95.33 * Math.pow(3.5 / v, 1.2); };
    for (v = 1.75; v <= 20; v += 0.25) c.push([q.X(v), q.Y(Hv(v))]);
    o += T.g(s.gas, q.s + T.line(c, 'l-a') + T.line([[q.X(V), q.Y(0)], [q.X(V), q.Y(Hv(V))], [q.X(0), q.Y(Hv(V))]], 'l-t thin dot') + T.circ(q.X(V), q.Y(Hv(V)), 6, 'f-f') + T.text(q.X(9), q.Y(120), 'H × V¹·² = constant', 'ta'));
  }
  /* lower half: the station and the main, or the pressure trace at the pump */
  var y1 = y0 + ph + 56, low = '', vw = small ? 50 : 66, vh = small ? 82 : 98, py = y1 + vh + 26, vx = small ? 58 : 74, tx = small ? W - 28 : W - 42;
  low += T.line([[18, py], [tx, py]], 'l-w') + T.circ(26, py, 12, 'f-s') + '<circle cx="26" cy="' + py + '" r="12" class="sl l-i"/>' + T.line([[20, py - 6], [33, py], [20, py + 6]], t > 0 && sc.t && !run ? 'l-d thin' : 'l-i thin') + T.rect(tx, py - 34, W - 12 - tx, 40, 'f-w w2') + T.line([[tx, py - 42], [tx, py + 6], [W - 12, py + 6], [W - 12, py - 42]], 'l-i thin');
  low += T.text(8, py + 30, t > 0 && sc.t && !run && !sc.steady ? 'tripped' : 'pumps') + T.text(W - 12, py + 30, 'delivery', '', 'end') + T.text((W + (small ? 40 : 60)) / 2, py + 30, small ? '12 km' : '12 km, DN800', '', 'middle');
  if (run) { V = [2, 2.5, 3, 3.5][Math.min(3, Math.floor(t))]; }
  low += T.g(s.ves, T.line([[vx + vw / 2, y1 + vh], [vx + vw / 2, py]], 'l-w') + vessel(vx, y1 - 4, vw, vh, V, !small || vh > 70));
  var rx = small ? 126 : 178, dx = small ? 116 : 150, r = [];
  if (run) r = [['Gas set at', T.n(V, 1) + ' m³', ''], ['Lowest on the line', (e.lo >= 0 ? '+' : '') + T.n(e.lo, 1) + ' m', e.lo >= 3 ? 'tw' : 'tf'], ['Result', e.lo >= 3 ? 'Passes' : 'Fails', e.lo >= 3 ? 'tw' : 'tf']];
  else if (sc.reads) r = sc.reads(t, V, h, lo, hi);
  else r = [['Head at the pump', T.n(h[0], h[0] < 20 ? 1 : 0) + ' m', prot ? 'tw' : 'tf'], prot ? ['Gas volume', T.n(V, 1) + ' m³', 'ta'] : ['Highest so far', T.n(Math.max.apply(null, hi), 0) + ' m', ''], ['Lowest so far', T.n(Math.min.apply(null, lo), 1) + ' m', '']];
  r.forEach(function (z, i) { low += T.read(rx + (i % 2) * dx, y1 + 8 + Math.floor(i / 2) * 50, z[0], z[1], z[2]); });
  o += T.g(1 - s.trace, low);
  if (s.trace > 0.01) {
    var th = H - y1 - 44, z = T.plot(x0, y1 + 6, w, th, [0, 150], [-20, 200], small ? [0, 50, 100, 150] : [0, 30, 60, 90, 120, 150], [0, 100, 200], 'Time after the trip (s)', 'Head at the pump (m)'), li = function (S, tt) { var b = []; for (var i = 0; i < S.H.length && i * S.dt <= tt; i++) b.push([z.X(i * S.dt), z.Y(S.H[i][0])]); return b; };
    var b = z.s; if (sc.cut) b += T.rect(z.X(sc.cut), y1 + 6, x0 + w - z.X(sc.cut), th, 'f-f w1') + T.line([[z.X(sc.cut), y1 + 6], [z.X(sc.cut), y1 + 6 + th]], 'l-f thin dash') + T.text(z.X(sc.cut) + 6, y1 + 20, 'missed by a ' + sc.cut + ' s run', 'tf');
    var u = li(prot ? P : U, t); if (u.length > 1) b += T.line(u, prot ? 'l-w' : 'l-f thin') + T.circ(u[u.length - 1][0], u[u.length - 1][1], 4.5, prot ? 'f-w' : 'f-f');
    o += T.g(s.trace, b);
  }
  return o;
}
var base = { p: 1, low: -20, top: 200, env: 0, ghost: 0, gas: 0, ves: 1, trace: 0, lim: 0 };
var steady = [['Head at the pump', '85.0 m', ''], ['Flow', '0.70 m³/s', '']];
var VESSEL = [
  { at: /How the Surge Vessel Works/, title: 'The pumps trip and the vessel answers', cap: 'The gas expands and pushes water into the main. Later the column swings back and squeezes the gas again.', t: [0, 150], dur: 15 },
  { at: /The Governing Equations/, title: 'One curve holds every state of the gas', cap: 'As the gas grows from 3.5 to 16.2 m³ its pressure slides down the curve, then climbs back past the start.', s: { gas: 1 }, t: [0, 150], dur: 15 },
  { at: /System Description/, title: 'The main, before anything happens', cap: 'Twelve kilometres of DN800. The head falls from 85.0 m at the pumps to 44.8 m at the delivery reservoir.', s: { lim: 1, ves: 0 }, reads: function () { return steady.concat([['Wave speed', '1,050 m/s', ''], ['Return time 2L/a', '22.9 s', '']]); } },
  { at: /Baseline Simulation/, title: 'No vessel: the column breaks', cap: 'The head drops to vapour along the line. When the cavities close, about 70 s in, the pressure jumps past the allowable. The exact peak depends on the model.', s: { p: 0, env: 1, ves: 0 }, t: [0, 75], dur: 16 },
  { at: /Steady gas pressure/, title: 'Where the gas starts', cap: '85.0 m of head plus the atmosphere is 95.33 m absolute, or 9.35 bar. Leave out the atmosphere and the whole sizing is wrong.', s: { gas: 1 }, reads: function () { return [['Absolute pressure', '9.35 bar', 'tf'], ['Gas volume', '3.5 m³', 'ta']]; } },
  { at: /Transient iteration/, title: 'Four tries at the gas volume', cap: 'A close look at the lowest pressure along the line. Only 3.5 m³ of gas keeps every point above +3 m.', s: { low: -10, top: 20 }, sweep: 1, t: [0, 3.999], dur: 8, fmt: function (t) { return 'run ' + (Math.min(3, Math.floor(t)) + 1); } },
  { at: /Final Results/, title: 'The same trip, now protected', cap: 'The shaded band is everywhere the pressure goes in 150 seconds. The thin red lines are the main without a vessel.', s: { env: 1, ghost: 1 }, t: [0, 150], dur: 15 },
  { at: /Minimum water reserve/, title: 'How close to empty it gets', cap: 'At its largest the gas fills 16.17 m³ of the 20 m³ shell. The last 3.83 m³ of water keeps the gas out of the main.', s: { env: 1 }, t: [0, TV], dur: 7, reads: function (t, V) { return [['Gas volume', T.n(V, 1) + ' m³', 'ta'], ['Water left', T.n(20 - V, 1) + ' m³', 'tw']]; } },
  { at: /Final Vessel Specification/, title: 'The vessel to order', cap: 'Every pressure in the band stays between +3 m and 136 m.', s: { env: 1 }, hold: 150, reads: function () { return [['Shell', '20 m³', ''], ['Gas at steady state', '3.5 m³', 'ta'], ['Lowest on the line', '+4.3 m', 'tw'], ['Highest', '119.2 m', 'tw']]; } }
];
var FLOW = [
  { at: /^Introduction/, title: 'The seconds a steady model never shows', cap: 'The reference main of this series: 12 km of DN800, 0.70 m³/s. Before the trip, nothing moves on the grade line.', s: { ves: 0 }, reads: function () { return steady; } },
  { at: /Step 1/, title: 'The pumps stop', cap: 'The first ten seconds after the station stops at once, the hard case used through this series. A real pump runs down on its inertia and falls more slowly.', s: { ves: 0, p: 0 }, t: [0, 10], dur: 9 },
  { at: /Step 3/, title: 'The wave travels at the speed you entered', cap: 'At 1,050 m/s the drop needs 11.4 s to reach the reservoir and 22.9 s to return. A wrong wave speed moves every event after it.', s: { ves: 0, p: 0 }, t: [0, 22.9], dur: 12, fmt: function (t) { return T.n(t, 1) + ' s'; } },
  { at: /Step 4/, title: 'Stop the run too early and you miss the peak', cap: 'The same main with a surge vessel. The highest pressure comes about 100 s after the trip, long after a 60 s run has ended.', s: { trace: 1 }, cut: 60, t: [0, 150], dur: 13 },
  { at: /Reading the Results/, title: 'The envelope, filled in as the run goes', cap: 'The upper and lower lines keep the highest and lowest head each point has seen so far. That band is what the results viewer shows you.', s: { ves: 0, p: 0, env: 1 }, t: [0, 75], dur: 16 },
  { at: /Column-Separation Slam/, title: 'The slam, slowed down', cap: 'Between 60 and 75 s the cavities close and the head at the pump jumps. Collapse peaks depend on the model, so read them as a warning.', s: { ves: 0, p: 0, env: 1, trace: 1 }, t: [60, 75], dur: 12, fmt: function (t) { return T.n(t, 1) + ' s'; } },
  { at: /Key Takeaways/, title: 'What the study is for', cap: 'The same trip with a 20 m³ surge vessel, inside both limits. The thin red lines are the main without it.', s: { env: 1, ghost: 1 }, t: [0, 150], dur: 15 }
];
AS.define({ base: base, draw: draw, scenes: /hammer-transient/.test(location.pathname) ? FLOW : VESSEL });
})();
