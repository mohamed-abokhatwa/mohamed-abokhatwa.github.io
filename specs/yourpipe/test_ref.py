"""Your-pipeline hydrostatic test: reference for yourpipe-test.js (check_test.py compares the two).

Required test head at every station: STP(x) from thrust_ref (EN 805: min(1.5 MDP, MDP + 5 bar), MDP = steady design
pressure + surge allowance). Upper limit: 1.5 x the rated pressure of the smallest class that carries MDP at that station
(the allowable site test pressure of ductile iron is about 1.5 PFA). A section can be tested in one go when one test grade line
H fits both: max(STP + z) <= min(LIM + z). Sections are built greedily from the pump end, never longer than `max_len`.
Make-up water allowed over the test (AWWA C600): L [US gal/h] = S [ft] D [in] sqrt(P [psi]) / 148,000."""
import math
import steady_ref as S, thrust_ref as R

FT, IN, PSI_M, GAL = 0.3048, 0.0254, 0.70307, 3.78541


def plan(P, dn, surge=20.0, max_len=1500.0, hours=2.0):
    cs = [S.case(P, 1), S.case(P, 1, sump=P['h_sump'] - 3), S.case(P, 1, eps=P['eps'] + 1e-3), S.case(P, 2), S.case(P, 3)]
    pr = S.pressures(P, cs); x, z = pr['x'], pr['z']; bar = S.BAR_M
    stp = [min(1.5 * (d + surge), d + surge + 5 * bar) for d in pr['design']]
    cls = [next((pn for pn in S.PN if pn * bar >= d + surge), 40) for d in pr['design']]
    lim = [1.5 * c * bar for c in cls]
    secs, i, n = [], 0, len(x)
    while i < n - 1:
        lo, hi, j = stp[i] + z[i], lim[i] + z[i], i
        while j + 1 < n:
            a, b = max(lo, stp[j + 1] + z[j + 1]), min(hi, lim[j + 1] + z[j + 1])
            if a > b or x[j + 1] - x[i] > max_len + 1e-9: break
            lo, hi, j = a, b, j + 1
        if j == i:                      # a single node cannot be tested within its limit: flag and move on
            j = i + 1; lo = max(stp[i] + z[i], stp[j] + z[j]); hi = min(lim[i] + z[i], lim[j] + z[j])
        seg = range(i, j + 1); zlo = min(z[k] for k in seg); zhi = max(z[k] for k in seg)
        H = lo; L = x[j] - x[i]; p_avg = H - sum(z[k] for k in seg) / len(seg)
        A = math.pi * (dn / 1000.0) ** 2 / 4
        allow = (L / FT) * (dn / 1000.0 / IN) * math.sqrt(max(0.0, p_avg) / PSI_M) / 148000.0 * GAL * hours
        sec = dict(a=x[i], b=x[j], H=H, ok=lo <= hi + 1e-9, p_low=H - zlo, p_high=H - zhi, vol=A * L, makeup=allow, margin=hi - lo)
        if secs and not sec['ok'] and not secs[-1]['ok']:      # one flagged stretch, not a row of slivers
            q = secs[-1]; q.update(b=sec['b'], H=max(q['H'], H), p_low=max(q['p_low'], sec['p_low']), p_high=min(q['p_high'], sec['p_high']), vol=q['vol'] + sec['vol'], makeup=q['makeup'] + sec['makeup'], margin=min(q['margin'], sec['margin']))
        else:
            secs.append(sec)
        i = j
    return dict(sections=secs, stp=stp, lim=lim, x=x, z=z)


if __name__ == '__main__':
    r = plan(S.DEFAULT, 800)
    for s in r['sections']:
        print('%6.0f-%6.0f  H %6.1f  low %5.1f  high %5.1f  vol %5.0f m3  makeup %5.0f L  %s' % (s['a'], s['b'], s['H'], s['p_low'], s['p_high'], s['vol'], s['makeup'], 'ok' if s['ok'] else 'SPLIT'))
