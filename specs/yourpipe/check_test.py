"""yourpipe-test.js must agree with test_ref.py on the check_steady mains with random surge, section length and duration."""
import json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import test_ref as R
from check_steady import mains
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rng = random.Random(9)
jobs = [dict(P=dict(P, prof=[list(p) for p in P['prof']]), dn=round(P['D'] * 1000), o=dict(surge=rng.choice([0, 20, 60]), max_len=rng.choice([500.0, 1500.0, 3000.0]), hours=rng.choice([1.0, 2.0, 24.0]))) for P in mains]
node = ("global.YPSteady=require(%r);const T=require(%r);const js=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(js.map(j=>T.plan(j.P,j.dn,j.o).sections)))") % (os.path.join(SITE, 'yourpipe-steady.js'), os.path.join(SITE, 'yourpipe-test.js'))
js = json.loads(subprocess.run(['node', '-e', node], input=json.dumps(jobs), capture_output=True, text=True, check=True).stdout)
worst, bad, n = 0.0, 0, 0
for j, b in zip(jobs, js):
    a = R.plan(j['P'], j['dn'], **j['o'])['sections']; ok = len(a) == len(b)
    for x, y in zip(a, b):
        n += 1; ok = ok and x['ok'] == y['ok']
        for k in ('a', 'b', 'H', 'p_low', 'p_high', 'vol', 'makeup', 'margin'):
            d = abs(x[k] - y[k]) / max(1.0, abs(x[k])); worst = max(worst, d); ok = ok and d < 1e-9
    bad += not ok
print(f'{len(jobs)} mains, {n} test sections: worst relative difference {worst:.1e}', 'ok' if not bad else f'{bad} BAD')
raise SystemExit(bad)
