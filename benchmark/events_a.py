"""Solver A for problems 13 to 24: method of characteristics at Courant number 1 in a network with devices in the nodes and between them.
At a node the pipes give: net inflow = S - I * h. Every device adds its own equation. State of a device moves by the trapezoidal rule."""
import math, numpy as np
from problems import P, G, HVAP, RHO
def bis(f, lo, hi, n=70):   # f falls from plus to minus
    for _ in range(n):
        x = .5 * (lo + hi)
        if f(x) > 0: lo = x
        else: hi = x
    return .5 * (lo + hi)
def area(D): return math.pi * D * D / 4
def loss(q): return q['f'] * q['L'] / q['D'] / (2 * G * area(q['D']) ** 2)
def steady(p):
    """steady flow of the main and of each link, and the head at both ends of each pipe"""
    ps = p['pipes']; Kt = sum(loss(q) for q in ps); r = p['res']; L = p.get('link', []); pu = [k for k in L if k['kind'] == 'pump']
    if 'Q0' in p: Q = p['Q0']
    elif 'V0' in p: Q = p['V0'] * area(ps[0]['D'])
    elif pu: n = 1 if len(pu) == 1 else 2; lift = r[ps[-1]['b']] - r.get('W', r[ps[0]['a']] if ps[0]['a'] in r else 0.); Q = bis(lambda Q: pu[0]['Hr'] * (1.25 - .25 * (Q / n / pu[0]['Qr']) ** 2) - lift - Kt * Q * Q, 0, 5)
    else: Q = math.sqrt((r[ps[0]['a']] - r[ps[-1]['b']]) / Kt)
    if isinstance(p.get('H0'), dict): return 0., [(p['H0'][k],) * 2 for k in 'SD']
    e = [None] * len(ps)
    if ps[-1]['b'] in r:
        h = r[ps[-1]['b']]
        for i in reversed(range(len(ps))):
            if i < len(ps) - 1 and ps[i]['b'] != ps[i + 1]['a']: h = r[ps[0]['a']] - sum(loss(q) for q in ps[:i + 1]) * Q * Q
            e[i] = (h + loss(ps[i]) * Q * Q, h); h = e[i][0]
    else:
        h = r[ps[0]['a']]
        for i, q in enumerate(ps): e[i] = (h, h - loss(q) * Q * Q); h = e[i][1]
    return Q, e
