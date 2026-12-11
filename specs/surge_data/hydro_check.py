"""Hydropower article, independent check of SurgeSpace's built-in hydro example: own steady solve, an elastic MOC of
the penstock (DVCM at interior nodes, quasi-steady Darcy-Weisbach), the surge shaft fed by a rigid tunnel column,
the wicket gates as an orifice whose area closes linearly, and the runner speed from I w dw/dt = eta rho g Q H
(no load after the rejection; efficiency falling as 1 - ((n/n0 - 1)/0.8)^2, runaway 1.8 x, and windage
1 % of rated power x (n/n0)^3, as SurgeSpace assumes when no runner characteristic is given). Quasi-steady friction:
compare with SurgeSpace's quasi-steady runs. Writes hydro_check.json."""
import json, math, os
import numpy as np
G = 9.81; RHO = 998.2; NU = 1.0e-6; HV = -10.09
LAKE, TAIL = 400.0, 232.0
LT, DT_, KT = 3000.0, 1.6, 0.5e-3        # tunnel
LP, DP, KP, AW = 1200.0, 1.2, 0.045e-3, 1150.0
LD, DD, KD = 40.0, 1.6, 0.3e-3           # draft tube
AS = math.pi * 8 ** 2 / 4; AC = math.pi * 1.6 ** 2 / 4; KS = 0.5
AT, AP, ADR = math.pi * DT_ ** 2 / 4, math.pi * DP ** 2 / 4, math.pi * DD ** 2 / 4
K0 = round(2 * 9.80665 * 160 / (6 / AP) ** 2, 2)    # gate loss open, as the example
ETA, N0, I = 0.9, 600.0, 60000.0
def f(D, Q, k):
    Re = max(abs(Q) / (math.pi * D * D / 4) * D / NU, 4000); return 0.25 / math.log10(k / (3.7 * D) + 5.74 / Re ** 0.9) ** 2
hf = lambda L, D, k, Q: f(D, Q, k) * L / D * (Q / (math.pi * D * D / 4)) ** 2 / (2 * G) * (1 if Q >= 0 else -1)
def steady():
    lo, hi = 1.0, 10.0
    for _ in range(100):
        Q = 0.5 * (lo + hi)
        tot = hf(LT, DT_, KT, Q) + hf(LP, DP, KP, Q) + K0 * (Q / AP) ** 2 / (2 * G) + hf(LD, DD, KD, Q)
        if tot > LAKE - TAIL: hi = Q
        else: lo = Q
    Q = 0.5 * (lo + hi); zs = LAKE - hf(LT, DT_, KT, Q); Hin = zs - hf(LP, DP, KP, Q)
    return Q, zs, Hin
def moc_interior(H, QU, QD, cav, z, B, R, dt):
    CP = H[:-1] + B * QD[:-1] - R * QD[:-1] * np.abs(QD[:-1]); CM = H[1:] - B * QU[1:] + R * QU[1:] * np.abs(QU[1:])
    Hn = np.empty_like(H); QUn = np.empty_like(QU); QDn = np.empty_like(QD)
    cp, cm = CP[:-1], CM[1:]; hv = z[1:-1] + HV; hl = 0.5 * (cp + cm); c0 = cav[1:-1]; mode = (c0 > 0) | (hl < hv)
    hp = np.where(mode, hv, hl); qu = (cp - hp) / B; qd = (hp - cm) / B; cn = np.where(mode, c0 + (qd - qu) * dt, 0.0); col = mode & (cn <= 0)
    hp = np.where(col, hl, hp); ql = (cp - cm) / (2 * B); qu = np.where(mode & ~col, qu, ql); qd = np.where(mode & ~col, qd, ql)
    cav[1:-1] = np.where(col, 0.0, np.maximum(cn, 0.0)); Hn[1:-1] = hp; QUn[1:-1] = qu; QDn[1:-1] = qd
    return Hn, QUn, QDn, CP[-1], CM[0]
