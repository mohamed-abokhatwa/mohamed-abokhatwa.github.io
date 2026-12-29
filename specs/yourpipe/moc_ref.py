"""Your-pipeline pilot: reference solver in Python.

specs/surge_data/fg_check.py (the independent MOC check of the field guide's one pipeline) with every pipeline value
turned into an input, so the reader's own main can be run. The browser solver (yourpipe.js, solve()) is a line-by-line
port of this file; check.py runs both on the field guide main and on random mains and requires them to agree.

Model (as fg_check, which has the pump at level 0; here the vessel sits at the pipe level of the pump, whatever it is): one pipe of uniform bore, Darcy-Weisbach friction (Swamee-Jain, quasi-steady), discrete vapour
cavities at every node, a pump with an ideal check valve running down on its inertia (or a prescribed speed ramp),
an optional bladder vessel at the pump, optional double-acting air valves, and an end valve (k 0.2 open) to the
delivery reservoir. A station valve of k 0.2 sits after the pump. The check valve reopens whenever the sump stands
higher than the line."""
import math
import numpy as np

G, RHO = 9.80665, 998.2
PA = 101325.0
HB = PA / (RHO * G)
HV = 2340.0 / (RHO * G) - HB
RA, TA = 287.1, 293.15
NU = 1.004e-6
WIND, CHURN = 0.02, 0.45
CURVES = dict(butterfly=[0, 0.01, 0.04, 0.09, 0.16, 0.26, 0.4, 0.57, 0.75, 0.92, 1],
              gate=[math.sqrt(v / 5) for v in (0, 0.0167, 0.0313, 0.0556, 0.1, 0.17, 0.333, 0.625, 1.25, 2.5, 5)])

# the field guide's one pipeline
DEFAULT = dict(L=12000.0, D=0.8, a=1050.0, eps=2.7e-3, prof=[(0, 0.0), (3000, 30.0), (5500, 12.0), (8000, 38.0), (12000, 25.0)],
               h_sump=5.0, h_res=44.8, k_valve=0.2, q_duty=0.7, h_duty=80.0, h_shut=100.0, eta=0.80, rpm=1480.0, inertia=44.02)


def inertia_estimate(p_kw, rpm):
    """Pump + motor moment of inertia (kg m2) from shaft power and speed (Thorley's correlations)."""
    n = rpm / 1000.0
    return 0.03768 * (p_kw / n ** 3) ** 0.9556 + 0.0043 * (p_kw / n) ** 1.48


def rel_area(law, s):
    s = min(1.0, max(0.0, s)); tab = CURVES[law]; x = s * 10; i = min(9, int(x))
    if law == 'gate':
        a2, b2 = tab[i] ** 2, tab[i + 1] ** 2
        return math.sqrt(a2 + (b2 - a2) * (x - i))
    return tab[i] + (tab[i + 1] - tab[i]) * (x - i)


def mdot(cdA, pu, pd):
    r = pd / pu
    if r > 0.528:
        return cdA * pu * math.sqrt(7.0 / (RA * TA) * (r ** 1.4286 - r ** 1.714))
    return 0.686 * cdA * pu / math.sqrt(RA * TA)


def bisect(f, lo, hi, n=80):
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def n_reaches(L):
    return int(min(400, max(60, round(L / 50.0))))


