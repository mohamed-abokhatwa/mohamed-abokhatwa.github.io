"""Looped network article, independent check: own steady solve (Darcy-Weisbach, Swamee-Jain; PVC k = 0.01 mm,
ductile iron 0.1 mm; the PRV holding 55 m at E) and the clean-room network MOC (net_moc) for the hydrant closures
with the PRV locked at its steady opening. Hydrant: 20 L/s class orifice to atmosphere (K = 150 on DN100), closing
linearly in area. Demands follow pressure (orifice) or are fixed. Writes loop_check.json."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import net_moc as NM
g = 9.81; NU = 1.0e-6
Z = dict(A=65, B=68, C=62, D=60, E=30, F=25, G=22, H=20, I=24, J=18)
DEM = dict(A=6, B=8, C=8, D=6, F=4, G=5, H=5, I=4, J=3)
PIPES = [('TRUNK', 'R1', 'A', 2200, 300, 1100, 0.1), ('AB', 'A', 'B', 840, 200, 420, 0.01), ('BC', 'B', 'C', 840, 200, 420, 0.01),
         ('CD', 'C', 'D', 840, 200, 420, 0.01), ('DA', 'D', 'A', 840, 200, 420, 0.01), ('EF', 'E', 'F', 420, 200, 420, 0.01),
         ('FG', 'F', 'G', 630, 150, 420, 0.01), ('GH', 'G', 'H', 630, 150, 420, 0.01), ('HI', 'H', 'I', 630, 150, 420, 0.01),
         ('IF', 'I', 'F', 630, 150, 420, 0.01), ('HJ', 'H', 'J', 420, 100, 420, 0.01)]
AH = math.pi * 0.1 ** 2 / 4; KH = 150.0
def fric(D, Q, k):
    V = abs(Q) / (math.pi * D * D / 4); Re = max(V * D / NU, 10); return 0.25 / math.log10(k / 1000 / (3.7 * D) + 5.74 / Re ** 0.9) ** 2
def q_of(L, D, k, dh):
    if abs(dh) < 1e-12: return 0.0
    A = math.pi * D * D / 4; q = 0.01
    for _ in range(50):
        f = fric(D, q, k); q = A * math.sqrt(2 * g * abs(dh) * D / (f * L))
    return math.copysign(q, dh)
def steady(hyd):
    """heads: R1 125, E held at 85 (the PRV set point, 55 m at 30 m); the PRV passes what the low zone takes."""
    unk = ['A', 'B', 'C', 'D', 'F', 'G', 'H', 'I', 'J']
    def flows(Hn):
        H = dict(R1=125.0, E=85.0, **Hn); return {p[0]: q_of(p[3], p[4] / 1000, p[6], H[p[1]] - H[p[2]]) for p in PIPES}, H
    def res(x):
        Hn = dict(zip(unk, x)); Q, H = flows(Hn); r = []
        for n in unk:
            s = sum(Q[p[0]] for p in PIPES if p[2] == n) - sum(Q[p[0]] for p in PIPES if p[1] == n) - DEM.get(n, 0) / 1000
            if n == hyd: s -= AH * math.sqrt(2 * g * max(H[n] - Z[n], 0) / KH)
            if n == 'D': s -= Q['EF']          # the PRV takes the low zone's supply out of D
            r.append(s)
        return np.array(r)
    x = np.array([118.0, 117, 116, 115, 82, 81, 80, 80, 79])
    for _ in range(60):
        F = res(x); J = np.zeros((9, 9))
        for i in range(9):
            d = np.zeros(9); d[i] = 1e-5; J[:, i] = (res(x + d) - F) / 1e-5
        x = x - np.linalg.solve(J, F)
        if np.abs(F).max() < 1e-10: break
    Q, H = flows(dict(zip(unk, x)))
    qh = AH * math.sqrt(2 * g * (H[hyd] - Z[hyd]) / KH)
    return Q, H, qh
def case(hyd, T, demand_kind, dt=0.01, Tend=60.0):
    Q, H, qh = steady(hyd)
    net = NM.Net(dt)
    zl = lambda a, b, L: (lambda s: Z.get(a, 0) + (Z.get(b, 0) - Z.get(a, 0)) * s / L) if a != 'R1' else (lambda s: 120 + (Z[b] - 120) * s / L)
    for (nm, a, b, L, d, c, k) in PIPES:
        net.pipe(nm, a, b, L, c, d / 1000, Q[nm], H[a], H[b], z=zl(a, b, L))
    net.pipe('PRV', 'D', 'E', 4.2, 420, 0.15, Q['EF'], H['D'], H['E'], z=lambda s: 30.0)
    net.pipe('LEAD', hyd, 'HY', 4.2, 420, 0.1, qh, H[hyd], H[hyd] - 1e-9, z=lambda s: Z[hyd])
    net.node('R1', kind='res', H=125.0)
    for n in Z:
        dq = DEM.get(n, 0) / 1000
        net.node(n, kind='junc', demand=((demand_kind, dq) if dq else None))
    tau = lambda t: min(1.0, max(0.0, 1 - (t - 1.0) / T))
    net.node('HY', kind='junc', demand=('orifice2', qh, Z[hyd], tau))
    NM.run(net, Tend, record=())
    P = net.pipes
    node_max = {}
    for n in Z:
        vals = [float(p.Hmax[-1]) - Z[n] for p in P.values() if p.n1 == n] + [float(p.Hmax[0]) - Z[n] for p in P.values() if p.n0 == n]
        node_max[n] = round(max(vals), 2)
    node_min = {}
    for n in Z:
        vals = [float(p.Hmin[-1]) - Z[n] for p in P.values() if p.n1 == n] + [float(p.Hmin[0]) - Z[n] for p in P.values() if p.n0 == n]
        node_min[n] = round(min(vals), 2)
    low = 'EFGHIJ'; high = 'ABCD'
    return dict(qh_lps=round(qh * 1000, 2), steady_p={n: round(H[n] - Z[n], 2) for n in Z}, q_lps={k: round(v * 1000, 2) for k, v in Q.items()},
                low_max=max(node_max[n] for n in low), high_max=max(node_max[n] for n in high), low_min=min(node_min[n] for n in low), high_min=min(node_min[n] for n in high), node_max=node_max)
out = {}
for lab, hyd, T, dk in [('H, 2 s, PRV locked', 'H', 2, 'orifice'), ('H, 2 s, PRV locked, fixed demands', 'H', 2, 'fixed'), ('J, 2 s, PRV locked', 'J', 2, 'orifice'), ('B, 2 s, PRV locked', 'B', 2, 'orifice')]:
    out[lab] = case(hyd, T, dk); o = out[lab]; print(lab, o['qh_lps'], 'low', o['low_max'], o['low_min'], 'high', o['high_max'], o['high_min'], 'H', o['node_max']['H'], 'J', o['node_max']['J'], flush=True)
print(out['H, 2 s, PRV locked']['steady_p'], out['H, 2 s, PRV locked']['q_lps'])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'loop_check.json'), 'w'))
