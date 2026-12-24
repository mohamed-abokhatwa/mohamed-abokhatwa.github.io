"""Solver B for problems 13 to 24: finite volumes in every pipe (second order in space, two-stage Runge-Kutta in time, half the wave speed limit).
Written apart from events_a.py and sharing no code with it. Each problem has its own few lines for what happens at the ends of its pipes,
solved with formulas where the other solver searches. Tanks, pump speeds and vapour pockets are plain ordinary differential equations in y."""
import math, numpy as np
from problems import P, G, HVAP, RHO
def root(f, a, b):   # regula falsi, Illinois rule
    fa, fb = f(a), f(b)
    for _ in range(200):
        x = b - fb * (b - a) / (fb - fa); fx = f(x)
        if abs(fx) < 1e-13 or abs(b - a) < 1e-12: break
        if fx * fb < 0: a, fa = b, fb
        else: fa *= .5
        b, fb = x, fx
    return x
def orifice(w, Z, C, z=0.):   # w - Z q = h, q = C sqrt(h - z): head and flow
    if w <= z or C <= 0: return w, 0.
    s = (math.sqrt((C * Z) ** 2 + 4 * (w - z)) - C * Z) / 2; return z + s * s, C * s
def minmod2(w):
    d = np.diff(w); p = d[:-1] * d[1:]; s = np.zeros(len(w)); k = p > 0; s[1:-1][k] = 2 * p[k] / (d[:-1] + d[1:])[k]; return s   # no slope in the end cells, so a steep front cannot overshoot there
