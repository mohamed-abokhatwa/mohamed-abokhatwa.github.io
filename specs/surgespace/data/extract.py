"""Chart data for the rewritten and new surge articles, taken from SurgeSpace runs
(specs/surgespace/data/results/*.json, written by scripts/surgespace_run.ts) and checked against the
independent solvers in specs/surge_data. usage: python3 extract.py [name ...]  -> data/<name>.json"""
import json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'surge_data'))
R = lambda n: json.load(open(os.path.join(HERE, 'results', n + '.json')))
W = lambda n, d: json.dump(d, open(os.path.join(HERE, n + '.json'), 'w'), separators=(',', ':'))

def check_valve():
    import check_valve_ode as ode
    d = R('check-valve-data'); A4 = math.pi * 0.4 ** 2 / 4
    rows = {r['load'] + ':' + r['valve']: r for r in d['tables'][-1]}
    cases = {}
    for c in d['captures']:
        load, valve = c['label'].split(':')
        T = c['t']; f = c['pumps']['PU-1']['flow']; ps = c['nodes']['PS']
        t_end = 60 if load == 'all' else 4.0
        k = [i for i, t in enumerate(T) if t <= t_end]
        # header jump at the first slam: the largest rise between successive samples after reversal
        kr = next((i for i in range(1, len(f)) if f[i] < 0), None)
        jump = 0.0
        sl = (c['summary'].get('slams') or [])
        if sl:
            ts = sl[0]['time_s']; i0 = max(i for i, t in enumerate(T) if t <= ts - 0.019)
            jump = max(ps[i0:i0 + 8]) - min(ps[i0 - 2:i0 + 2])
        step = 1 if load != 'all' else 1
        cases[c['label']] = dict(t=[T[i] for i in k][::step], v=[round(f[i] / 1000 / A4, 3) for i in k][::step], ps=[ps[i] for i in k][::step],
                                 vr=round(rows[c['label']]['vr_close'] or 0, 3), jump=round(jump, 1), t_rev=rows[c['label']]['t_rev'], decel=rows[c['label']]['decel'],
                                 line_min=rows[c['label']]['min_m'], line_max=rows[c['label']]['max_m'])
    h = ode.run(1e-4); t, q, H, w = h[-1]
    j = max(0, len(h) - 1 - 1000); dec = (h[j][1] - h[-1][1]) / (h[-1][0] - h[j][0]) / A4
    q2 = math.sqrt((ode.Hs + ode.Hsh - H) / ode.k); Y = 1 / ode.B + 2 / (2 * ode.k * q2)
    check = dict(t_rev=round(t, 3), decel=round(dec, 2), header=round(H, 2), jump_per_mps=round(A4 / Y, 2))
    W('check-valve', dict(cases=cases, ode=check))
    for lbl in ('one:swing', 'one:tilting', 'one:nozzle'):
        c = cases[lbl]; print(lbl, 'V_R', c['vr'], 'jump', c['jump'], 'hand', round(c['vr'] * check['jump_per_mps'], 1))
    print('ode', check)

