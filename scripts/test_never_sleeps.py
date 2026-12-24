#!/usr/bin/env python3
"""The Pipeline That Never Sleeps: two independent checks.

1. The hydraulics are worked again here (steady state with every fault, and the pressure wave by the method of characteristics).
2. An "engineer" that sees only the noisy readings on the page must name the fault and place it. A case nobody can solve is a defect.
  python3 scripts/test_never_sleeps.py [cases]"""
import json, math, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = int(sys.argv[1]) if len(sys.argv) > 1 else 480
JS = r"""
const S=require('./never-sleeps-core.js'),out=[],N=+process.argv[1];
for(let n=1;n<=N;n++){const c=S.caseOf(n),o={c,rows:[],exp:[],rng:[]};
 for(let k=0;k<30;k++){const t=c.start+3000+k*60;const r=S.read(t,true),e=S.expected(t);o.rows.push([r.n,...r.p,...r.q,...r.kw]);o.exp.push([...e.p,...e.q,e.kw]);}
 for(const dt of [600,5400]){const T=S.truth(c.start+dt),f=T.g;o.rng.push({g:f,n:T.n,ws:T.ws,h:T.s.h,qin:T.s.qin,qout:T.s.qout,p:S.GAUGE.map(g=>T.s.head(g)-S.ground(g))});}
 const F=S.fast(c);o.wave=F.wave;o.ft=F.t;o.fp=F.p;o.n0=S.running(c.start);if(n<=60&&F.wave){const X=S.fast(c,{clean:true,to:n<=6?900:100});o.clean=X.p;o.cq=X.q}
 out.push(o)}
let tank=[9,0];for(let d=0;d<120;d++){for(let i=0;i<1440;i+=10){const v=S.tank(S.EPOCH+d*86400+i*60).level;tank=[Math.min(tank[0],v),Math.max(tank[1],v)]}const a=S.tank(S.EPOCH+d*86400+86399.99).level;if(Math.abs(a-3)>1e-3)throw 'tank does not close on day '+d}
const g=[1,2,3,50,777].map(n=>{const c=S.caseOf(n),r=S.read(c.start+4000,true);return [c.type,c.km??c.at,...r.p.map(v=>v.toFixed(2)),...r.q.map(v=>v.toFixed(4))].join(' ')});
process.stdout.write(JSON.stringify({out,tank,g,model:S.MODEL}))"""
r = subprocess.run(['node', '-e', JS, str(CASES)], cwd=ROOT, capture_output=True, text=True)
if r.returncode:
    raise SystemExit('never-sleeps engine failed: ' + r.stderr[-400:])
data = json.loads(r.stdout)

g, L, D, a = 9.81, 42000.0, 0.88, 1050.0
S = math.pi * D ** 2 / 4
PROF = [(0, 8), (3, 14), (5, 22), (8.6, 58), (11, 38), (13.6, 78), (17, 52), (20, 30), (23, 24), (26, 60), (29, 84), (33, 108), (36, 92), (39, 101), (42, 118)]
GAUGE = [0, 5, 11, 17, 23, 29, 35, 41]; VALVE = [2.6, 9.8, 15.2, 20.4, 26.2, 31, 38.4]; HIGH = [8.6, 13.6, 33]


def z(km):
    for (x1, z1), (x2, z2) in zip(PROF, PROF[1:]):
        if km <= x2:
            return z1 + (z2 - z1) * (km - x1) / (x2 - x1)


def i_f(q):
    """friction slope, Darcy-Weisbach with the Swamee-Jain factor (roughness 0.1 mm)"""
    v = abs(q) / S; re = max(v * D / 1e-6, 4000)
    f = 0.25 / math.log10(1e-4 / (3.7 * D) + 5.74 / re ** 0.9) ** 2
    return math.copysign(f / D * v * v / (2 * g), q)


def pumps(h, ws):
    return sum(math.sqrt(max(0, (w * 205 - h) / 500)) for w in ws)


def secant(f, x0, x1):
    f0, f1 = f(x0), f(x1)
    for _ in range(60):
        if abs(f1) < 1e-11 or f1 == f0:
            break
        x0, x1, f0 = x1, x1 - f1 * (x1 - x0) / (f1 - f0), f1
        f1 = f(x1)
    return x1


def march(c, grow, ws):
    """steady state marched reach by reach from the pumps, 200 m at a time"""
    def run(h):
        q = pumps(h, ws); H = 12 + h; hs = [H]; qs = q
        for k in range(1, 211):
            H -= i_f(q) * 200; hs.append(H)
            if c.get('km') and k == round(c['km'] * 5):
                if c.get('cda'):
                    q -= c['cda'] * grow * math.sqrt(2 * g * max(0, H - z(c['km'])))
                if c.get('k'):
                    H -= c['k'] * grow * q * abs(q)
        return H - 121, hs, qs, q
    h = secant(lambda v: run(v)[0], 140, 150)
    return (12 + h,) + run(h)[1:]


