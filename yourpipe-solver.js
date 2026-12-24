/* yourpipe-solver.js: the reader's pipeline, method of characteristics.
   A line-by-line port of specs/yourpipe/moc_ref.py (itself specs/surge_data/fg_check.py with the pipeline as input).
   specs/yourpipe/check.py runs both on the field guide main and on random mains and requires them to agree. */
(function (root) {
'use strict';
var G = 9.80665, RHO = 998.2, PA = 101325.0;
var HB = PA / (RHO * G), HV = 2340.0 / (RHO * G) - HB;
var RA = 287.1, TA = 293.15, NU = 1.004e-6, WIND = 0.02, CHURN = 0.45;
var CURVES = {
  butterfly: [0, 0.01, 0.04, 0.09, 0.16, 0.26, 0.4, 0.57, 0.75, 0.92, 1],
  gate: [0, 0.0167, 0.0313, 0.0556, 0.1, 0.17, 0.333, 0.625, 1.25, 2.5, 5].map(function (v) { return Math.sqrt(v / 5); })
};
var DEFAULT = { L: 12000, D: 0.8, a: 1050, eps: 2.7e-3, prof: [[0, 0], [3000, 30], [5500, 12], [8000, 38], [12000, 25]],
  h_sump: 5, h_res: 44.8, k_valve: 0.2, q_duty: 0.7, h_duty: 80, h_shut: 100, eta: 0.80, rpm: 1480, inertia: 44.02 };

function inertiaEstimate(pkw, rpm) { var n = rpm / 1000; return 0.03768 * Math.pow(pkw / (n * n * n), 0.9556) + 0.0043 * Math.pow(pkw / n, 1.48); }
function relArea(law, s) {
  s = Math.min(1, Math.max(0, s)); var tab = CURVES[law], x = s * 10, i = Math.min(9, Math.floor(x));
  if (law === 'gate') { var a2 = tab[i] * tab[i], b2 = tab[i + 1] * tab[i + 1]; return Math.sqrt(a2 + (b2 - a2) * (x - i)); }
  return tab[i] + (tab[i + 1] - tab[i]) * (x - i);
}
function mdot(cdA, pu, pd) {
  var r = pd / pu;
  if (r > 0.528) return cdA * pu * Math.sqrt(7.0 / (RA * TA) * (Math.pow(r, 1.4286) - Math.pow(r, 1.714)));
  return 0.686 * cdA * pu / Math.sqrt(RA * TA);
}
function bisect(f, lo, hi, n) { n = n || 80; for (var k = 0; k < n; k++) { var mid = 0.5 * (lo + hi); if (f(mid) > 0) lo = mid; else hi = mid; } return 0.5 * (lo + hi); }
function nReaches(L) { return Math.min(400, Math.max(60, pyRound(L / 50))); }
function interp(x, xs, ys) {
  if (x <= xs[0]) return ys[0]; if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
  for (var i = 0; i < xs.length - 1; i++) if (x <= xs[i + 1]) return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i]);
  return ys[ys.length - 1];
}
/* numpy round-half-even, for int(round()) parity with Python */
function pyRound(v) { var f = Math.floor(v), d = v - f; if (Math.abs(d - 0.5) < 1e-12) return (f % 2 === 0) ? f : f + 1; return Math.round(v); }

