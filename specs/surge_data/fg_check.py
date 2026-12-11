"""Field guide 'Ten Costly Mistakes in Pressure Pipeline Design': independent check of the SurgeSpace runs on the one
pipeline, with a method-of-characteristics code written for this check.

The pipeline: 12 km DN800 (a = 1050 m/s, Darcy-Weisbach, eps 2.7 mm, quasi-steady friction), profile 0 m at the pump,
30 m at 3 km, 12 m at 5.5 km, 38 m at 8 km, 25 m at 12 km, end valve (k 0.2 open) to a reservoir at 44.8 m. One pump,
sump 5 m, head 100 - 40.82 Q^2 at rated speed, 1480 rpm, 80 %, inertia 44.02 kg m2, ideal check valve.
Boundaries:
  node 0   pump (run-down on its inertia, or a prescribed speed ramp) in parallel with an optional bladder vessel
           (vertical, D = (2V/pi)^(1/3), n = 1.2, 400 mm connection, k 0.5 out / 2.5 in, gas from the pre-charge);
           discrete vapour cavity at the pump end once the check valve has shut.
  interior discrete vapour cavities; optional double-acting air valves at 3 km and 8 km (isothermal air, Cd 0.6).
  node N   end valve to the reservoir, closing on a stroke law (gate or butterfly tables, same as valve_check.py).
The check valve reopens whenever the sump stands higher than the line (as in SurgeSpace).
Writes fg_check.json. Compare with SurgeSpace's quasi-steady-friction runs (fieldguide_qs.json)."""
import json, math, os, sys
import numpy as np

G, RHO = 9.80665, 998.2
PA = 101325.0
HB = PA / (RHO * G)                      # 10.35 m
HV = 2340.0 / (RHO * G) - HB             # vapour, gauge pressure head (-10.11 m)
RA, TA = 287.1, 293.15
L, D, A_WAVE, EPS, NU = 12000.0, 0.8, 1050.0, 2.7e-3, 1.004e-6
AREA = math.pi * D * D / 4
PROF = [(0, 0.0), (3000, 30.0), (5500, 12.0), (8000, 38.0), (12000, 25.0)]
H_SUMP, H_RES, K_END = 5.0, 44.8, 0.2
C0, KP = 100.0, 20.0 / 0.49              # pump: H = C0 w^2 - KP Q^2 (Q >= 0)
OMEGA0 = 1480 * 2 * math.pi / 60
ETA = 0.80
WIND, CHURN = 0.02, 0.45                 # as in indep_moc.PumpRundownBC

CURVES = dict(butterfly=[0, 0.01, 0.04, 0.09, 0.16, 0.26, 0.4, 0.57, 0.75, 0.92, 1],
              gate=[math.sqrt(v / 5) for v in (0, 0.0167, 0.0313, 0.0556, 0.1, 0.17, 0.333, 0.625, 1.25, 2.5, 5)])


def rel_area(law, s):
    s = min(1.0, max(0.0, s)); tab = CURVES[law]; x = s * 10; i = min(9, int(x))
    if law == 'gate':
        a2, b2 = tab[i] ** 2, tab[i + 1] ** 2
        return math.sqrt(a2 + (b2 - a2) * (x - i))
    return tab[i] + (tab[i + 1] - tab[i]) * (x - i)


def fric(q):
    """Darcy factor, Swamee-Jain, vectorised."""
    re = np.maximum(np.abs(q) / AREA * D / NU, 4000.0)
    return 0.25 / np.log10(EPS / (3.7 * D) + 5.74 / re ** 0.9) ** 2


def steady():
    """Pump + line + end valve: solve for Q."""
    lo, hi = 0.1, 1.2
    for _ in range(200):
        q = 0.5 * (lo + hi)
        f = float(fric(np.array([q]))[0])
        v = q / AREA
        need = (H_RES - H_SUMP) + f * L / D * v * v / (2 * G) + 2 * K_END * v * v / (2 * G)   # two valves at k 0.2
        if C0 - KP * q * q > need:
            lo = q
        else:
            hi = q
    return 0.5 * (lo + hi)


def mdot(cdA, pu, pd):
    r = pd / pu
    if r > 0.528:
        return cdA * pu * math.sqrt(7.0 / (RA * TA) * (r ** 1.4286 - r ** 1.714))
    return 0.686 * cdA * pu / math.sqrt(RA * TA)