bad, n_checks, worst = [], 0, 0
for o in data['out']:
    c = o['c']
    for s in o['rng']:
        h, hs, qi, qo = march(c, s['g'], s['ws'])
        d = max([abs(h - s['h']), 100 * abs(qi - s['qin']), 100 * abs(qo - s['qout'])] + [abs(hs[round(k * 5)] - z(k) - p) for k, p in zip(GAUGE, s['p'])])
        worst = max(worst, d); n_checks += 11
        if d > 1e-4:
            bad.append('steady case %d differs by %.5f' % (c['n'], d))


# ---- the wave: written from the characteristic equations with separate arrays, no shared code
def wave(c, n, T):
    dt = 200 / a; B = a / (g * S); _, hs, q0, _ = march({}, 0, [1] * n); H = hs[:]; Hd = hs[:]; Q = [q0] * 211; Qd = Q[:]
    kf = round(c['km'] * 5); st = round(20 / dt); out = []
    for s in range(round((T + 20) / dt) + 1):
        t = (s - st) * dt
        if t > 0 and s:
            r = min(1, t / c['ramp']); nH, nHd, nQ, nQd = H[:], Hd[:], Q[:], Qd[:]
            for i in range(211):
                if i: cp = Hd[i-1] + B * Qd[i-1] - 200 * i_f(Qd[i-1])
                if i < 210: cm = H[i+1] - B * Q[i+1] + 200 * i_f(Q[i+1])
                if i == 0:
                    lo, hi = -50.0, 205.0
                    for _ in range(45):
                        m = (lo + hi) / 2
                        if pumps(m, [1] * n) > (12 + m - cm) / B: lo = m
                        else: hi = m
                    nH[0] = nHd[0] = 12 + lo; nQ[0] = nQd[0] = (nH[0] - cm) / B
                elif i == 210:
                    nH[i] = nHd[i] = 121; nQ[i] = nQd[i] = (cp - 121) / B
                elif i == kf and c.get('cda'):
                    lo, hi = z(c['km']), max(cp, cm) + 1          # continuity at the leak, solved by bisection
                    for _ in range(60):
                        m = (lo + hi) / 2
                        if (cp - m) / B - (m - cm) / B - c['cda'] * r * math.sqrt(2 * g * (m - z(c['km']))) > 0: lo = m
                        else: hi = m
                    nH[i] = nHd[i] = lo; nQ[i] = (cp - lo) / B; nQd[i] = (lo - cm) / B
                elif i == kf:
                    lo, hi = -3.0, 3.0
                    for _ in range(60):
                        m = (lo + hi) / 2
                        if cp - B * m - c['k'] * r * m * abs(m) - (cm + B * m) > 0: lo = m
                        else: hi = m
                    nQ[i] = nQd[i] = lo; nH[i] = cp - B * lo; nHd[i] = cm + B * lo
                else:
                    nH[i] = nHd[i] = (cp + cm) / 2; nQ[i] = nQd[i] = (cp - cm) / (2 * B)
            H, Hd, Q, Qd = nH, nHd, nQ, nQd
        out.append([H[round(k * 5)] - z(k) for k in GAUGE])
    return out


wv, settle = 0, 0
for o in [o for o in data['out'] if 'clean' in o][:14]:
    long = o['c']['n'] <= 6
    ref = wave(o['c'], o['n0'], 900 if long else 100)
    for s, row in enumerate(ref):
        for j, v in enumerate(row):
            wv = max(wv, abs(v - o['clean'][j][s])); n_checks += 1
    if long:                                                  # long after the fault the wave must rest on the steady answer
        _, hs, _, _ = march(o['c'], 1, [1] * o['n0'])
        settle = max(settle, max(abs(hs[round(k * 5)] - z(k) - row[-1]) for k, row in zip(GAUGE, o['clean'])))
if wv > 1e-5: bad.append('wave differs by %.6f m' % wv)
if settle > 0.05: bad.append('wave does not settle on the steady state: %.3f m' % settle)
if not (1.0 < data['tank'][0] and data['tank'][1] < 5.8): bad.append('tank level out of range %s' % data['tank'])


# ---- the engineer: only the readings
def mean(v): return sum(v) / len(v)


