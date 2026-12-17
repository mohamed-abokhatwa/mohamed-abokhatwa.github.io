"""Your-pipeline thrust: reference for yourpipe-thrust.js (check_thrust.py compares the two).

Pressures come from steady_ref: MDP(x) = steady design pressure + a surge allowance; the system test pressure follows
EN 805 where surge is not calculated in detail, STP = min(1.5 MDP, MDP + 5 bar). Thrust on a fitting uses the outside
area (the joint seals on the outside diameter): T = 2 p A sin(theta / 2) at a bend, p A at a closed valve or dead end.
Outside diameter for ductile iron approx. OD = 1.03 DN + 18 mm.

Blocks, factor of safety FS on both:
  sag (under-bend, thrust down into the ground) and horizontal bends and the end valve: bearing area = FS T / sigma_allow
  crest (over-bend, thrust up): gravity block volume = FS T / gamma_c (24 kN/m3, 14 kN/m3 below the water table)."""
import math
import steady_ref as S

G, RHO = S.G, S.RHO


def od(dn):
    return (1.03 * dn + 18.0) / 1000.0


def bends(prof):
    out = []
    for i in range(1, len(prof) - 1):
        (x0, z0), (x1, z1), (x2, z2) = prof[i - 1], prof[i], prof[i + 1]
        th = math.atan2(z2 - z1, x2 - x1) - math.atan2(z1 - z0, x1 - x0)
        if abs(th) > 1e-9:
            out.append(dict(s=x1, z=z1, th=th, kind='crest' if th < 0 else 'sag'))
    return out


def at(pr, s):
    xs = pr['x']; i = min(range(len(xs)), key=lambda k: abs(xs[k] - s))
    return pr['design'][i]


def thrust(P, dn, surge=20.0, sigma=150.0, fs=1.5, wet=False, extra=()):
    cs = [S.case(P, 1), S.case(P, 1, sump=P['h_sump'] - 3), S.case(P, 1, eps=P['eps'] + 1e-3), S.case(P, 2), S.case(P, 3)]
    pr = S.pressures(P, cs)
    A = math.pi * od(dn) ** 2 / 4; gc = 14.0 if wet else 24.0
    bar = S.BAR_M
    def stp(mdp): return min(1.5 * mdp, mdp + 5 * bar)
    rows = []
    for b in bends(P['prof']):
        mdp = at(pr, b['s']) + surge; t = stp(mdp)
        T = 2 * RHO * G * t * A * math.sin(abs(b['th']) / 2) / 1000.0          # kN
        Tr = 2 * RHO * G * at(pr, b['s']) * A * math.sin(abs(b['th']) / 2) / 1000.0
        r = dict(b, mdp=mdp, stp=t, T=T, T_run=Tr, deg=math.degrees(abs(b['th'])))
        if b['kind'] == 'crest': r['vol'] = fs * T / gc
        else: r['area'] = fs * T / sigma
        rows.append(r)
    for s, deg in extra:                                                        # horizontal bends the reader adds
        mdp = at(pr, s) + surge; t = stp(mdp); T = 2 * RHO * G * t * A * math.sin(math.radians(deg) / 2) / 1000.0
        rows.append(dict(s=s, kind='horizontal', deg=deg, mdp=mdp, stp=t, T=T, T_run=None, area=fs * T / sigma))
    L = P['L']; mdp = at(pr, L) + surge; t = stp(mdp); T = RHO * G * t * A / 1000.0
    rows.append(dict(s=L, kind='end', deg=None, mdp=mdp, stp=t, T=T, T_run=RHO * G * at(pr, L) * A / 1000.0, area=fs * T / sigma))
    return dict(A=A, od=od(dn), rows=rows)


if __name__ == '__main__':
    r = thrust(S.DEFAULT, 800, extra=[(1500, 45), (10000, 90)])
    print('OD %.3f m, A %.3f m2' % (r['od'], r['A']))
    for x in r['rows']:
        print(x['kind'], x['s'], None if x['deg'] is None else round(x['deg'], 2), 'MDP %.1f STP %.1f T %.1f kN' % (x['mdp'], x['stp'], x['T']), round(x.get('vol', x.get('area', 0)), 2))
