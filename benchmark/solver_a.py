"""Solver A: method of characteristics on a grid where every wave lands exactly on a node (Courant number 1), friction to second order.
run(p, m): m multiplies the grid. Returns times, head at the gauges, device records, and the head and flow fields."""
import math, numpy as np
from problems import P, G, HATM, HVAP, RHO
def bis(f, lo, hi):
    for _ in range(90):
        x = .5 * (lo + hi)
        if f(x) > 0: lo = x
        else: hi = x
    return .5 * (lo + hi)
def pump_steady(p):
    q, pu = p['pipes'][0], p['pump']; A = math.pi * q['D'] ** 2 / 4; R = q['f'] * q['L'] / q['D'] / (2 * G * A * A); hr = p['res']['R']
    return bis(lambda Q: pu['Hr'] * (1.25 - .25 * (Q / pu['Qr']) ** 2) - hr - R * Q * Q, 0, 3 * pu['Qr'])
def run(pid, m=1, T=None, keep=0, p=None, theta=1.0):
    """p: another problem in place of P[pid]. theta below 1 reads the feet of the waves between the nodes, as a program with a poor time step does."""
    p = p or P[pid]; ps = p['pipes']; T = T or p['T']; tt = [q['L'] / q['c'] for q in ps]; base = {1: 20, 2: 20, 3: 100, 7: 40}.get(pid)
    if len(ps) > 1: u = p.get('u', .1); n = [round(t / u) * m for t in tt]; dt = u / m
    else: n = [(base or 60) * m]; dt = tt[0] / n[0]
    dt *= theta; N = round(T / dt); A = [math.pi * q['D'] ** 2 / 4 for q in ps]; B = [q['c'] / (G * a) for q, a in zip(ps, A)]; R = [q['f'] * q['L'] / k / q['D'] / (2 * G * a * a) for q, a, k in zip(ps, A, n)]
    ends = {}
    for i, q in enumerate(ps): ends.setdefault(q['a'], []).append((i, 0)); ends.setdefault(q['b'], []).append((i, 1))
    Q0 = pump_steady(p) if 'pump' in p else p['Q0']; q0 = [p.get('split', {}).get(i, 0 if q['b'] in p.get('dead', []) else Q0) for i, q in enumerate(ps)]
    H = []; Q = []; Hn = dict(p['res'])   # steady state, walked from the reservoir
    if 'H0' in p: H = [np.full(k + 1, p['H0']) for k in n]; Q = [np.zeros(k + 1) for k in n]
    else:
        for i, q in enumerate(ps):
            s = R[i] * q0[i] * abs(q0[i]) * np.arange(n[i] + 1)
            H.append((Hn[q['a']] - s) if q['a'] in Hn else (Hn[q['b']] + s[-1] - s)); Hn.setdefault(q['b'], H[i][-1]); Hn.setdefault(q['a'], H[i][0]); Q.append(np.full(n[i] + 1, q0[i]))
    ve, pu, ta, va = p.get('vessel'), p.get('pump'), p.get('tank'), p.get('valve'); rec = []; gh = np.zeros((N + 1, len(p['gauges'])))
    HA = ve.get('hatm', HATM) if ve else HATM; al = 1.0; vol = ve['V0'] if ve else 0.0; qv = 0.0; cav = 0.0; qc = 0.0; shut = False; dn = None
    if ve: dn = ve['n']; hg = H[ends[dn][0][0]][-1 if ends[dn][0][1] else 0]; Cg = (hg + HA) * vol ** ve['n_gas']; Hd = hg
    if ta: Hd = H[0][-1]; qv = 0.0; At = math.pi * ta['D'] ** 2 / 4
    if pu: om = pu['rpm'] * math.pi / 30; Tr = RHO * G * pu['Qr'] * pu['Hr'] / pu['eta'] / om; kI = Tr / (pu['I'] * om); beta = lambda a_, v: a_ * (.45 * a_ + .55 * v); vq = Q0 / pu['Qr']
    top = [h.copy() for h in H]; low = [h.copy() for h in H]; F = []; step = max(1, N // keep) if keep else 0
    def note(k):
        for j, (_, i, x) in enumerate(p['gauges']): gh[k, j] = H[i][round(x * n[i])]
        rec.append((k * dt, vol, al, cav, qv, Q[0][0], Q[-1][-1]))
        if keep and k % step == 0: F.append((k * dt, [h.copy() for h in H], [q.copy() for q in Q], vol, al, cav))
    if va and va['kind'] in ('stop', 'cavity'): i, e = ends['V'][0]; H[i][-1] = H[i][-1] + B[i] * Q[i][-1]; Q[i][-1] = 0.0   # the valve is shut at t = 0+
    note(0); top = [np.maximum(a, b) for a, b in zip(top, H)]; low = [np.minimum(a, b) for a, b in zip(low, H)]
    for k in range(1, N + 1):
        t = k * dt; Cp = []; Cm = []; Bp = []; Bm = []
        for i in range(len(ps)):
            h, q = H[i], Q[i]
            if theta < 1:
                hl, ql = theta * h[:-1] + (1 - theta) * h[1:], theta * q[:-1] + (1 - theta) * q[1:]; hr_, qr = theta * h[1:] + (1 - theta) * h[:-1], theta * q[1:] + (1 - theta) * q[:-1]
                Cp.append(hl + B[i] * ql); Bp.append(B[i] + R[i] * np.abs(ql)); Cm.append(hr_ - B[i] * qr); Bm.append(B[i] + R[i] * np.abs(qr)); continue
            Cp.append(h[:-1] + B[i] * q[:-1]); Bp.append(B[i] + R[i] * np.abs(q[:-1])); Cm.append(h[1:] - B[i] * q[1:]); Bm.append(B[i] + R[i] * np.abs(q[1:]))
        H1 = [None] * len(ps); Q1 = [None] * len(ps)
        for i in range(len(ps)):
            h = np.empty(n[i] + 1); q = np.empty(n[i] + 1); cp, bp, cm, bm = Cp[i][:-1], Bp[i][:-1], Cm[i][1:], Bm[i][1:]
            h[1:-1] = (cp * bm + cm * bp) / (bp + bm); q[1:-1] = (cp - cm) / (bp + bm); H1[i] = h; Q1[i] = q
        for nd, es in ends.items():
            c = [(Cp[i][-1], Bp[i][-1]) if e else (Cm[i][0], Bm[i][0]) for i, e in es]; S = sum(x / y for x, y in c); I = sum(1 / y for _, y in c)   # net inflow to the node = S - I * h
            if nd in p['res']: h = p['res'][nd]
            elif va and nd == 'V':
                if va['kind'] == 'orifice':
                    tau = max(0., 1 - t / va['Tc']); cv = tau * Q0 / math.sqrt(va['H0']); h = S / I
                    if cv > 0: y = (-cv + math.sqrt(cv * cv + 4 * I * S)) / (2 * I); h = y * y
                elif va['kind'] == 'flow': h = (S - Q0 * max(0., 1 - t / va['Tc'])) / I
                elif va['kind'] == 'cavity':
                    h = S / I; hv = p['z']['V'] + p.get('hvap', HVAP)
                    if cav > 0 or h < hv:
                        qn = S - I * hv; cn = cav - dt * (qn if cav == 0 else .5 * (qn + qc))
                        if cn > 0: h = hv; cav = cn; qc = qn
                        else: cav = 0.0; qc = 0.0; h = S / I
                else: h = S / I
            elif ta and nd == ta['n']: h = (S + qv + 2 * At / dt * Hd) / (I + 2 * At / dt); qv = S - I * h; Hd = h
            elif nd == dn or (pu and nd == pu['n']):
                def after(qp):   # head at the node for a flow qp from the pump
                    if not ve: return (S + qp) / I, 0.0
                    f = lambda qi: (lambda h_: Cg / max(1e-9, vol - dt * .5 * (qi + qv)) ** ve['n_gas'] - HA + ve['k'] * qi * abs(qi) - h_)((S + qp - qi) / I)
                    qi = bis(lambda x: -f(x), -20, 20); return (S + qp - qi) / I, qi
                qp = 0.0
                if pu:
                    a1 = al
                    for _ in range(30):
                        hp = lambda v: pu['Hr'] * (1.25 * a1 * a1 - .25 * v * v)
                        if shut or hp(0) <= after(0.)[0]: v = 0.0
                        elif not ve: v = bis(lambda v: hp(v) - after(v * pu['Qr'])[0], 0, 3)
                        else: v = bis(lambda v: hp(v) - after(v * pu['Qr'])[0], 0, 3)
                        a2 = max(0., al - dt * kI * .5 * (beta(al, vq) + beta(a1, v)))
                        if abs(a2 - a1) < 1e-13: break
                        a1 = a2
                    al = a1; vq = v; qp = v * pu['Qr']
                    if v == 0: shut = True
                h, qi = after(qp)
                if ve: vol -= dt * .5 * (qi + qv); qv = qi
            else: h = S / I
            for (i, e), (x, y) in zip(es, c):
                if e: H1[i][-1] = h; Q1[i][-1] = (x - h) / y
                else: H1[i][0] = h; Q1[i][0] = (h - x) / y
        H, Q = H1, Q1; note(k); top = [np.maximum(a, b) for a, b in zip(top, H)]; low = [np.minimum(a, b) for a, b in zip(low, H)]
    return dict(t=np.arange(N + 1) * dt, h=gh, rec=np.array(rec), F=F, n=n, dt=dt, Q0=Q0, top=top, low=low)
