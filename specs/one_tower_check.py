"""One Tower (one-tower.html): reference model in Python. The page's JS (model()) must reproduce these numbers for every preset."""
import math, json

BARM, NET, PMIN, PMAX = 0.0981, 0.75, 1.5, 5.0
KST, K0, TIW, TIS = 3460, 273.15, 22.0, 24.0
FDC = 60.0
DW, DHT, DD = 0.91, 2.13, 0.076
KDOOR = DW * DW * DHT / (2 * (DW - DD))          # stack article: N per Pa
FLIM = 133
SOLAR, SUNLIT, SHGC = 500, 0.5, 0.25
QAIR, VDUCT, RF, KRISER = 1.5, 12, 1.8, 0.35
OAPP = 10.0                                       # L/s per person
CP, DT, VCHW, TTOP, AP, WMIN = 4.187, 8.0, 3.0, 6.7, 1.2, 3.3
REJ, COP, HRS, MK = 1.25, 5.5, 4000, 2.0
ETA = 0.70


def pws(T): return 0.61094 * math.exp(17.625 * T / (T + 243.04))
def W(T, rh, P=101.325): pw = rh * pws(T); return 0.62198 * pw / (P - pw)
def enth(T, w): return 1.006 * T + w * (2501 + 1.86 * T)
def specvol(T, w): return 0.287 * (T + 273.15) * (1 + 1.6078 * w) / 101.325


def model(H, Fh, S, Tp, Den, PN, Pf, Tw, Ts, RH, I, U, Eb):
    r = {}
    nf = math.floor(H / Fh + 0.5); r['floors'] = nf
    hs = H / nf
    side = [S * (1 - (1 - Tp) * ((i + 0.5) * hs) / H) for i in range(nf)]
    r['gfa'] = sum(s * s for s in side)
    fac = sum(4 * s * hs for s in side)
    r['aAvg'] = r['gfa'] / nf
    r['facRatio'] = fac / r['gfa']
    r['top'] = S * Tp
    r['occ'] = r['gfa'] * NET / Den
    # pressure zoning
    Zd = max(1, PN - PMIN) / BARM; Zf = Pf / BARM; Zc = PN / BARM; Zt = (PMAX - PMIN) / BARM
    r.update(Zd=Zd, Zf=Zf, Zc=Zc, Zt=Zt)
    gov = min(Zd, Zf, Zc)
    r['govern'] = gov
    r['governBy'] = 'fire standpipe' if gov == Zf else ('domestic riser' if gov == Zd else 'chilled water')
    nz = math.ceil(H / gov - 1e-9)
    nopt = max(1, math.floor(nf * math.sqrt(KRISER / (2 * r['aAvg'])) + 0.5))
    N = max(nz, nopt)
    r.update(mechZone=nz, mechOpt=nopt, mechN=N)
    Hz = H / N; r['Hz'] = Hz
    r['mechPct'] = 100 * (N * r['aAvg'] + KRISER * nf * nf / (2 * N)) / r['gfa']

    def sysz(Z):
        step = max(1, math.floor(Z / Hz + 1e-9))
        return step, math.ceil(N / step - 1e-9), math.ceil(H / Z - 1e-9)
    r['domStep'], r['domZones'], r['domIdeal'] = sysz(Zd)
    r['fireStep'], r['fireZones'], r['fireIdeal'] = sysz(Zf)
    r['chwStep'], r['chwStages'], r['chwIdeal'] = sysz(Zc)
    r['prvGroups'] = math.ceil(H / Zt - 1e-9)
    # stack, both seasons
    gw = KST * (1 / (Tw + K0) - 1 / (TIW + K0))
    gs = KST * (1 / (TIS + K0) - 1 / (Ts + K0))
    r['gw'], r['gs'] = gw, gs
    g = max(abs(gw), abs(gs)); r['season'] = 'summer' if abs(gs) > abs(gw) else 'winter'
    r['dpW'], r['dpS'] = abs(gw) * H, abs(gs) * H
    r['doorOne'] = FDC + KDOOR * g * H / 2
    r['doorComp'] = FDC + KDOOR * g * Hz / 2
    # outdoor air
    wo = W(Ts, RH / 100); ho = enth(Ts, wo)
    wr = W(24, 0.5); hr = enth(24, wr)
    ws = W(12, 1.0)
    qoa = r['occ'] * OAPP / 1000
    m = qoa / specvol(Ts, wo)
    r['qoa'] = qoa
    r['ho'], r['hr'] = ho, hr
    r['oaMW'] = m * max(0, ho - hr) / 1000
    r['condD'] = m * max(0, wo - ws) * 86.4          # m3/day (1 kg/s = 86.4 m3/day)
    # cooling
    envW = r['facRatio'] * (U * max(0, Ts - TIS) + SHGC * SOLAR * SUNLIT)
    r['envW'] = envW
    div = 0.55 + 0.45 / math.sqrt(max(nf / 4, 1)); r['div'] = div
    r['connMW'] = (envW + I) * r['gfa'] / 1e6 + r['oaMW']
    r['envMW'] = envW * r['gfa'] * div / 1e6
    r['intMW'] = I * r['gfa'] * div / 1e6
    r['coolMW'] = r['envMW'] + r['intMW'] + r['oaMW']
    r['coolWm2'] = r['coolMW'] * 1e6 / r['gfa']
    # chilled water
    qc = r['coolMW'] * 1000 / (CP * DT)
    r['chwQ'] = qc
    r['chwD'] = 1000 * math.sqrt(4 * (qc / 1000) / (math.pi * VCHW))
    r['chwStatic'] = H * BARM
    r['perPlant'] = math.floor((TTOP - WMIN) / AP + 1e-9) + 1
    r['plants'] = math.ceil(r['chwStages'] / r['perPlant'] - 1e-9)
    r['tCascade'] = TTOP - (r['chwStages'] - 1) * AP
    # air
    fpp = nf / N; r['fpp'] = fpp
    airQ = fpp * r['aAvg'] * QAIR / 1000
    r['riserCentral'] = RF * airQ / VDUCT
    r['oaFrac'] = qoa / (r['gfa'] * QAIR / 1000)
    r['riserDoas'] = RF * airQ * r['oaFrac'] / (VDUCT * 0.667)
    # heat rejection and water
    r['rejMW'] = r['coolMW'] * REJ
    mkH = MK * r['rejMW']; r['mkD'] = mkH * 24; r['mkY'] = mkH * HRS
    r['condPct'] = 100 * r['condD'] / r['mkD']
    r['waterGWh'] = r['mkY'] * Eb / 1e6
    # domestic
    fx = r['occ'] * 0.35; p = 0.02; qf = 0.15
    r['domQ'] = fx * p * qf + 1.96 * qf * math.sqrt(fx * p * (1 - p))
    r['domDay'] = r['occ'] * 0.22
    r['eTop'] = H / (367 * ETA)
    r['eAvg'] = (H / 2 + 30) / (367 * ETA)
    r['tapTop'] = Eb + r['eTop']
    r['domGWh'] = r['domDay'] * 365 * r['eAvg'] / 1e6
    # lifts
    r['lifts'] = max(2, math.ceil(r['occ'] / 400))
    r['liftKW'] = r['lifts'] * 150 * 0.20 * 0.45
    # energy
    r['chillerGWh'] = r['coolMW'] / COP * HRS / 1000
    r['fanGWh'] = airQ * N * 1200 / 1000 / 0.65 * HRS / 1e6
    r['liftGWh'] = r['liftKW'] * HRS / 1e6 * 2.2
    peq = max(0, I - 75 * r['occ'] / r['gfa'])
    r['plugGWh'] = peq * r['gfa'] * HRS / 1e9
    r['totalGWh'] = r['chillerGWh'] + r['fanGWh'] + r['plugGWh'] + r['domGWh'] + r['liftGWh']
    r['eui'] = r['totalGWh'] * 1e6 / r['gfa']
    r['waterPct'] = 100 * r['waterGWh'] / r['chillerGWh']
    return r


