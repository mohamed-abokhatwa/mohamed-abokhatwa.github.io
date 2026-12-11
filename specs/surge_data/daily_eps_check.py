"""Daily operation article, independent check of the extended-period run: tank mass balance on the town supply
(one pump curve through (0, 82), (60 L/s, 64), (90 L/s, 46) m; 20 m DN400 + 3 km DN300, Darcy-Weisbach with
Swamee-Jain, k = 0.1 mm; works level 102 m; tank floor 150 m, 18 m diameter; town demand 45 L/s x the 24 h pattern),
pump controls of the example (PU1 on below 2 m, off above 5.5 m; PU2 on below 1.2 m, off above 4.5 m).
Writes daily_eps_check.json: switch times and the level every 15 min."""
import json, math, os
import numpy as np
PAT = [0.5, 0.4, 0.35, 0.35, 0.4, 0.6, 1.1, 1.5, 1.4, 1.2, 1.1, 1.05, 1.1, 1.0, 0.95, 0.95, 1.0, 1.2, 1.45, 1.5, 1.3, 1.0, 0.8, 0.6]
QD = 0.045; AT = math.pi * 18 ** 2 / 4
c = np.polyfit([0, 0.06, 0.09], [82, 64, 46], 2)
def f(D, Q, k=1e-4, nu=1.0e-6):
    V = Q / (math.pi * D * D / 4); Re = max(V * D / nu, 1); return 0.25 / math.log10(k / (3.7 * D) + 5.74 / Re ** 0.9) ** 2
def hf(Q):
    out = 0
    for L, D in ((20, 0.4), (3000, 0.3)):
        A = math.pi * D * D / 4; out += f(D, Q) * L / D * (Q / A) ** 2 / 19.62
    return out
def qpump(level, n):
    lo, hi = 0.0, 0.2 * n
    for _ in range(80):
        m = 0.5 * (lo + hi); hp = np.polyval(c, m / n)
        if hp - (150 + level - 102) - hf(m) > 0: lo = m
        else: hi = m
    return lo
dt = 10.0; lv = 4.0; on = [True, True]; t = 0.0; log = []; levels = []
while t < 48 * 3600 + 1:
    if abs(t / 900 - round(t / 900)) < 1e-9: levels.append(round(lv, 3))
    n = sum(on); q = qpump(lv, n) if n else 0.0
    d = QD * PAT[int(t // 3600) % 24]
    lv += (q - d) / AT * dt; t += dt
    for i, (a, b) in enumerate(((2.0, 5.5), (1.2, 4.5))):
        if on[i] and lv > b: on[i] = False; log.append(('PU%d off' % (i + 1), round(t / 3600, 2)))
        if not on[i] and lv < a: on[i] = True; log.append(('PU%d on' % (i + 1), round(t / 3600, 2)))
print(log); print('q one pump at 2.0 / 5.5 m:', round(qpump(2.0, 1) * 1000, 2), round(qpump(5.5, 1) * 1000, 2), 'two at 1.2:', round(qpump(1.2, 2) * 1000, 2))
json.dump(dict(log=log, levels=levels, q1_2=qpump(2.0, 1) * 1000, q1_55=qpump(5.5, 1) * 1000, q2_12=qpump(1.2, 2) * 1000), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'daily_eps_check.json'), 'w'))
