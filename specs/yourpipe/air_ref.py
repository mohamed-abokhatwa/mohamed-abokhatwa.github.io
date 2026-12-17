"""Your-pipeline air valves: reference for yourpipe-air.js (check_air.py compares the two).

Where (AWWA M51 practice): the pump discharge; every summit; every change of gradient where the line turns down more
steeply or rises less steeply (a crest bend that is not a summit); and along long legs at a spacing of at most
`interval` (default 800 m). Low points get washouts, not air valves.

How big (large orifice, Cd 0.6, compressible orifice flow at 20 C):
  inflow  : the line drains by gravity, full bore, down every leg that falls away from the valve (a burst or an emergency
            drain at the low point); air must enter at that rate with no more than `dp_in` of vacuum (default 0.35 bar).
  outflow : filling at `v_fill` (default 0.3 m/s) pushes the same volume of air out at no more than `dp_out` (0.14 bar),
            low enough to avoid slam when the water reaches the float.
The valve is the smallest standard size whose orifice passes both."""
import math
import steady_ref as S

G, NU = 9.80665, 1.004e-6
PA, RA, TA, CD = 101325.0, 287.1, 293.15, 0.6
SIZES = [25, 50, 80, 100, 150, 200, 250, 300]


def mdot1(pu, pd):
    r = pd / pu
    if r > 0.528:
        return pu * math.sqrt(7.0 / (RA * TA) * (r ** 1.4286 - r ** 1.714))
    return 0.686 * pu / math.sqrt(RA * TA)


def orifice(q, pu, pd):
    """diameter (m) of an orifice with Cd 0.6 that passes q m3/s of air measured at the upstream state"""
    if q <= 0: return 0.0
    m = pu / (RA * TA) * q
    A = m / (CD * mdot1(pu, pd))
    return math.sqrt(4 * A / math.pi)


def drain_q(D, eps, s):
    """full-bore gravity flow on slope s (energy gradient = s)"""
    if s <= 0: return 0.0
    A = math.pi * D * D / 4; v = 1.0
    for _ in range(60):
        v = math.sqrt(2 * G * D * s / S.fric(v * A, D, eps))
    return v * A


def valves(P, v_fill=0.3, dp_in=0.35, dp_out=0.14, interval=800.0):
    prof, D, eps = P['prof'], P['D'], P['eps']
    legs = [(prof[i], prof[i + 1]) for i in range(len(prof) - 1)]
    slope = [(b[1] - a[1]) / (b[0] - a[0]) for a, b in legs]
    pts = [dict(s=0.0, z=prof[0][1], why='pump discharge', fall=[slope[0]] if slope[0] < 0 else [])]
    for i in range(1, len(prof) - 1):
        s0, s1 = slope[i - 1], slope[i]
        if s0 > 0 and s1 <= 0 or s0 >= 0 and s1 < 0:
            pts.append(dict(s=prof[i][0], z=prof[i][1], why='summit', fall=[s0] + ([s1] if s1 < 0 else []) if s0 > 0 else [s1]))
        elif s1 < s0:
            pts.append(dict(s=prof[i][0], z=prof[i][1], why='change of gradient', fall=[s1] if s1 < 0 else [s0]))
    for i, ((x0, z0), (x1, z1)) in enumerate(legs):
        n = int(math.ceil((x1 - x0) / interval - 1e-9))
        for k in range(1, n):
            x = x0 + (x1 - x0) * k / n
            pts.append(dict(s=x, z=z0 + (z1 - z0) * k / n, why='long ' + ('ascent' if slope[i] > 0 else 'descent' if slope[i] < 0 else 'level run'), fall=[slope[i]] if slope[i] != 0 else []))
    pts.sort(key=lambda p: p['s'])
    A = math.pi * D * D / 4; qf = v_fill * A; dpi, dpo = dp_in * 1e5, dp_out * 1e5
    for p in pts:
        p['q_in'] = sum(drain_q(D, eps, abs(s)) for s in p['fall'])
        p['q_out'] = qf
        p['d_in'] = orifice(p['q_in'], PA, PA - dpi)
        p['d_out'] = orifice(qf, PA + dpo, PA)
        need = max(p['d_in'], p['d_out']) * 1000
        p['dn'] = next((d for d in SIZES if d >= need), None)
        del p['fall']
    vol = A * P['L']
    return dict(valves=pts, q_fill=qf, fill_h=vol / qf / 3600.0, vol=vol)


if __name__ == '__main__':
    r = valves(S.DEFAULT)
    print('fill %.0f L/s, %.1f h, %.0f m3' % (r['q_fill'] * 1000, r['fill_h'], r['vol']))
    for p in r['valves']:
        print('%7.0f %-20s in %6.0f L/s d %5.0f mm  out d %4.0f mm  -> DN%s' % (p['s'], p['why'], p['q_in'] * 1000, p['d_in'] * 1000, p['d_out'] * 1000, p['dn']))