def run(Tc, N=60, T=120.0, shaft=True):
    """Elastic tunnel (wave speed adjusted to fit the time step) + shaft as a junction tank + elastic penstock."""
    Q0, zs0, Hin0 = steady()
    dx = LP / N; dt = dx / AW; Bp = AW / (G * AP)
    Nt = int(round(LT / (1100.0 * dt))); at = LT / (Nt * dt); Bt = at / (G * AT)
    zp = np.interp(np.arange(N + 1) * dx, [0, 500, 1200], [385, 330, 232]); zt = np.linspace(395, 385, Nt + 1)
    Rp = (zs0 - Hin0) / Q0 ** 2 / N; Rt = (LAKE - zs0) / Q0 ** 2 / Nt
    Hp = zs0 - np.arange(N + 1) * Rp * Q0 * Q0; Ht = LAKE - np.arange(Nt + 1) * Rt * Q0 * Q0
    Qp = [np.full(N + 1, Q0), np.full(N + 1, Q0)]; Qt = [np.full(Nt + 1, Q0), np.full(Nt + 1, Q0)]
    cp_, ct_ = np.zeros(N + 1), np.zeros(Nt + 1)
    Hd0 = TAIL + hf(LD, DD, KD, Q0); Cv = Q0 / math.sqrt(Hin0 - Hd0)
    ratedP = RHO * G * 6 * 160 * ETA; om0 = N0 * 2 * math.pi / 60
    zl = zs0; Sold = 0.0; c = dt / (2 * AS)
    w = 1.0; pmax = Hp - zp; pmin = Hp - zp; zmax = zl; wmax = 1.0
    for n in range(int(round(T / dt))):
        t = (n + 1) * dt; tau = min(1.0, max(0.0, 1 - (t - 1.0) / Tc))
        Htn, QtU, QtD, CPt, CMt = moc_interior(Ht, Qt[0], Qt[1], ct_, zt, Bt, Rt, dt)
        Hpn, QpU, QpD, CPp, CMp = moc_interior(Hp, Qp[0], Qp[1], cp_, zp, Bp, Rp, dt)
        # lake
        Htn[0] = LAKE; QtU[0] = QtD[0] = (LAKE - CMt) / Bt
        # shaft junction (tunnel end, penstock start)
        if shaft:
            h = (zl + c * (CPt / Bt + CMp / Bp + Sold)) / (1 + c / Bt + c / Bp)
            qt = (CPt - h) / Bt; qp = (h - CMp) / Bp; Snew = qt - qp; zl = zl + c * (Snew + Sold); Sold = Snew
        else:
            h = (CPt / Bt + CMp / Bp) / (1 / Bt + 1 / Bp); qt = (CPt - h) / Bt; qp = qt
        Htn[-1] = h; QtU[-1] = QtD[-1] = qt; Hpn[0] = h; QpU[0] = QpD[0] = qp
        # gates
        cg = tau * Cv; rhs = CPp - Hd0
        q = (-Bp + math.sqrt(Bp * Bp + 4 * rhs / cg ** 2)) / (2 / cg ** 2) if (cg > 0 and rhs > 0) else 0.0
        Hpn[-1] = CPp - Bp * q; QpU[-1] = QpD[-1] = q
        if t > 1.0:
            P = ETA * max(0.0, 1 - ((w - 1) / 0.8) ** 2) * RHO * G * q * max(Hpn[-1] - Hd0, 1e-3); Pw = 0.01 * ratedP * w ** 3
            w = max(0.0, w + dt * (P - Pw) / (I * w * om0 * om0))
        Ht, Qt, Hp, Qp = Htn, [QtU, QtD], Hpn, [QpU, QpD]
        p = Hp - zp; np.maximum(pmax, p, out=pmax); np.minimum(pmin, p, out=pmin); zmax = max(zmax, zl); wmax = max(wmax, w)
    return dict(inlet_max=round(float(pmax[-1]), 2), inlet_min=round(float(pmin[-1]), 2), bend_min=round(float(pmin[int(round(500 / dx))]), 2),
                line_max=round(float(pmax.max()), 2), shaft_max=round(float(zmax), 2), speed_pct=round(wmax * 100, 1))
Q0, zs0, Hin0 = steady(); print('steady Q %.3f shaft %.2f inlet p %.2f' % (Q0, zs0, Hin0 - 232))
out = dict(steady=dict(Q=Q0, shaft=zs0, inlet_p=Hin0 - 232))
for Tc in (5, 10, 20, 40):
    for N in (60, 120):
        o = run(Tc, N=N, T=120.0); out['T%d N%d' % (Tc, N)] = o; print(Tc, N, o, flush=True)
o = run(10, N=120, T=120.0, shaft=False); out['T10 N120 no shaft'] = o; print('no shaft', o)
o = run(10, N=60, T=700.0); out['T10 N60 700 s'] = o; print('700 s', o)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hydro_check.json'), 'w'))
