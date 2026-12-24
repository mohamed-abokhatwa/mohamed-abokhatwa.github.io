"""Exact answers for the problems without friction. No grid and no time step: each value is found by following the waves back in time
to the last thing that changed them (the idea is Tijsseling and Bergant's, 2007). Used for problems 1, 2, 4, 5, 6, 7, 20 and 24."""
import math
from functools import lru_cache
from problems import P, G, HVAP
def area(q): return math.pi * q['D'] ** 2 / 4
def valve_line(pid, T=None):
    """Problems 1, 2 and 7: one pipe, reservoir to valve. Returns Cp(t), the wave arriving at the valve, and head(t), flow(t), cavity(t) at the valve."""
    p = P[pid]; q = p['pipes'][0]; A = area(q); B = q['c'] / (G * A); hr = p['res']['R']; Q0 = p['Q0']; per = 2 * q['L'] / q['c']; T = T or p['T']; kind = p['valve']['kind']
    if kind == 'orifice':
        Tc, H0 = p['valve']['Tc'], p['valve']['H0']
        @lru_cache(None)
        def st(t):   # (head, flow) at the valve
            if t < 0: return hr, Q0
            if t < per: cp = hr + B * Q0
            else: h, f = st(round(t - per, 9)); cp = 2 * hr - (h - B * f)
            cv = max(0., 1 - t / Tc) * Q0 / math.sqrt(H0); y = (-cv * B + math.sqrt(cv * cv * B * B + 4 * cp)) / 2; return y * y, (cp - y * y) / B
        return st, None
    hv = p['z']['V'] + HVAP if kind == 'cavity' else -1e9
    ev = [(0.0, hr + B * Q0)]   # the arriving wave Cp: (from time, value), exact and piecewise constant
    out = []; vol = 0.0; t = 0.0; i = 0
    while t < T + per:
        cp = ev[i][1]; tn = ev[i + 1][0] if i + 1 < len(ev) else math.inf
        open_ = vol > 1e-12 or cp < hv
        if open_:
            h = hv; f = (cp - hv) / B; tc = t + vol / f if f > 0 else math.inf
        else: h = cp; f = 0.0; tc = math.inf
        tn = min(tn, tc, t + per); out.append((t, h, f, vol))
        cn = 2 * hr - (h - B * f); s = t + per
        if abs(ev[-1][1] - cn) > 1e-9: ev.append((s, cn))
        elif len(ev) == i + 1: ev.append((s, cn))
        if open_: vol = max(0.0, vol - f * (tn - t)); vol = 0.0 if tn == tc else vol
        t = tn
        while i + 1 < len(ev) and ev[i + 1][0] <= t + 1e-12: i += 1
    return out, ev
def at(out, t):
    """state at time t from the list of steps"""
    k = 0
    for j, o in enumerate(out):
        if o[0] <= t + 1e-9: k = j
        else: break
    t0, h, f, v = out[k]; return h, f, max(0.0, v - f * (t - t0)) if (v > 0 or f < 0) else 0.0
def inside(pid, out, ev, x, t):
    """head and flow inside the pipe of problem 1 or 7 at distance x and time t"""
    p = P[pid]; q = p['pipes'][0]; A = area(q); B = q['c'] / (G * A); hr = p['res']['R']; d = (q['L'] - x) / q['c']
    s = t + d; cp = [v for a, v in ev if a <= s + 1e-9]; cp = cp[-1] if cp else hr + B * p['Q0']
    if t - d < -1e-9: cm = hr - B * p['Q0']
    else: h, f, _ = at(out, t - d); cm = h - B * f
    return (cp + cm) / 2, (cp - cm) / (2 * B)
def network(pid):
    """Problems 1, 4, 5 and 6: instant closure in a frictionless network. head(node, k) and flow(pipe, end, k) at k tenths of a second."""
    p = P[pid]; ps = p['pipes']; B = [q['c'] / (G * area(q)) for q in ps]; n = [round(10 * q['L'] / q['c']) for q in ps]; hr = p['res']['R']
    q0 = [p.get('split', {}).get(i, 0. if q['b'] in p.get('dead', []) else p['Q0']) for i, q in enumerate(ps)]
    at_ = {}
    for i, q in enumerate(ps): at_.setdefault(q['a'], []).append((i, 0)); at_.setdefault(q['b'], []).append((i, 1))
    @lru_cache(None)
    def wave(i, e, k):   # what arrives at end e of pipe i: head + B * (flow towards that end), sent from the other end n[i] steps ago
        j = k - n[i]; s = 1 if e else -1
        if j < 0: return hr + s * B[i] * q0[i]
        h = head(ps[i]['a'] if e else ps[i]['b'], j); return h + s * B[i] * flow(i, 1 - e, j)
    @lru_cache(None)
    def head(nd, k): return hr if nd in p['res'] else sum(wave(i, e, k) / B[i] for i, e in at_[nd]) / sum(1 / B[i] for i, e in at_[nd])
    @lru_cache(None)
    def flow(i, e, k):
        h = head(ps[i]['b'] if e else ps[i]['a'], k); w = wave(i, e, k); return (w - h) / B[i] if e else (h - w) / B[i]
    def within(i, j, k):   # j steps from the start of pipe i
        a, b = k - j, k - (n[i] - j)
        cp = hr + B[i] * q0[i] if a < 0 else head(ps[i]['a'], a) + B[i] * flow(i, 0, a); cm = hr - B[i] * q0[i] if b < 0 else head(ps[i]['b'], b) - B[i] * flow(i, 1, b); return (cp + cm) / 2
    return head, flow, within, n
def beating(times):
    """Problem 20: a valve whose opening swings for ever. The wave that returns now left the valve 2 L / c ago."""
    p = P[20]; q = p['pipes'][0]; d = p['at'][0]; B = q['c'] / (G * area(q)); hr = p['res']['R']; Q0 = p['V0'] * area(q); per = 2 * q['L'] / q['c']; out = []
    for t in times:
        s = [t - k * per for k in range(int((t + 1e-9) // per), -1, -1)]; cp = hr + B * Q0
        for x in s: c = Q0 / math.sqrt(hr) * (1 + d['amp'] * math.sin(2 * math.pi * x / d['period'])); y = (-c * B + math.sqrt(c * c * B * B + 4 * cp)) / 2; h = y * y; cp = 2 * hr - (h - B * c * y)
        out.append(h)
    return out
def failed_open(steps):
    """Problem 24: still water at two pressures, joined at once. Every wave is a sum of jumps that split at the joint. Head at the dead end after 0, 1, 2 ... tenths of a second."""
    p = P[24]; a, b = p['pipes']; Ya, Yb = area(a) / a['c'], area(b) / b['c']; na, nb = round(10 * a['L'] / a['c']), round(10 * b['L'] / b['c']); s = (p['H0']['S'] - p['H0']['D']) / (Ya + Yb); end = [p['H0']['D']] * (steps + 1)
    A = [0.] * (steps + 1); Bk = [0.] * (steps + 1)   # jumps arriving at the joint from the two pipes
    def send(k, up, down):   # a jump leaves the joint: the reservoir turns it over, the dead end doubles it and sends it back
        if k + 2 * na <= steps: A[k + 2 * na] -= up
        for j in range(k + nb, steps + 1): end[j] += 2 * down
        if k + 2 * nb <= steps: Bk[k + 2 * nb] += down
    send(0, -s * Yb, s * Ya)
    for k in range(1, steps + 1):
        if A[k] or Bk[k]: n = 2 * (Ya * A[k] + Yb * Bk[k]) / (Ya + Yb); send(k, n - A[k], n - Bk[k])
    return end
