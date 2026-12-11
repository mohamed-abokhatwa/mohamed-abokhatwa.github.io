"""Daily operation article, independent check: clean-room MOC (indep_moc) on the town supply rising main
(3 km DN300 ductile iron, a = 1,080 m/s, PS-D at 100 m, high point 128 m at 1.6 km, tank floor 150 m) with the
6 m3 vessel (3 m3 gas) at the pumps. Instant stop of the running pumps from four operating states read from the
SurgeSpace extended-period run. Writes daily_check.json."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import indep_moc as IM
r2 = lambda x: round(float(x), 2)
# state: (flow m3/s, steady pressure head at PS-D m, tank level m) from SurgeSpace's steady solution
STATES = {'one pump, tank 2.0 m': (0.06988, 60.63, 2.0), 'one pump, tank 5.5 m': (0.06544, 63.11, 5.5),
          'two pumps, tank 1.2 m': (0.10428, 69.81, 1.2), 'two pumps, tank 4.5 m': (0.09842, 71.15, 4.5)}
out = {}
for k, (q, p0, lv) in STATES.items():
    for N in (60, 120, 240):
        L = IM.Line(L=3000.0, D=0.3, a=1080.0, N=N, Q0=q, H_up=100 + p0, H_dn=150 + lv)
        L.z = np.interp(L.x, [0, 1600, 3000], [100, 128, 150])
        bc = IM.VesselBC(V0=3.0, Vtot=6.0, Kout=0.5, Kin=2.5, Dc=0.2)
        r = IM.simulate(L, bc, t_end=120.0)
        hp = L.node_at(1600) if (1600 / L.dx).is_integer() else int(round(1600 / L.dx))
        o = dict(psd_max=r2(r['pmax'][0]), psd_min=r2(r['pmin'][0]), hp_min=r2(r['pmin'][hp]), line_max=r2(r['pmax'].max()), cav_L=round(r['cav_total_max'] * 1000, 2), gas_max=r2(getattr(bc, 'Vmax', 0)))
        out['%s N%d' % (k, N)] = o; print(k, N, o, flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'daily_check.json'), 'w'))
