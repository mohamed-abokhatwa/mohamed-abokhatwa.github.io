"""Your-pipeline materials: reference for yourpipe-mat.js (check_mat.py compares the two).

The reader's main at its duty flow, rebuilt in five materials of the same nominal size. Bore: DN for ductile iron, steel
and GRP; 0.93 DN for PVC-O and 0.882 DN for PE100 SDR17, which are sized on the outside diameter. Wave speed and new
roughness are typical; `age` mm is added to every roughness for the pipe in service.
With match=True every material gets the same bore (the plastic pipes one outside size up).
Joukowsky head a v / g is the most a sudden stop can add; pump head = static + friction + two valves of k 0.2."""
import math
import steady_ref as S

G, RHO = S.G, S.RHO
MATS = [('di', 'Ductile iron, cement lined', 1050.0, 0.1, 1.0), ('steel', 'Steel, epoxy lined', 1000.0, 0.05, 1.0), ('grp', 'GRP', 450.0, 0.03, 1.0),
        ('pvco', 'PVC-O', 350.0, 0.01, 0.93), ('pe', 'PE100 SDR17', 300.0, 0.01, 0.882)]


def compare(P, dn, age=0.0, tariff=0.08, hours=6000.0, match=False):
    Q = P['q_duty']; st = P['h_res'] - P['h_sump']; out = []
    for key, name, a, eps, f_id in MATS:
        D = dn / 1000.0 * (1.0 if match else f_id); A = math.pi * D * D / 4; v = Q / A; e = (eps + age) / 1000.0
        f = S.fric(Q, D, e); hf = f * P['L'] / D * v * v / (2 * G); hv = 2 * P['k_valve'] * v * v / (2 * G)
        H = st + hf + hv; kw = RHO * G * Q * H / (P['eta'] * S.ETA_M) / 1000.0
        out.append(dict(key=key, name=name, a=a, D=D, v=v, hf=hf, H=H, dH=a * v / G, kw=kw, kwh=kw / (Q * 3.6), cost=kw * hours * tariff))
    return out


if __name__ == '__main__':
    for r in compare(S.DEFAULT, 800, age=0.25):
        print('%-28s D %.3f v %.2f hf %5.1f H %5.1f  a v/g %5.0f  %4.0f kW  USD %7.0f' % (r['name'], r['D'], r['v'], r['hf'], r['H'], r['dH'], r['kw'], r['cost']))
