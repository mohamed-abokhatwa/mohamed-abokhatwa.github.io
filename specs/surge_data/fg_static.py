"""Field guide 'Ten Costly Mistakes': the hand calculations on the one pipeline, each done two ways.
Writes fg_static.json.
  M1  economic diameter (Swamee-Jain and Colebrook friction; grid search and golden section)
  M3  Joukowsky against the model
  M6  quasi-steady flow against valve travel, effective closure time, Michaud
  M8  thrust at a 45 degree bend (2 p A sin(theta/2), and the vector sum of the two end forces)
  M9  free expansion and restrained force of an above-ground steel crossing (two forms)
  M10 water to pressurise a test section, and the pressure drop a leak gives, with and without trapped air
"""
import json, math, os
G, RHO, NU = 9.80665, 998.2, 1.004e-6
PA = 101325.0
L, Q, EPS = 12000.0, 0.6987, 2.7e-3
STATIC = 44.8 - 5.0
out = {}


def f_sj(q, d, eps=EPS):
    re = abs(q) / (math.pi * d * d / 4) * d / NU
    return 0.25 / math.log10(eps / (3.7 * d) + 5.74 / re ** 0.9) ** 2


def f_cw(q, d, eps=EPS):
    re = abs(q) / (math.pi * d * d / 4) * d / NU
    f = 0.02
    for _ in range(100):
        f = (-2 * math.log10(eps / (3.7 * d) + 2.51 / (re * math.sqrt(f)))) ** -2
    return f


# ---------------------------------------------------------------- M1 economic diameter
ECON = dict(price=0.08, hours=8000, eta=0.75, rate=0.08, years=30, c800=1200.0, expo=1.4)
CRF = ECON['rate'] * (1 + ECON['rate']) ** ECON['years'] / ((1 + ECON['rate']) ** ECON['years'] - 1)


def annual(d, fr=f_sj, price=None, c800=None):
    price = ECON['price'] if price is None else price
    c800 = ECON['c800'] if c800 is None else c800
    v = Q / (math.pi * d * d / 4)
    hf = fr(Q, d) * L / d * v * v / (2 * G)
    head = STATIC + hf
    kw = RHO * G * Q * head / ECON['eta'] / 1000
    energy = kw * ECON['hours'] * price
    capital = CRF * c800 * (d / 0.8) ** ECON['expo'] * L
    return dict(d=d, v=v, hf=hf, head=head, kw=kw, energy=energy, capital=capital, total=energy + capital, jouk=1050 * v / G)


def golden(fn, a, b):
    gr = (math.sqrt(5) - 1) / 2
    c, d = b - gr * (b - a), a + gr * (b - a)
    for _ in range(80):
        if fn(c) < fn(d):
            b = d
        else:
            a = c
        c, d = b - gr * (b - a), a + gr * (b - a)
    return (a + b) / 2


rows = [annual(d / 1000) for d in (600, 700, 800, 900, 1000)]
grid = [annual(d / 1000) for d in range(500, 1201, 5)]
d_grid = min(grid, key=lambda r: r['total'])['d']
d_gold = golden(lambda d: annual(d)['total'], 0.5, 1.2)
d_cw = golden(lambda d: annual(d, f_cw)['total'], 0.5, 1.2)
sens = {}
for name, kw in (('energy 0.05', dict(price=0.05)), ('energy 0.12', dict(price=0.12)), ('pipe cost -30 %', dict(c800=840)), ('pipe cost +30 %', dict(c800=1560))):
    sens[name] = round(golden(lambda d: annual(d, **kw)['total'], 0.5, 1.4) * 1000)
curve = [dict(d=r['d'], energy=round(r['energy']), capital=round(r['capital']), total=round(r['total'])) for r in grid if r['d'] * 1000 % 25 == 0]
out['M1'] = dict(assumptions=dict(ECON, crf=round(CRF, 5)),
                 rows=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()} for r in rows],
                 optimum_mm=dict(grid=round(d_grid * 1000), golden_sj=round(d_gold * 1000, 1), golden_colebrook=round(d_cw * 1000, 1)),
                 sensitivity_mm=sens, curve=curve,
                 check_sj_vs_cw_800=dict(sj=round(f_sj(Q, 0.8), 5), cw=round(f_cw(Q, 0.8), 5)))

