"""Writes the answer files in data/ from the two solvers and the exact solutions, after checking them against each other.
python3 build.py          calculate, check and write; what has not changed is kept from the last run
python3 build.py --fresh  the same with nothing kept (about a minute and a half)
python3 build.py --check  only look that data/ belongs to these programs (used before every commit)"""
import copy, hashlib, inspect, json, math, os, pickle, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); DATA = os.path.join(HERE, 'data'); sys.setrecursionlimit(20000)
def stamp(): return hashlib.sha256(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('problems.py', 'solver_a.py', 'solver_b.py', 'events_a.py', 'events_b.py', 'exact.py', 'build.py'))).hexdigest()[:12]
if '--check' in sys.argv:
    if json.load(open(os.path.join(DATA, 'index.json')))['stamp'] != stamp(): sys.exit('benchmark: data is older than the programs, run python3 benchmark/build.py')
    print('benchmark: 24 answer files belong to the programs'); sys.exit()
import numpy as np, solver_a as A, solver_b as B, events_a as EA, events_b as EB, exact as X
from problems import P, G, HATM, HVAP, RHO
from multiprocessing import Pool
FINE = {1: 8, 2: 8, 3: 16, 4: 8, 5: 8, 6: 8, 7: 1, 8: 4, 9: 8, 10: 64, 11: 16, 12: 4, 13: 256, 14: 16, 15: 16, 16: 32, 17: 4, 18: 32, 19: 8, 20: 8, 21: 16, 22: 4, 23: 16, 24: 4}; SECOND = {2: 800, 3: 1200, 8: 200, 9: 300, 10: 1600, 11: 400, 12: 300}; CELL = {13: 1.25, 14: 3., 15: 3., 16: 6., 17: 5., 18: 4., 19: 8., 20: 5., 21: 4., 22: (20., 7.5), 23: 5., 24: 2.}   # second solver: cells in a pipe, or their length in metres
def thin(t, h, tol):
    """keep only the points a straight line cannot replace"""
    keep = np.zeros(len(t), bool); keep[[0, -1]] = True; st = [(0, len(t) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        d = np.abs(h[a + 1:b] - (h[a] + (h[b] - h[a]) * (t[a + 1:b] - t[a]) / (t[b] - t[a]))); i = int(d.argmax())
        if d[i] > tol: keep[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return t[keep], h[keep]
def mistakes(pid):
    if pid > 12: return mistakes_e(pid)
    def ch(f): p = copy.deepcopy(P[pid]); f(p); return p
    def al(k, m): return lambda p: [q.__setitem__(k, q[k] * m) for q in p['pipes']]
    def wave(m): return ch(lambda p: (al('c', m)(p), p.__setitem__('u', .1 / m)))
    def put(d, k, x): return ch(lambda p: (p[d] if d else p).__setitem__(k, x))
    o = [('The wave speed looks about 25 % too high', 'Check the wave speed of each pipe.', wave(1.25)), ('The wave speed looks about 20 % too low', 'Check the wave speed of each pipe.', wave(.8)),
         ('The waves are being smoothed out by the calculation itself', 'Shorten the time step, or choose one that lets a wave cross every pipe in a whole number of steps.', None)]
    if pid in (1, 2, 4, 5, 6, 7): o.append(('Friction is still switched on', 'This problem has no friction. Use the smoothest pipe your program allows.', ch(lambda p: [q.__setitem__('f', .02) for q in p['pipes']])))
    else: o += [('Friction is missing', 'Check the friction factor. A Fanning factor is a quarter of the Darcy factor used here.', ch(al('f', .25))), ('Friction is about double', 'Check the friction factor, the roughness and the diameter.', ch(al('f', 2)))]
    if pid == 2: o += [('The valve closes at once', 'The valve takes 6 s to close.', put('valve', 'kind', 'stop')), ('The valve closes in half the time', 'The valve takes 6 s to close.', put('valve', 'Tc', 3.)), ('The flow falls in a straight line, where it should be the open area', 'Set the opening of the valve against time. The flow follows from the pressure.', put('valve', 'kind', 'flow'))]
    if pid == 4: o += [('The two diameters are swapped', 'The first pipe is 0.6 m, the second 0.4 m.', ch(lambda p: (p['pipes'][0].__setitem__('D', .4), p['pipes'][1].__setitem__('D', .6)))), ('Both pipes have the smaller diameter', 'The first pipe is 0.6 m.', ch(lambda p: p['pipes'][0].__setitem__('D', .4)))]
    if pid == 5: o += [('The dead-end branch is missing', 'Add the 300 m branch, closed at its end.', ch(lambda p: (p['pipes'].pop(), p.__setitem__('dead', []), p.__setitem__('gauges', [('V', 1, 1.)])))), ('The branch has the diameter of the main', 'The branch is 0.3 m.', ch(lambda p: p['pipes'][2].__setitem__('D', .5)))]
    if pid == 6: o += [('One side of the loop is missing', 'The water has two ways from A to B.', ch(lambda p: (p['pipes'].pop(1), p.__setitem__('split', {}), p.__setitem__('gauges', [('V', 3, 1.)]))))]
    if pid == 7: o += [('There is no limit at vapour pressure', 'Your program let the water stretch below vapour pressure. Switch on its cavity model.', put('valve', 'kind', 'stop')), ('The vapour pressure was typed as an absolute value', 'It is -10.0 m on the gauge scale.', put(None, 'hvap', .24)), ('The elevation of the valve is missing', 'The valve is 3 m above the reservoir outlet.', put('z', 'V', 0.))]
    if pid == 8: o += [('The tank is too wide, perhaps a radius typed as a diameter', 'The tank is 10 m across.', put('tank', 'D', 20.)), ('The tank is too narrow', 'The tank is 10 m across.', put('tank', 'D', 5.))]
    if pid in (9, 11, 12):
        V0 = P[pid]['vessel']['V0']; o += [('The gas exponent looks like 1.0', 'Use 1.2.', put('vessel', 'n_gas', 1.)), ('The gas exponent looks like 1.4', 'Use 1.2.', put('vessel', 'n_gas', 1.4)), ('The gas volume is about double', 'The gas starts at %g m\u00b3.' % V0, put('vessel', 'V0', 2 * V0)), ('The gas volume is about half', 'The gas starts at %g m\u00b3.' % V0, put('vessel', 'V0', V0 / 2))]
        if pid != 11: o.append(('Atmospheric pressure is missing from the gas law', 'The gas law needs absolute pressure: gauge plus 10.33 m.', put('vessel', 'hatm', 0.)))
    if pid == 12: o.append(('The loss at the vessel connection is missing', 'The connection loses 40 Q\u00b2 metres, in both directions.', put('vessel', 'k', 0.)))
    if pid == 10: I = P[10]['pump']['I']; o += [('The inertia is about four times too high', 'GD\u00b2 is four times the inertia. This problem gives the inertia, 12 kg m\u00b2.', put('pump', 'I', 4 * I)), ('The inertia is about four times too low', 'Pump and motor together have 12 kg m\u00b2.', put('pump', 'I', I / 4)), ('The pump stops at once', 'The pump runs down with an inertia of 12 kg m\u00b2.', put('pump', 'I', I / 100))]
    return o if pid != 12 else o[2:]   # in problem 12 the wave speed hardly changes the head at the pump
def mistakes_e(pid):
    def ch(f): p = copy.deepcopy(P[pid]); f(p); return p
    def pipes(k, m): return lambda p: [q.__setitem__(k, q[k] * m) for q in p['pipes']]
    def wave(m): return ch(lambda p: (pipes('c', m)(p), p.__setitem__('u', p['u'] / m)))
    def link(**a): return ch(lambda p: p['link'][0].update(a))
    def at(i=0, **a): return ch(lambda p: p['at'][i].update(a))
    o = [('The wave speed looks about 25 % too high', 'Check the wave speed of each pipe.', wave(1.25)), ('The wave speed looks about 20 % too low', 'Check the wave speed of each pipe.', wave(.8)),
         ('The waves are being smoothed out by the calculation itself', 'Shorten the time step, or choose one that lets a wave cross every pipe in a whole number of steps.', None)]
    if pid in (20, 24): o.append(('Friction is still switched on', 'This problem has no friction. Use the smoothest pipe your program allows.', ch(lambda p: [q.__setitem__('f', .02) for q in p['pipes']])))
    else: o += [('Friction is missing', 'Check the friction factor. A Fanning factor is a quarter of the Darcy factor used here.', ch(pipes('f', .25))), ('Friction is about double', 'Check the friction factor, the roughness and the diameter.', ch(pipes('f', 2)))]
    if 'I' in P[pid].get('link', [{}])[0]:
        I = P[pid]['link'][0]['I']; o += [('The inertia is about four times too high', 'GD\u00b2 is four times the inertia. This problem gives the inertia, %g kg m\u00b2.' % I, link(I=4 * I)), ('The inertia is about four times too low', 'Pump and motor together have %g kg m\u00b2.' % I, link(I=I / 4))][:1 if pid in (14, 17) else 2]   # a lighter pump changes 14 and 17 too little to see
    if pid == 13: o += [('The check valve shuts without delay, when the flow turns', 'It is a slow valve. It shuts at 4.75 s, after the water has started to run back.', link(shuts=4.27)), ('The check valve shuts a quarter of a second too late', 'It shuts at 4.75 s.', link(shuts=5.)), ('The pump head disappears at once', 'It falls to zero in a straight line over 1 s.', link(Tf=1e-6))]
    if pid == 14: o += [('There is no limit at vapour pressure', 'Your program let the water stretch below vapour pressure on the hill. Switch on its cavity model.', ch(lambda p: p.__setitem__('at', []))), ('The vapour pressure was typed as an absolute value', 'It is -10.0 m on the gauge scale.', ch(lambda p: p.__setitem__('hvap', .24)))]
    if pid == 15: o += [('The one-way tank is missing', 'Put it on the hill, at 300 m.', ch(lambda p: p.__setitem__('at', []))), ('The tank behaves like an open surge tank', 'It has a check valve. Water can only leave it.', at(kind='tank')), ('The loss in the pipe of the tank is missing', 'It loses 20 Q\u00b2 metres.', at(k=1e-6))]
    if pid == 17: o += [('Both pumps stop', 'Only one pump loses its power. The other keeps its full speed.', ch(lambda p: p['link'][1].pop('runs')))]
    if pid == 18: o += [('The relief valve never opens', 'It starts to open at 100 m.', at(C=0.)), ('The relief valve opens 10 m too late', 'It starts to open at 100 m and is full open at 130 m.', at(Hs=110.)), ('The relief valve is about half the size', 'Full open it passes 0.02 times the root of the head, in m\u00b3/s.', at(C=.01)), ('The end valve shuts at once', 'Its flow falls to zero in a straight line over 3 s.', at(Tc=1e-6))]
    if pid == 19: o += [('The hole looks too small, as if a discharge coefficient was used again', 'The 0.04 m\u00b2 already includes it.', at(A=.024)), ('The level of the hole is missing', 'The pipe is at 20 m, so the hole sees the head above 20 m.', at(z=0.))]
    if pid == 20: o += [('The valve swings with the wrong period', 'One full swing takes 4 s.', at(period=8.)), ('The swing of the valve is about half', 'The open area goes 25 % up and 25 % down.', at(amp=.125))]
    if pid == 21: o += [('There is no limit at vapour pressure', 'Your program let the water stretch below vapour pressure after the valve. Switch on its cavity model.', ch(lambda p: p.__setitem__('at', []))), ('The vapour pressure was typed as an absolute value', 'It is -10.0 m on the gauge scale.', ch(lambda p: p.__setitem__('hvap', .24)))]
    if pid == 22: o += [('The surge tank is missing', 'It stands between the tunnel and the penstock.', ch(lambda p: p['at'].pop(0))), ('The surge tank is too narrow, perhaps 5 m', 'It is 10 m across.', at(D=5.)), ('The turbine gate closes in half the time', 'It takes 10 s.', at(1, Tc=5.))]
    if pid == 23: o += [('The pump never restarts', 'It starts again at 4.75 s.', link(back=1e9)), ('The restart comes too late', 'It starts again at 4.75 s.', link(back=8.)), ('The pump stops at once', 'Its speed falls in a straight line over 3 s.', link(stop=1e-6))]
    if pid == 24: o += [('Both pipes have the larger diameter', 'The pipe after the valve is 0.2 m.', ch(lambda p: p['pipes'][1].__setitem__('D', .3))), ('The pipe after the valve starts at zero', 'It starts at 40 m.', ch(lambda p: p['H0'].__setitem__('D', 0.)))]
    return o if pid != 22 else o[2:]   # in problem 22 the wave speed hardly changes the highest and lowest
def rigid(pid):
    """a separate check with a stiff water column: no waves, one ordinary differential equation, fourth order Runge-Kutta"""
    p = P[pid]; q = p['pipes'][0]; S = math.pi * q['D'] ** 2 / 4; k = q['f'] * q['L'] / q['D'] / (2 * G * S * S); m = q['L'] / G / S
    if pid == 8: At = math.pi * p['tank']['D'] ** 2 / 4; f = lambda y: np.array([(p['res']['R'] - y[1] - k * y[0] * abs(y[0])) / m, y[0] / At]); y = np.array([p['Q0'], p['res']['R'] - k * p['Q0'] ** 2]); head = lambda y: y[1]
    else:
        v = p['vessel']; s = 1 if pid == 11 else -1; h0 = p.get('H0', p['res']['R'] + k * p['Q0'] ** 2); C = (h0 + HATM) * v['V0'] ** v['n_gas']; head = lambda y: C / y[1] ** v['n_gas'] - HATM
        f = lambda y: np.array([(s * (p['res']['R'] - head(y)) - k * y[0] * abs(y[0])) / m, -s * y[0]]); y = np.array([p['Q0'], v['V0']])
    dt = p['T'] / 60000; o = []
    for _ in range(60001): o.append(head(y)); a = f(y); b = f(y + dt / 2 * a); c = f(y + dt / 2 * b); d = f(y + dt * c); y = y + dt / 6 * (a + 2 * b + 2 * c + d)
    return max(o), min(o)
def kept(a):
    """job(a), or its result from an earlier run when the problem and the programs have not changed since"""
    src = ''.join(open(os.path.join(HERE, f)).read() for f in (('solver_a.py', 'solver_b.py', 'exact.py') if a[1] < 13 else ('events_a.py', 'events_b.py', 'exact.py'))) + ''.join(inspect.getsource(f) for f in (job, job_e, mistakes, mistakes_e, rigid)) + repr((a, P[a[1]], FINE[a[1]], SECOND.get(a[1]), CELL.get(a[1])))
    f = os.path.join(tempfile.gettempdir(), 'osb-kept-%s.pkl' % hashlib.sha256(src.encode()).hexdigest()[:24])
    if '--fresh' not in sys.argv and os.path.exists(f): return pickle.load(open(f, 'rb'))
    r = job(a); pickle.dump(r, open(f + '.%d' % os.getpid(), 'wb')); os.replace(f + '.%d' % os.getpid(), f); return r
def job(a):
    kind, pid = a[:2]; p = P[pid]
    if pid > 12: return job_e(a, kind, pid, p)
    if kind == 'B': r = B.run(pid, SECOND[pid]); return a, r['t'], r['h'], r['st']
    if kind == 'R': return a, rigid(pid)
    if kind == 'H': r = A.run(pid, max(1, round(FINE[pid] * .7))); return a, [(r['h'][:, j].max(), r['h'][:, j].min()) for j in range(r['h'].shape[1])]
    if kind == 'M':
        x = mistakes(pid)[a[2]]; r = A.run(pid, 1 if pid != 8 else 1, p=x[2] or p, theta=1. if x[2] else .6); t = np.linspace(0, p['T'], 301); return a, x[0], x[1], np.interp(t, r['t'], r['h'][:, 0])
    NF = 800 if pid == 12 else 400; r = A.run(pid, FINE[pid], keep=NF); t = r['t']; H = r['h']
    if pid == 7:   # the cavity opens and closes between grid points, so the exact answer is used
        out, ev = X.valve_line(7); t = np.round(np.arange(0, p['T'] + 1e-9, .002), 6); H = np.array([[X.at(out, s)[0], X.inside(7, out, ev, 500, s)[0]] for s in t]); cav = lambda s: X.at(out, s)[2]
    fr = []; xs = [np.linspace(0, 1, 41 if len(p['pipes']) == 1 else 13)] * len(p['pipes']); tf = np.linspace(0, p['T'], NF + 1); dev = []
    ti = [f[0] for f in r['F']]
    for s in tf:
        j = min(range(len(ti)), key=lambda i: abs(ti[i] - s)) if len(ti) < 2 else int(np.clip(np.searchsorted(ti, s - 1e-9), 0, len(ti) - 1)); f = r['F'][j]
        if pid == 7: hq = [X.inside(7, out, ev, 1000 * x, s) for x in xs[0]]; fr.append(([x[0] for x in hq], [x[1] for x in hq])); dev.append(X.at(out, s)[2]); continue
        fr.append((np.concatenate([np.interp(x, np.linspace(0, 1, len(h)), h) for x, h in zip(xs, f[1])]), np.concatenate([np.interp(x, np.linspace(0, 1, len(h)), h) for x, h in zip(xs, f[2])]))); dev.append((f[3], f[4], f[5]))
    if pid == 7: h = np.array([f[0] for f in fr]); top = [h.max(0)]; low = [h.min(0)]
    else: top = [np.interp(x, np.linspace(0, 1, len(h)), h) for x, h in zip(xs, r['top'])]; low = [np.interp(x, np.linspace(0, 1, len(h)), h) for x, h in zip(xs, r['low'])]
    return a, t, H, r['rec'][:, :6] if pid != 7 else np.array([[s, 0, 1, cav(s)] for s in t]), fr, dev, top, low, r['Q0']
def job_e(a, kind, pid, p):
    if kind == 'B': r = EB.run(pid, CELL[pid]); return a, r['t'], r['h'], r['y']
    if kind == 'H': r = EA.run(pid, max(1, round(FINE[pid] * .7))); return a, [(r['h'][:, j].max(), r['h'][:, j].min()) for j in range(r['h'].shape[1])]
    if kind == 'M': x = mistakes(pid)[a[2]]; r = EA.run(pid, 1 if pid != 13 else 4, p=x[2] or p, theta=1. if x[2] else .6); t = np.linspace(0, p['T'], 301); return a, x[0], x[1], np.interp(t, r['t'], r['h'][:, 0])
    r = EA.run(pid, FINE[pid], keep=400); f = r['F']; ti = np.array([x[0] for x in f]); near = lambda s: f[min(len(f) - 1, int(np.abs(ti - s).argmin()))]; xs = [np.linspace(0, 1, 25 if len(p['pipes']) == 1 else 17)] * len(p['pipes'])
    pick = lambda u: np.concatenate([np.interp(x, np.linspace(0, 1, len(h)), h) for x, h in zip(xs, u)]); g = [near(s) for s in np.linspace(0, p['T'], 401)]; ends = lambda u: [np.interp(x, np.linspace(0, 1, len(h)), h) for x, h in zip(xs, u)]
    return a, r['t'], r['h'], r['rec'], [(pick(x[1]), pick(x[2])) for x in g], [x[3:] for x in g], ends(r['top']), ends(r['low']), r['Q0'], EA.margin(p, r), r['start'][0], r['links']
def colebrook(f, D, Q, nu=1e-6):
    """roughness in mm that gives the friction factor f in water at 20 degrees, or None if even a smooth pipe gives more"""
    re = abs(Q) / (math.pi * D * D / 4) * D / nu; y = 10 ** (-1 / (2 * math.sqrt(f))) - 2.51 / re / math.sqrt(f); return round(y * 3.7 * D * 1000, 3) if y > 0 else None
def events(o, pid, p, t, rec, dev, A_):
    """what the moving parts do, for the 3D model and the tables. rec: time, pocket, speed, flow of the first and second link, flow of the devices, tank level"""
    col = lambda j, k=4: [round(float(v[j]), k) for v in dev]; lk = p.get('link', [{}]); ks = [d['kind'] for d in p.get('at', [])]
    if 'cavity' in ks: o['cav'] = [round(float(v[0]) * 1000, 2) for v in dev]
    if lk[0].get('kind') == 'pump': o['speed'] = col(1)
    if 'stop' in lk[0]: s = np.linspace(0, p['T'], 401); o['speed'] = [round(max(0., 1 - v / lk[0]['stop']) if v < lk[0]['back'] else min(1., (v - lk[0]['back']) / lk[0]['up']), 4) for v in s]
    if lk[0].get('kind') in ('pump', 'fade'): o['q1'] = col(2); o['q1max'] = round(float(rec[:, 3].max()), 4); o['q1min'] = round(float(rec[:, 3].min()), 4)
    if len(lk) > 1: o['q2'] = col(3); o['q2max'] = round(float(rec[:, 4].max()), 4)
    if ks and ks[0] in ('relief', 'burst', 'oneway'): o['out'] = col(4); o['outmax'] = round(float(np.abs(rec[:, 5]).max()), 4)
    if 'tank' in ks or 'oneway' in ks: o['level'] = col(5, 3); o['levlo'] = round(float(rec[:, 6].min()), 3); o['levhi'] = round(float(rec[:, 6].max()), 3)
    if 'I' in lk[0]: z = (rec[1:, 3] <= 0); o['shut'] = round(float(t[1:][z.argmax()]), 3) if z.any() else None; print('       check valve shuts at', o['shut'])
    if lk[0].get('kind') == 'fade': o['shut'] = lk[0]['shuts']; o['turn'] = round(float(A_[10][0]['turn']), 3)
if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True); J = [('B', 22), ('A', 12), ('B', 10), ('B', 3), ('B', 14), ('B', 15), ('B', 13), ('A', 10), ('A', 11), ('A', 9)] + [('B', k) for k in (16, 19, 17, 21, 18, 20, 23, 24, 12, 11, 9, 8, 2)] + [('A', k) for k in range(13, 25)] + [('A', k) for k in (8, 3, 7, 6, 5, 4, 2, 1)] + [('R', k) for k in (8, 9, 11)] + [('H', k) for k in (3, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23)] + [('M', k, i) for k in P for i in range(len(mistakes(k)))]
    with Pool(6) as pool: R = {x[0]: x[1:] for x in pool.imap_unordered(kept, J)}
    bad = []; idx = []
    def ok(c, s): print(('  ok   ' if c else '  BAD  ') + s); bad.extend([] if c else [s])
    for pid, p in P.items():
        t, H, rec, fr, dev, top, low, Q0 = R['A', pid][:8]
        if pid == 19: t = np.concatenate(([0.], t)); H = np.vstack(([R['A', pid][9], H[0, 1]], H)); rec = np.vstack((rec[:1], rec))   # the calm head before the burst is the highest of all, so it belongs to the answer
        h = H[:, 0]; print('OSB-%02d' % pid, p['name']); chk = []
        if pid == 1: e = max(abs((100 + 1000 / G * (1 if int(s // 2) % 2 == 0 else -1)) - v) for s, v in zip(t[1:], h[1:]) if abs(s / 2 - round(s / 2)) > 1e-6); ok(e < 1e-9, 'solver A against the exact waves: %.1e m' % e); chk = ['exact', e]
        if pid in (4, 5, 6):
            hd = X.network(pid)[0]; j = 0; r = A.run(pid, 1); e = max(abs(hd(p['gauges'][0][0], round(10 * s)) - v) for s, v in zip(r['t'][1:], r['h'][1:, 0])); ok(e < 1e-9, 'solver A against the exact waves: %.1e m' % e); chk = ['exact', e]
        if pid == 2:
            st = X.valve_line(2)[0]; e = max(abs(st(round(s, 9))[0] - v) for s, v in zip(t[1::8], h[1::8])); ok(e < 1e-6, 'solver A against the exact waves: %.1e m' % e); chk = ['exact', e]
        if pid == 7: r = A.run(7, 32); e = abs(r['h'][:, 0].max() - h.max()); ok(e < 1e-6 and abs(r['rec'][:, 3].max() - rec[:, 3].max()) < 5e-4, 'solver A against the exact waves: peak %.1e m, largest cavity %.2f and %.2f litres' % (e, 1000 * r['rec'][:, 3].max(), 1000 * rec[:, 3].max())); chk = ['exact', e]
        if pid == 20: e = max(abs(a - b) for a, b in zip(X.beating(t[::40]), h[::40])); ok(e < 1e-9, 'solver A against the exact waves: %.1e m' % e); chk = ['exact', e]
        if pid == 24: k = round(.1 / (t[1] - t[0])); e = max(abs(a - b) for a, b in zip(X.failed_open(round(p['T'] * 10)), h[::k])); ok(e < 1e-9, 'solver A against the exact waves: %.1e m' % e); chk = ['exact', e]
        if pid > 12: mg = R['A', pid][8]; ok(mg > -1e-6, 'the water never falls below vapour pressure away from a pocket: %.2f m to spare' % mg)
        if pid in SECOND or pid in CELL:
            tb, hb, sb = R['B', pid]
            if pid == 19: hb[0] = H[0]
            d = np.abs(np.interp(t, tb, hb[:, 0]) - h); sw = h.max() - h.min(); e = float(np.median(d)); pk = max(abs(hb[:, 0].max() - h.max()), abs(hb[:, 0].min() - h.min())); ok(e < .003 * sw and pk < (.02 if pid == 13 else .012) * sw, 'solver B: typical difference %.4f m, peak difference %.3f m, swing %.1f m' % (e, pk, sw)); chk = chk or ['two', round(e, 4), round(float(pk), 3)]
        if ('R', pid) in R: a, b = R['R', pid][0]; ok(abs(a - h.max()) < .10 * (h.max() - h.min()), 'stiff water column: highest %.2f, lowest %.2f, against %.2f and %.2f' % (a, b, h.max(), h.min())); chk.append([round(a, 2), round(b, 2)])
        g = []
        for j, (n, i, x) in enumerate(p['gauges']): a, b = thin(*((t, H[:, j]) if pid != 3 else (t[::2], H[::2, j])), .02 if pid in (3, 22) else .01 if pid == 20 else .004); g.append(dict(n=n, pipe=i, x=x, t=[round(float(v), 4) for v in a], h=[round(float(v), 3) for v in b], hi=[round(float(H[:, j].max()), 3), round(float(t[H[:, j].argmax()]), 3)], lo=[round(float(H[:, j].min()), 3), round(float(t[H[:, j].argmin()]), 3)]))
        o = dict(id=pid, name=p['name'], T=p['T'], pipes=p['pipes'], Q0=round(float(Q0), 6), check=chk, gauges=g, nx=[len(x) for x in top], top=[[round(float(v), 2) for v in x] for x in top], low=[[round(float(v), 2) for v in x] for x in low],
                 hscale=(hs := 100 if h.max() - h.min() < 60 else 10), H=[[round(float(v) * hs) for v in f[0]] for f in fr], Q=[[round(float(v) / max(Q0, 1e-9) * 1000) if Q0 else round(float(v) * 1000) for v in f[1]] for f in fr])
        if pid == 7: o['cav'] = [round(float(v) * 1000, 2) for v in dev]
        if 'vessel' in p: o['vol'] = [round(float(v[0]), 4) for v in dev]; o['volmax'] = [round(float(rec[:, 1].max()), 4), round(float(rec[:, 0][rec[:, 1].argmax()]), 2)]; o['volmin'] = [round(float(rec[:, 1].min()), 4), round(float(rec[:, 0][rec[:, 1].argmin()]), 2)]
        if 'pump' in p: o['speed'] = [round(float(v[1]), 4) for v in dev]
        o['peakdiff'] = round(float(pk), 2) if pid in SECOND or pid in CELL else 0; o['rough'] = [colebrook(q['f'], q['D'], Q0) if q['f'] and Q0 else None for q in p['pipes']]
        tt = np.linspace(0, p['T'], 301); sw = h.max() - h.min(); M = [R[k] for k in R if k[0] == 'M' and k[1] == pid]; M = [dict(l=m[0], fix=m[1], h=[round(float(v), 2) for v in m[2]]) for m in sorted(M, key=lambda m: m[0]) if np.abs(m[2] - np.interp(tt, t, h)).max() > .05 * sw]
        if pid == 19: R['H', pid][0][0] = (H[0, 0], R['H', pid][0][0][1])
        if ('H', pid) in R: o['pm'] = max(.01, math.ceil(100 * max(max(abs(a - H[:, j].max()), abs(b - H[:, j].min())) for j, (a, b) in enumerate(R['H', pid][0]))) / 100); ok(o['pm'] < .06, 'another grid changes the highest and lowest by less than %.2f m' % o['pm'])
        if pid > 12: events(o, pid, p, t, rec, dev, R['A', pid])
        if 'pump' in p:   # the check valve shuts when the flow of the pump, pipe flow less what the vessel gives, first reaches zero
            q = rec[:, 5] - (np.gradient(rec[:, 1], rec[:, 0]) if 'vessel' in p else 0); o['shut'] = round(float(rec[:, 0][(q[2:] < 1e-6).argmax() + 2]), 3); print('       check valve shuts at', o['shut'])
        o['period'] = {1: 4, 2: 4, 3: 60, 4: 4, 5: 4, 6: 5.2, 7: 4, 8: 480, 9: 85, 10: 4.8, 11: 10, 12: 135, 13: 4, 14: 10.8, 15: 1.2, 16: 12, 17: 10, 18: 8, 19: 8, 20: 4, 21: 6, 22: 320, 23: 6, 24: 1.6}[pid]; g[0]['start'] = round(float(R['A', pid][9]), 3) if pid > 12 else round(float(p.get('H0', (p['res'].get('R') + (1 if p['pipes'][0]['a'] != 'R' else -1) * sum(q['f'] * q['L'] / q['D'] * (Q0 / (math.pi * q['D'] ** 2 / 4)) ** 2 / (2 * G) for q in p['pipes'])))), 3)   # period: main swing in seconds, sets how much a wave front may be early or late
        o['definition'] = {k: v for k, v in p.items() if k not in ('gauges', 'pipes', 'name', 'T', 'Q0')}
        json.dump(o, open(os.path.join(DATA, 'osb-%02d.json' % pid), 'w'), separators=(',', ':'), ensure_ascii=False); json.dump(M, open(os.path.join(DATA, 'osb-%02d-mistakes.json' % pid), 'w'), separators=(',', ':'), ensure_ascii=False)
        print('       gauge %s: highest %.2f at %.2f s, lowest %.2f at %.2f s; %d points; %d mistakes; lowest anywhere %.2f' % (g[0]['n'], *g[0]['hi'], *g[0]['lo'], len(g[0]['t']), len(M), min(min(x) for x in o['low']))); idx.append(dict(id=pid, hi=g[0]['hi'], lo=g[0]['lo']))
    if bad: sys.exit('benchmark: %d checks failed, index not written' % len(bad))
    json.dump(dict(stamp=stamp(), problems=idx), open(os.path.join(DATA, 'index.json'), 'w'), separators=(',', ':'))
