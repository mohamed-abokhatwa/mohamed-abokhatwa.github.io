#!/usr/bin/env python3
"""Checks the HAMMER Model Doctor's file reader and rules, and the nameplate sums, against separate calculations. Made-up data only.
   python3 scripts/test_new_tools.py"""
import json, math, os, random, sqlite3, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); g, rho = 9.80665, 998.2; random.seed(5)
def node(js, data=''): return subprocess.run(['node', '-e', js], input=data, capture_output=True, text=True, check=True, cwd=ROOT).stdout
def fail(t): raise SystemExit('test_new_tools: ' + t)
# 1. the reader of SQLite files, against Python's own: many rows, long texts over several pages, empty values, small pages
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, 'a.sqlite')
    for ps in (1024, 8192):
        if os.path.exists(f): os.remove(f)
        c = sqlite3.connect(f); c.execute('pragma page_size=%d' % ps); c.execute('create table `T` (id INTEGER PRIMARY KEY, "a b" REAL, n INTEGER, s TEXT, d DECIMAL(10,2) DEFAULT (1), CONSTRAINT x UNIQUE (id))')
        R = [(i, random.choice([None, random.gauss(0, 1e6), 0.0]), random.choice([0, 1, -5, 300, -70000, 2 ** 31, -2 ** 40]), random.choice(['', 'é' * random.randint(1, 9), 'x' * random.randint(0, 30000)]) if i % 50 == 0 else 'p%d' % i, i / 4) for i in range(1, 6001)]
        c.executemany('insert into T values (?,?,?,?,?)', R); c.commit(); c.close()
        J = json.loads(node("const H=require('./hammer-doctor-core.js'),b=require('fs').readFileSync(%s);const r=H.DB(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)).rows('T');console.log(JSON.stringify(r.map(x=>[x.id,x['a b'],x.n,x.s.length,x.d])))" % json.dumps(f)))
        if J != [[a, b, n, len(s), q] for a, b, n, s, q in R]: fail('the SQLite reader differs from Python at page size %d' % ps)
# 2. the rules, on the sample with its planted mistakes and on small changes to it
S = "const H=require('./hammer-doctor-core.js'),S=()=>JSON.parse(require('fs').readFileSync('hammer-doctor-sample.json'))[0];const t=(f,o)=>{const m=S();f&&f(m);return H.check(m,o).items.map(i=>i.level+' '+i.title)};"
A = json.loads(node(S + "console.log(JSON.stringify([t(),t(m=>{m.time=300}),t(m=>{m.vapour=-10.9}),t(m=>{m.pumps[0].I=0}),t(m=>{m.pipes[0].cv=false}),t(m=>{m.pipes[3].c=1600}),t(m=>{m.pumps[0].I=400}),t(null,{pn:6}),t(null,{pn:10}),t(m=>{m.vessels=[{label:'V',vol:10,gas:4,n:1.2,most:9.8}]}),t(m=>{m.valves=[{label:'A',inn:.1,out:.1,big:.1}]}),t(m=>{Object.keys(m.nodes).forEach(k=>m.nodes[k].z+=2200)})]))"))
W = ['fix The run stops too early', 'ok The run is long enough for the waves', 'look Vapour pressure does not fit the site level', 'fix Pump PMP-1 has no inertia', 'fix No check valve at pump PMP-1', 'fix Wave speed above that of water', 'look Inertia of pump PMP-1', 'fix Highest pressure against PN 6', 'ok Highest pressure against PN 10', 'fix Water left in vessel V', 'look Air valves let air out as fast as they let it in', 'fix Vapour pressure does not fit the site level']
for i, (a, w) in enumerate(zip(A, W)):
    if w not in a: fail('rule %d, expected "%s", got %s' % (i, w, a))
for w in ('fix The water column breaks', 'look Wave speed does not fit the material', 'look High points without an air valve', 'look No protection in this run', 'ok Inertia of pump PMP-1'):
    if w not in A[0]: fail('the sample no longer shows "%s"' % w)
subprocess.run(['node', 'scripts/doctor_sample.js', '--check'], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)
# 3. the nameplate
C = []
for i in range(300):
    q = 10 ** random.uniform(-3, .5); h = random.uniform(5, 300); hs = h * random.uniform(1.05, 1.5); n = random.choice([980, 1480, 2960]); eff = random.uniform(50, 90); em = random.uniform(85, 97)
    ds = math.sqrt(q / 1.5 * 4 / math.pi); dd = math.sqrt(q / 2.5 * 4 / math.pi); dz = random.uniform(-1, 2); r = random.choice([1, 1, random.uniform(.7, 1.05)]); x = random.uniform(.5, 1.2) * q * r; loss = random.uniform(-4, 25)
    want = r * r * hs - (hs - h) * (x / q) ** 2; H = want * (1 - loss / 100); vs = 4 * x / math.pi / ds ** 2; vd = 4 * x / math.pi / dd ** 2; ps = random.uniform(-.3, 2); e = eff * (1 - (x / q / r - 1) ** 2) / 100; en = e * random.uniform(.7, 1)
    C.append(dict(p=dict(tag='P~%d &#é' % i, place='A/b', q=q, h=h, n=n, eff=eff, hs=hs, em=em, ds=ds, dd=dd, dz=dz, u='ls', maker='', sn=''), m=dict(ps=ps, pd=ps + (H - dz - (vd * vd - vs * vs) / 2 / g) * rho * g / 1e5, q=x, kw=rho * g * x * H / 1000 / en / (em / 100), n=n * r), x=dict(H=H, want=want, loss=loss, now=en)))
R = json.loads(node("const N=require('./pump-nameplate-core.js'),C=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(C.map(c=>{const u=N.unpack(N.pack(c.p));return [!!u&&u.tag===c.p.tag&&u.q===c.p.q,u&&N.judge(u,c.m)]})))", json.dumps(C)))
for c, (same, o) in zip(C, R):
    lv = 'ok' if c['x']['loss'] <= 3 else 'look' if c['x']['loss'] <= 10 else 'fix'
    if not same or o['level'] != lv or any(abs(o[k] - v) > 1e-6 * max(1, abs(v)) for k, v in c['x'].items()): fail('the nameplate differs for %s: %s' % (c, o))
print('new tools: 12,000 rows, 17 rules and 300 pumps agree')
