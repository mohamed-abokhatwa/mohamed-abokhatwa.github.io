"""SWRO article, independent check of the permeate line: single-pipe MOC with the discrete vapour cavity model,
written for this check. 250 m DN400 GRP, a = 450 m/s, rising linearly from 2 m to 14 m; product tank head 18 m;
115.8 L/s of permeate (SurgeSpace's steady flow; head 18.41 m at the rack) falling linearly to zero over 1 s from
t = 1 s. No protection. Writes perm_check.json for N = 50, 100, 200, 400 reaches."""
import json, math, os
import numpy as np
g = 9.81; HV = -10.09     # vapour pressure head used by SurgeSpace's runs (gauge)
def run(N, T=30.0):
    L, D, a = 250.0, 0.4, 450.0; A = math.pi * D * D / 4; B = a / (g * A); dx = L / N; dt = dx / a
    Q0 = 0.1158; Hup, Hdn = 18.41, 18.0; R = (Hup - Hdn) / Q0 ** 2 / N
    z = np.linspace(2.0, 14.0, N + 1); H = Hup - np.arange(N + 1) * R * Q0 * Q0
    QU = np.full(N + 1, Q0); QD = QU.copy(); cav = np.zeros(N + 1)
    pmax = H - z; pmin = H - z
    qs = lambda t: Q0 * min(1.0, max(0.0, 1 - (t - 1.0)))
    for n in range(int(round(T / dt))):
        t = (n + 1) * dt
        CP = H[:-1] + B * QD[:-1] - R * QD[:-1] * np.abs(QD[:-1])     # from node i-1 (i = 1..N)
        CM = H[1:] - B * QU[1:] + R * QU[1:] * np.abs(QU[1:])         # from node i+1 (i = 0..N-1)
        Hn = np.empty_like(H); QUn = np.empty_like(QU); QDn = np.empty_like(QD)
        # interior
        cp, cm = CP[:-1], CM[1:]; hv = z[1:-1] + HV
        hl = 0.5 * (cp + cm); c0 = cav[1:-1]; mode = (c0 > 0) | (hl < hv)
        hp = np.where(mode, hv, hl); qu = (cp - hp) / B; qd = (hp - cm) / B
        cn = np.where(mode, c0 + (qd - qu) * dt, 0.0); col = mode & (cn <= 0)
        hp = np.where(col, hl, hp); ql = (cp - cm) / (2 * B)
        qu = np.where(mode & ~col, qu, ql); qd = np.where(mode & ~col, qd, ql)
        cav[1:-1] = np.where(col, 0.0, np.maximum(cn, 0.0)); Hn[1:-1] = hp; QUn[1:-1] = qu; QDn[1:-1] = qd
        # upstream: the permeate source, with a cavity if the head falls to vapour
        q = qs(t); h = CM[0] + B * q; hv0 = z[0] + HV
        if cav[0] > 0 or h < hv0:
            qd0 = (hv0 - CM[0]) / B; c = cav[0] + (qd0 - q) * dt
            if c > 0: cav[0] = c; h = hv0; qdn = qd0
            else: cav[0] = 0.0; qdn = q
        else: qdn = q
        Hn[0] = h; QUn[0] = q; QDn[0] = qdn
        # downstream reservoir
        Hn[-1] = Hdn; QUn[-1] = QDn[-1] = (CP[-1] - Hdn) / B
        H, QU, QD = Hn, QUn, QDn
        p = H - z; np.maximum(pmax, p, out=pmax); np.minimum(pmin, p, out=pmin)
    return dict(port_max=round(float(pmax[0]), 2), port_min=round(float(pmin[0]), 2), line_max=round(float(pmax.max()), 2), line_min=round(float(pmin.min()), 2))
out = {}
for N in (50, 100, 200, 400):
    out['N%d' % N] = run(N); print(N, out['N%d' % N], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'perm_check.json'), 'w'))