# ---------------------------------------------------------------- M3 Joukowsky
A800 = math.pi * 0.8 ** 2 / 4
V0 = Q / A800
dHj = 1050 * V0 / G
out['M3'] = dict(v0=round(V0, 4), dH=round(dHj, 1), up=round(85.05 + dHj, 1), down=round(85.05 - dHj, 1),
                 check_from_momentum=round(RHO * 1050 * V0 / (RHO * G), 1))

# ---------------------------------------------------------------- M6 valve travel
CURVES = dict(butterfly=[0, 0.01, 0.04, 0.09, 0.16, 0.26, 0.4, 0.57, 0.75, 0.92, 1],
              gate=[math.sqrt(v / 5) for v in (0, 0.0167, 0.0313, 0.0556, 0.1, 0.17, 0.333, 0.625, 1.25, 2.5, 5)])


def rel_area(law, s):
    s = min(1.0, max(0.0, s)); tab = CURVES[law]; x = s * 10; i = min(9, int(x))
    if law == 'gate':
        a2, b2 = tab[i] ** 2, tab[i + 1] ** 2
        return math.sqrt(a2 + (b2 - a2) * (x - i))
    return tab[i] + (tab[i + 1] - tab[i]) * (x - i)


def q_at(law, s):
    tau = rel_area(law, s)
    if tau <= 0:
        return 0.0
    lo, hi = 0.0, 1.2
    for _ in range(200):
        q = (lo + hi) / 2
        v = q / A800
        need = STATIC + f_sj(q, 0.8) * L / 0.8 * v * v / (2 * G) + 0.2 * v * v / (2 * G) + 0.2 / tau ** 2 * v * v / (2 * G)
        if 100 - 40.816 * q * q > need:
            lo = q
        else:
            hi = q
    return (lo + hi) / 2


q_full = q_at('butterfly', 1.0)
travel = {}
for law in ('butterfly', 'gate'):
    pts = [(round(s / 100, 2), round(q_at(law, s / 100) / q_full, 4)) for s in range(0, 101)]
    s90 = min(s for s, r in pts if r >= 0.9)          # smallest opening that still passes 90 % of the flow
    travel[law] = dict(points=pts[::2], s90=s90)
mich = lambda T: 2 * L * V0 / (G * T)
out['M6'] = dict(q_full_lps=round(q_full * 1000, 1), travel=travel, two_L_a=round(2 * L / 1050, 2),
                 michaud={str(T): round(mich(T), 1) for T in (23, 60, 120, 240, 600)},
                 effective={law: {str(T): dict(T_eff=round(T * travel[law]['s90'], 1), michaud=round(mich(T * travel[law]['s90']), 1))
                                  for T in (240, 600)} for law in travel},
                 shutoff_hgl=105.0)

# ---------------------------------------------------------------- M8 thrust at a 45 degree bend at the low point (STA 5+500, 12 m)
DE = 0.842                      # EN 545 DN800 outside diameter
A_DE = math.pi * DE ** 2 / 4
th = math.radians(45)
# pressure heads at the bend (m): working from the steady state; the two surge peaks from the SurgeSpace envelopes
# (fieldguide.json, hmax at STA 5+500 less the 12 m pipe level); the test pressure from EN 805 with the surge estimated:
# MDPa = working + 200 kPa allowance, STP = the lower of 1.5 MDPa and MDPa + 500 kPa
pw_bar = (66.61 - 12.0) * RHO * G / 1e5
MDPa = pw_bar + 2.0
STP_bar = min(1.5 * MDPa, MDPa + 5.0)
pressures = dict(working=66.61 - 12.0, test=STP_bar * 1e5 / (RHO * G), trip_no_vessel=131.54 - 12.0, valve_23s=216.89 - 12.0)
thr = {}
for k, h in pressures.items():
    p = RHO * G * h
    F1 = 2 * p * A_DE * math.sin(th / 2)
    fx, fy = p * A_DE * (1 - math.cos(th)), p * A_DE * math.sin(th)          # vector sum of the two end forces
    F2 = math.hypot(fx, fy)
    thr[k] = dict(head_m=round(h, 1), bar=round(p / 1e5, 2), kN=round(F1 / 1000, 1), kN_vector=round(F2 / 1000, 1),
                  block_m2_100kPa=round(F1 / 100e3, 2), block_m2_150kPa=round(F1 / 150e3, 2))
out['M8'] = dict(DE=DE, MDPa_bar=round(MDPa, 2), STP_bar=round(STP_bar, 2), thrust=thr,
                 ratio={k: round(v['kN'] / thr['working']['kN'], 2) for k, v in thr.items()})