PRE = {
    'tower':  dict(H=1006, Fh=4.0, S=56, Tp=0.64, Den=18, PN=16, Pf=12, Tw=5,  Ts=46, RH=10, I=35, U=1.8, Eb=7.0),
    'coast':  dict(H=1006, Fh=4.0, S=56, Tp=0.64, Den=18, PN=16, Pf=12, Tw=14, Ts=43, RH=45, I=35, U=1.8, Eb=3.7),
    'super':  dict(H=380,  Fh=3.9, S=52, Tp=0.80, Den=12, PN=16, Pf=12, Tw=14, Ts=43, RH=45, I=45, U=1.6, Eb=3.7),
    'res':    dict(H=300,  Fh=3.2, S=28, Tp=1.00, Den=35, PN=16, Pf=12, Tw=14, Ts=43, RH=45, I=22, U=2.2, Eb=3.7),
}

if __name__ == '__main__':
    out = {}
    for k, p in PRE.items():
        r = model(**p); out[k] = r
        print('==', k)
        for kk in ['floors', 'gfa', 'top', 'occ', 'governBy', 'govern', 'mechZone', 'mechOpt', 'mechN', 'Hz', 'mechPct',
                   'domZones', 'domIdeal', 'fireZones', 'chwStages', 'chwIdeal', 'prvGroups', 'season', 'dpW', 'dpS',
                   'doorOne', 'doorComp', 'qoa', 'ho', 'hr', 'oaMW', 'condD', 'envW', 'div', 'connMW', 'envMW', 'intMW',
                   'coolMW', 'coolWm2', 'chwQ', 'chwD', 'perPlant', 'plants', 'tCascade', 'riserCentral', 'oaFrac',
                   'riserDoas', 'rejMW', 'mkD', 'condPct', 'waterGWh', 'eTop', 'tapTop', 'domGWh', 'lifts',
                   'chillerGWh', 'fanGWh', 'plugGWh', 'liftGWh', 'domGWh', 'totalGWh', 'eui', 'waterPct']:
            v = r[kk]
            print(f'  {kk:13s}', round(v, 3) if isinstance(v, float) else v)
    json.dump(out, open(__file__.replace('.py', '.json'), 'w'), indent=1)
