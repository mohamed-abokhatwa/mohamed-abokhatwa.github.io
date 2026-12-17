"""yourpipe-air.js must agree with air_ref.py on the check_steady mains with random fill rates, vacuum limits and spacings."""
import json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import air_ref as R
from check_steady import mains
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rng = random.Random(5); jobs = []
for P in mains:
    jobs.append(dict(P=dict(P, prof=[list(p) for p in P['prof']]), o=dict(v_fill=rng.choice([0.05, 0.3, 0.6]), dp_in=rng.choice([0.1, 0.35, 0.5]), dp_out=rng.choice([0.05, 0.14]), interval=rng.choice([400.0, 800.0, 1000.0]))))
node = ("global.YPSteady=require(%r);const A=require(%r);const js=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(js.map(j=>A.valves(j.P,j.o))))") % (os.path.join(SITE, 'yourpipe-steady.js'), os.path.join(SITE, 'yourpipe-air.js'))
js = json.loads(subprocess.run(['node', '-e', node], input=json.dumps(jobs), capture_output=True, text=True, check=True).stdout)
worst, bad, n = 0.0, 0, 0
for j, b in zip(jobs, js):
    a = R.valves(j['P'], **j['o']); ok = len(a['valves']) == len(b['valves'])
    for x, y in zip(a['valves'], b['valves']):
        n += 1; ok = ok and x['why'] == y['why'] and x['dn'] == y['dn']
        for k in ('s', 'q_in', 'd_in', 'd_out'):
            d = abs(x[k] - y[k]) / max(1.0, abs(x[k])); worst = max(worst, d); ok = ok and d < 1e-9
    bad += not ok
print(f'{len(jobs)} mains, {n} air valves: worst relative difference {worst:.1e}', 'ok' if not bad else f'{bad} BAD')
raise SystemExit(bad)