# ---------------------------------------------------------------- M9 above-ground steel crossing
Ls, OD, wt, alpha, Es, dT = 300.0, 0.813, 0.0127, 12e-6, 207e9, 40.0
As = math.pi * (OD - wt) * wt
dL = alpha * Ls * dT
sig = Es * alpha * dT
F = sig * As
F_from_dL = Es * As * dL / Ls
A_od = math.pi * OD ** 2 / 4
F_end = STP_bar * 1e5 * A_od                          # pressure end thrust at an unrestrained joint, at the test pressure
F_end2 = STP_bar * 1e5 * math.pi * (OD / 2) ** 2
out['M9'] = dict(end_thrust_kN=round(F_end / 1000), end_thrust_kN_check=round(F_end2 / 1000), L=Ls, OD=OD, wt=wt, dT=dT, dL_mm=round(dL * 1000, 1), stress_MPa=round(sig / 1e6, 1), area_m2=round(As, 5),
                 force_MN=round(F / 1e6, 2), force_MN_check=round(F_from_dL / 1e6, 2), force_t=round(F / G / 1000))

# ---------------------------------------------------------------- M10 hydrotest with trapped air
Lt, e, Edi, Kw = 1000.0, 0.0117, 170e9, 2.15e9      # 1 km section, K9 DN800 wall 11.7 mm
Vt = A800 * Lt
C = 1 / Kw + 0.8 / (e * Edi)
STP10 = STP_bar                                      # the same EN 805 test pressure as the thrust block (section M8)
p_test = STP10 * 1e5                                 # gauge
p_abs = p_test + PA
air_rows = []
for phi in (0.0, 0.005, 0.01, 0.02, 0.03):
    Va0 = phi * Vt                                   # air at atmospheric pressure before pressurising
    Va = Va0 * PA / p_abs                            # isothermal (Boyle)
    water = Vt * C * p_test + (Va0 - Va)             # water pumped in
    # second way: integrate the compressibility of water + pipe + air from 0 to p_test
    n, w2 = 2000, 0.0
    for i in range(n):
        p1, p2 = p_test * i / n, p_test * (i + 1) / n
        pm = 0.5 * (p1 + p2)
        w2 += (Vt * C + (Va0 * PA / (pm + PA) ** 2)) * (p2 - p1)
    leak = 0.020                                     # 20 L lost in the test hour
    stiff = Vt * C + Va / p_abs                      # dV/dp at test pressure
    drop = leak / stiff
    air_rows.append(dict(air_pct=phi * 100, water_m3=round(water, 3), water_m3_check=round(w2, 3), drop_bar_20L=round(drop / 1e5, 3)))
# EN 805 air check: drain water to drop the pressure by dp; allowed volume 1.2 V dp (1/Ew + D/(e Er))
dp = 1.0e5
dv_allow = 1.2 * Vt * C * dp
air_check = []
for phi in (0.0, 0.0025, 0.005, 0.01, 0.02):
    Va = phi * Vt * PA / p_abs
    dv_air = Va * (p_abs / (p_abs - dp) - 1)            # trapped air expands (isothermal) as the pressure falls
    dv = Vt * C * dp + dv_air
    air_check.append(dict(air_pct=phi * 100, drained_L=round(dv * 1000, 1), allowed_L=round(dv_allow * 1000, 1), passes=bool(dv <= dv_allow)))
lo, hi = 0.0, 0.02                                       # air content at which the check just fails
for _ in range(60):
    m = (lo + hi) / 2
    Va = m * Vt * PA / p_abs
    if Vt * C * dp + Va * (p_abs / (p_abs - dp) - 1) <= dv_allow: lo = m
    else: hi = m
out['M10'] = dict(air_check=air_check, air_check_limit_pct=round(lo * 100, 3), section_m=Lt, volume_m3=round(Vt, 1), C_per_Pa=C, STP_bar=round(STP10, 2), rows=air_rows)

json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fg_static.json'), 'w'), indent=1)
if __name__ == '__main__':
    print(json.dumps({k: (v if k not in ('M1', 'M6') else {kk: vv for kk, vv in v.items() if kk not in ('curve', 'travel')}) for k, v in out.items()}, indent=1)[:6000])
    print('travel s90', {k: v['s90'] for k, v in out['M6']['travel'].items()})
