"""Your-pipeline steady state: reference model in Python. yourpipe-steady.js is a line-by-line port and
check_steady.py requires the two to agree on the field guide main and on random mains.

The same pipeline and pump as the trip article (moc_ref.py): one bore, Swamee-Jain friction, a station valve and an end
valve of k 0.2 each, identical pumps with H = H0 - K (Q/n)^2 (H0 = 1.25 x duty head, duty point at the best efficiency
point), pump efficiency eta = eta_bep (2r - r^2) with r = q/q_bep, motor efficiency 0.95.

Pressure classes: the design pressure at a point is the highest of running in any operating case, the pumps
dead-headed against a closed end valve (sump + H0 - z), and standing with the delivery reservoir holding the line
(h_res - z). Surge comes on top of this and is the subject of the trip article.

Economic diameter: design flow = duty flow, head = static + friction + valves at each standard bore, energy at the best
efficiency, present value over the years at the discount rate, pipe cost = c1000 x (D / 1 m)^b per metre installed,
pump station cost per kW installed."""
import math

G, RHO, NU = 9.80665, 998.2, 1.004e-6
ETA_M = 0.95
BAR_M = 1e5 / (RHO * G)                      # 10.21 m per bar
PN = [6, 10, 16, 25, 40]
DN_STD = [200, 250, 300, 350, 400, 450, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1400, 1600, 1800, 2000]

DEFAULT = dict(L=12000.0, D=0.8, eps=2.7e-3, prof=[(0, 0.0), (3000, 30.0), (5500, 12.0), (8000, 38.0), (12000, 25.0)],
               h_sump=5.0, h_res=44.8, k_valve=0.2, q_duty=0.7, h_duty=80.0, h_shut=100.0, eta=0.80)
ECON = dict(tariff=0.08, hours=6000.0, years=30.0, rate=0.06, c1000=1400.0, b=1.4, ckw=1000.0)


def fric(q, D, eps):
    A = math.pi * D * D / 4
    re = max(abs(q) / A * D / NU, 4000.0)
    return 0.25 / math.log10(eps / (3.7 * D) + 5.74 / re ** 0.9) ** 2


def system_head(P, Q, D=None, eps=None, sump=None):
    D = P['D'] if D is None else D; eps = P['eps'] if eps is None else eps; sump = P['h_sump'] if sump is None else sump
    A = math.pi * D * D / 4; v = Q / A
    return (P['h_res'] - sump) + (fric(Q, D, eps) * P['L'] / D + 2 * P['k_valve']) * v * v / (2 * G)


def pump_head(P, Q, n=1):
    K = (P['h_shut'] - P['h_duty']) / P['q_duty'] ** 2
    return P['h_shut'] - K * (Q / n) ** 2


def op_point(P, n=1, eps=None, sump=None):
    sump = P['h_sump'] if sump is None else sump
    K = (P['h_shut'] - P['h_duty']) / P['q_duty'] ** 2
    if P['h_shut'] <= P['h_res'] - sump:
        return 0.0
    lo, hi = 0.0, n * math.sqrt(P['h_shut'] / K)
    for _ in range(200):
        q = 0.5 * (lo + hi)
        if pump_head(P, q, n) > system_head(P, q, eps=eps, sump=sump):
            lo = q
        else:
            hi = q
    return 0.5 * (lo + hi)


def eff(P, q_each):
    r = q_each / P['q_duty']
    return max(0.05, P['eta'] * (2 * r - r * r))


def case(P, n=1, eps=None, sump=None):
    """Everything about one operating case."""
    eps = P['eps'] if eps is None else eps; sump = P['h_sump'] if sump is None else sump
    Q = op_point(P, n, eps, sump)
    D, L = P['D'], P['L']; A = math.pi * D * D / 4; v = Q / A
    Hp = pump_head(P, Q, n) if Q > 0 else P['h_shut']
    f = fric(Q, D, eps)
    h0 = sump + Hp - P['k_valve'] * v * v / (2 * G)          # grade line leaving the station
    hf = f * L / D * v * v / (2 * G)
    e = eff(P, Q / n) if Q > 0 else 0.0
    p_el = RHO * G * Q * Hp / e / ETA_M if Q > 0 else 0.0      # W, all pumps
    kwh_m3 = p_el / (Q * 3.6e6) if Q > 0 else float('inf')
    return dict(n=n, eps=eps, sump=sump, Q=Q, v=v, Hp=Hp, f=f, h0=h0, hf=hf, eta=e, r=Q / n / P['q_duty'], p_el=p_el, kwh_m3=kwh_m3)


