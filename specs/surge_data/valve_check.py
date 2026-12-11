"""Gravity main valve closure, independent check: MOC with a discrete vapour cavity model and quasi-steady
Darcy-Weisbach friction. Reservoir 80 m, 8 km DN700 (a = 1100 m/s, eps = 0.1 mm) falling 75 -> 30 m, valve
(k_open 0.2) discharging to a 50 m tank. Valve area law from the same tables as SurgeSpace (devices.ts).
Writes valve_check.json."""
import json, math, os
import numpy as np
G = 9.81
L, D, a, eps, nu = 8000.0, 0.7, 1100.0, 1e-4, 1.0e-6
A = math.pi * D * D / 4
H_UP, H_DN, K0 = 80.0, 50.0, 0.2
ZJ = [(0, 75.0), (2000, 60.0), (4000, 45.0), (6000, 38.0), (8000, 30.0)]
HV = -10.1                                   # vapour, pressure head (m)
CURVES = dict(butterfly=[0, 0.01, 0.04, 0.09, 0.16, 0.26, 0.4, 0.57, 0.75, 0.92, 1],
              globe=[0, 0.12, 0.22, 0.33, 0.43, 0.53, 0.63, 0.73, 0.82, 0.91, 1],
              gate=[math.sqrt(v / 5) for v in (0, 0.0167, 0.0313, 0.0556, 0.1, 0.17, 0.333, 0.625, 1.25, 2.5, 5)])
def area(law, s):
    s = min(1, max(0, s)); tab = CURVES[law]; x = s * 10; i = min(9, int(x))
    if law == 'gate': a2, b2 = tab[i] ** 2, tab[i + 1] ** 2; return math.sqrt(a2 + (b2 - a2) * (x - i))
    return tab[i] + (tab[i + 1] - tab[i]) * (x - i)
def fric(v):
    re = max(abs(v) * D / nu, 4000); return 0.25 / math.log10(eps / (3.7 * D) + 5.74 / re ** 0.9) ** 2
def steady():
    v = 2.0
    for _ in range(100):
        f = fric(v); v = math.sqrt(2 * G * (H_UP - H_DN) / (f * L / D + K0 + f * 20 / D))   # valve k0 + the 20 m tail pipe
    return v, f
def stroke_at(t, op):
    if 'curve' in op:
        c = op['curve']
        if t <= c[0][0]: return c[0][1]
        for (t0, s0), (t1, s1) in zip(c, c[1:]):
            if t <= t1: return s0 + (s1 - s0) * (t - t0) / (t1 - t0)
        return c[-1][1]
    return max(0.0, 1 - t / op['T'])
def run(law, op, N=80, T_end=300.0, hist=False):
    v0, f = steady(); Q0 = v0 * A; dx = L / N; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * D * A * A)
    x = np.arange(N + 1) * dx; z = np.interp(x, [p[0] for p in ZJ], [p[1] for p in ZJ])
    H = H_UP - (f * dx / D / (2 * G)) * v0 * v0 * np.arange(N + 1) - v0 * v0 / (2 * G) * 0   # steady HGL (entrance loss neglected)
    QU = np.full(N + 1, Q0); QD = QU.copy(); cav = np.zeros(N + 1)
    KT = f * 20 / D                                        # tail pipe to the tank, not throttled
    pmax = H - z; pmin = H - z; out_t, out_h = [], []
    for n in range(1, int(T_end / dt) + 1):
        t = n * dt; CP = np.empty(N + 1); CM = np.empty(N + 1)
        CP[1:] = H[:-1] + B * QD[:-1] - R * QD[:-1] * np.abs(QD[:-1])
        CM[:-1] = H[1:] - B * QU[1:] + R * QU[1:] * np.abs(QU[1:])
        Hn = H.copy(); QUn = QU.copy(); QDn = QD.copy()
        Hn[0] = H_UP; QDn[0] = QUn[0] = (H_UP - CM[0]) / B
        Hv = z[1:N] + HV
        hp = 0.5 * (CP[1:N] + CM[1:N]); free = (cav[1:N] <= 0) & (hp >= Hv)
        qu = (CP[1:N] - hp) / B; qd = (hp - CM[1:N]) / B
        cu = (CP[1:N] - Hv) / B; cd = (Hv - CM[1:N]) / B
        newcav = cav[1:N] + dt * (np.where(free, 0, cd - cu))
        hn = np.where(free, hp, Hv); qun = np.where(free, qu, cu); qdn = np.where(free, qd, cd)
        coll = (~free) & (newcav <= 0)
        hn = np.where(coll, hp, hn); qun = np.where(coll, qu, qun); qdn = np.where(coll, qd, qdn); newcav = np.where(coll, 0, newcav)
        Hn[1:N] = hn; QUn[1:N] = qun; QDn[1:N] = qdn; cav[1:N] = np.maximum(newcav, 0)
        tau = area(law, stroke_at(t - 1.0, op)) if t >= 1.0 else 1.0
        if tau <= 0: q = 0.0
        else:   # CP - B q = H_DN + (K0 / tau^2 + KT) q^2 / (2 g A^2)
            aa = (K0 / tau ** 2 + KT) / (2 * G * A * A); bb = B; cc = H_DN - CP[N]
            q = (-bb + math.sqrt(bb * bb - 4 * aa * cc)) / (2 * aa) if cc < 0 else 0.0
        Hn[N] = CP[N] - B * q; QUn[N] = QDn[N] = q
        if Hn[N] < z[N] + HV: Hn[N] = z[N] + HV
        H, QU, QD = Hn, QUn, QDn
        p = H - z; pmax = np.maximum(pmax, p); pmin = np.minimum(pmin, p)
        if hist and n % max(1, int(0.5 / dt)) == 0: out_t.append(round(t, 2)); out_h.append(round(float(p[N]), 2))
    o = dict(max=round(float(pmax.max()), 2), min=round(float(pmin.min()), 2), v0=round(v0, 3), q0=round(Q0 * 1000, 1))
    if hist: o['t'], o['h'] = out_t, out_h
    return o
if __name__ == '__main__':
    out = dict(sweep=[], extra={})
    for law in ('gate', 'butterfly', 'globe'):
        for T in (5, 10, 20, 40, 60, 120, 240):
            r = run(law, dict(T=T)); out['sweep'].append(dict(law=law, T=T, **r)); print(law, T, r, flush=True)
    for lab, law, c in (('butterfly two-stage 120', 'butterfly', [[0, 1], [10, 0.3], [120, 0]]), ('butterfly two-stage 60', 'butterfly', [[0, 1], [10, 0.3], [60, 0]]),
                        ('gate two-stage 120', 'gate', [[0, 1], [10, 0.3], [120, 0]])):
        r = run(law, dict(curve=c)); out['extra'][lab] = r; print(lab, r, flush=True)
    out['breaks'] = []
    for law, bs in (('butterfly', (0.5, 0.4, 0.3, 0.2)), ('globe', (0.3, 0.1, 0.05)), ('gate', (0.3, 0.1, 0.05))):
        for b in bs:
            r = run(law, dict(curve=[[0, 1], [10, b], [120, 0]])); out['breaks'].append(dict(law=law, b=b, **r)); print(law, b, r, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'valve_check.json'), 'w'))
