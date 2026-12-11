"""SAV against relief valve, independent check: MOC with a discrete vapour cavity model and quasi-steady
Darcy-Weisbach friction. 3 km of level DN500 (a = 1100 m/s, eps = 0.1 mm) from the pump to a reservoir at 125 m.
At t = 1 s the pump flow falls to zero in 0.5 s (station stops at once). Devices at the pump end, with the same
laws as SurgeSpace (devices.ts): relief Q = Cd A lift sqrt(2 g p), lift over 10 % of the set head; SAV
Q = Cd A x(t) sqrt(2 g p), x opening/hold/closing on a timer started by low pressure. Writes sav_check.json."""
import json, math, os
import numpy as np
G = 9.81
L, D, a, eps, nu, HRES, Q0 = 3000.0, 0.5, 1100.0, 1e-4, 1e-6, 125.0, 0.2002
A = math.pi * D * D / 4; HV = -10.1
def fric(v):
    re = max(abs(v) * D / nu, 4000); return 0.25 / math.log10(eps / (3.7 * D) + 5.74 / re ** 0.9) ** 2
def run(dev=None, N=60, T=120.0):
    v0 = Q0 / A; f = fric(v0); dx = L / N; dt = dx / a; B = a / (G * A); R = f * dx / (2 * G * D * A * A)
    H = HRES + R * Q0 * Q0 * (N - np.arange(N + 1)); QU = np.full(N + 1, Q0); QD = QU.copy(); cav = np.zeros(N + 1)
    pmax = H.copy(); pmin = H.copy(); trig = -1.0; hist = []
    def qdev(h, t):
        p = max(h, 0.0)
        if dev is None: return 0.0
        Ad = math.pi * dev['d'] ** 2 / 4
        if dev['kind'] == 'relief':
            if p <= dev['set']: return 0.0
            lift = min(1.0, (p - dev['set']) / (0.1 * dev['set'])); return 0.7 * Ad * lift * math.sqrt(2 * G * p)
        x = 0.0
        if trig >= 0:
            s = t - trig; to, th, tc = dev['open'], dev['hold'], dev['close']
            x = s / to if s < to else 1.0 if s < to + th else max(0.0, 1 - (s - to - th) / tc)
        return 0.6 * Ad * x * math.sqrt(2 * G * p)
    for n in range(1, int(T / dt) + 1):
        t = n * dt
        CP = np.empty(N + 1); CM = np.empty(N + 1)
        CP[1:] = H[:-1] + B * QD[:-1] - R * QD[:-1] * np.abs(QD[:-1])
        CM[:-1] = H[1:] - B * QU[1:] + R * QU[1:] * np.abs(QU[1:])
        Hn = H.copy(); QUn = QU.copy(); QDn = QD.copy()
        hp = 0.5 * (CP[1:N] + CM[1:N]); free = (cav[1:N] <= 0) & (hp >= HV)
        qu = (CP[1:N] - hp) / B; qd = (hp - CM[1:N]) / B; cu = (CP[1:N] - HV) / B; cd = (HV - CM[1:N]) / B
        nc = cav[1:N] + dt * np.where(free, 0, cd - cu)
        hn = np.where(free, hp, HV); qun = np.where(free, qu, cu); qdn = np.where(free, qd, cd)
        coll = (~free) & (nc <= 0)
        Hn[1:N] = np.where(coll, hp, hn); QUn[1:N] = np.where(coll, qu, qun); QDn[1:N] = np.where(coll, qd, qdn); cav[1:N] = np.where(coll, 0, np.maximum(nc, 0))
        Hn[N] = HRES; QUn[N] = QDn[N] = (CP[N] - HRES) / B
        qp = Q0 if t < 1.0 else max(0.0, Q0 * (1 - (t - 1.0) / 0.5))
        g = lambda h: h - CM[0] - B * (qp - qdev(h, t))         # increasing in h
        lo, hi = -20.0, 600.0
        if g(lo) > 0: h0 = lo
        else:
            for _ in range(80):
                m = 0.5 * (lo + hi)
                if g(m) > 0: hi = m
                else: lo = m
            h0 = 0.5 * (lo + hi)
        if h0 < HV: h0 = HV                                     # (cavity at the pump end: not reached in these cases)
        Hn[0] = h0; QDn[0] = QUn[0] = (h0 - CM[0]) / B
        if dev is not None and dev['kind'] == 'sav':
            if trig >= 0 and t - trig >= dev['open'] + dev['hold'] + dev['close']: trig = -1.0
            if trig < 0 and h0 < dev['low']: trig = t
        H, QU, QD = Hn, QUn, QDn
        pmax = np.maximum(pmax, H); pmin = np.minimum(pmin, H)
    i = int(np.argmax(pmax))
    return dict(max=round(float(pmax.max()), 2), at_m=round(i * dx), m0_max=round(float(pmax[0]), 2), min=round(float(pmin.min()), 2), m0_min=round(float(pmin[0]), 2), cav=round(float(cav.max()) * 1000, 1))
if __name__ == '__main__':
    S = lambda d, **k: dict(kind='sav', d=d, low=100.0, open=2.0, hold=10.0, close=30.0, **k)
    cases = [('none', None), ('relief 150 set 150', dict(kind='relief', d=0.15, set=150.0)), ('relief 300 set 150', dict(kind='relief', d=0.3, set=150.0)),
             *[('sav %d' % d, S(d / 1000)) for d in (50, 80, 100, 125, 150, 200, 250, 300)],
             ('sav 150 hold 10 close 10', {**S(0.15), 'close': 10.0}), ('sav 150 hold 10 close 60', {**S(0.15), 'close': 60.0})]
    out = {}
    for k, dv in cases:
        out[k] = run(dv); print(k, out[k], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sav_check.json'), 'w'))
