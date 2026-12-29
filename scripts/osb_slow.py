"""Fine frames of the moment the water column closes on the hill, for the slow motion of problem 14 of the Open Surge Benchmark.
Writes surge-benchmark-slow-14.json. Only for the picture: the problem, its answers and benchmark/data stay as published.
The frames in benchmark/data are 0.1 s apart, too far for a wave that crosses the short pipe in 0.3 s."""
import json, math, os, sys
import numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(ROOT, 'benchmark'))
import events_a as EA
from problems import P, G
r = EA.run(14, 4, keep=3200); F = r['F']; D = json.load(open(os.path.join(ROOT, 'benchmark', 'data', 'osb-14.json')))
t = np.array([f[0] for f in F]); vol = np.array([f[3] for f in F]); k = next(i for i in range(len(t) - 1, 0, -1) if vol[i] == 0 and vol[i - 1] > 0); tc = t[k]
q = F[k - 1][2]; dv = (q[0][-1] - q[1][0]) / (math.pi * .25 ** 2); jump = F[k][1][0][-1] - F[k - 1][1][0][-1]
assert abs(jump - 1000 * dv / 2 / G) < .01 * jump, 'the jump is a dv / 2g'
i = round(36 / .1); a = np.interp(np.linspace(0, 1, 17), np.linspace(0, 1, len(F[0][1][1])), F[round(36 / r['dt'])][1][1]); assert np.median(abs(a - np.array(D['H'][i][17:]) / D['hscale'])) < .5, 'same run as the published answer'
def box(v, n):
    """n values along the pipe, each the mean of its own stretch, so that a steep front moves smoothly from one to the next; the two ends stay exact"""
    x = np.linspace(0, 1, len(v)); w = .5 / (n - 1); g = np.linspace(-1, 1, 25); o = [float(np.interp(np.clip(c + w * g, 0, 1), x, v).mean()) for c in np.linspace(0, 1, n)]; o[0] = float(v[0]); o[-1] = float(v[-1]); return o
nx = [25, 44]; pick = [j for j in range(len(t)) if -.7 <= t[j] - tc <= 3.2 and (-.3 <= t[j] - tc <= 1.1 or round((t[j] - tc) / .0125) % 4 == 0)]
o = dict(tc=round(float(tc), 4), jump=round(float(jump), 1), dv=round(float(dv), 2), nx=nx, t=[round(float(t[j]), 4) for j in pick], cav=[round(float(vol[j]) * 1000, 1) for j in pick],
         H=[[round(v * D['hscale']) for a, n in zip(F[j][1], nx) for v in box(a, n)] for j in pick], Q=[[round(v / r['Q0'] * 1000) for a, n in zip(F[j][2], nx) for v in box(a, n)] for j in pick])
f = os.path.join(ROOT, 'surge-benchmark-slow-14.json'); json.dump(o, open(f, 'w'), separators=(',', ':')); print('closes at %.3f s, columns meet at %.2f m/s, head jumps %.1f m; %d frames, %d KB' % (tc, dv, jump, len(pick), os.path.getsize(f) // 1024))
