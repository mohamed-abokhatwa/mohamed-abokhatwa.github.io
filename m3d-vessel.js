/* m3d-vessel.js: a surge vessel at a pump station, cut open, in real size. The trip is calculated here with the method of characteristics on the
   site's reference main (12 km, DN800, 0.70 m3/s, 85.0 m to 44.8 m, a = 1,050 m/s, n = 1.2), the same as in surge-vessel.html. */
(function () {
'use strict';
var M3 = window.M3, P = M3.P, K = M3.K, T = M3.T, S = M3.S, RX = M3.RX, RY = M3.RY, RZ = M3.RZ, M = M3.M, PI = Math.PI, TP = 2 * PI, sin = Math.sin, cos = Math.cos, Mesh = M3.Mesh, box = M3.box, cyl = M3.cyl, lathe = M3.lathe;
var LINK = { free: [.5, .5], diff: [2, 10], plate: [25, 25] };
/* the pump stops at once behind an ideal check valve; the vessel feeds the main */
function trip(q) {
  var L = q.L || 12000, D = q.D || .8, a = q.a || 1050, Q0 = q.Q || .7, H0 = q.H0 || 85, Hr = q.Hr === undefined ? 44.8 : q.Hr, n = 1.2, g = 9.81, N = q.N || 120, A = PI * D * D / 4, B = a / (g * A), dt = L / N / a, R = (H0 - Hr) / (Q0 * Q0) / N, Av = PI * .16 / 4 * Math.pow((q.Dn || .4) / .4, 2), k = q.k, H = [], F = [], i, V = q.gas, C = (H0 + 10.33) * Math.pow(V, n), Qv = 0, out = { t: [], h: [], v: [], q: [], qm: [], lo: 1e9, hi: -1e9, dt: dt }, steps = Math.ceil((q.T || 150) / dt), s;
  for (i = 0; i <= N; i++) { H.push(H0 - R * i * Q0 * Q0); F.push(Q0); }
  for (s = 0; s <= steps; s++) {
    out.t.push(s * dt); out.h.push(H[0]); out.v.push(V); out.q.push(Qv); out.qm.push(F[0]); for (i = 0; i <= N; i++) { if (H[i] < out.lo) { out.lo = H[i]; out.lox = i / N; } if (H[i] > out.hi) out.hi = H[i]; }
    var h = H.slice(), f = F.slice(), cm = H[1] - B * F[1] + R * F[1] * Math.abs(F[1]), Q = Qv, it;
    for (it = 0; it < 40; it++) { var V1 = Math.max(.01, V + dt * (Q + Qv) / 2), kk = (Q > 0 ? k[0] : k[1]) / (2 * g * Av * Av), pg = C * Math.pow(V1, -n) - 10.33, e = pg - kk * Q * Math.abs(Q) - cm - B * Q, d = -n * (pg + 10.33) / V1 * dt / 2 - 2 * kk * Math.abs(Q) - B, x = e / d; Q -= x; if (Math.abs(x) < 1e-10) break; }
    V = Math.max(.01, V + dt * (Q + Qv) / 2); Qv = Q; h[0] = cm + B * Q; f[0] = Q;
    for (i = 1; i < N; i++) { var cp = H[i - 1] + B * F[i - 1] - R * F[i - 1] * Math.abs(F[i - 1]), cn = H[i + 1] - B * F[i + 1] + R * F[i + 1] * Math.abs(F[i + 1]); h[i] = (cp + cn) / 2; f[i] = (cp - cn) / (2 * B); }
    h[N] = Hr; f[N] = (H[N - 1] + B * F[N - 1] - R * F[N - 1] * Math.abs(F[N - 1]) - Hr) / B; H = h; F = f;
  }
  out.vmax = Math.max.apply(0, out.v); return out;
}
function at(r, y, t) { var x = Math.max(0, t) / r.dt, i = Math.min(y.length - 2, Math.floor(x)); return y[i] + (y[i + 1] - y[i]) * Math.min(1, x - i); }
if (window.M3D) M3D.scene('vessel', function (v) {
  var st = v.st, val = v.val, r, G, open = 1, pre = 4, spin = 0, parts = [], pr = v.data.mode;
  function geo() { var Vs = val.shell, R = Math.pow(Vs / (PI * 2.55), 1 / 3), b = R / 2, h = Vs / (PI * R * R) - 4 / 3 * b; G = { R: R, b: b, h: h, y: 2.55, H: h + 2 * b }; G.tab = [0]; for (var i = 0; i < 300; i++) { var y = (i + .5) / 300 * G.H, q = rad(y); G.tab.push(G.tab[i] + PI * q * q * G.H / 300); } }
  function rad(y) { var q; if (y < G.b) { q = 1 - y / G.b; return G.R * Math.sqrt(Math.max(0, 1 - q * q)); } if (y > G.b + G.h) { q = (y - G.b - G.h) / G.b; return G.R * Math.sqrt(Math.max(0, 1 - q * q)); } return G.R; }
  function level(w) { var i = 1; while (i < 300 && G.tab[i] < w) i++; return G.H * (i - 1 + (w - G.tab[i - 1]) / (G.tab[i] - G.tab[i - 1] || 1)) / 300; }
  function calc() { r = trip({ gas: val.gas, k: LINK[val.link] }); r.empty = r.vmax > val.shell; r.left = Math.max(0, 1 - r.vmax / val.shell); }
  function wedge(h) { var c = -.05, a = c + h - PI / 2, b = c - h + PI / 2; return { a: [sin(a), 0, cos(a), 0], b: [sin(b), 0, cos(b), 0] }; }
  function build() {
    geo(); var all = v.all, R = G.R, y0 = G.y, w = .03 + R * .012, k, HY = .86, rm = .42, ny = y0 + .02; parts = [];
    /* shell with nozzles, one closed solid that the wedge cuts */
    var sh = new Mesh(); sh.add(P.shell(R + w, G.h, G.b + w, w, K.vessel), T(0, y0 - w, 0)); sh.add(cyl(.11, .3, K.pipe), T(0, y0 + G.H, 0)); sh.add(M3.flange(.11, .09, 8), T(0, y0 + G.H + .3, 0)); v.shell = v.sec(sh);
    var ex = new Mesh(); [-.45, .45].forEach(function (z) { ex.add(P.eye(.09), M(T(-R * .3, y0 + G.H - R * .12, z * R), RY(PI / 2))); });
    /* manhole at the back left */ var mh = new Mesh(); mh.add(cyl(.33, .32, K.vessel), T(0, 0, 0)); mh.add(cyl(.46, .06, K.flange), T(0, .3, 0)); mh.add(cyl(.46, .07, K.flange), T(0, .37, 0)); for (k = 0; k < 16; k++) mh.add(M3.bolt(.016, .14), T(.4 * sin(k * TP / 16), .3, .4 * cos(k * TP / 16))); mh.add(P.eye(.04), T(0, .43, 0)); ex.add(mh, M(T(0, y0 + 1.25, 0), RY(-1.15), T(0, 0, R - .08), RX(PI / 2)));
    /* level glass on the right side */ var gx = R * 1.0, a = 1.62, L = G.H * .74, lg = new Mesh(); [0, 1].forEach(function (e) { lg.add(M3.rod([0, e * L, R - .04], [0, e * L, R + .26], .026, K.brass)); lg.add(cyl(.05, .12, K.brass), T(0, e * L - .06, R + .26)); }); ex.add(lg, M(T(0, y0 + G.H * .13, 0), RY(a))); v.lg = { y: y0 + G.H * .13, L: L, x: (R + .26) * sin(a), z: (R + .26) * cos(a) }; parts.glass = st.U(cyl(.032, 1, [.85, .93, .95, .16, 0, .05, 8], 16)); parts.col = st.U(cyl(.024, 1, [.12, .45, .72, 1, 0, .2, 0], 12));
    /* legs and feet */ for (k = 0; k < 4; k++) { a = PI / 4 + k * PI / 2; var q = R + w + .085, lx = q * sin(a), lz = q * cos(a), lh = y0 + G.b + .55; ex.add(box(.17, lh, .17, K.dark, .01), M(T(lx, lh / 2, lz), RY(a))); ex.add(box(.34, .62, .03, K.vessel, .006), M(T((R + w + .008) * sin(a), y0 + G.b + .3, (R + w + .008) * cos(a)), RY(a))); ex.add(box(.42, .04, .42, K.dark), T(lx, .19, lz)); ex.add(box(.62, .18, .62, K.conc), T(lx, .09, lz)); [-.14, .14].forEach(function (d) { ex.add(M3.prism(6, .03, .05, K.bolt), T(lx + d, .21, lz + .14)); ex.add(M3.prism(6, .03, .05, K.bolt), T(lx + d, .21, lz - .14)); }); }
    /* the main under the vessel, open towards the reader, with a check valve on the pump side */
    var O = .86, C = 1.16, x0 = -5.2, x1 = 6.6, cx = -2.7, pipe = function (a, b) { return M3.tube(M3.round([[a, HY, 0], [b, HY, 0]], .1, .4), rm, .04, K.pipe, 44, C + O, C - O + TP); }; all.add(pipe(x0, cx - .5)); all.add(pipe(cx + .5, x1)); all.add(M3.tube(M3.round([[-.42, HY, 0], [.42, HY, 0]], .1, .4), rm + .012, .05, K.pipe, 44)); [-.46, .46].forEach(function (x) { all.add(P.flangeX(rm, x), T(0, HY, 0)); }); [cx - .5, cx + .5].forEach(function (x) { all.add(P.flangeX(rm, x), T(0, HY, 0)); }); v.sec(P.swing(rm), T(cx, HY, 0), { a: [0, 0, 1, 0] }); parts.flap = st.U(P.flap(rm)); parts.fp = [cx - .14, HY + rm - .06, 0]; [-4.4, -1.55, 2.2, 5.2].forEach(function (x) { all.add(saddle(rm, HY), T(x, 0, 0)); }); all.add(P.flangeX(rm, 4.3), T(0, HY, 0));
    var wt = new Mesh(); wt.add(cyl(rm - .055, cx - .5 - x0, M3.WATER, 40), M(T(x0 + .01, HY, 0), M3.ALX)); wt.add(cyl(rm - .055, x1 - cx - .5, M3.WATER, 40), M(T(cx + .5, HY, 0), M3.ALX)); parts.main = st.U(wt); parts.wet = [{ o: st.U(P.wetSwing(rm)), t: T(cx, HY, 0) }];
    /* the connection: free, differential (check valve with a small bypass) or a plate */
    var up = y0 - w, r4 = .21, lk = val.link, nz = new Mesh(); nz.add(M3.tube(M3.round([[0, HY + rm - .06, 0], [0, up + .06, 0]], .1, .3), r4, .02, K.pipe, 36));
    if (lk === 'plate') { v.sec(M3.tube(M3.round([[0, HY + rm - .06, 0], [0, up + .06, 0]], .1, .3), r4, .02, K.pipe, 36), T(0, 0, 0), wedge(1.45)); v.sec(new Mesh().add(M3.flange(r4, .14, 12), T(0, 0, 0)).add(M3.ring(.105, .27, .02, K.brass), T(0, -.01, 0)), T(0, (HY + rm + up) / 2, 0), wedge(1.45)); }
    else if (lk === 'diff') { var my = (HY + rm + up) / 2; v.sec(M3.tube(M3.round([[0, HY + rm - .06, 0], [0, my - .3, 0]], .1, .3), r4, .02, K.pipe, 36), T(0, 0, 0), wedge(1.45)); v.sec(M3.tube(M3.round([[0, my + .3, 0], [0, up + .06, 0]], .1, .3), r4, .02, K.pipe, 36), T(0, 0, 0), wedge(1.45)); v.sec(P.swing(r4), M(T(0, my, 0), RZ(-PI / 2), S(.62, 1, 1)), { a: [0, 0, 1, 0] }); parts.f2 = st.U(P.flap(r4)); parts.f2p = [r4 - .06, my + .085, 0]; all.add(M3.pipe([[.16, my + .42, -.05], [.62, my + .42, -.05], [.62, my - .42, -.05], [.16, my - .42, -.05]], .06, K.pipe, .14)); all.add(P.flangeX(.06, .0), M(T(.62, my, -.05), RZ(PI / 2))); all.add(box(.16, .2, .16, K.body), T(.62, my, -.05)); all.add(P.handwheel(.11, K.yellow), M(T(.80, my, -.05), RZ(-PI / 2))); all.add(M3.rod([.68, my, -.05], [.8, my, -.05], .016, K.shaft)); }
    else v.sec(M3.tube(M3.round([[0, HY + rm - .06, 0], [0, up + .06, 0]], .1, .3), r4, .02, K.pipe, 36), T(0, 0, 0), wedge(1.45));
    /* water in the connection */
    (function () { var y0w = HY + rm - .08, y1w = up + .07, my = (HY + rm + up) / 2, q = r4 - .03, W = new Mesh(); if (lk === 'diff') { W.add(cyl(q, my - .3 - y0w, P.WET, 40), T(0, y0w, 0)); W.add(cyl(q, y1w - my - .3, P.WET, 40), T(0, my + .3, 0)); parts.wet.push({ o: st.U(P.wetSwing(r4)), t: M(T(0, my, 0), RZ(-PI / 2), S(.62, 1, 1)) }); } else W.add(cyl(q, y1w - y0w, P.WET, 40), T(0, y0w, 0)); parts.wet.push({ o: st.U(W), t: M3.ID }); parts.my = lk === 'diff' ? my : 99; })();
    if (lk !== 'plate') { ex.add(M3.flange(r4, .13, 12), T(0, up - .2, 0)); }
    /* gauge on the main */ all.add(P.gauge(), M(T(2.9, HY + rm - .02, .05), S(P.GS))); parts.need = st.U(P.needle()); parts.gl = st.U(P.glass()); parts.gp = [2.9, HY + rm - .02, .05];
    all.add(P.person(), M(T(-4.25, 0, 1.15), RY(.35))); [x0, x1].forEach(function (x) { all.add(P.flangeX(rm, x), T(0, HY, 0)); }); all.add(box(12.6, .1, 4.6, K.conc, .01), T(.6, -.05, 0)); v.sec(ex);
    /* water, gas, bladder */
    var o = [], N = 60; for (k = 0; k <= N; k++) { var y = G.H * k / N; o.push([rad(y) * .995, y]); } parts.w = st.U(lathe(o, 0, TP, 64, M3.WATER)); parts.gas = st.U(lathe(o, 0, TP, 64, [.95, .58, .16, .34, 0, .3, 0])); parts.top = st.U(lathe([[0, 0], [1, 0], [1, .004], [0, .004]], 0, TP, 64, M3.SURF));
    var rub = [.78, .40, .20, .80, 0, .5, 12], bo = o.map(function (q) { return [q[0] * .955, G.H / 2 + (q[1] - G.H / 2) * .985]; }); parts.bag = st.U(lathe(bo, 0, TP, 56, rub)); var hb = []; for (k = 0; k <= 16; k++) hb.push([sin(k / 16 * PI / 2), -cos(k / 16 * PI / 2)]); hb.push([0, 0]); parts.bot = st.U(lathe(hb, 0, TP, 56, rub)); parts.dot = st.U(M3.sphere(.03, [1, 1, 1, 1], 8)); parts.d = []; for (k = 0; k < 40; k++) parts.d.push({ u: M3.rnd(k), a: M3.rnd(k + 70), b: M3.rnd(k + 150), nz: k < 12 });
    parts.lv = v.label('\u00a0', [0, 0, 0], 'o3-g', true); parts.lg = v.label('\u00a0', [0, 0, 0], 'o3-g', true); parts.lm = v.label('\u00a0', [2.9, HY + rm + .62, .05], 'o3-g', true); v.label('Check valve', [cx, .02, .9]); v.label(lk === 'diff' ? 'Free out, throttled in' : lk === 'plate' ? 'Orifice plate' : 'Free connection', [.95, (HY + rm + up) / 2 + .1, 0]); v.label('Main, DN800', [5.4, HY + rm + .3, 0]);
    st.ground = { y: -.1, r: 17, cell: 1, c: [0, 0, 0] }; st.light = { c: [.4, 3.2, 0], r: 8.6 }; st.aoR = .55; st.hatch = 16;
    var top = y0 + G.H; v.S && (v.S.views = views()); }
  function saddle(r, h) { var p = [], k, w = r * 1.25, y = h - r * .45; p.push([-w, 0], [w, 0], [w, y]); for (k = 0; k <= 14; k++) { var a = Math.asin(.45) + (PI - 2 * Math.asin(.45)) * k / 14; p.push([r * cos(a), h - r * sin(a)]); } p.push([-w, y]); return new Mesh().add(M3.extrude(p, .3, K.conc), RY(PI / 2)); }
  function views() { var top = G.y + G.H; return { 'Whole vessel': { c: [.5, top * .5, 0], d: top * 2.2, yaw: -.42, pitch: .16 }, 'Inside': { c: [0, G.y + G.H * .42, 0], d: G.H * 1.95, yaw: -.2, pitch: .16 }, 'Connection': { c: [.1, 1.75, 0], d: 5, yaw: -.06, pitch: .16 } }; }
  function f(x, d) { return (x < 0 ? '\u2212' : '') + Math.abs(x).toFixed(d === undefined ? 1 : d); }
  var tt = 0; geo0(); function geo0() { val.shell = 20; geo(); }
  return {
    T: 150 + pre, t0: 0, speed: 8, wide: 1.15, lens: 1.9, range: [2.5, 34], views: views(),
    controls: [{ id: 'gas', t: 'Gas in normal running', min: 1.5, max: 8, step: .1, v: 3.5, f: function (x) { return x.toFixed(1) + ' m\u00b3'; } }, { id: 'shell', t: 'Size of the vessel', min: 10, max: 40, step: 1, v: 20, f: function (x) { return x + ' m\u00b3'; } }, { id: 'link', t: 'Connection to the main', of: [['free', 'Free'], ['diff', 'Differential'], ['plate', 'Plate']], v: 'diff' }, { id: 'type', t: 'Type', of: [['air', 'Air over water'], ['bag', 'Bladder']], v: 'air' }, { id: 'cut', t: 'Shell', of: [['open', 'Cut open'], ['shut', 'Closed']], v: 'open' }],
    build: function () { calc(); build(); }, change: function (id) { if (id === 'gas') calc(); else if (id === 'shell' || id === 'link' || id === '*') { calc(); v.fresh(); } },
    step: function (dt) { var go = val.cut === 'open' ? 1 : 0; open += (go - open) * (st.calm ? 1 : Math.min(1, dt * 5)); if (Math.abs(go - open) > .003) v.ask(); else open = go; },
    draw: function (dt) {
      var t = v.t - pre, V = Math.min(val.shell * .999, at(r, r.v, t)), h = t < 0 ? 85 : at(r, r.h, t), q = t < 0 ? 0 : at(r, r.q, t), qm = t < 0 ? .7 : at(r, r.qm, t), y = level(val.shell - V), Y = G.y + y, k, bag = val.type === 'bag';
      v.shell.p.cut = open > .01 ? wedge(open * 1.15) : null;
      parts.fl = parts.fl === undefined ? 1 : parts.fl + ((t < 0 ? 1 : 0) - parts.fl) * Math.min(1, dt * 10); if (st.calm) parts.fl = t < 0 ? 1 : 0; st.draw(parts.flap, M(T(parts.fp[0], parts.fp[1], 0), RZ(1.2 * parts.fl)));
      if (val.link === 'diff') { var o2 = q > .01 ? Math.min(1, q * 3 + .3) : 0; parts.fo = parts.fo === undefined ? o2 : parts.fo + (o2 - parts.fo) * Math.min(1, dt * 8); st.draw(parts.f2, M(T(parts.f2p[0], parts.f2p[1], 0), RZ(-PI / 2 + 1.1 * parts.fo), S(.62, 1, 1))); }
      st.draw(parts.main, M3.ID, { alpha: .9, cull: 1 }); parts.wet.forEach(function (w) { st.draw(w.o, w.t, { pre: 1, alpha: .62, cull: 1, nosh: 1 }); }); st.draw(parts.need, M(T(parts.gp[0], parts.gp[1] + .78 * P.GS, parts.gp[2]), S(P.GS), RZ(-(-2.2 + 4.4 * M3.clamp((h + 10) / 170, 0, 1)))));
      parts.d.forEach(function (p) { var s = p.nz ? q * 3.4 : 0, m = qm * 1.7; if (v.playing) p.u += dt * (p.nz ? s * .55 : m * .12) * 1.6; p.u = (p.u % 1 + 1) % 1; var a = p.a * TP, rr = Math.sqrt(p.b); if (p.nz) { if (Math.abs(q) < .004) return; var Yn = M3.lerp(G.y + Math.min(y, 1.2), 1.0, p.u), wn = Math.abs(Yn - parts.my) < .31 ? P.wetR.swing(.21, (Yn - parts.my) / -.62) : .18, xn = .14 * rr * cos(a); st.draw(parts.dot, T(xn, Yn, Math.sqrt(wn * wn - xn * xn) + .012), { flat: [1, 1, 1, .95] }); } else { var x = -5.1 + 11.6 * p.u, R2 = Math.abs(x + 2.7) < .5 ? P.wetR.swing(.42, x + 2.7) + .012 : .37; if (t >= 0 && x < 0) return; st.draw(parts.dot, M(T(x, .86 + R2 * cos(1.16 + (p.b - .5) * 1.4), R2 * sin(1.16 + (p.b - .5) * 1.4)), S(M3.clamp(1 + Math.abs(qm) * 4, 1, 4), 1, 1)), { flat: [1, 1, 1, .95] }); } });
      /* level glass */ var gy = M3.clamp((Y - v.lg.y) / v.lg.L, .001, 1); st.draw(parts.col, M(T(v.lg.x, v.lg.y, v.lg.z), S(1, v.lg.L * gy, 1)));
      st.draw(parts.w, T(0, G.y, 0), { clip: Y, t: 1, cull: 1, alpha: 1 });
      if (bag) { var bh = Math.min(y * .9, G.R * .55), R1 = Math.max(.02, rad(y) * .955), yb = Y; st.draw(parts.bag, T(0, G.y, 0), { cut: { a: [0, -1, 0, -yb] }, t: 1, back: 1 }); st.draw(parts.bot, M(T(0, yb, 0), S(R1, Math.max(.01, bh * .5), R1)), { t: 1, back: 1 }); }
      else st.draw(parts.top, M(T(0, Y, 0), S(rad(y) * .99, 1, rad(y) * .99)), { t: 1 });
      if (!bag) st.draw(parts.gas, T(0, G.y, 0), { cut: { a: [0, -1, 0, -Y] }, t: 1, cull: 1, alpha: M3.clamp(.3 + (h + 10) / 110, .25, 1.6) });
      st.draw(parts.glass, M(T(v.lg.x, v.lg.y, v.lg.z), S(1, v.lg.L, 1)), { t: 1 }); st.draw(parts.gl, M(T(parts.gp[0], parts.gp[1], parts.gp[2]), S(P.GS)), { t: 1, cull: 1 });
      parts.lm.e.textContent = f(h) + ' m'; parts.lg.p = [0, Math.min(G.y + G.H * .9, (Y + G.y + G.H) / 2), G.R * .3]; parts.lg.e.textContent = 'Gas ' + V.toFixed(1) + ' m\u00b3'; parts.lv.p = [0, Math.max(G.y + .25, (Y + G.y) / 2), G.R * .5]; parts.lv.e.textContent = 'Water ' + (val.shell - V).toFixed(1) + ' m\u00b3';
    },
    out: function () { var t = v.t - pre, h = t < 0 ? 85 : at(r, r.h, t), V = at(r, r.v, t), bad = r.lo < 3; return [['Pumps', t < 0 ? 'Running' : 'Stopped'], ['Gas pressure now, absolute', (95.33 * Math.pow(val.gas / V, 1.2) * .0980665).toFixed(2) + ' bar'], ['Lowest on the line, limit 3.0 m', r.lo < -9.8 ? 'Water breaks' : f(r.lo) + ' m', bad ? 'bad' : 'good'], ['Highest on the line, limit 136 m', r.lo < -9.8 ? 'Not reliable' : f(r.hi, 0) + ' m', r.hi > 136 || r.lo < -9.8 ? 'bad' : 'good'], ['Water left at the worst moment', r.empty ? 'Empty' : Math.round(r.left * 100) + ' %', r.empty || r.left < .1 ? 'bad' : 'good']]; },
    chart: function () { var x = [0, pre], y = [85, 85], i; for (i = 0; i < r.t.length; i += 4) { x.push(r.t[i] + pre); y.push(r.h[i]); } return { T: 150 + pre, lo: -20, hi: 160, ticks: [0, 50, 100, 150], lim: [3, 136], limt: 'Limits, 3 m and 136 m', s: [{ n: 'Pressure at the station, m', c: 'var(--accent)', x: x, y: y }] }; }
  };
});
if (typeof module !== 'undefined') module.exports = trip; window.M3trip = trip;
})();