def diagnose(o):
    R = [[m - e for m, e in zip(r[1:11], x[:10])] for r, x in zip(o['rows'], o['exp'])]
    dp = [mean([r[j] for r in R]) for j in range(8)]; qi, qo = mean([r[9] for r in o['rows']]), mean([r[10] for r in o['rows']]); ei, eo = mean([x[8] for x in o['exp']]), mean([x[9] for x in o['exp']])
    kw = [[r[11 + p] / x[10] for r, x in zip(o['rows'], o['exp']) if r[11 + p] > 0] for p in range(4)]; bal = (qo - qi) / ei
    moved = [j for j in range(8) if abs(dp[j]) > 0.3]
    if abs(bal) > 0.012 and not moved:
        return 'meter', 0 if abs(qi - ei) > abs(qo - eo) else 1
    if len(moved) == 1 and abs(bal) < 0.012 and abs(qi - ei) < 0.006 * ei:
        return 'gauge', moved[0]
    if bal < -0.012:
        if o['wave']:                                         # the V in the fast record: least squares on arrival times
            t, best = o['ft'], None; arr = []
            for j in range(8):
                base = mean(o['fp'][j][:90]); k = next((k for k in range(100, len(t)) if all(abs(o['fp'][j][m] - base) > 0.28 for m in (k, k + 1, k + 2) if m < len(t))), None)
                if k is not None and j not in (7,): arr.append((GAUGE[j], t[k]))
            for k in range(0, 2101):
                x = k / 50; e = [q - abs(x - y) * 1000 / a for y, q in arr]; m = mean(e); s = sum((v - m) ** 2 for v in e)
                if best is None or s < best[0]: best = (s, x)
            return 'leak', best[1]
        best = None                                           # no wave: the two hydraulic slopes cross at the leak
        rows = [(mean([r[1 + j] for r in o['rows'] if r[0] == n]) + z(GAUGE[j]), GAUGE[j], n) for n in (2, 3) if sum(r[0] == n for r in o['rows']) > 5 for j in range(8)]
        fl = {n: (mean([r[9] for r in o['rows'] if r[0] == n]), mean([r[10] for r in o['rows'] if r[0] == n])) for n in {r[2] for r in rows}}
        for k in range(20, 410):
            x = k / 10; s = 0
            for h, km, n in rows:
                s1, s2 = i_f(fl[n][0]), i_f(fl[n][1])
                s += (h - (121 + s2 * (L - max(km, x) * 1000) + s1 * max(0, x - km) * 1000)) ** 2
            if best is None or s < best[0]: best = (s, x)
        return 'leak', best[1]
    weak = [p for p in range(4) if kw[p] and mean(kw[p]) < 0.965]
    if dp[0] < -0.5 and weak:
        return 'pump', min(weak, key=lambda p: mean(kw[p]))
    j = max(range(7), key=lambda j: dp[j] - dp[j + 1])        # the step in the pressure line lies between two gauges
    inside = lambda s: next((x for x in s if GAUGE[j] < x < GAUGE[j + 1]), None)
    return ('valve', inside(VALVE)) if o['wave'] else ('air', inside(HIGH))


miss, err, kinds = [], {'V': [], 'slope': []}, {}
for o in data['out']:
    c = o['c']; ty, at = diagnose(o); true = c.get('km', c.get('at')); kinds.setdefault(c['type'], [0, 0])[1] += 1
    ok = ty == c['type'] and (abs(at - true) <= 2 if ty == 'leak' else at == true)
    if ty == c['type'] == 'leak': err['V' if o['wave'] else 'slope'].append(abs(at - true))
    kinds[c['type']][0] += ok
    if not ok: miss.append((c['n'], c['type'], true, ty, at, c.get('frac') and round(c['frac'], 3), c.get('sudden')))
if '-v' in sys.argv or miss: print('missed', len(miss), miss[:12])
print('never sleeps: %d hydraulic checks, worst steady %.1e m, worst wave %.1e m, wave rests within %.3f m; engineer solved %s' % (n_checks, worst, wv, settle, ', '.join('%s %d/%d' % (k, *v) for k, v in sorted(kinds.items()))))
print('leak placed within (km): wave worst %.2f, mean %.2f; slopes worst %.2f, mean %.2f' % (max(err['V']), mean(err['V']), max(err['slope']), mean(err['slope'])))
GOLD = os.path.join(ROOT, 'specs', 'never_sleeps_model%d.json' % data['model'])
if '--freeze' in sys.argv: json.dump(data['g'], open(GOLD, 'w'), indent=0)
if os.path.exists(GOLD) and json.load(open(GOLD)) != data['g']: bad.append('the frozen model changed: old cases and downloaded data no longer match')
if len(miss) > 0.01 * CASES: bad.append('%d of %d cases cannot be solved from the readings' % (len(miss), CASES))
if bad: raise SystemExit('\n'.join(bad[:8]))
