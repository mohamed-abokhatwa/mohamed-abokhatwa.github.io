"""yourpipe-steady.js must agree with steady_ref.py on the field guide main and random mains."""
import json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import steady_ref as S

HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.abspath(os.path.join(HERE, '..', '..'))
rng = random.Random(1218)
mains = [S.DEFAULT]
while len(mains) < 40:
    L = rng.choice([800, 2500, 6000, 12000, 26000, 45000]) * 1.0; z0 = rng.choice([0.0, 60.0, 300.0])
    pts = sorted(rng.uniform(0.1, 0.9) * L for _ in range(rng.randint(0, 4)))
    prof = [(0.0, z0)] + [(round(s), round(z0 + rng.uniform(-10, 80), 1)) for s in pts] + [(L, round(z0 + rng.uniform(0, 60), 1))]
    D = rng.choice([0.2, 0.4, 0.6, 0.9, 1.4]); q = round(rng.uniform(0.6, 2.2) * D * D, 3)
    P = dict(S.DEFAULT, L=L, D=D, eps=rng.choice([0.05e-3, 0.5e-3, 2e-3]), prof=prof, h_sump=z0 + rng.uniform(-4, 6), q_duty=q, eta=rng.choice([0.72, 0.8, 0.86]))
    P['h_res'] = prof[-1][1] + rng.uniform(3, 25)
    hd = round(S.system_head(P, q) + rng.uniform(-3, 10), 1)
    if hd <= P['h_res'] - P['h_sump'] + 1: continue
    P.update(h_duty=hd, h_shut=round(1.25 * hd, 1)); mains.append(P)
E2 = dict(S.ECON, tariff=0.12, c1000=900.0, b=1.25)
CASES = lambda P: [dict(n=1), dict(n=2), dict(n=3), dict(n=1, eps=P['eps'] + 1e-3), dict(n=1, sump=P['h_sump'] - 3)]

def py_one(P):
    cs = [S.case(P, **k) for k in CASES(P)]
    pr = S.pressures(P, cs)
    return dict(cases=[{k: c[k] for k in ('Q', 'v', 'Hp', 'h0', 'hf', 'eta', 'p_el', 'kwh_m3')} for c in cs], pr={k: pr[k] for k in ('pmin', 'pmax', 'design')},
                zones=pr['zones'], e1=S.economics(P), e2=S.economics(P, E2))

js_in = json.dumps([dict(P, prof=[list(p) for p in P['prof']]) for P in mains])
node = ("const S=require(%r);const ms=JSON.parse(require('fs').readFileSync(0,'utf8'));const E2=%s;"
        "process.stdout.write(JSON.stringify(ms.map(P=>{const ks=[{n:1},{n:2},{n:3},{n:1,eps:P.eps+1e-3},{n:1,sump:P.h_sump-3}];"
        "const cs=ks.map(k=>S.oneCase(P,k.n,k.eps,k.sump));const pr=S.pressures(P,cs);"
        "return {cases:cs.map(c=>({Q:c.Q,v:c.v,Hp:c.Hp,h0:c.h0,hf:c.hf,eta:c.eta,p_el:c.p_el,kwh_m3:c.kwh_m3})),pr:{pmin:pr.pmin,pmax:pr.pmax,design:pr.design},zones:pr.zones,"
        "e1:S.economics(P),e2:S.economics(P,Object.assign({},S.ECON,E2))};})))") % (os.path.join(SITE, 'yourpipe-steady.js'), json.dumps({'tariff': 0.12, 'c1000': 900.0, 'b': 1.25}))
js = json.loads(subprocess.run(['node', '-e', node], input=js_in, capture_output=True, text=True, check=True).stdout)

worst, bad = 0.0, 0
def rel(a, b): return abs(a - b) / max(1.0, abs(a))
for P, js1 in zip(mains, js):
    p = py_one(P); d = 0.0
    for a, b in zip(p['cases'], js1['cases']):
        for k in a:
            if a[k] == float('inf'): continue
            d = max(d, rel(a[k], b[k]))
    for k in ('pmin', 'pmax', 'design'):
        d = max(d, max(abs(u - v) for u, v in zip(p['pr'][k], js1['pr'][k])))
    zp = [[round(a, 6), round(b, 6), c] for a, b, c in p['zones']]; zj = [[round(a, 6), round(b, 6), c] for a, b, c in js1['zones']]
    for e in ('e1', 'e2'):
        if p[e]['best'] != js1[e]['best']: d = 1
        for a, b in zip(p[e]['rows'], js1[e]['rows']): d = max(d, rel(a['total'], b['total']))
    ok = d < 1e-9 and zp == zj; bad += not ok; worst = max(worst, d)
    if not ok or P is S.DEFAULT:
        print('ok ' if ok else 'BAD', f"L={P['L']/1000:g} km D={P['D']} Q={p['cases'][0]['Q']*1000:.1f} L/s zones={[(round(a), round(b), c) for a, b, c in p['zones']]} econ DN{p['e1']['best']}", f'|diff| {d:.1e}')
print(f'{len(mains)} mains, 5 operating cases each, pressures at every station, PN zones, two sets of costs: worst relative difference {worst:.1e}')
if __name__ == "__main__": raise SystemExit(bad)
