"""Tower riser article, independent check: clean-room DVCM MOC (indep_moc) on the transfer riser: 50 m of
horizontal header then 250 m vertical, DN200 steel, a = 1,300 m/s, 60.9 L/s, head 256.7 m at the pumps, tank
level 252 m at the top. Instant stop behind an ideal check valve, and the same with a 1 m3 vessel (0.5 m3 gas).
Writes riser_check.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import indep_moc as IM
r2 = lambda x: round(float(x), 2)
def line(N):
    L = IM.Line(L=300.0, D=0.2, a=1300.0, N=N, Q0=0.0609, H_up=256.7, H_dn=252.0)
    L.z = np.interp(L.x, [0, 50, 300], [0, 0, 250]); return L
out = {}
for k, f in {'instant stop': lambda: IM.StoppedPumpBC(), 'instant stop vessel 1 m3': lambda: IM.VesselBC(V0=0.5, Vtot=1.0, Kout=0.5, Kin=2.5, Dc=0.15),
             'instant stop vessel 0.5 m3': lambda: IM.VesselBC(V0=0.25, Vtot=0.5, Kout=0.5, Kin=2.5, Dc=0.15), 'instant stop vessel 2 m3': lambda: IM.VesselBC(V0=1.0, Vtot=2.0, Kout=0.5, Kin=2.5, Dc=0.15)}.items():
    for N in (60, 120, 240, 480):
        bc = f(); r = IM.simulate(line(N), bc, t_end=60.0)
        i = int(np.argmax(r['pmax'])); j = int(np.argmin(r['pmin']))
        o = dict(max=r2(r['pmax'].max()), at_m=round(i * 300 / N), t_max=r2(r['tmax'][i]), pump_max=r2(r['pmax'][0]), pump_min=r2(r['pmin'][0]), min=r2(r['pmin'].min()), min_at=round(j * 300 / N),
                 cav_L=round(r['cav_total_max'] * 1000, 1), gas_max=r2(getattr(bc, 'Vmax', 0)))
        out['%s N%d' % (k, N)] = o; print(k, N, o, flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'riser_check.json'), 'w'))
