"""Your-pipeline pilot: the browser solver (yourpipe-solver.js) must agree with moc_ref.py.
Runs the field guide main and random mains (profile, bore, wave speed, flow, pump, protection, events) through both."""
import json, math, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import moc_ref as M

HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.abspath(os.path.join(HERE, '..', '..'))
rng = random.Random(20261218)


def random_main():
    L = rng.choice([2500, 6000, 9000, 12000, 18000, 26000]) * 1.0
    n = rng.randint(1, 4); pts = sorted(rng.uniform(0.1, 0.9) * L for _ in range(n))
    z = [0.0] + [rng.uniform(-10, 60) for _ in pts] + [rng.uniform(0, 50)]
    prof = [(0.0, 0.0)] + [(round(s), round(v, 1)) for s, v in zip(pts, z[1:-1])] + [(L, round(z[-1], 1))]
    D = rng.choice([0.3, 0.5, 0.8, 1.0, 1.2]); a = rng.choice([400, 950, 1050, 1200])
    q = round(rng.uniform(0.8, 2.0) * D * D, 3)
    z0 = rng.choice([0.0, 35.0, 120.0])                        # datum of the pump end; the vessel sits at the pipe level there
    prof = [(s, round(v + z0, 1)) for s, v in prof]
    P = dict(M.DEFAULT, L=L, D=D, a=a, prof=prof, eps=rng.choice([0.1e-3, 1e-3, 2.7e-3]), h_sump=z0 + 5.0, h_res=z[-1] + z0 + rng.uniform(5, 20), q_duty=q)
    # duty head: what the main needs at the duty flow, plus a margin; shutoff 1.25 x duty
    area = math.pi * D * D / 4; v = q / area
    f = 0.25 / math.log10(P['eps'] / (3.7 * D) + 5.74 / (v * D / M.NU) ** 0.9) ** 2
    hd = round((P['h_res'] - P['h_sump']) + f * L / D * v * v / (2 * M.G) + rng.uniform(0, 8), 1)
    P.update(h_duty=hd, h_shut=round(1.25 * hd, 1))
    P['inertia'] = round(M.inertia_estimate(M.RHO * M.G * q * hd / P['eta'] / 1000, P['rpm']), 2)
    return P


def random_case(P):
    hp = max(P['prof'][1:-1], key=lambda p: p[1]) if len(P['prof']) > 2 else (P['L'] / 2, 0)
    c = rng.choice([{}, {'vessel': (round(rng.uniform(5, 120), 1), round(rng.uniform(10, 60), 1))},
                    {'air': [(hp[0], 0.15, 0.05)]}, {'pump': 'ramp', 'ramp_T': 40.0}, {'pump': 'run', 'valve': 30.0}])
    c = dict(c, T=150.0, watch=[0, int(round(hp[0] / (P['L'] / M.n_reaches(P['L']))))])
    return c


cases = [(M.DEFAULT, {'T': 300.0, 'watch': [0, 60, 160]}), (M.DEFAULT, {'vessel': (100, 35), 'T': 300.0}),
         (M.DEFAULT, {'air': [(3000.0, 0.2, 0.05), (8000.0, 0.2, 0.05)], 'T': 300.0})]
for _ in range(12):
    while True:                                   # the page refuses a main that cannot run full (steady pressure below 0 anywhere)
        P = random_main(); s = M.run(P, {'T': 1e-6})
        if min(h - z for h, z in zip(s['h_steady'], s['z'])) >= 0:
            break
    cases.append((P, random_case(P)))

# datum check: the field guide main raised 80 m, with a vessel and air valves, must give the same pressures as at datum 0
UP = dict(M.DEFAULT, prof=[(s, z + 80.0) for s, z in M.DEFAULT['prof']], h_sump=85.0, h_res=124.8)
for c in ({'vessel': (100, 35), 'T': 300.0}, {'air': [(3000.0, 0.2, 0.05), (8000.0, 0.2, 0.05)], 'T': 300.0}):
    a0, a1 = M.run(M.DEFAULT, c), M.run(UP, c)
    d0 = max(abs(a0[k] - a1[k]) for k in ('max', 'min', 'cav'))
    print('ok ' if d0 < 1e-6 else 'BAD', 'datum +80 m,', 'vessel' if 'vessel' in c else 'air valves', f'|diff| {d0:.1e}')
    if d0 >= 1e-6:
        raise SystemExit(1)
    cases.append((UP, c))

KEYS = ['q0', 'h_m0', 'max', 'min', 'cav', 'cav_sum', 'max_at', 'min_at']
py = []
for P, c in cases:
    r = M.run(P, c)
    py.append({k: r[k] for k in KEYS} | {'pmin': r['pmin'], 'pmax': r['pmax'], 'hist': r['hist']['p'], 'vessel': r.get('vessel'), 'air': r.get('air')})
js_in = json.dumps([[dict(P, prof=[list(p) for p in P['prof']]), c] for P, c in cases])
node = ("const S=require(%r);const cs=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(cs.map(([P,c])=>{const r=S.run(P,c);return {q0:r.q0,h_m0:r.h_m0,max:r.max,min:r.min,cav:r.cav,cav_sum:r.cav_sum,max_at:r.max_at,min_at:r.min_at,pmin:r.pmin,pmax:r.pmax,hist:r.hist.p,vessel:r.vessel||null,air:r.air||null};})))") % os.path.join(SITE, 'yourpipe-solver.js')
js = json.loads(subprocess.run(['node', '-e', node], input=js_in, capture_output=True, text=True, check=True).stdout)

worst = 0.0; bad = 0
for j, ((P, c), a, b) in enumerate(zip(cases, py, js)):
    d = max(abs(a[k] - b[k]) for k in KEYS)
    d = max(d, max(abs(u - v) for u, v in zip(a['pmin'], b['pmin'])), max(abs(u - v) for u, v in zip(a['pmax'], b['pmax'])))
    for u, v in zip(a['hist'], b['hist']):
        d = max(d, max(abs(p - q) for p, q in zip(u, v)))
    if a['vessel']:
        d = max(d, max(abs(a['vessel'][k] - b['vessel'][k]) for k in ('gas0', 'minGas', 'maxGas')))
    if a['air']:
        d = max(d, max(abs(p - q) for p, q in zip(a['air'], b['air'])))
    worst = max(worst, d); ok = d < 1e-6; bad += not ok
    print('ok ' if ok else 'BAD', f"L={P['L']/1000:.1f} km D={P['D']} a={P['a']} case={ {k: v for k, v in c.items() if k not in ('watch', 'T')} }",
          f"max {a['max']:.2f} min {a['min']:.2f} cav {a['cav']*1000:.0f} L  |diff| {d:.1e}")
print('worst difference over every node and every saved time:', f'{worst:.1e} m'); raise SystemExit(bad)