function run(P, c) {
  c = c || {};
  var L = P.L, D = P.D, AW = P.a, EPS = P.eps, PROF = P.prof, HS = P.h_sump, HR = P.h_res, KE = P.k_valve;
  var AREA = Math.PI * D * D / 4, C0 = P.h_shut, KP = (P.h_shut - P.h_duty) / (P.q_duty * P.q_duty);
  var OMEGA0 = P.rpm * 2 * Math.PI / 60, ETA = P.eta, I = P.inertia;
  function fric(q) { var re = Math.max(Math.abs(q) / AREA * D / NU, 4000); var l = Math.log10(EPS / (3.7 * D) + 5.74 / Math.pow(re, 0.9)); return 0.25 / (l * l); }
  function steady() {
    var lo = 0, hi = Math.sqrt(C0 / KP);
    for (var k = 0; k < 200; k++) { var q = 0.5 * (lo + hi), f = fric(q), v = q / AREA;
      var need = (HR - HS) + f * L / D * v * v / (2 * G) + 2 * KE * v * v / (2 * G);
      if (C0 - KP * q * q > need) lo = q; else hi = q; }
    return 0.5 * (lo + hi);
  }
  var N = c.N || nReaches(L), TEND = c.T || 300;
  var dx = L / N, dt = dx / AW, B = AW / (G * AREA);
  var xs = PROF.map(function (p) { return p[0]; }), zs = PROF.map(function (p) { return p[1]; });
  var x = new Float64Array(N + 1), z = new Float64Array(N + 1), hv = new Float64Array(N + 1), i, k;
  for (i = 0; i <= N; i++) { x[i] = i * dx; z[i] = interp(x[i], xs, zs); hv[i] = z[i] + HV; }
  var Q0 = steady(), f0 = fric(Q0), v0 = Q0 / AREA;
  var QLIM = Math.max(5, 2 * Q0);   /* search range for the flow at the pump and the vessel, m3/s */
  var HM0 = HS + C0 - KP * Q0 * Q0 - KE * v0 * v0 / (2 * G);
  var H = new Float64Array(N + 1), QU = new Float64Array(N + 1), QD = new Float64Array(N + 1), cav = new Float64Array(N + 1);
  for (i = 0; i <= N; i++) { H[i] = HM0 - i * (f0 * dx / D * v0 * v0 / (2 * G)); QU[i] = Q0; QD[i] = Q0; }
  var Hst = Float64Array.from(H);
  var elastic = !!c.no_cavitation;
  var rr = dx / (2 * G * D * AREA * AREA);
  var P0 = RHO * G * Q0 * (HM0 - HS) / ETA, Tr = P0 / OMEGA0;
  var pump = { w: 1, closed: false, T_old: 0 };
  var mode = c.pump || 'trip', latch = !!c.latch, rampT = c.ramp_T || 0;
  function torque(w, q, hp, closed) { var t = 0, om = w * OMEGA0;
    if (q > 0 && om > 1e-12 && hp > 0) t += RHO * G * q * hp / (ETA * om);
    t += WIND * Tr * w * w; if (closed) t += CHURN * Tr * w * w; return t; }
  pump.T_old = torque(1, Q0, HM0 - HS, false);
  var tev = c.t_event == null ? 1.0 : c.t_event;
  function pumpFlow(Hn, w) { var arg = (HS + C0 * w * w - Hn) / KP; return arg > 0 ? Math.sqrt(arg) : 0; }

  var ves = null;
  if (c.vessel) {
    var Vt = c.vessel[0], pre = c.vessel[1];
    var Dv = Math.pow(2 * Vt / Math.PI, 1 / 3), Av = Math.PI * Dv * Dv / 4;
    var depth = function (Vg) { return (Vt - Vg) / Av; };
    var Vg = Vt * 0.5;
    for (k = 0; k < 200; k++) { var p0 = HM0 - z[0] - depth(Vg) + HB; Vg = Math.min(Vt, Vt * (pre + HB) / p0); }
    var dc = c.vessel_conn || 0.4, Ac = Math.PI * dc * dc / 4;
    ves = { Vt: Vt, Vg: Vg, Vg0: Vg, C: (HM0 - z[0] - depth(Vg) + HB) * Math.pow(Vg, 1.2), depth: depth, q_old: 0,
      rout: 0.5 / (2 * G * Ac * Ac), rin: 2.5 / (2 * G * Ac * Ac), minGas: Vg, maxGas: Vg, emptied: false };
  }
  function vesHead(qv) {
    var Vg = ves.Vg + 0.5 * dt * (qv + ves.q_old); Vg = Math.min(Math.max(Vg, 1e-6), ves.Vt);
    var hg = ves.C / Math.pow(Vg, 1.2) - HB + ves.depth(Vg) + z[0];
    return [hg - (qv > 0 ? ves.rout : ves.rin) * qv * Math.abs(qv), Vg];
  }
  var avs = (c.air || []).map(function (a) {
    return { k: Math.min(N - 1, Math.max(1, pyRound(a[0] / dx))), m: 0, V: 0, cin: 0.6 * Math.PI * a[1] * a[1] / 4, cout: 0.6 * Math.PI * a[2] * a[2] / 4, Vmax: 0 };
  });
  var law = c.law || 'butterfly', vclose = c.valve;
  function opening(t) {
    if (vclose == null || t <= tev) return 1;
    var tt = t - tev;
    if (typeof vclose === 'number') return Math.max(0, 1 - tt / vclose);
    for (var j = 0; j < vclose.length - 1; j++) { var A = vclose[j], Bp = vclose[j + 1]; if (tt <= Bp[0]) return A[1] + (Bp[1] - A[1]) * (tt - A[0]) / (Bp[0] - A[0]); }
    return vclose[vclose.length - 1][1];
  }
  var pmax = new Float64Array(N + 1), pmin = new Float64Array(N + 1), cavmax = new Float64Array(N + 1);
  for (i = 0; i <= N; i++) { pmax[i] = pmin[i] = H[i] - z[i]; }
  var pumpCav = 0;
  var watch = c.watch || [0];
  var hist = { t: [], p: watch.map(function () { return []; }), cav: [], w: [] };
  var nsteps = pyRound(TEND / dt), every = Math.max(1, pyRound((c.hist_dt || 0.5) / dt));
  var CP = new Float64Array(N), CM = new Float64Array(N);
  var Hn = new Float64Array(N + 1), QUn = new Float64Array(N + 1), QDn = new Float64Array(N + 1);
  for (var s = 0; s < nsteps; s++) {
    var t = (s + 1) * dt;
    for (i = 0; i < N; i++) {
      var qd_ = QD[i], qu_ = QU[i + 1];
      CP[i] = H[i] + B * qd_ - fric(qd_) * rr * qd_ * Math.abs(qd_);
      CM[i] = H[i + 1] - B * qu_ + fric(qu_) * rr * qu_ * Math.abs(qu_);
    }
    for (i = 1; i < N; i++) {
      var cp = CP[i - 1], cm = CM[i], hl = 0.5 * (cp + cm);
      if (elastic) { Hn[i] = hl; QUn[i] = QDn[i] = (cp - cm) / (2 * B); continue; }
      var c0 = cav[i], m = (c0 > 0) || (hl < hv[i]);
      var hp = m ? hv[i] : hl, qu = (cp - hp) / B, qd = (hp - cm) / B;
      var cn = m ? c0 + (qd - qu) * dt : 0, col = m && cn <= 0;
      if (col) hp = hl;
      var ql = (cp - cm) / (2 * B);
      if (!(m && !col)) { qu = ql; qd = ql; }
      cav[i] = col ? 0 : Math.max(cn, 0);
      Hn[i] = hp; QUn[i] = qu; QDn[i] = qd;
    }
    avs.forEach(function (av) {
      var kk = av.k, cpk = CP[kk - 1], cmk = CM[kk];
      function after(h) {
        var pa = Math.max(RHO * G * (h - z[kk] + HB), 500), md;
        if (pa < PA) md = mdot(av.cin, PA, pa); else if (av.m > 0) md = -mdot(av.cout, pa, PA); else md = 0;
        var mm = Math.max(av.m + dt * md, 0);
        return [mm, mm > 0 ? mm * RA * TA / pa : 0];
      }
      var fa = function (h) { return (cpk - h) / B - (h - cmk) / B + (after(h)[1] - av.V) / dt; };
      var h = bisect(fa, hv[kk] + 1e-9, Math.max(H[kk], z[kk]) + 300, 90);
      var r = after(h); av.m = r[0]; av.V = r[1]; cav[kk] = 0; av.Vmax = Math.max(av.Vmax, av.V);
      Hn[kk] = h; QUn[kk] = (cpk - h) / B; QDn[kk] = (h - cmk) / B;
    });
    var cm0 = CM[0], wg, a_ = 0;
    if (mode === 'trip' && t > tev) { a_ = dt / (I * OMEGA0); wg = Math.max(pump.w - a_ * pump.T_old, 0); }
    else if (mode === 'ramp' && t > tev) wg = Math.max(0, 1 - (t - tev) / rampT);
    else wg = 1;
    var solve0 = function (w) {
      var qpf = (pump.closed && latch) ? function () { return 0; } : function (h) { return pumpFlow(h, w); };
      if (!ves) { var g = function (h) { return qpf(h) - (h - cm0) / B; };
        var h = bisect(g, Math.min(cm0, HV) - 50, cm0 + B * QLIM + 200); return [h, qpf(h), null]; }
      var g2 = function (qv) { var vh = vesHead(qv)[0]; return vh - cm0 - B * (qpf(vh) + qv); };
      if (ves.Vg >= ves.Vt - 1e-9 && g2(0) > 0) return null;
      var qv = bisect(g2, -QLIM, ves.Vg < ves.Vt - 1e-9 ? QLIM : 0), r = vesHead(qv);
      return [r[0], qpf(r[0]) + qv, [qv, r[1]]];
    };
    var dead = ves !== null && solve0(wg) === null, h0, q0, vs, qp, sol;
    if (dead) { h0 = cm0; q0 = 0; vs = null; }
    else if (mode === 'trip' && t > tev) {
      for (k = 0; k < 60; k++) {
        sol = solve0(wg); h0 = sol[0]; q0 = sol[1]; vs = sol[2];
        qp = q0 - (vs ? vs[0] : 0);
        var ct = (pump.closed && latch) || qp <= 0;
        var Tn = torque(wg, qp, h0 - HS, ct);
        var wn = Math.max(pump.w - 0.5 * a_ * (pump.T_old + Tn), 0);
        if (Math.abs(wn - wg) < 1e-13) { wg = wn; break; }
        wg = wn;
      }
      sol = solve0(wg); h0 = sol[0]; q0 = sol[1]; vs = sol[2];
      qp = q0 - (vs ? vs[0] : 0);
      var ct2 = (pump.closed && latch) || qp <= 0;
      pump.T_old = torque(wg, qp, h0 - HS, ct2); pump.closed = ct2; pump.w = wg;
    }
    if (!dead && !(mode === 'trip' && t > tev)) {
      sol = solve0(wg); h0 = sol[0]; q0 = sol[1]; vs = sol[2];
      qp = q0 - (vs ? vs[0] : 0);
      if (t > tev && qp <= 0 && mode === 'ramp') pump.closed = true;
      pump.w = wg;
    }
    if (((!ves && pump.closed) || dead) && !elastic) {
      if (pumpCav > 0 || cm0 < hv[0]) {
        var qd0 = (hv[0] - cm0) / B, pc = pumpCav + qd0 * dt;
        if (pc > 0) { pumpCav = pc; h0 = hv[0]; q0 = qd0; } else { pumpCav = 0; h0 = cm0; q0 = 0; }
      } else { h0 = cm0; q0 = 0; }
    }
    if (vs) { ves.q_old = vs[0]; ves.Vg = vs[1]; ves.minGas = Math.min(ves.minGas, ves.Vg); ves.maxGas = Math.max(ves.maxGas, ves.Vg); if (ves.Vg >= ves.Vt - 1e-6) ves.emptied = true; }
    Hn[0] = h0; QUn[0] = QDn[0] = q0; cav[0] = pumpCav;
    var tau = relArea(law, opening(t)), cpN = CP[N - 1], qn;
    if (tau <= 1e-9) qn = 0;
    else { var rv = KE / (2 * G * AREA * AREA * tau * tau), dh = cpN - HR;
      qn = dh >= 0 ? (-B + Math.sqrt(B * B + 4 * rv * dh)) / (2 * rv) : -(-B + Math.sqrt(B * B - 4 * rv * dh)) / (2 * rv); }
    var hN = cpN - B * qn;
    if (!elastic && hN < hv[N]) hN = hv[N];
    Hn[N] = hN; QUn[N] = QDn[N] = qn;
    var sw;
    sw = H; H = Hn; Hn = sw; sw = QU; QU = QUn; QUn = sw; sw = QD; QD = QDn; QDn = sw;
    var csum = 0;
    for (i = 0; i <= N; i++) { var pi = H[i] - z[i]; if (pi > pmax[i]) pmax[i] = pi; if (pi < pmin[i]) pmin[i] = pi; if (cav[i] > cavmax[i]) cavmax[i] = cav[i]; csum += cav[i]; }
    if (s % every === 0) { hist.t.push(t); hist.w.push(pump.w); hist.cav.push(csum); for (k = 0; k < watch.length; k++) hist.p[k].push(H[watch[k]] - z[watch[k]]); }
  }
  var imax = 0, imin = 0, icav = 0, csum2 = 0;
  for (i = 0; i <= N; i++) { if (pmax[i] > pmax[imax]) imax = i; if (pmin[i] < pmin[imin]) imin = i; if (cavmax[i] > cavmax[icav]) icav = i; csum2 += cavmax[i]; }
  var o = { N: N, dt: dt, q0: Q0, v0: v0, h_m0: HM0, f0: f0, max: pmax[imax], max_at: x[imax], min: pmin[imin], min_at: x[imin],
    cav: cavmax[icav], cav_at: x[icav], cav_sum: csum2, x: Array.from(x), z: Array.from(z), h_steady: Array.from(Hst),
    pmax: Array.from(pmax), pmin: Array.from(pmin), hist: hist };
  if (ves) o.vessel = { gas0: ves.Vg0, minGas: ves.minGas, maxGas: ves.maxGas, emptied: ves.emptied };
  if (avs.length) o.air = avs.map(function (a) { return a.Vmax; });
  return o;
}
var api = { run: run, DEFAULT: DEFAULT, inertiaEstimate: inertiaEstimate, nReaches: nReaches, HV: HV, G: G };
if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.YPSolver = api;
})(typeof window !== 'undefined' ? window : this);
