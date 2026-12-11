"""SurgeSpace-vs-HAMMER article, independent check of SurgeSpace's built-in rising main: own MOC written for this
check. 5 km DN600 (a = 1100 m/s) from the pumps (z 96 m) over the high point HP2600 (146 m) to a tank at 150 m,
531.8 L/s steady; profile from the example. The pumps stop at once behind their check valves; a 30 m3 vessel (15 m3 gas,
n = 1.2, 400 mm connection, k 0.5 out / 2.5 in) feeds the line; an air valve at HP2600 (100 mm in, 25 mm out,
Cd 0.6, isothermal air, Wylie & Streeter orifice mass flow); DVCM at the other nodes; quasi-steady friction with a
Darcy-Weisbach factor from Swamee-Jain (eps 0.1 mm) at each node's flow. Compare with SurgeSpace's 'check twin' run. Writes hammer_check.json."""
import json, math, os
import numpy as np
G, RHO = 9.80665, 998.2; PA = 101325.0; HB = PA / (RHO * G); HV = 2340.0 / (RHO * G) - HB
RA, TA = 287.1, 293.15; RHOA = PA / (RA * TA)
L, D, a, Q0 = 5000.0, 0.6, 1100.0, 0.5318   # SurgeSpace's steady flow (the example says 500 L/s nominal)
PROF = [(0, 96), (500, 104), (900, 116), (1200, 121), (1900, 136), (2600, 146), (3200, 140), (3800, 138), (4400, 143), (5000, 147)]
H0, HT = 96 + 75.48, 150.0
A = math.pi * D * D / 4; AC = math.pi * 0.4 ** 2 / 4
def mdot(cdA, pu, pd):   # mass flow from pu to pd through an orifice (kg/s), pu > pd, air at TA
    r = pd / pu
    if r > 0.528: return cdA * pu * math.sqrt(7.0 / (RA * TA) * (r ** 1.4286 - r ** 1.714))
    return 0.686 * cdA * pu / math.sqrt(RA * TA)
CIN, COUT = 0.6 * math.pi * 0.1 ** 2 / 4, 0.6 * math.pi * 0.025 ** 2 / 4
def run(N, T=400.0):
    dx = L / N; dt = dx / a; B = a / (G * A); x = np.arange(N + 1) * dx
    z = np.interp(x, [p[0] for p in PROF], [p[1] for p in PROF]); R = (H0 - HT) / Q0 ** 2 / N
    nu = 1.004e-6; fsj = lambda q: 0.25 / np.log10(1e-4 / (3.7 * D) + 5.74 / np.maximum(np.abs(q) / A * D / nu, 4000) ** 0.9) ** 2
    f0 = float(fsj(np.array([Q0]))[0]); Rf = lambda q: R * fsj(q) / f0
    H = H0 - np.arange(N + 1) * R * Q0 * Q0; QU = np.full(N + 1, Q0); QD = QU.copy(); cav = np.zeros(N + 1)
    kav = int(round(2600 / dx)); m_air = 0.0; V_air = 0.0
    n_ = 1.2; Vg = 15.0; Cg = (H0 - 96 + HB) * Vg ** n_; Qv_old = Q0
    rout, rin = 0.5 / (2 * G * AC * AC), 2.5 / (2 * G * AC * AC)
    pmin = H - z; pmax = H - z; tmin = np.zeros(N + 1); amax = (0.0, 0.0); gone = None; gmax = (Vg, 0.0)
    for s in range(int(round(T / dt))):
        t = (s + 1) * dt
        CP = H[:-1] + B * QD[:-1] - Rf(QD[:-1]) * QD[:-1] * np.abs(QD[:-1]); CM = H[1:] - B * QU[1:] + Rf(QU[1:]) * QU[1:] * np.abs(QU[1:])
        Hn = np.empty_like(H); QUn = np.empty_like(QU); QDn = np.empty_like(QD)
        cp, cm = CP[:-1], CM[1:]; hv = z[1:-1] + HV; hl = 0.5 * (cp + cm); c0 = cav[1:-1]; mode = (c0 > 0) | (hl < hv)
        hp = np.where(mode, hv, hl); qu = (cp - hp) / B; qd = (hp - cm) / B; cn = np.where(mode, c0 + (qd - qu) * dt, 0.0); col = mode & (cn <= 0)
        hp = np.where(col, hl, hp); ql = (cp - cm) / (2 * B); qu = np.where(mode & ~col, qu, ql); qd = np.where(mode & ~col, qd, ql)
        cav[1:-1] = np.where(col, 0.0, np.maximum(cn, 0.0)); Hn[1:-1] = hp; QUn[1:-1] = qu; QDn[1:-1] = qd
        # air valve node (overrides the DVCM result there)
        k = kav; cpk, cmk = CP[k - 1], CM[k]
        def air_after(h):
            p = max(RHO * G * (h - z[k] + HB), 500.0)
            md = mdot(CIN, PA, p) if p < PA else (-mdot(COUT, p, PA) if m_air > 0 else 0.0)
            m = max(m_air + dt * md, 0.0); return m, (m * RA * TA / p if m > 0 else 0.0)
        f = lambda h: (cpk - h) / B - (h - cmk) / B + (air_after(h)[1] - V_air) / dt
        lo, hi = z[k] + HV + 1e-9, max(H[k], z[k]) + 200
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if f(mid) > 0: lo = mid
            else: hi = mid
        h = 0.5 * (lo + hi); m_air, V_air = air_after(h); cav[k] = 0.0
        Hn[k] = h; QUn[k] = (cpk - h) / B; QDn[k] = (h - cmk) / B
        # vessel at node 0, pumps stopped: Qv = flow into the line
        def fv(q):
            Vn = Vg + 0.5 * dt * (q + Qv_old); hg = Cg / max(Vn, 1e-6) ** n_ - HB
            return 96 + hg - (rout if q > 0 else rin) * q * abs(q) - (CM[0] + B * q)
        lo, hi = -5.0, 5.0
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if fv(mid) > 0: lo = mid
            else: hi = mid
        q = 0.5 * (lo + hi); Vg = Vg + 0.5 * dt * (q + Qv_old); Qv_old = q
        Hn[0] = CM[0] + B * q; QUn[0] = QDn[0] = q
        Hn[-1] = HT; QUn[-1] = QDn[-1] = (CP[-1] - HT) / B
        H, QU, QD = Hn, QUn, QDn
        p = H - z; lower = p < pmin; pmin = np.where(lower, p, pmin); tmin = np.where(lower, t, tmin); np.maximum(pmax, p, out=pmax)
        if V_air > amax[0]: amax = (V_air, t)
        if gone is None and amax[0] > 1 and V_air <= 1e-6: gone = t
        if Vg > gmax[0]: gmax = (Vg, t)
    i = int(np.argmin(pmin))
    early = None
    return dict(air_max=round(amax[0], 2), air_max_t=round(amax[1], 1), air_gone_t=gone and round(gone, 1), gas_max=round(gmax[0], 2), gas_max_t=round(gmax[1], 1),
                psd_min=round(float(pmin[0]), 2), hp_min=round(float(pmin[kav]), 2), line_min=round(float(pmin[i]), 2), line_min_at=float(x[i]), line_min_t=round(float(tmin[i]), 1),
                line_max=round(float(pmax.max()), 2))
out = {}
for N in (100, 200):
    out['N%d' % N] = run(N); print(N, out['N%d' % N], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hammer_check.json'), 'w'))
