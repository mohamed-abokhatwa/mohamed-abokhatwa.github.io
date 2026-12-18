"""yourpipe-age.js must agree with age_ref.py on the check_steady mains with random flows, decay rates and stops."""
import json, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import age_ref as R
from check_steady import mains
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rng = random.Random(3)
jobs = [dict(P=dict(P, prof=[list(p) for p in P['prof']]), o=dict(frac=rng.choice([0.1, 0.3, 1.0]), c0=rng.choice([0.5, 1.0, 2.0]), kb=rng.choice([0.1, 0.5, 2.0]), kw=rng.choice([0.0, 0.1, 0.5]), stop_h=rng.choice([0.0, 8.0, 48.0]), c_min=0.2)) for P in mains]
node = ("global.YPSteady=require(%r);const T=require(%r);const js=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "process.stdout.write(JSON.stringify(js.map(j=>{const r=T.run(j.P,j.o);r.frac_min=isFinite(r.frac_min)?r.frac_min:null;return r;})))") % (os.path.join(SITE, 'yourpipe-steady.js'), os.path.join(SITE, 'yourpipe-age.js'))
js = json.loads(subprocess.run(['node', '-e', node], input=json.dumps(jobs), capture_output=True, text=True, check=True).stdout)
worst, bad = 0.0, 0
for j, b in zip(jobs, js):
    a = R.run(j['P'], **j['o']); ok = True
    for k in ('t_end', 'c_end', 'dose', 'k', 'vol'):
        d = abs(a[k] - b[k]) / max(1.0, abs(a[k])); worst = max(worst, d); ok = ok and d < 1e-9
    fa, fb = a['frac_min'], b['frac_min']
    ok = ok and ((fa == float('inf') and fb is None) or (fb is not None and abs(fa - fb) / max(1, fa) < 1e-9))
    d = max(abs(u - v) for u, v in zip(a['c'], b['c'])); worst = max(worst, d); ok = ok and d < 1e-9
    bad += not ok
print(f'{len(jobs)} mains, 61 stations each: worst relative difference {worst:.1e}', 'ok' if not bad else f'{bad} BAD')
raise SystemExit(bad)
