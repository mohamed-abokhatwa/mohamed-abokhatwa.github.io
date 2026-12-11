"""Drawings-to-model article, independent check: the rising main built from the long section (DN504 DI, a = 1128 m/s,
6.2 km, 301 L/s, head 99.4 m at the pumps, tank 78 m) with a vessel at the pumps after a two-pump trip; the pumps
stop at once behind their check valves (the data-sheet inertia of 11 kg m2 runs them down in about a second), so
the vessel feeds the line alone. indep_moc (clean-room DVCM, quasi-steady friction) with the profile replaced by the
long section. No air valves (SurgeSpace has the two on the drawings). Writes drawings_check.json."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import indep_moc as IM
LS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'surgespace', 'data', 'drawings.json')))['LS']
ch = [r[0] for r in LS]; zz = [r[2] for r in LS]
def line(N):
    L = IM.Line(L=6200.0, D=0.504, a=1128.0, N=N, Q0=0.30113, H_up=99.4, H_dn=78.0, profile='flat')
    L.z = np.interp(L.x, ch, zz); return L
out = {}
for V, gas in ((11.5, 5.75), (9.0, 3.15), (5.5, 1.92)):
    for N in (124, 248):
        r = IM.simulate(line(N), IM.VesselBC(V0=gas, Vtot=V, Kout=0.5, Kin=2.5, n=1.2, Dc=0.35), t_end=200.0)
        s = IM.env_summary(r); x = line(N).x
        pmin = np.array(r['Hmin']) - line(N).z if 'Hmin' in r else None
        k = int(np.argmin(pmin)) if pmin is not None else None
        out['V%.1f N%d' % (V, N)] = dict(summary=IM.jclean(s), min=None if k is None else round(float(pmin[k]), 2), at=None if k is None else float(x[k]))
        print(V, N, out['V%.1f N%d' % (V, N)], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drawings_check.json'), 'w'))
