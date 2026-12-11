"""PE article, independent check: MOC with Kelvin-Voigt retarded strain (Covas-type source term, derived here
from continuity), quasi-steady Darcy-Weisbach friction. Reservoir 60 m -> 2 km PE100 bore 441.2 mm, wall 29.4 mm
-> valve (k_open 50, flow area = opening, linear closure 1 s from t = 1 s) -> tank at 50 m. Writes pe_check.json."""
import json, math, os
G = 9.81; RHO = 1000.0; D = 0.4412; E_W = 0.0294; A = math.pi * D * D / 4; L = 2000.0; EPS = 0.007e-3; NU = 1e-6
HR, HO, K0 = 60.0, 50.0, 50.0
def fdw(Q):
    re = max(abs(Q) / A * D / NU, 4000); return 0.25 / math.log10(EPS / (3.7 * D) + 5.74 / re ** 0.9) ** 2
def run(a=300.0, J=(), tau=(), N=80, T=120.0, hist=False):
    dx = L / N; dt = dx / a; B = a / (G * A)
    fac = RHO * G * D / (2 * E_W); Jk = [j * 1e-9 for j in J]; dk = [math.exp(-dt / t) for t in tau]
    c1 = (2 * a * a / G) * fac * sum(j * (1 - d) for j, d in zip(Jk, dk))
    tau_v = lambda t: 1.0 if t < 1 else max(0.0, 1 - (t - 1) / 1.0)
    # steady state
    Q = 0.2
    for _ in range(100):
        f = fdw(Q); hf = f * L / D / (2 * G * A * A); Q = math.sqrt((HR - HO) / (hf + K0 / (2 * G * A * A)))
    R = fdw(Q) * dx / (2 * G * D * A * A)
    H = [HR - R * Q * Q * i for i in range(N + 1)]; Qs = [Q] * (N + 1); H0 = H[:]
    eps = [[0.0] * (N + 1) for _ in Jk]
    def src_solve(Cavg, i, w):
        """Solve H_P*(1 + c1/w) = Cavg + (c1*H0 + (2a²/g)·Σ(1-d)eps)/w  (w = 1 inner node, 1 at ends with one characteristic)."""
        extra = c1 * H0[i] + (2 * a * a / G) * sum((1 - d) * e[i] for d, e in zip(dk, eps))
        return (Cavg + extra) / (1 + c1)
    t = 0.0; out = []; hv = []
    for step in range(int(round(T / dt))):
        t += dt; Hn = H[:]; Qn = Qs[:]
        # characteristics with friction: C+: H_P = CP - B Q_P - S ; C-: H_P = CM + B Q_P - S ; CP = H_A + B Q_A - R' Q_A|Q_A|
        Rf = lambda q: fdw(q) * dx / (2 * G * D * A * A)
        CPs = [H[i - 1] + B * Qs[i - 1] - Rf(Qs[i - 1]) * Qs[i - 1] * abs(Qs[i - 1]) for i in range(1, N + 1)]
        CMs = [H[i + 1] - B * Qs[i + 1] + Rf(Qs[i + 1]) * Qs[i + 1] * abs(Qs[i + 1]) for i in range(0, N)]
        for i in range(1, N):
            CP, CM = CPs[i - 1], CMs[i]
            Hp = src_solve((CP + CM) / 2, i, 1)
            S = c1 * (Hp - H0[i]) - (2 * a * a / G) * sum((1 - d) * e[i] for d, e in zip(dk, eps))
            Hn[i] = Hp; Qn[i] = (CP - Hp - S) / B
        # upstream reservoir
        CM = CMs[0]; Hn[0] = HR
        S0 = c1 * (HR - H0[0]) - (2 * a * a / G) * sum((1 - d) * e[0] for d, e in zip(dk, eps))
        Qn[0] = (HR - CM + S0) / B
        # downstream valve: Q = Cv*tau*sqrt(H - HO), C+: H = CP - B Q - S(H); S(H) = c1 (H - H0) - X
        CP = CPs[N - 1]; X = (2 * a * a / G) * sum((1 - d) * e[N] for d, e in zip(dk, eps))
        tv = tau_v(t)
        if tv <= 0: Qp = 0.0
        else:
            Cv = tv * A * math.sqrt(2 * G / K0)
            lo, hi = -1.0, 1.0
            for _ in range(80):
                q = 0.5 * (lo + hi); Hh = (CP - B * q + c1 * H0[N] + X) / (1 + c1)
                g = q - math.copysign(Cv * math.sqrt(abs(Hh - HO)), Hh - HO)
                if g > 0: hi = q
                else: lo = q
            Qp = 0.5 * (lo + hi)
        Hn[N] = (CP - B * Qp + c1 * H0[N] + X) / (1 + c1); Qn[N] = Qp
        for k in range(len(Jk)):
            for i in range(N + 1):
                F = fac * (Hn[i] - H0[i]); eps[k][i] = Jk[k] * F + (eps[k][i] - Jk[k] * F) * dk[k]
        H, Qs = Hn, Qn
        hv.append((t, H[N]))
        if hist and step % max(1, int(round(0.5 / dt))) == 0: out.append([round(t, 2), round(H[N], 2)])
    w = lambda t0, t1: [h for (x, h) in hv if t0 <= x < t1]
    r = dict(q0=round(Q * 1000, 1), hv0=round(H0[N], 2), valve_1=round(max(w(0, 20)), 2), valve_min1=round(min(w(10, 30)), 2), valve_2=round(max(w(20, 40)), 2),
             valve_4=round(max(w(70, 95)), 2), swing_end=round(max(w(100, 120)) - min(w(100, 120)), 2))
    if hist: r['hist'] = out
    return r
if __name__ == '__main__':
    VE = ((0.05, 0.1, 0.15), (0.05, 0.5, 5))
    cases = {'elastic a 300': dict(a=300), 'elastic a 266': dict(a=266), 'elastic a 228': dict(a=228),
             'viscoelastic a 300': dict(a=300, J=VE[0], tau=VE[1]), 'viscoelastic a 300 creep x2': dict(a=300, J=(0.1, 0.2, 0.3), tau=VE[1]),
             'viscoelastic a 300 fast only': dict(a=300, J=(0.05,), tau=(0.05,))}
    out = {}
    for k, kw in cases.items():
        out[k] = run(hist=k in ('elastic a 300', 'viscoelastic a 300'), **kw); print(k, {q: v for q, v in out[k].items() if q != 'hist'}, flush=True)
    out['grid'] = {str(n): run(a=300, J=VE[0], tau=VE[1], N=n)['valve_1'] for n in (40, 160)}; print('grid', out['grid'])
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pe_check.json'), 'w'))