def run(pid, dx=5., T=None):
    p = P[pid]; T = T or p['T']; ps = p['pipes']; m = len(ps); S = [math.pi / 4 * q['D'] ** 2 for q in ps]; Z = [q['c'] / G / a for q, a in zip(ps, S)]; J = [q['f'] / (q['D'] * 2 * G * a * a) for q, a in zip(ps, S)]   # J: head lost per metre at unit flow
    N = [round(q['L'] / d) for q, d in zip(ps, dx if isinstance(dx, tuple) else (dx,) * m)]; D = [q['L'] / k for q, k in zip(ps, N)]; r = p['res']; lk = p.get('link', [{}])[0]; dv = p.get('at', [{}])[0]; F = [j * q['L'] for j, q in zip(J, ps)]; tot = sum(F)
    c2 = .25 * lk['Hr'] / lk['Qr'] ** 2 if 'Hr' in lk else 0.; end = r.get(ps[-1]['b'])
    # steady flow in closed form, then the head at the start of each pipe
    if pid == 24: Q0 = 0.; h0 = [160., 40.]
    else:
        lift = (end if end is not None else 0.) - r.get('W', r.get(ps[0]['a'], 0.))
        if pid in (14, 15, 16, 23): Q0 = math.sqrt((1.25 * lk['Hr'] - lift) / (c2 + tot))
        elif pid == 17: Q0 = math.sqrt((1.25 * lk['Hr'] - lift) / (c2 / 4 + tot))
        elif pid == 19: Q0 = math.sqrt(-lift / tot)
        else: Q0 = p.get('Q0') or p['V0'] * S[0]
        if pid in (13, 14, 15, 17, 23): h0 = [end + sum(F[i:]) * Q0 ** 2 for i in range(m)]
        elif pid in (16, 21): h0 = [r['R'], end + F[1] * Q0 ** 2]
        else: h0 = [r['R'] - sum(F[:i]) * Q0 ** 2 for i in range(m)]
    X = [(np.arange(k) + .5) * d for k, d in zip(N, D)]; H = [h - j * Q0 ** 2 * x for h, j, x in zip(h0, J, X)]; Q = [np.full(k, Q0) for k in N]; hv = p.get('z', {}).get(dv.get('n'), 0.) + HVAP
    y = np.zeros(2); w0 = lk.get('rpm', 60.) * math.pi / 30; mem = dict(shut=False); At = math.pi / 4 * dv.get('D', 1.) ** 2
    if 'I' in lk: y[0] = 1.; T0 = RHO * G * lk['Qr'] * lk['Hr'] / lk['eta'] / w0
    if pid == 15: y[1] = dv['H']
    if pid == 22: y[1] = h0[1]
    if pid in (20, 22): Cv = Q0 / math.sqrt(h0[-1] - F[-1] * Q0 ** 2)
    if pid == 13: hp = h0[0] - r['W']
    def spin(al, q): return -T0 * al * (.45 * al + .55 * q / lk['Qr']) / (lk['I'] * w0) if al > 0 else 0.
    def push(al, ws, Zs, wd, Zd):   # flow of a pump between two waves, or none when its check valve shuts
        if mem['shut']: return 0.
        K = 1.25 * lk['Hr'] * al * al - wd + ws
        if K <= 0:
            if 'I' in lk: mem['shut'] = True
            return 0.
        return (math.sqrt((Zs + Zd) ** 2 + 4 * c2 * K) - Zs - Zd) / (2 * c2)
    def joint(ws, wd, q=0.):   # two pipes and an inflow q: common head
        a, b = 1 / Z[0], 1 / Z[1]; return (ws * a + wd * b + q) / (a + b)
    def ends(up, dn, y, t):
        """up[i], dn[i]: waves reaching the far and the near end of pipe i. Gives heads and flows (near, far) of every pipe and dy/dt."""
        e = [[None, None] for _ in ps]; d = np.zeros(2); E = lambda i, h: (h, (h - dn[i]) / Z[i]); O = lambda i, h: (h, (up[i] - h) / Z[i])
        if ps[0]['a'] in r: e[0][0] = E(0, r[ps[0]['a']])
        if end is not None: e[-1][1] = O(m - 1, end)
        if pid == 13:
            q = 0. if t >= lk['shuts'] - 1e-9 else (r['W'] + hp * max(0., 1 - t / lk['Tf']) - dn[0]) / Z[0]
            e[0][0] = (dn[0] + Z[0] * q, q)
        elif pid in (14, 15):
            q = push(y[0], 0., 0., dn[0], Z[0]); d[0] = spin(y[0], q); e[0][0] = (dn[0] + Z[0] * q, q); h = joint(up[0], dn[1])
            if pid == 14:
                if y[1] > 0 or h < hv: h = hv; d[1] = (hv - dn[1]) / Z[1] - (up[0] - hv) / Z[0]
            elif h < y[1]: g = 1 / (1 / Z[0] + 1 / Z[1]); qt = (math.sqrt(g * g + 4 * dv['k'] * (y[1] - h)) - g) / (2 * dv['k']); d[1] = -qt / At; h += g * qt
            e[0][1] = O(0, h); e[1][0] = E(1, h)
        elif pid == 16: q = push(y[0], up[0], Z[0], dn[1], Z[1]); d[0] = spin(y[0], q); e[0][1] = (up[0] - Z[0] * q, q); e[1][0] = (dn[1] + Z[1] * q, q)
        elif pid == 17:
            hm = 1.25 * lk['Hr']; one = lambda a, h: math.sqrt(max(0., (hm * a * a - h) / c2)); a = 0. if mem['shut'] else y[0]; f = lambda h: one(a, h) + one(1., h) - (h - dn[0]) / Z[0]; h = root(f, dn[0] - 1e-9, hm) if f(dn[0]) > 0 else dn[0]; q = one(a, h); d[0] = spin(y[0], q); e[0][0] = E(0, h)
            if q <= 0: mem['shut'] = True
        elif pid == 18:
            w = up[0] - Z[0] * Q0 * max(0., 1 - t / dv['Tc']); h = w
            if h > dv['Hs']: h = root(lambda x: (w - x) / Z[0] - dv['C'] * min(1., (x - dv['Hs']) / dv['band']) * math.sqrt(x), dv['Hs'], w)
            e[0][1] = O(0, h)
        elif pid == 19: h, _ = orifice(joint(up[0], dn[1]), 1 / (1 / Z[0] + 1 / Z[1]), dv['A'] * math.sqrt(2 * G), dv['z']); e[0][1] = O(0, h); e[1][0] = E(1, h)
        elif pid == 20: h, q = orifice(up[0], Z[0], Cv * (1 + dv['amp'] * math.sin(2 * math.pi * t / dv['period']))); e[0][1] = (h, q)
        elif pid == 21:
            e[0][1] = (up[0], 0.); h = dn[1]
            if y[1] > 0 or h < hv: h = hv; d[1] = (hv - dn[1]) / Z[1]
            e[1][0] = E(1, h)
        elif pid == 22: e[0][1] = O(0, y[1]); e[1][0] = E(1, y[1]); d[1] = (e[0][1][1] - e[1][0][1]) / At; e[1][1] = orifice(up[1], Z[1], Cv * (.5 + .5 * math.cos(math.pi * t / p['at'][1]['Tc'])) ** 2 if t < p['at'][1]['Tc'] else 0.)
        elif pid == 23: a = max(0., 1 - t / lk['stop']) if t < lk['back'] else min(1., (t - lk['back']) / lk['up']); q = push(a, 0., 0., dn[0], Z[0]); e[0][0] = (dn[0] + Z[0] * q, q)
        elif pid == 24: h = joint(up[0], dn[1]); e[0][1] = O(0, h); e[1][0] = E(1, h); e[1][1] = (up[1], 0.)
        return e, d
    def rate(H, Q, y, t):
        W = []; up = []; dn = []
        for h, q, z in zip(H, Q, Z): u = h + z * q; v = h - z * q; su, sv = minmod2(u), minmod2(v); W.append((u + su / 2, v - sv / 2)); up.append(u[-1] + su[-1] / 2); dn.append(v[0] - sv[0] / 2)
        e, dy = ends(up, dn, y, t); dH = []; dQ = []; face = []
        for i in range(m):
            (hn, qn), (hf, qf) = e[i]; u = np.concatenate(([hn + Z[i] * qn], W[i][0])); v = np.concatenate((W[i][1], [hf - Z[i] * qf])); h = (u + v) / 2; q = (u - v) / (2 * Z[i]); h[0], h[-1], q[0], q[-1] = hn, hf, qn, qf; c = ps[i]['c']
            dH.append(-c * Z[i] * np.diff(q) / D[i]); dQ.append(-c / Z[i] * np.diff(h) / D[i] - J[i] * c / Z[i] * Q[i] * np.abs(Q[i])); face.append(h)
        return dH, dQ, dy, face
    n = math.ceil(T / (.5 * min(d / q['c'] for d, q in zip(D, ps)))); dt = T / n; out = np.zeros((n + 1, len(p['gauges']))); ys = np.zeros((n + 1, 2)); at = [(g[1], round(g[2] * N[g[1]])) for g in p['gauges']]; t = 0.
    for k in range(n + 1):
        a, b, d, f = rate(H, Q, y, t); out[k] = [f[i][j] for i, j in at]; ys[k] = y
        if k == n: break
        H1 = [h + dt * x for h, x in zip(H, a)]; Q1 = [q + dt * x for q, x in zip(Q, b)]; y1 = y + dt * d; y1[y1 < 0] = 0.; a2, b2, d2, _ = rate(H1, Q1, y1, t + dt)
        H = [(h + g + dt * x) / 2 for h, g, x in zip(H, H1, a2)]; Q = [(q + g + dt * x) / 2 for q, g, x in zip(Q, Q1, b2)]; y = (y + y1 + dt * d2) / 2; y[y < 0] = 0.; t = (k + 1) * dt
    return dict(t=np.arange(n + 1) * dt, h=out, y=ys, Q0=Q0)