def run(P, case):
    L, D, A_WAVE, EPS = P['L'], P['D'], P['a'], P['eps']
    PROF = P['prof']; H_SUMP, H_RES, K_END = P['h_sump'], P['h_res'], P['k_valve']
    AREA = math.pi * D * D / 4
    C0 = P['h_shut']; KP = (P['h_shut'] - P['h_duty']) / P['q_duty'] ** 2
    OMEGA0 = P['rpm'] * 2 * math.pi / 60; ETA = P['eta']; I = P['inertia']

    def fric(q):
        re = np.maximum(np.abs(q) / AREA * D / NU, 4000.0)
        return 0.25 / np.log10(EPS / (3.7 * D) + 5.74 / re ** 0.9) ** 2

    def steady():
        lo, hi = 0.0, math.sqrt(C0 / KP)
        for _ in range(200):
            q = 0.5 * (lo + hi)
            f = float(fric(np.array([q]))[0]); v = q / AREA
            need = (H_RES - H_SUMP) + f * L / D * v * v / (2 * G) + 2 * K_END * v * v / (2 * G)
            if C0 - KP * q * q > need:
                lo = q
            else:
                hi = q
        return 0.5 * (lo + hi)

    N = case.get('N', n_reaches(L))
    T_END = case.get('T', 300.0)
    dx = L / N; dt = dx / A_WAVE; B = A_WAVE / (G * AREA)
    x = np.arange(N + 1) * dx
    z = np.interp(x, [p[0] for p in PROF], [p[1] for p in PROF])
    hv = z + HV
    Q0 = steady()
    QLIM = max(5.0, 2 * Q0)   # search range for the flow at the pump and the vessel, m3/s
    f0 = float(fric(np.array([Q0]))[0])
    Rr = lambda q: fric(q) * dx / (2 * G * D * AREA * AREA)
    v0 = Q0 / AREA
    H_M0 = H_SUMP + C0 - KP * Q0 * Q0 - K_END * v0 * v0 / (2 * G)
    H = H_M0 - np.arange(N + 1) * (f0 * dx / D * v0 * v0 / (2 * G))
    H_steady = H.copy()
    QU = np.full(N + 1, Q0); QD = QU.copy(); cav = np.zeros(N + 1)
    elastic = case.get('no_cavitation', False)

    P0 = RHO * G * Q0 * (H_M0 - H_SUMP) / ETA
    Tr = P0 / OMEGA0
    pump = dict(w=1.0, closed=False, T_old=None)
    mode = case.get('pump', 'trip')
    latch = case.get('latch', False)
    ramp_T = case.get('ramp_T', 0.0)

    def torque(w, q, hp, closed):
        t = 0.0; om = w * OMEGA0
        if q > 0 and om > 1e-12 and hp > 0:
            t += RHO * G * q * hp / (ETA * om)
        t += WIND * Tr * w * w
        if closed:
            t += CHURN * Tr * w * w
        return t

    pump['T_old'] = torque(1.0, Q0, H_M0 - H_SUMP, False)
    t_ev = case.get('t_event', 1.0)

    def pump_flow(Hn, w):
        arg = (H_SUMP + C0 * w * w - Hn) / KP
        return math.sqrt(arg) if arg > 0 else 0.0

    ves = None
    if case.get('vessel'):
        Vt, pre = case['vessel']
        Dv = (2 * Vt / math.pi) ** (1 / 3); Av = math.pi * Dv * Dv / 4
        depth = lambda Vg: (Vt - Vg) / Av
        Vg = Vt * 0.5
        for _ in range(200):
            p0 = H_M0 - z[0] - depth(Vg) + HB
            Vg = min(Vt, Vt * (pre + HB) / p0)
        dc = case.get('vessel_conn', 0.4)
        Ac = math.pi * dc ** 2 / 4
        ves = dict(Vt=Vt, Vg=Vg, Vg0=Vg, C=(H_M0 - z[0] - depth(Vg) + HB) * Vg ** 1.2, depth=depth, q_old=0.0,
                   rout=0.5 / (2 * G * Ac * Ac), rin=2.5 / (2 * G * Ac * Ac), minGas=Vg, maxGas=Vg, emptied=False)

    def ves_head(qv):
        Vg = ves['Vg'] + 0.5 * dt * (qv + ves['q_old'])
        Vg = min(max(Vg, 1e-6), ves['Vt'])
        hg = ves['C'] / Vg ** 1.2 - HB + ves['depth'](Vg) + z[0]          # vessel at the pipe level of the pump
        return hg - (ves['rout'] if qv > 0 else ves['rin']) * qv * abs(qv), Vg

    avs = []
    for (xa, din, dout) in case.get('air', []):
        k = min(N - 1, max(1, int(round(xa / dx))))
        avs.append(dict(k=k, m=0.0, V=0.0, cin=0.6 * math.pi * din ** 2 / 4, cout=0.6 * math.pi * dout ** 2 / 4, Vmax=0.0))

    law = case.get('law', 'butterfly')
    vclose = case.get('valve')

    def opening(t):
        if vclose is None or t <= t_ev:
            return 1.0
        tt = t - t_ev
        if isinstance(vclose, (int, float)):
            return max(0.0, 1.0 - tt / vclose)
        pts = vclose
        for (ta, sa), (tb, sb) in zip(pts, pts[1:]):
            if tt <= tb:
                return sa + (sb - sa) * (tt - ta) / (tb - ta)
        return pts[-1][1]

    p = H - z
    pmax, pmin = p.copy(), p.copy(); cavmax = np.zeros(N + 1)
    pump_cav = 0.0
    watch = case.get('watch', [0])
    hist = dict(t=[], p=[[] for _ in watch], cav=[], w=[])
    if case.get('flows'): hist.update(qu=[], qd=[])   # flow on each side of the node case['flows']
    nsteps = int(round(T_END / dt))
    every = max(1, int(round(case.get('hist_dt', 0.5) / dt)))
    for s in range(nsteps):
        t = (s + 1) * dt
        R_d = Rr(QD[:-1]); R_u = Rr(QU[1:])
        CP = H[:-1] + B * QD[:-1] - R_d * QD[:-1] * np.abs(QD[:-1])
        CM = H[1:] - B * QU[1:] + R_u * QU[1:] * np.abs(QU[1:])
        Hn = np.empty_like(H); QUn = np.empty_like(QU); QDn = np.empty_like(QD)
        cp, cm = CP[:-1], CM[1:]
        hl = 0.5 * (cp + cm)
        if elastic:
            Hn[1:-1] = hl; QUn[1:-1] = QDn[1:-1] = (cp - cm) / (2 * B)
        else:
            c0 = cav[1:-1]; m = (c0 > 0) | (hl < hv[1:-1])
            hp = np.where(m, hv[1:-1], hl); qu = (cp - hp) / B; qd = (hp - cm) / B
            cn = np.where(m, c0 + (qd - qu) * dt, 0.0); col = m & (cn <= 0)
            hp = np.where(col, hl, hp); ql = (cp - cm) / (2 * B)
            qu = np.where(m & ~col, qu, ql); qd = np.where(m & ~col, qd, ql)
            cav[1:-1] = np.where(col, 0.0, np.maximum(cn, 0.0))
            Hn[1:-1] = hp; QUn[1:-1] = qu; QDn[1:-1] = qd
        for av in avs:
            k = av['k']; cpk, cmk = CP[k - 1], CM[k]

            def after(h, av=av, k=k):
                pa = max(RHO * G * (h - z[k] + HB), 500.0)
                if pa < PA:
                    md = mdot(av['cin'], PA, pa)
                elif av['m'] > 0:
                    md = -mdot(av['cout'], pa, PA)
                else:
                    md = 0.0
                mm = max(av['m'] + dt * md, 0.0)
                return mm, (mm * RA * TA / pa if mm > 0 else 0.0)
            fa = lambda h: (cpk - h) / B - (h - cmk) / B + (after(h)[1] - av['V']) / dt
            h = bisect(fa, hv[k] + 1e-9, max(H[k], z[k]) + 300.0, 90)
            av['m'], av['V'] = after(h); cav[k] = 0.0
            av['Vmax'] = max(av['Vmax'], av['V'])
            Hn[k] = h; QUn[k] = (cpk - h) / B; QDn[k] = (h - cmk) / B
        cm0 = CM[0]
        if mode == 'trip' and t > t_ev:
            a_ = dt / (I * OMEGA0)
            w_g = max(pump['w'] - a_ * pump['T_old'], 0.0)
        elif mode == 'ramp' and t > t_ev:
            w_g = max(0.0, 1.0 - (t - t_ev) / ramp_T)
        else:
            w_g = 1.0

        def solve0(w):
            if pump['closed'] and latch:
                qp_fn = lambda h: 0.0
            else:
                qp_fn = lambda h: pump_flow(h, w)
            if ves is None:
                g = lambda h: qp_fn(h) - (h - cm0) / B
                h = bisect(g, min(cm0, HV) - 50, cm0 + B * QLIM + 200)
                return h, qp_fn(h), None
            g = lambda qv: ves_head(qv)[0] - cm0 - B * (qp_fn(ves_head(qv)[0]) + qv)
            if ves['Vg'] >= ves['Vt'] - 1e-9 and g(0.0) > 0:
                return None
            qv = bisect(g, -QLIM, QLIM if ves['Vg'] < ves['Vt'] - 1e-9 else 0.0)
            h, Vg = ves_head(qv)
            return h, qp_fn(h) + qv, (qv, Vg)

        dead = ves is not None and solve0(w_g) is None
        if dead:
            h0, q0, vs = cm0, 0.0, None
        elif mode == 'trip' and t > t_ev:
            for _ in range(60):
                h0, q0, vs = solve0(w_g)
                qp = q0 - (vs[0] if vs else 0.0)
                closed_t = (pump['closed'] and latch) or qp <= 0.0
                Tn = torque(w_g, qp, h0 - H_SUMP, closed_t)
                w_new = max(pump['w'] - 0.5 * a_ * (pump['T_old'] + Tn), 0.0)
                if abs(w_new - w_g) < 1e-13:
                    w_g = w_new; break
                w_g = w_new
            h0, q0, vs = solve0(w_g)
            qp = q0 - (vs[0] if vs else 0.0)
            closed_t = (pump['closed'] and latch) or (qp <= 0.0)
            pump['T_old'] = torque(w_g, qp, h0 - H_SUMP, closed_t)
            pump['closed'] = closed_t; pump['w'] = w_g
        if not dead and not (mode == 'trip' and t > t_ev):
            h0, q0, vs = solve0(w_g)
            qp = q0 - (vs[0] if vs else 0.0)
            if t > t_ev and qp <= 0.0 and mode == 'ramp':
                pump['closed'] = True
            pump['w'] = w_g
        if ((ves is None and pump['closed']) or dead) and not elastic:
            if pump_cav > 0 or cm0 < hv[0]:
                qd0 = (hv[0] - cm0) / B
                pc = pump_cav + qd0 * dt
                if pc > 0:
                    pump_cav = pc; h0, q0 = hv[0], qd0
                else:
                    pump_cav = 0.0; h0, q0 = cm0, 0.0
            else:
                h0, q0 = cm0, 0.0
        if vs:
            ves['q_old'], ves['Vg'] = vs
            ves['minGas'] = min(ves['minGas'], ves['Vg']); ves['maxGas'] = max(ves['maxGas'], ves['Vg'])
            if ves['Vg'] >= ves['Vt'] - 1e-6:
                ves['emptied'] = True
        Hn[0] = h0; QUn[0] = QDn[0] = q0
        cav[0] = pump_cav
        tau = rel_area(law, opening(t))
        cpN = CP[-1]
        if tau <= 1e-9:
            qn = 0.0
        else:
            rv = K_END / (2 * G * AREA * AREA * tau * tau)
            dh = cpN - H_RES
            if dh >= 0:
                qn = (-B + math.sqrt(B * B + 4 * rv * dh)) / (2 * rv)
            else:
                qn = -(-B + math.sqrt(B * B - 4 * rv * dh)) / (2 * rv)
        hN = cpN - B * qn
        if not elastic and hN < hv[-1]:
            hN = hv[-1]
        Hn[-1] = hN; QUn[-1] = QDn[-1] = qn
        H, QU, QD = Hn, QUn, QDn
        p = H - z
        if s % every == 0:
            hist['t'].append(t); hist['w'].append(pump['w']); hist['cav'].append(float(cav.sum()))
            for j, k in enumerate(watch):
                hist['p'][j].append(float(p[k]))
            if 'qu' in hist: k = case['flows']; hist['qu'].append(float(QU[k])); hist['qd'].append(float(QD[k]))
        np.maximum(pmax, p, out=pmax); np.minimum(pmin, p, out=pmin); np.maximum(cavmax, cav, out=cavmax)
    imax, imin, icav = int(np.argmax(pmax)), int(np.argmin(pmin)), int(np.argmax(cavmax))
    o = dict(N=N, dt=dt, q0=Q0, v0=v0, h_m0=H_M0, f0=f0, max=float(pmax[imax]), max_at=float(x[imax]),
             min=float(pmin[imin]), min_at=float(x[imin]), cav=float(cavmax[icav]), cav_at=float(x[icav]),
             cav_sum=float(cavmax.sum()), x=x.tolist(), z=z.tolist(), h_steady=H_steady.tolist(),
             pmax=pmax.tolist(), pmin=pmin.tolist(), hist=hist)
    if ves:
        o['vessel'] = dict(gas0=ves['Vg0'], minGas=ves['minGas'], maxGas=ves['maxGas'], emptied=ves['emptied'])
    if avs:
        o['air'] = [av['Vmax'] for av in avs]
    return o