def air_plan():
    d = R('air-plan-data'); rg = R('air-plan-range')['tables'][-1]
    plan = json.loads(next(l for l in d['output'] if l.startswith('PLAN '))[5:])
    keep = ['As built: one air valve at the high point', 'No air valves', 'M51 plan, double air valves', 'M51 plan, three-stage anti-slam',
            'M51 plan, admit freely, release through DN25', 'High point only, admit freely, release through DN25', 'Vessel 30 m³ at the pump, the one high-point valve']
    rows = {r['case']: r for r in d['tables'][-1]}
    cases = []
    for c in d['captures']:
        if c['label'] not in keep: continue
        p = c['profile']; n = len(p['s']); step = max(1, n // 400)
        lo = [r['max_m'] for r in rg if r['case'] == c['label']] + [rows[c['label']]['max_m']]
        hp_air = c['airValves'].get('HP2600', {}).get('air')
        k = [i for i, t in enumerate(c['t']) if t <= 60]
        cases.append(dict(label=c['label'], s=p['s'][::step], z=p['z'][::step], h0=p['h_steady'][::step], hx=p['h_max'][::step], hn=p['h_min'][::step],
                          t=[c['t'][i] for i in k], psd=[c['nodes']['PS-D'][i] for i in k], hp=[c['nodes']['HP2600'][i] for i in k],
                          air=[hp_air[i] for i in k] if hp_air else None, max=rows[c['label']]['max_m'], rmin=min(lo), rmax=max(lo),
                          min=rows[c['label']]['min_m'], cav=rows[c['label']]['cavity_l'], air_m3=rows[c['label']]['air_m3'],
                          nval=rows[c['label']]['valves'], slams=rows[c['label']]['av_slams'], worst=rows[c['label']]['worst_slam_m'],
                          valves=list(c['airValves'].keys())))
    W('air-plan', dict(plan=plan, cases=cases))
    for c in cases: print('%-55s max %5.1f range %5.1f-%5.1f min %5.1f cav %5d air %5.2f slams %d worst %.1f' % (c['label'], c['max'], c['rmin'], c['rmax'], c['min'], c['cav'], c['air_m3'], c['slams'], c['worst']))

def control_valves():
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'surge_data'))
    import fcv_check
    d = R('fcv-data'); rows = {r['case']: r for r in d['tables'][-1]}
    keep = ['FCV locked at its steady opening', 'FCV acting, 3 s response', 'FCV acting, 1 s response', 'FCV closes over 60 s on power failure', 'FCV closes over 120 s on power failure']
    cases = []
    for c in d['captures']:
        if c['label'] not in keep: continue
        v = list(c['valves'].values())[0]; st = 2
        cases.append(dict(label=c['label'], t=c['t'][::st], m0=c['nodes']['M0'][::st], e12=c['nodes']['E12'][::st], open=v['opening'][::st], q=v['flow'][::st],
                          gas=c['vessels']['M0']['gas'][::st], max=rows[c['label']]['max_m'], min=rows[c['label']]['min_m'], e12_min=rows[c['label']]['e12_min'], gas_max=round(rows[c['label']]['gas_max'], 2)))
    import prv_check
    pd = R('prv-data'); prv = pd['tables'][-1]
    pk = ['5 s closure, PRV locked at its steady opening', '60 s closure, PRV locked', '60 s closure, PRV acting, 1 s response',
          'Two-stage 30 s to 5 %, then 270 s, PRV locked', 'Two-stage 30 s to 5 %, then 270 s, PRV acting, 3 s', '60 s closure, PRV acting 3 s, relief valve DN150 at the zone valve, 70 m']
    pc = []
    for c in pd['captures']:
        if c['label'] not in pk: continue
        T = c['t']; idx = [i for i in range(len(T)) if (T[i] <= 150 and i % 2 == 0) or (T[i] > 150 and i % 8 == 0)]
        pv = c['valves']['PRV-1']; zv = c['valves']['V-1']; row = next(r for r in prv if r['case'] == c['label'])
        pc.append(dict(label=c['label'], t=[T[i] for i in idx], U=[c['nodes']['U'][i] for i in idx], D=[c['nodes']['D'][i] for i in idx], Z=[c['nodes']['Z'][i] for i in idx],
                       prv=[round(pv['opening'][i], 3) for i in idx], zv=[round(zv['opening'][i], 3) for i in idx], q=[round(pv['flow'][i]) for i in idx],
                       u_max=row['u_max'], z_max=max(row['z_max'], row['d_max']), line_max=row['line_max'], at=row['at']))
    pcheck = dict(s5=prv_check.run([(0, 1), (5, 0)]), s60=prv_check.run([(0, 1), (60, 0)]), two=prv_check.run([(0, 1), (30, 0.05), (300, 0)], T=400))
    nm = fcv_check.run(); nm60 = fcv_check.run(close=60); nm120 = fcv_check.run(close=120)
    W('control-valves', dict(fcv=cases, all=[{k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()} for r in d['tables'][-1]], prv=prv, prvh=pc,
                             netmoc=nm, netmoc60=nm60, netmoc120=nm120, prvcheck=pcheck))
    for c in pc: print('%-70s u %6.1f zone %6.1f' % (c['label'], c['u_max'], c['z_max']))
    print('prv check', pcheck); print('net_moc close', nm60, nm120)
    for c in cases: print('%-45s max %6.1f min %6.1f e12min %6.1f gas %5.2f' % (c['label'], c['max'], c['min'], c['e12_min'], c['gas_max']))
    print('net_moc locked', nm)

