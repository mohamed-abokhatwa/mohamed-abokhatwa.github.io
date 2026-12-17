"""yourpipe-thrust.js must agree with thrust_ref.py on the check_steady mains, with random surge, soil and bends."""
import json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import thrust_ref as R
from check_steady import mains     # the same 40 mains; importing it also runs that check
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rng = random.Random(77); jobs = []
for P in mains:
    jobs.append(dict(P=dict(P, prof=[list(p) for p in P['prof']]), dn=round(P['D'] * 1000), surge=rng.choice([0, 20, 45.5]), sigma=rng.choice([75, 150, 300]),
                     wet=rng.random() < .5, extra=[[round(rng.uniform(0, P['L'])), rng.choice([11.25, 22.5, 45, 90])] for _ in range(rng.randint(0, 3))]))
node = ("const S=require(%r);global.YPSteady=require(%r);const T=require(%r);const js=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(js.map(j=>T.thrust(j.P,j.dn,{surge:j.surge,sigma:j.sigma,wet:j.wet,extra:j.extra}).rows)))") % (
    os.path.join(SITE, 'yourpipe-steady.js'), os.path.join(SITE, 'yourpipe-steady.js'), os.path.join(SITE, 'yourpipe-thrust.js'))
js = json.loads(subprocess.run(['node', '-e', node], input=json.dumps(jobs), capture_output=True, text=True, check=True).stdout)
worst = 0.0; bad = 0
for j, rows in zip(jobs, js):
    py = R.thrust(j['P'], j['dn'], j['surge'], j['sigma'], 1.5, j['wet'], [tuple(e) for e in j['extra']])['rows']
    ok = len(py) == len(rows)
    for a, b in zip(py, rows):
        ok = ok and a['kind'] == b['kind']
        for k in ('mdp', 'stp', 'T', 'vol', 'area', 'deg'):
            if a.get(k) is not None:
                d = abs(a[k] - b[k]) / max(1.0, abs(a[k])); worst = max(worst, d); ok = ok and d < 1e-9
    bad += not ok
print(f'{len(jobs)} mains, {sum(len(r) for r in js)} fittings: worst relative difference {worst:.1e}', 'ok' if not bad else f'{bad} BAD')
raise SystemExit(bad)
