"""Least-cost protection article, independent check: clean-room DVCM MOC (indep_moc) on the hilly reference main
(high points 30 m at 3 km and 38 m at 8 km), station stopped at once, with the vessels of the article.
Writes ga_check.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import indep_moc as IM
r2 = lambda x: round(float(x), 2)
def line(N=120):
    L = IM.Line(N=N); L.z = np.interp(L.x, [0, 3000, 5500, 8000, 12000], [0, 30, 12, 38, 25]); return L
cases = {
    'none': lambda: IM.StoppedPumpBC(),
    'ga 80/40': lambda: IM.VesselBC(V0=40.0, Vtot=80.0, Kout=0.5, Kin=2.5, Dc=0.517),
    'engineer 50/20': lambda: IM.VesselBC(V0=20.0, Vtot=50.0, Kout=2.0, Kin=10.0, Dc=0.4),
    'engineer 40/16': lambda: IM.VesselBC(V0=16.0, Vtot=40.0, Kout=2.0, Kin=10.0, Dc=0.4),
    'engineer 60/20': lambda: IM.VesselBC(V0=20.0, Vtot=60.0, Kout=2.0, Kin=10.0, Dc=0.4),
    'ga 60/30': lambda: IM.VesselBC(V0=30.0, Vtot=60.0, Kout=0.5, Kin=2.5, Dc=0.47),
}
out = {}
for k, f in cases.items():
    for N in (120, 240):
        bc = f(); r = IM.simulate(line(N), bc, t_end=150.0)
        o = dict(max=r2(r['pmax'].max()), min=r2(r['pmin'].min()), at_m=round(int(np.argmin(r['pmin'])) * 12000 / N), cav_L=round(r['cav_total_max'] * 1000),
                 emptied=bool(getattr(bc, 'emptied', False)), gas_max=r2(getattr(bc, 'Vmax', 0)))
        out['%s N%d' % (k, N)] = o; print(k, N, o, flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ga_check.json'), 'w'))
