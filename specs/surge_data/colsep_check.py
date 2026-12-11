"""Column separation on the reference main, independent check (clean-room DVCM and DGCM, quasi-steady friction).
Writes colsep_check.json: grid sensitivity of the collapse peak, gas fraction, and the no-cavity (linear) run."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import indep_moc as IM, dgcm as DG
r2 = lambda x: round(float(x), 2)
out = dict(grid=[], gas=[], hist={})
for N in (30, 60, 120, 240, 480):
    r = IM.simulate(IM.Line(N=N), IM.StoppedPumpBC(), t_end=150.0)
    d = DG.dgcm(IM.Line(N=N), IM.StoppedPumpBC(), t_end=150.0, alpha0=1e-7)
    i = int(np.argmax(r['pmax']))
    out['grid'].append(dict(N=N, dt=round(12000 / N / 1050, 4), dvcm_max=r2(r['pmax'].max()), at_m=round(i * 12000 / N), t_max=r2(r['tmax'][i]),
                            dvcm_min=r2(r['pmin'].min()), cav_total_L=round(r['cav_total_max'] * 1000), dgcm_max=r2(d['lmax'])))
    print(out['grid'][-1], flush=True)
for a in (1e-8, 1e-7, 1e-6, 1e-5, 1e-4):
    d = DG.dgcm(IM.Line(N=120), IM.StoppedPumpBC(), t_end=150.0, alpha0=a)
    out['gas'].append(dict(alpha=a, dgcm_max=r2(d['lmax']), dgcm_min=r2(d['lmin']), vmax_free_gas_L=round(d['vmax_free_gas'] * 1000)))
    print(out['gas'][-1], flush=True)
r = IM.simulate(IM.Line(N=120), IM.StoppedPumpBC(), t_end=150.0)
dt = 12000 / 120 / 1050
out['hist']['dvcm'] = dict(dt=dt, p0=[r2(x) for x in r['node0_p'][::8]])
pv = IM.P_VAP; IM.P_VAP = -1e9
r = IM.simulate(IM.Line(N=120), IM.StoppedPumpBC(), t_end=150.0)
IM.P_VAP = pv
out['linear'] = dict(max=r2(r['pmax'].max()), min=r2(r['pmin'].min()), t_max=r2(r['tmax'][int(np.argmax(r['pmax']))]))
out['hist']['linear'] = dict(dt=dt, p0=[r2(x) for x in r['node0_p'][::8]])
print(out['linear'])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'colsep_check.json'), 'w'))
