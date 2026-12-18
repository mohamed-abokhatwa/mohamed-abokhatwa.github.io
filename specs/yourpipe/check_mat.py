"""yourpipe-mat.js must agree with mat_ref.py on the check_steady mains with random ageing, prices and bore matching."""
import json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import mat_ref as R
from check_steady import mains
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rng = random.Random(11)
jobs = [dict(P=dict(P, prof=[list(p) for p in P['prof']]), dn=round(P['D'] * 1000), o=dict(age=rng.choice([0.0, 0.25, 1.0]), tariff=rng.choice([0.05, 0.12]), hours=rng.choice([3000.0, 8760.0]), match=rng.random() < .5)) for P in mains]
node = ("global.YPSteady=require(%r);const T=require(%r);const js=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(js.map(j=>T.compare(j.P,j.dn,j.o))))") % (os.path.join(SITE, 'yourpipe-steady.js'), os.path.join(SITE, 'yourpipe-mat.js'))
js = json.loads(subprocess.run(['node', '-e', node], input=json.dumps(jobs), capture_output=True, text=True, check=True).stdout)
worst, bad = 0.0, 0
for j, b in zip(jobs, js):
    a = R.compare(j['P'], j['dn'], **j['o'])
    for x, y in zip(a, b):
        for k in ('D', 'v', 'hf', 'H', 'dH', 'kw', 'cost'):
            d = abs(x[k] - y[k]) / max(1.0, abs(x[k])); worst = max(worst, d); bad += d > 1e-9
print(f'{len(jobs)} mains, 5 materials each: worst relative difference {worst:.1e}', 'ok' if not bad else f'{bad} BAD')
raise SystemExit(bool(bad))