def bisect(f, lo, hi, n=80):
    """root of a decreasing function"""
    for _ in range(n):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def run(case):
    N = case.get('N', 240)
    T_END = case.get('T', 300.0)
    dx = L / N; dt = dx / A_WAVE; B = A_WAVE / (G * AREA)
    x = np.arange(N + 1) * dx
    z = np.interp(x, [p[0] for p in PROF], [p[1] for p in PROF])
    hv = z + HV
    Q0 = steady()
    f0 = float(fric(np.array([Q0]))[0])
    Rr = lambda q: fric(q) * dx / (2 * G * D * AREA * AREA)          # per-reach resistance
    v0 = Q0 / AREA
    H_M0 = H_SUMP + C0 - KP * Q0 * Q0 - K_END * v0 * v0 / (2 * G)       # after the station valve
    H = H_M0 - np.arange(N + 1) * (f0 * dx / D * v0 * v0 / (2 * G))
    QU = np.full(N + 1, Q0); QD = QU.copy(); cav = np.zeros(N + 1)
    elastic = case.get('no_cavitation', False)

    # ---- pump
    I = 44.02
    P0 = RHO * G * Q0 * (H_M0 - H_SUMP) / ETA            # shaft power at duty (valve loss neglected)
    Tr = P0 / OMEGA0
    pump = dict(w=1.0, closed=False, T_old=None)
    mode = case.get('pump', 'trip')
    latch = case.get('latch', False)                     # False: the check valve reopens when the sump is higher than the line                       # trip | ramp | run
    ramp_T = case.get('ramp_T', 0.0)

    def torque(w, q, hp, closed):
        t = 0.0
        om = w * OMEGA0
        if q > 0 and om > 1e-12 and hp > 0:          # no driving torque while the sump pushes water through
            t += RHO * G * q * hp / (ETA * om)
        t += WIND * Tr * w * w
        if closed:
            t += CHURN * Tr * w * w
        return t

    pump['T_old'] = torque(1.0, Q0, H_M0 - H_SUMP, False)
    t_ev = case.get('t_event', 1.0)

    def pump_flow(Hn, w):
        """flow the pump delivers into node 0 at head Hn and speed ratio w (check valve: >= 0)."""
        arg = (H_SUMP + C0 * w * w - Hn) / KP
        return math.sqrt(arg) if arg > 0 else 0.0

    # ---- vessel
    ves = None
    if case.get('vessel'):
        Vt, pre = case['vessel']
        Dv = (2 * Vt / math.pi) ** (1 / 3); Av = math.pi * Dv * Dv / 4
        depth = lambda Vg: (Vt - Vg) / Av
        Vg = Vt * 0.5
        for _ in range(200):
            p0 = H_M0 - depth(Vg) + HB
            Vg = min(Vt, Vt * (pre + HB) / p0)
        Ac = math.pi * 0.4 ** 2 / 4
        ves = dict(Vt=Vt, Vg=Vg, Vg0=Vg, C=(H_M0 - depth(Vg) + HB) * Vg ** 1.2, depth=depth, q_old=0.0,
                   rout=0.5 / (2 * G * Ac * Ac), rin=2.5 / (2 * G * Ac * Ac), minGas=Vg, maxGas=Vg, emptied=False)

    def ves_head(qv):
        """head at the vessel connection for a vessel outflow qv over the next step (and the new gas volume)."""
        Vg = ves['Vg'] + 0.5 * dt * (qv + ves['q_old'])
        Vg = min(max(Vg, 1e-6), ves['Vt'])
        hg = ves['C'] / Vg ** 1.2 - HB + ves['depth'](Vg)
        return hg - (ves['rout'] if qv > 0 else ves['rin']) * qv * abs(qv), Vg

    # ---- air valves
    avs = []
    if case.get('air'):
        din, dout = case['air']
        for xa in (3000.0, 8000.0):
            k = int(round(xa / dx))
            avs.append(dict(k=k, m=0.0, V=0.0, cin=0.6 * math.pi * din ** 2 / 4, cout=0.6 * math.pi * dout ** 2 / 4, Vmax=0.0))

    # ---- end valve
    law = case.get('law', 'butterfly')
    vclose = case.get('valve')                            # None | (T,) linear | list of (t, opening)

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
    hist = dict(t=[], M0=[], HP1=[], HP2=[], w=[]); k1, k2 = int(round(3000 / dx)), int(round(8000 / dx))
    nsteps = int(round(T_END / dt))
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
        # air valves (override)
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
        # ---- node 0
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
                # H = cm0 + B q, q = qp(H)
                g = lambda h: qp_fn(h) - (h - cm0) / B
                h = bisect(g, min(cm0, HV) - 50, cm0 + B * 5 + 200)
                return h, qp_fn(h), None
            g = lambda qv: ves_head(qv)[0] - cm0 - B * (qp_fn(ves_head(qv)[0]) + qv)
            if ves['Vg'] >= ves['Vt'] - 1e-9 and g(0.0) > 0:
                return None                      # bladder fully expanded and the line cannot refill it: closed end
            qv = bisect(g, -5.0, 5.0 if ves['Vg'] < ves['Vt'] - 1e-9 else 0.0)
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
        # dead end with a cavity at the pump once nothing can enter (no vessel, check valve shut)
        if ((ves is None and pump['closed']) or dead) and not elastic:
            if pump_cav > 0 or cm0 < hv[0]:
                qd0 = (hv[0] - cm0) / B          # flow drawn into the pipe from the cavity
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
        # ---- node N: end valve
        tau = rel_area(law, opening(t))
        cpN = CP[-1]
        if tau <= 1e-9:
            qn = 0.0
        else:
            rv = K_END / (2 * G * AREA * AREA * tau * tau)
            dh = cpN - H_RES
            # dh = B q + rv q|q|
            if dh >= 0:
                qn = (-B + math.sqrt(B * B + 4 * rv * dh)) / (2 * rv)
            else:
                qn = -(-B + math.sqrt(B * B - 4 * rv * dh)) / (2 * rv)
        hN = cpN - B * qn
        if not elastic and hN < hv[-1]:
            hN = hv[-1]                                   # not reached in these cases; kept as a guard
        Hn[-1] = hN; QUn[-1] = QDn[-1] = qn
        H, QU, QD = Hn, QUn, QDn
        p = H - z
        if s % max(1, int(round(0.5 / dt))) == 0:
            hist['t'].append(round(t, 2)); hist['M0'].append(round(float(p[0]), 2)); hist['HP1'].append(round(float(p[k1]), 2)); hist['HP2'].append(round(float(p[k2]), 2)); hist['w'].append(round(pump['w'], 4))
        np.maximum(pmax, p, out=pmax); np.minimum(pmin, p, out=pmin); np.maximum(cavmax, cav, out=cavmax)
    imax, imin, icav = int(np.argmax(pmax)), int(np.argmin(pmin)), int(np.argmax(cavmax))
    o = dict(label=case['label'], N=N, q0_lps=round(Q0 * 1000, 1), h_m0=round(H_M0, 2), max_m=round(float(pmax[imax]), 2), max_at_m=float(x[imax]),
             min_m=round(float(pmin[imin]), 2), min_at_m=float(x[imin]), cav_L=round(float(cavmax[icav]) * 1000), cav_at_m=float(x[icav]),
             cav_sum_L=round(float(cavmax.sum()) * 1000))
    if case.get('hist'):
        o['hist'] = hist
    if ves:
        o['vessel'] = dict(gas0=round(ves['Vg0'], 2), minGas=round(ves['minGas'], 2), maxGas=round(ves['maxGas'], 2), emptied=ves['emptied'])
    if avs:
        o['air_L'] = [round(av['Vmax'] * 1000) for av in avs]
    return o