def grade(P, c, xs):
    D, L = P['D'], P['L']
    return [c['h0'] - c['f'] * x / D * c['v'] ** 2 / (2 * G) for x in xs]


def stations(P, step=None):
    L = P['L']; n = int(min(400, max(60, round(L / 50.0)))); dx = L / n
    xs = [i * dx for i in range(n + 1)]
    ps = [p[0] for p in P['prof']]; zs = [p[1] for p in P['prof']]
    def zi(x):
        for i in range(len(ps) - 1):
            if x <= ps[i + 1]:
                return zs[i] + (zs[i + 1] - zs[i]) * (x - ps[i]) / (ps[i + 1] - ps[i])
        return zs[-1]
    return xs, [zi(x) for x in xs]


def pressures(P, cases):
    """running min / max over the cases, shut-off, standstill and design pressure at every station, plus PN zones"""
    xs, zs = stations(P)
    run = [[h - z for h, z in zip(grade(P, c, xs), zs)] for c in cases if c['Q'] > 0]
    pmin = [min(r[i] for r in run) for i in range(len(xs))]
    pmax = [max(r[i] for r in run) for i in range(len(xs))]
    shut = [P['h_sump'] + P['h_shut'] - z for z in zs]
    stand = [P['h_res'] - z for z in zs]
    design = [max(a, b, c) for a, b, c in zip(pmax, shut, stand)]
    cls = [next((pn for pn in PN if pn * BAR_M >= d), None) for d in design]
    zones = []
    for x, c in zip(xs, cls):
        if zones and zones[-1][2] == c:
            zones[-1][1] = x
        else:
            zones.append([x, x, c])
    return dict(x=xs, z=zs, pmin=pmin, pmax=pmax, shut=shut, stand=stand, design=design, zones=zones)


def economics(P, E=ECON):
    pvf = (1 - (1 + E['rate']) ** -E['years']) / E['rate']
    out = []
    for dn in DN_STD:
        D = dn / 1000.0; Q = P['q_duty']
        H = system_head(P, Q, D=D)
        p_el = RHO * G * Q * H / (P['eta'] * ETA_M)
        energy = p_el / 1000 * E['hours'] * E['tariff'] * pvf
        pipe = P['L'] * E['c1000'] * D ** E['b']
        pumps = E['ckw'] * p_el / 1000
        out.append(dict(dn=dn, v=Q / (math.pi * D * D / 4), H=H, kw=p_el / 1000, energy=energy, pipe=pipe, pumps=pumps, total=energy + pipe + pumps))
    best = min(out, key=lambda r: r['total'])
    return dict(rows=out, best=best['dn'], pvf=pvf)


if __name__ == '__main__':
    P = DEFAULT
    c = case(P)
    print('duty: Q %.1f L/s, v %.2f, Hp %.2f, h0 %.2f, hf %.2f, eta %.3f, kW %.0f, kWh/m3 %.4f' % (c['Q'] * 1000, c['v'], c['Hp'], c['h0'], c['hf'], c['eta'], c['p_el'] / 1000, c['kwh_m3']))
    for n in (2, 3):
        cn = case(P, n); print(f'{n} pumps: Q {cn["Q"]*1000:.1f} L/s ({cn["Q"]/c["Q"]*100:.0f} %), each at {cn["r"]*100:.0f} % of BEP')
    pr = pressures(P, [case(P), case(P, 2), case(P, sump=P['h_sump'] - 3)])
    print('zones', [(round(a), round(b), c) for a, b, c in pr['zones']], 'design max', round(max(pr['design']), 1))
    ec = economics(P); print('economic DN', ec['best'], [(r['dn'], round(r['total'] / 1e6, 2)) for r in ec['rows'] if 500 <= r['dn'] <= 1200])
