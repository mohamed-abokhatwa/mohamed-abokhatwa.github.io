"""Solver B: finite volumes. Written apart from solver A and sharing no code with it. The two wave families are carried by a second-order
upwind scheme with a limiter, stepped by a two-stage Runge-Kutta method at half the wave speed limit. Pumps, vessels and tanks are plain
ordinary differential equations stepped with the pipe. One pipe only: problems 1, 2, 3 and 8 to 12."""
import math, numpy as np
from problems import P, G, HATM, RHO
def run(pid, N=400, T=None):
    p = P[pid]; q = p['pipes'][0]; T = T or p['T']; L, D, c, f = q['L'], q['D'], q['c'], q['f']; S = math.pi * D * D / 4; Z = c / G / S   # Z: head per unit of flow
    left, right = q['a'], q['b']; pump, ves, tank, valve = (p.get(k) for k in ('pump', 'vessel', 'tank', 'valve')); Kf = f / (2 * D * S); loss = f * L / D / (2 * G * S * S)
    if pump:   # steady flow, by the quadratic formula: rated curve against static lift and friction
        a = pump['Hr'] * .25 / pump['Qr'] ** 2 + loss; Q0 = math.sqrt((1.25 * pump['Hr'] - p['res'][right]) / a)
    else: Q0 = p['Q0']
    dx = L / N; x = (np.arange(N) + .5) * dx; Hl = p['res'].get(left); Hr = p['res'].get(right)
    if 'H0' in p: H = np.full(N, p['H0'])
    elif Hl is not None: H = Hl - loss * Q0 * Q0 * x / L
    else: H = Hr + loss * Q0 * Q0 * (L - x) / L
    Q = np.full(N, Q0); h_end = p.get('H0', Hl - loss * Q0 * Q0 if Hl is not None else Hr + loss * Q0 * Q0)
    st = np.zeros(2); w0 = pump['rpm'] / 60 * 2 * math.pi if pump else 1.   # st[0]: gas volume or tank level, st[1]: pump speed over rated
    if ves: st[0] = ves['V0']; K = (h_end + HATM) * ves['V0'] ** ves['n_gas']
    if tank: st[0] = h_end; At = math.pi * tank['D'] ** 2 / 4
    if pump: st[1] = 1.; T0 = RHO * G * pump['Qr'] * pump['Hr'] / pump['eta'] / w0; closed = [False]
    def device(w, sgn, st, t):
        """w is the wave reaching the device; at the device head = w - sgn*Z*flow (sgn = +1 at the right end). Returns head, flow, rate of change of st."""
        if tank: return st[0], (w - st[0]) / Z, np.array([(w - st[0]) / Z / At, 0.])
        if valve:
            if valve['kind'] == 'stop': return w, 0., np.zeros(2)
            k = max(0., 1 - t / valve['Tc']) * Q0 / math.sqrt(valve['H0']); r = (math.sqrt((k * Z) ** 2 + 4 * w) - k * Z) / 2; return r * r, (w - r * r) / Z, np.zeros(2)
        qp = 0.; al = st[1]; gas = K / st[0] ** ves['n_gas'] - HATM if ves else 0.; kv = ves['k'] if ves else 0.
        def node(qp):   # head at the device and flow into the vessel, when the pump gives qp
            if not ves: return (w + Z * qp if sgn < 0 else w - Z * qp), 0.
            e = w + Z * qp if sgn < 0 else w - Z * qp   # e - Z*qi = gas + kv*qi*|qi|
            d = e - gas
            qi = d / Z if kv == 0 else math.copysign((math.sqrt(Z * Z + 4 * kv * abs(d)) - Z) / (2 * kv), d); return e - Z * qi, qi
        rate = np.zeros(2)
        if pump:
            if not closed[0]:
                lo, hi = 0., 3.
                g = lambda v: pump['Hr'] * (1.25 * al * al - .25 * v * v) - node(v * pump['Qr'])[0]
                if g(0.) <= 0: closed[0] = True
                else:
                    v = .9
                    for _ in range(60):   # secant on a falling curve, kept inside a bracket
                        gv = g(v)
                        if gv > 0: lo = v
                        else: hi = v
                        dv = (g(v + 1e-6) - gv) / 1e-6; vn = v - gv / dv if dv else .5 * (lo + hi); vn = vn if lo < vn < hi else .5 * (lo + hi)
                        if abs(vn - v) < 1e-13: break
                        v = vn
                    qp = v * pump['Qr']
            v = qp / pump['Qr']; rate[1] = -T0 * al * (.45 * al + .55 * v) / (pump['I'] * w0) if al > 0 else 0.
        h, qi = node(qp)
        if ves: rate[0] = -qi
        return h, (qp - qi if sgn < 0 else qi), rate
    def slope(w):
        d = np.diff(w); a, b = d[:-1], d[1:]; pr = a * b; s = np.zeros(len(w)); m = pr > 0; s[1:-1][m] = 2 * pr[m] / (a + b)[m]; s[0] = d[0]; s[-1] = d[-1]; return s
    def rhs(H, Q, st, t):
        up = H + Z * Q; dn = H - Z * Q; su, sd = slope(up), slope(dn); wu = up[-1] + su[-1] / 2; wd = dn[0] - sd[0] / 2
        if Hl is not None: hL, qL, r = Hl, (Hl - wd) / Z, np.zeros(2)
        else: hL, qL, r = device(wd, -1, st, t)
        if Hr is not None: hR, qR = Hr, (wu - Hr) / Z
        else: hR, qR, r = device(wu, 1, st, t)
        fu = np.empty(N + 1); fd = np.empty(N + 1); fu[1:] = up + su / 2; fu[0] = hL + Z * qL; fd[:-1] = dn - sd / 2; fd[-1] = hR - Z * qR
        h = (fu + fd) / 2; qf = (fu - fd) / (2 * Z); h[0], h[-1], qf[0], qf[-1] = hL, hR, qL, qR
        return -c * Z * np.diff(qf) / dx, -c / Z * np.diff(h) / dx - Kf * Q * np.abs(Q), r, (hL, hR, h, qL, qR)
    n = math.ceil(T / (.5 * dx / c)); dt = T / n; ts = np.arange(n + 1) * dt; out = np.zeros((n + 1, len(p['gauges']))); sv = np.zeros((n + 1, 2)); fc = [round(g[2] * N) for g in p['gauges']]; lo = 1e9; t = 0.
    for k in range(n + 1):
        a, b, r, e = rhs(H, Q, st, t); out[k] = e[2][fc]; sv[k] = st
        if k == n: break
        H1, Q1, s1 = H + dt * a, Q + dt * b, st + dt * r; a2, b2, r2, _ = rhs(H1, Q1, s1, t + dt)
        H = (H + H1 + dt * a2) / 2; Q = (Q + Q1 + dt * b2) / 2; st = (st + s1 + dt * r2) / 2; t += dt
    return dict(t=ts, h=out, st=sv, Q0=Q0)
