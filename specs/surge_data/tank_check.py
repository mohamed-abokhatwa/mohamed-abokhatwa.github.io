"""Surge tank article, independent check: rigid-column (mass oscillation) model, RK4.
Reservoir 100 m -> 4 km DN1000 -> tank at ST -> 500 m DN1000 -> throttling valve (k_open 280, flow area = opening)
-> 20 m tail -> tank at 30 m. Plain tank (connection losses k_in 1, k_out 0.5 on the connection area) or
differential tank (riser + chamber, ports Cd 0.6 from the pipe junction to the chamber, as SurgeSpace models it).
Writes tank_check.json."""
import json, math, os
G = 9.81; D = 1.0; A = math.pi * D * D / 4; EPS = 0.5e-3; NU = 1e-6
L1, L2, LT = 4000.0, 500.0, 20.0; HR, HO, K0 = 100.0, 30.0, 280.0
def f_dw(Q):
    v = abs(Q) / A; re = max(v * D / NU, 4000); return 0.25 / math.log10(EPS / (3.7 * D) + 5.74 / re ** 0.9) ** 2
def run(Ds=4.0, conn=1.0, riser=0.0, ports=0.0, op=('close', 1.0, 0.0, 10.0), T=1200.0, dt=0.02, hist=False):
    As = math.pi * Ds ** 2 / 4; Acn = math.pi * conn ** 2 / 4; rin, rout = 1 / (2 * G * Acn ** 2), 0.5 / (2 * G * Acn ** 2)
    Ar = math.pi * riser ** 2 / 4 if riser else As; Ac = As - Ar if riser else 0.0; rp = 1 / (2 * G * 0.6 ** 2 * ports ** 2) if ports else 0.0
    kv = lambda tau: (K0 / max(tau, 1e-9) ** 2) / (2 * G * A * A)
    tau = lambda t: op[1] if t < 1 else (op[1] + (op[2] - op[1]) * min(1.0, (t - 1) / op[3]))
    # steady state (tank level = junction head, no tank flow)
    Q = 1.5
    for _ in range(200):
        f = f_dw(Q); R1 = f * L1 / (2 * G * D * A * A); R2 = f * (L2 + LT) / (2 * G * D * A * A)
        Q = math.sqrt((HR - HO) / (R1 + R2 + kv(op[1])))
    Hj = HR - R1 * Q * Q; s = [Q, Q, Hj, Hj]          # Q1 tunnel, Q2 penstock, zr riser (or tank), zc chamber
    def junction(s):
        """Junction head H and the riser/port flows that satisfy Q1 - Q2 = Qr + Qp (bisection in H)."""
        Q1, Q2, zr, zc = s
        def qr(H): d = H - zr; return math.copysign(math.sqrt(abs(d) / (rin if d > 0 else rout)), d)
        def qp(H): d = H - zc; return math.copysign(math.sqrt(abs(d) / rp), d) if ports else 0.0
        lo, hi = min(zr, zc) - 200, max(zr, zc) + 200
        for _ in range(100):
            m = 0.5 * (lo + hi)
            if qr(m) + qp(m) > Q1 - Q2: hi = m
            else: lo = m
        H = 0.5 * (lo + hi); return H, qr(H), qp(H)
    def deriv(t, s):
        Q1, Q2, zr, zc = s; H, Qr, Qp = junction(s)
        d1 = G * A / L1 * (HR - H - f_dw(Q1) * L1 / (2 * G * D * A * A) * Q1 * abs(Q1))
        tv = tau(t)
        if tv <= 0 and Q2 <= 0: d2 = 0.0
        else: d2 = G * A / (L2 + LT) * (H - HO - (f_dw(Q2) * (L2 + LT) / (2 * G * D * A * A) + kv(tv)) * Q2 * abs(Q2))
        return [d1, d2, Qr / Ar, Qp / Ac if riser else 0.0]
    t = 0.0; zmax = zmin = s[2]; zcmax = s[3]; pk = []; out = []; Hvmax = 0; last = s[2]; rising = True
    n = int(T / dt)
    for k in range(n):
        if tau(t) <= 0 and s[1] > 0 and tau(t + dt) <= 0: pass
        k1 = deriv(t, s); k2 = deriv(t + dt / 2, [a + dt / 2 * b for a, b in zip(s, k1)])
        k3 = deriv(t + dt / 2, [a + dt / 2 * b for a, b in zip(s, k2)]); k4 = deriv(t + dt, [a + dt * b for a, b in zip(s, k3)])
        s = [a + dt / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(s, k1, k2, k3, k4)]
        if tau(t + dt) <= 0: s[1] = max(s[1], 0.0) if s[1] < 1e-6 else s[1]
        t += dt; zmax = max(zmax, s[2]); zmin = min(zmin, s[2]); zcmax = max(zcmax, s[3])
        if rising and s[2] < last: pk.append((round(t, 1), round(last, 2))); rising = False
        elif not rising and s[2] > last: rising = True
        last = s[2]
        if hist and k % int(1 / dt) == 0: out.append([round(t, 1), round(s[2], 3), round(s[3], 3)])
    o = dict(q0=round(Q * 1000, 1), z0=round(Hj, 2), zmax=round(zmax, 2), zmin=round(zmin, 2), zcmax=round(zcmax, 2), peaks=pk[:4])
    if hist: o['hist'] = out
    return o
if __name__ == '__main__':
    out = {}
    for Ds in (3, 4, 6, 8): out['plain %d m' % Ds] = run(Ds=Ds, hist=(Ds == 4)); print(Ds, {k: v for k, v in out['plain %d m' % Ds].items() if k != 'hist'}, flush=True)
    for c in (600, 400): out['throttled 4 m DN%d' % c] = run(conn=c / 1000); print(c, out['throttled 4 m DN%d' % c], flush=True)
    for pa in (0.1, 0.05, 0.2):
        k = 'differential ports %s' % pa; out[k] = run(riser=1.2, ports=pa, hist=(pa == 0.1)); print(k, {q: v for q, v in out[k].items() if q != 'hist'}, flush=True)
    out['plain 4 m opening 30 to 100'] = run(op=('open', 0.3, 1.0, 10.0)); print('open', out['plain 4 m opening 30 to 100'], flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tank_check.json'), 'w'))