def run(pid, m=1, T=None, keep=0, p=None, theta=1.0):
    p = p or P[pid]; ps = p['pipes']; T = T or p['T']; u = p['u']; n = [round(q['L'] / q['c'] / u) * m for q in ps]; dt = u / m * theta; N = round(T / dt); np_ = range(len(ps))
    B = [q['c'] / (G * area(q['D'])) for q in ps]; R = [loss(q) / k for q, k in zip(ps, n)]; Q0, e0 = steady(p); H = [np.linspace(a, b, k + 1) for (a, b), k in zip(e0, n)]; Q = [np.full(k + 1, Q0) for k in n]
    ends = {}
    for i, q in enumerate(ps): ends.setdefault(q['a'], []).append((i, 0)); ends.setdefault(q['b'], []).append((i, 1))
    links = [dict(k, al=1., shut=False, turn=None, v=None, q=Q0 / max(1, sum(x['kind'] == 'pump' for x in p.get('link', [])))) for k in p.get('link', [])]; ats = {a['n']: dict(a, vol=0., q=0.) for a in p.get('at', [])}; hv = p.get('hvap', HVAP); z = p.get('z', {})
    def head0(nd): i, e = ends[nd][0]; return H[i][-1 if e else 0]
    for a in ats.values():
        if a['kind'] in ('tank', 'oneway'): a['lev'] = head0(a['n']) if a['kind'] == 'tank' else a['H']; a['A'] = area(a['D'])
        if a['kind'] in ('close', 'beat'): a['C'] = Q0 / math.sqrt(head0(a['n']))
    for k in links:
        if k['kind'] == 'pump':
            k['v'] = k['q'] / k['Qr']
            if 'I' in k: om = k['rpm'] * math.pi / 30; k['kI'] = RHO * G * k['Qr'] * k['Hr'] / k['eta'] / om / (k['I'] * om)
        if k['kind'] == 'fade': k['h0'] = head0(k['b']) - p['res'][k['a']]
    rec = []; gh = np.zeros((N + 1, len(p['gauges']))); F = []; step = max(1, N // keep) if keep else 0; tb = lambda a, v: a * (.45 * a + .55 * v)
    def beta(al, v): return tb(al, v)
    def speed(k, t): return max(0., 1 - t / k['stop']) if t < k['back'] else min(1., (t - k['back']) / k['up'])
    def note(k):
        for j, (_, i, x) in enumerate(p['gauges']): gh[k, j] = H[i][round(x * n[i])]
        rec.append((k * dt, sum(a['vol'] for a in ats.values()), links[0]['al'] if links else 0., links[0]['q'] if links else 0., links[1]['q'] if len(links) > 1 else 0., sum(a['q'] for a in ats.values()), next((a['lev'] for a in ats.values() if 'lev' in a), 0.)))
        if keep and k % step == 0: F.append((k * dt, [h.copy() for h in H], [q.copy() for q in Q]) + rec[-1][1:])
    def oneport(a, S, I, t, d):
        """head of the node with its device; d = 0 at the start, when nothing has moved yet"""
        k = a['kind']; h = S / I
        if k == 'cavity':
            lim = z.get(a['n'], 0.) + hv
            if a['vol'] > 0 or h < lim:
                q = S - I * lim; v = a['vol'] - d * .5 * (q + (a['q'] if a['vol'] > 0 else q))
                if v > 0 or d == 0: a['vol'] = v; a['q'] = q; return lim
            a['vol'] = 0.; a['q'] = 0.; return h
        if k == 'relief': S = S - Q0 * max(0., 1 - t / a['Tc']); h = S / I; f = lambda x: S - I * x - a['C'] * min(1., max(0., (x - a['Hs']) / a['band'])) * math.sqrt(max(x, 0.)); h = h if h <= a['Hs'] else bis(f, a['Hs'], h); a['q'] = S - I * h; return h
        if k in ('burst', 'close', 'beat'):
            C, zz = (a['A'] * math.sqrt(2 * G), a['z']) if k == 'burst' else (a['C'] * ((math.cos(math.pi / 2 * t / a['Tc']) ** 4 if t < a['Tc'] else 0.) if k == 'close' else 1 + a['amp'] * math.sin(2 * math.pi * t / a['period'])), 0.); a['q'] = 0.
            if h <= zz or C == 0: return h
            y = (-C + math.sqrt(C * C + 4 * I * (S - I * zz))) / (2 * I); a['q'] = C * y; return zz + y * y
        if k == 'tank': g = d / (2 * a['A']); h = (S + (a['lev'] / g + a['q'] if d else 0)) / (I + 1 / g) if d else a['lev']; q = S - I * h; a['lev'] = h; a['q'] = q; return h
        if k == 'oneway':
            g = d / (2 * a['A'])
            f = lambda q: a['lev'] - g * (a['q'] + q) - a['k'] * q * q - (S + q) / I; q = bis(f, 0., 5.) if f(0.) > 0 else 0.; a['lev'] -= g * (a['q'] + q); a['q'] = q; return (S + q) / I
    def solve(t, d, SI):
        """heads of all nodes at time t from the arriving waves"""
        h = dict(p['res']); done = {}
        for k in links:
            a, b = k['a'], k['b']; Sb, Ib = SI[b]; ha = (lambda q: p['res'][a]) if a in p['res'] else (lambda q: (SI[a][0] - q) / SI[a][1]); hb = lambda q: (Sb + q) / Ib
            if k['kind'] == 'shut': k['q'] = 0.; continue
            if k['kind'] == 'open': q = (SI[a][0] / SI[a][1] - Sb / Ib) / (1 / SI[a][1] + 1 / Ib); k['q'] = q; h[a] = ha(q); h[b] = hb(q)
            if k['kind'] == 'fade':
                q = Ib * (p['res'][a] + k['h0'] * max(0., 1 - t / k['Tf'])) - Sb
                if q < 0 and k['turn'] is None: k['turn'] = t - d * (-q) / (k['q'] - q)
                if t >= k['shuts'] - 1e-9: k['shut'] = True; q = 0.
                k['q'] = q; h[b] = hb(q)
            if k['kind'] == 'pump' and b not in done:
                mates = [x for x in links if x['b'] == b]; done[b] = 1; tr = [x for x in mates if not x.get('runs')][0]; al = tr['al'] if 'I' in tr else speed(tr, t); a0 = tr['al']; v0 = tr['v']
                def flows(al, dh): return [0. if x['shut'] else x['Qr'] * math.sqrt(max(0., (1.25 * (1. if x.get('runs') else al) ** 2 - dh / x['Hr']) / .25)) for x in mates]
                for _ in range(60):
                    if len(mates) > 1: x = bis(lambda y: sum(flows(al, y - p['res'][a])) - (Ib * y - Sb), -50., 400.); qs = flows(al, x - p['res'][a])
                    elif tr['shut'] or 1.25 * al * al * tr['Hr'] <= hb(0.) - ha(0.): qs = [0.]
                    else: qs = [bis(lambda q: tr['Hr'] * (1.25 * al * al - .25 * (q / tr['Qr']) ** 2) - (hb(q) - ha(q)), 0., 5.)]
                    if 'I' not in tr or d == 0: break
                    i = mates.index(tr); a2 = max(0., a0 - d * tr['kI'] * .5 * (tb(a0, v0) + tb(al, qs[i] / tr['Qr'])))
                    if abs(a2 - al) < 1e-13: break
                    al = a2
                for x, q in zip(mates, qs): x['q'] = q; x['v'] = q / x['Qr']
                tr['al'] = al; tr['v'] = tr['q'] / tr['Qr']
                if 'I' in tr and tr['q'] <= 0: tr['shut'] = True
                h[b] = hb(sum(qs))
                if a not in p['res']: h[a] = ha(sum(qs))
        for nd, (S, I) in SI.items():
            if nd not in h: h[nd] = oneport(ats[nd], S, I, t, d) if nd in ats else S / I
        return h
    def put(h, W, H, Q):
        for nd, es in ends.items():
            for i, e in es:
                x, y = W[i][e]
                if e: H[i][-1] = h[nd]; Q[i][-1] = (x - h[nd]) / y
                else: H[i][0] = h[nd]; Q[i][0] = (h[nd] - x) / y
    def sums(W): return {nd: (sum(W[i][e][0] / W[i][e][1] for i, e in es), sum(1 / W[i][e][1] for i, e in es)) for nd, es in ends.items() if nd not in p['res']}
    W = [((H[i][0] - B[i] * Q0, B[i]), (H[i][-1] + B[i] * Q0, B[i])) for i in np_]; top = [h.copy() for h in H]; low = [h.copy() for h in H]; start = [e0[g[1]][0] + (e0[g[1]][1] - e0[g[1]][0]) * g[2] for g in p['gauges']]
    put(solve(0., 0., sums(W)), W, H, Q); note(0); top = [np.maximum(a, h) for a, h in zip(top, H)]; low = [np.minimum(a, h) for a, h in zip(low, H)]
    for k in range(1, N + 1):
        W = []; H1 = []; Q1 = []
        for i in np_:
            h, q = H[i], Q[i]
            if theta < 1: hl, ql, hr, qr = theta * h[:-1] + (1 - theta) * h[1:], theta * q[:-1] + (1 - theta) * q[1:], theta * h[1:] + (1 - theta) * h[:-1], theta * q[1:] + (1 - theta) * q[:-1]
            else: hl, ql, hr, qr = h[:-1], q[:-1], h[1:], q[1:]
            cp = hl + B[i] * ql; bp = B[i] + R[i] * np.abs(ql); cm = hr - B[i] * qr; bm = B[i] + R[i] * np.abs(qr); a = np.empty(n[i] + 1); b = np.empty(n[i] + 1); den = bp[:-1] + bm[1:]
            a[1:-1] = (cp[:-1] * bm[1:] + cm[1:] * bp[:-1]) / den; b[1:-1] = (cp[:-1] - cm[1:]) / den; H1.append(a); Q1.append(b); W.append(((cm[0], bm[0]), (cp[-1], bp[-1])))
        put(solve(k * dt, dt, sums(W)), W, H1, Q1); H, Q = H1, Q1; note(k)
        for i in np_: np.maximum(top[i], H[i], out=top[i]); np.minimum(low[i], H[i], out=low[i])
    return dict(t=np.arange(N + 1) * dt, h=gh, rec=np.array(rec), F=F, n=n, dt=dt, Q0=Q0, top=top, low=low, start=start, links=links)
def margin(p, r):
    """smallest head above the vapour line anywhere in the pipes, m"""
    z = p.get('z', {}); return min(float((l - np.linspace(z.get(q['a'], 0.), z.get(q['b'], 0.), len(l)) - HVAP).min()) for q, l in zip(p['pipes'], r['low']))
if __name__ == '__main__':
    for k in range(13, 25):
        r = run(k, 2); h = r['h']; print(k, P[k]['name'], 'Q0 %.4f' % r['Q0'], '| margin %.2f' % margin(P[k], r), '|', ' '.join('%s %.2f@%.2f %.2f@%.2f' % (g[0], h[:, j].max(), r['t'][h[:, j].argmax()], h[:, j].min(), r['t'][h[:, j].argmin()]) for j, g in enumerate(P[k]['gauges'])), '| vol %.3f q1 %.3f..%.3f q2max %.3f qat %.3f lev %.2f..%.2f' % (r['rec'][:, 1].max(), r['rec'][:, 3].min(), r['rec'][:, 3].max(), r['rec'][:, 4].max(), np.abs(r['rec'][:, 5]).max(), r['rec'][:, 6].min(), r['rec'][:, 6].max()))
