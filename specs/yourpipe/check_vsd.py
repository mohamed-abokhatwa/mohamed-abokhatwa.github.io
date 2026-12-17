"""yourpipe-vsd.js must agree with vsd_ref.py on the check_steady mains at flows from 30 to 100 %."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import vsd_ref as R
from check_steady import mains
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
F = [0.3, 0.45, 0.6, 0.75, 0.9, 1.0]
jobs = [dict(P, prof=[list(p) for p in P['prof']], rpm=1480.0) for P in mains]
node = ("global.YPSteady=require(%r);const V=require(%r);const js=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(js.map(P=>%s.map(f=>V.strategies(P,f)))))") % (os.path.join(SITE, 'yourpipe-steady.js'), os.path.join(SITE, 'yourpipe-vsd.js'), json.dumps(F))
js = json.loads(subprocess.run(['node', '-e', node], input=json.dumps(jobs), capture_output=True, text=True, check=True).stdout)
worst, bad, n = 0.0, 0, 0
for P, rows in zip(jobs, js):
    for f, b in zip(F, rows):
        a = R.strategies(P, f); n += 1
        for k1, k2 in (('throttle', 'kwh'), ('throttle', 'burnt'), ('drive', 'kwh'), ('drive', 'r'), ('drive', 'eta'), ('onoff', 'kwh')):
            d = abs(a[k1][k2] - b[k1][k2]) / max(1.0, abs(a[k1][k2])); worst = max(worst, d); bad += d > 1e-9
        d = abs(a['r_min'] - b['r_min']); worst = max(worst, d); bad += d > 1e-9
print(f'{len(jobs)} mains, {n} part-flow points: worst relative difference {worst:.1e}', 'ok' if not bad else f'{bad} BAD')
raise SystemExit(bool(bad))
