"""Independent check for the control valve article (rewrite of control-valve-transients-hammer):
the reference main at 0.60 m3/s, with the FCV at the reservoir inlet LOCKED at its steady opening (a two-way
orifice into the 44.8 m reservoir passing 0.60 m3/s with the steady 16 m drop), the series vessel at the pump end
and the station stopping at once (net_moc, as s16)."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net_moc as NM
g = 9.81
def Rk(K, dn=0.4): return K/(2*g*(math.pi*dn*dn/4)**2)
Rm = 40.2/0.49/12000
Q = 0.60; hR = 44.8
def run(T=150, close=None):
    hE = hR + 0.0
    k = (100 - 80)/0.49; hP = 5 + 100 - k*Q*Q          # pump curve at 0.60 m3/s
    hE = hP - Rm*12000*Q*Q
    net = NM.Net(100/1050)
    net.pipe('m', 'P', 'E', 12000, 1050, 0.8, Q, hP, hE, R=Rm)
    v = dict(V0=3.5, n=1.2, Rout=Rk(2.0), Rin=Rk(10.0))
    net.node('P', kind='junc', vessel=v); net.node('E', kind='junc', demand=('orifice2', Q, hR) + ((lambda t: max(0.0, 1 - max(0.0, t - 1.0)/close),) if close else ()))
    r = NM.run(net, T, record=[('m', 0), ('m', net.pipes['m'].n), 'E:q_now'], stride=4)
    p = net.pipes['m']
    if close:
        return dict(close=close, line_min=round(float(p.Hmin.min()), 2), x_min=float(p.x[int(p.Hmin.argmin())]) if hasattr(p, 'x') else int(p.Hmin.argmin()), end_min=round(float(p.Hmin[-1]), 2), line_max=round(float(p.Hmax.max()), 2), gas_max=round(v['Vmax'], 2))
    return dict(hP=round(hP, 2), hE=round(hE, 2), line_min=round(float(p.Hmin.min()), 2), line_max=round(float(p.Hmax.max()), 2),
                gas_max=round(v['Vmax'], 2), q_min=round(min(r['hist']['E:q_now']), 3))
if __name__ == '__main__':
    print(run())
    print(run(close=60))
    print(run(close=120))