if __name__ == '__main__':
    # must reproduce specs/surge_data/fg_check.json on the field guide main
    import json, os
    ref = {(r['label'], r['N']): r for r in json.load(open(os.path.join(os.path.dirname(__file__), '..', 'surge_data', 'fg_check.json')))}
    AIR = lambda di, do: [(3000.0, di, do), (8000.0, di, do)]
    cases = [('Trip, unprotected', {}), ('Air valves DN200, double, 200/50', dict(air=AIR(0.2, 0.05))),
             ('Vessel 100 m3, pre-charge 35 m', dict(vessel=(100, 35))), ('Stop ramp 60 s', dict(pump='ramp', ramp_T=60)),
             ('Valve butterfly, 240 s', dict(pump='run', valve=240, T=500))]
    bad = 0
    for label, c in cases:
        r = run(DEFAULT, dict(c, N=240)); f = ref[(label, 240)]
        pairs = [(round(r['q0'] * 1000, 1), f['q0_lps']), (round(r['max'], 2), f['max_m']), (round(r['min'], 2), f['min_m']),
                 (round(r['cav'] * 1000), f['cav_L']), (round(r['cav_sum'] * 1000), f['cav_sum_L'])]
        ok = all(a == b for a, b in pairs); bad += not ok
        print('ok ' if ok else 'BAD', label, pairs)
    print('inertia estimate for the default pump:', round(inertia_estimate(1000 * 9.80665 * 0.6987 * 80.0 / 0.8 / 1000, 1480), 2))
    raise SystemExit(bad)