def boundaries():
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'surge_data'))
    import bnd_check
    d = R('bnd-data'); rows = {r['case']: r for r in d['tables'][-1]}
    rng = R('bnd-range')['tables'][-1]
    chk = {str(e): bnd_check.run(e) for e in ('res', 'demand', 30, 10, 5, 'oneway')}
    keys = ['res', 'demand', '30', '10', '5', 'oneway']
    cases = []
    for c, k in zip(d['captures'], keys):
        r = rows[c['label']]; p = c['profile']; n = len(p['s']); step = max(1, n // 300)
        tk = c['tanks'].get('END') if c.get('tanks') else None
        cases.append(dict(label=c['label'], key=k, s=p['s'][::step], h0=p['h_steady'][::step], hx=p['h_max'][::step], hn=p['h_min'][::step],
                          t=c['t'][::2], m0=c['nodes']['M0'][::2], end=c['nodes']['END'][::2], level=[round(x, 3) for x in tk['level'][::2]] if tk else None,
                          max=r['max_m'], min=r['min_m'], at=r['at'], end_min=r['end_min'], gas=round(r['gas_max'], 2),
                          level_min=r['level_min'], cav=r.get('cav') or 0, check=chk[k]))
    W('boundaries', dict(cases=cases, range=rng))
    for c in cases: print('%-45s max %6.1f min %6.1f end %6.2f lvl %s cav %s | check %s' % (c['label'], c['max'], c['min'], c['end_min'], c['level_min'], c['cav'], c['check']))

def scada():
    d = R('scada-data'); rows = d['tables'][-1]
    c = d['captures'][0]; t = c['t']; dt = round(t[1] - t[0], 4)
    out = dict(dt=dt, t=t, nodes={}, methods={}, air=[r for r in rows if r['case'].startswith('Vessel air')],
               instant=[r for r in rows if r['case'].startswith('Station stops at once')])
    M = [('logger', 'Transient logger, 10 samples/s', 0.1, 'inst'), ('poll1', 'SCADA poll every 1 s', 1, 'inst'),
         ('avg1', 'Historian 1 s average', 1, 'avg'), ('poll10', 'SCADA poll every 10 s', 10, 'inst'),
         ('avg60', 'Historian 1 min average', 60, 'avg'), ('rbe', 'Report by exception, 0.5 bar deadband', 1, 'rbe')]
    for node, nm in (('M0', 'pump'), ('J-1', 'mid')):
        y = c['nodes'][node]; out['nodes'][nm] = y
        for key, lab, P, kind in M:
            k = max(1, int(round(P / dt))); res = []
            for off in range(0, k, max(1, k // 10)):
                if kind == 'inst': ts = t[off::k]; ys = y[off::k]
                elif kind == 'avg':
                    ts = [t[min(i + k - 1, len(t) - 1)] for i in range(0, len(y), k)]; ys = [sum(y[i:i + k]) / len(y[i:i + k]) for i in range(0, len(y), k)]
                else:
                    last = y[0]; ts = [t[0]]; ys = [last]
                    for i in range(0, len(y), k):
                        if abs(y[i] - last) >= 5.1: last = y[i]; ts.append(t[i]); ys.append(y[i])
                res.append((max(ys), min(ys), ts, ys))
                if kind == 'rbe': break
            mx = [r[0] for r in res]; mn = [r[1] for r in res]
            out['methods'].setdefault(key, dict(label=lab))[nm] = dict(max_lo=round(min(mx), 1), max_hi=round(max(mx), 1), min_lo=round(min(mn), 1), min_hi=round(max(mn), 1),
                                                                        t=[round(x, 2) for x in res[0][2]], y=[round(x, 2) for x in res[0][3]], n=len(res[0][3]))
    W('scada', out)
    for k, v in out['methods'].items(): print('%-42s pump %s-%s / %s-%s   mid %s-%s / %s-%s  n=%d' % (v['label'], v['pump']['max_lo'], v['pump']['max_hi'], v['pump']['min_lo'], v['pump']['min_hi'], v['mid']['max_lo'], v['mid']['max_hi'], v['mid']['min_lo'], v['mid']['min_hi'], v['pump']['n']))
    print('true pump', max(out['nodes']['pump']), min(out['nodes']['pump']), 'mid', max(out['nodes']['mid']), min(out['nodes']['mid']))

if __name__ == '__main__':
    for n in (sys.argv[1:] or ['check_valve']): globals()[n.replace('-', '_')]()