CASES = [
    dict(label='Trip, unprotected'),
    dict(label='Trip, unprotected, no column separation', no_cavitation=True),
    dict(label='Air valves DN200, double, 200/200', air=(0.2, 0.2)),
    dict(label='Air valves DN200, double, 200/50', air=(0.2, 0.05)),
    dict(label='Vessel 100 m3, pre-charge 20 m', vessel=(100, 20)),
    dict(label='Vessel 100 m3, pre-charge 35 m', vessel=(100, 35)),
    dict(label='Vessel 100 m3, pre-charge 50 m', vessel=(100, 50)),
    dict(label='Vessel 100 m3, pre-charge 80 m', vessel=(100, 80)),
    dict(label='Valve butterfly, 23 s', pump='run', valve=23, law='butterfly'),
    dict(label='Valve butterfly, 240 s', pump='run', valve=240, law='butterfly', T=500),
    dict(label='Valve gate, 240 s', pump='run', valve=240, law='gate', T=500),
    dict(label='Valve butterfly, two-stage 30 s to 15 %, then 210 s', pump='run', valve=[(0, 1), (30, 0.15), (240, 0)], law='butterfly', T=500),
    dict(label='Valve butterfly, 600 s', pump='run', valve=600, law='butterfly', T=800),
    dict(label='Stop ramp 30 s', pump='ramp', ramp_T=30),
    dict(label='Stop ramp 60 s', pump='ramp', ramp_T=60),
    dict(label='Stop ramp 120 s', pump='ramp', ramp_T=120),
    dict(label='Stop ramp 240 s', pump='ramp', ramp_T=240, T=440),
]

if __name__ == '__main__':
    pick = sys.argv[1:]
    out = []
    for c in CASES:
        if pick and not any(k in c['label'] for k in pick):
            continue
        for N in ((240, 480) if c['label'] in ('Trip, unprotected', 'Vessel 100 m3, pre-charge 35 m', 'Valve butterfly, 240 s') else (240,)):
            r = run(dict(c, N=N)); out.append(r); print(json.dumps(r), flush=True)
    if not pick:
        json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fg_check.json'), 'w'), indent=0)
