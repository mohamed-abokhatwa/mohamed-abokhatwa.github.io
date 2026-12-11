"""Independent check for the boundary conditions article (rewrite of boundary-conditions-reservoir-tank):
the reference main (12 km DN800, a = 1,050 m/s, 0.70 m3/s, 85.0 m at the pump, 44.8 m at the end) with the series
vessel at the pump, the station stopping at once, and five downstream ends (net_moc)."""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net_moc as NM
g = 9.81
def Rk(K, dn=0.4): return K/(2*g*(math.pi*dn*dn/4)**2)
Rm = 40.2/0.49/12000
def run(end, T=150):
    Q = 0.70; hE = 44.8
    if end == 'oneway': hE = 44.8 + 1.0*(Q/(math.pi*0.16))**2/(2*g)     # check valve, K = 1, into the 44.8 m reservoir
    hP = hE + Rm*12000*Q*Q
    net = NM.Net(100/1050)
    net.pipe('m', 'P', 'E', 12000, 1050, 0.8, Q, hP, hE, R=Rm)
    v = dict(V0=3.5, n=1.2, Rout=Rk(2.0), Rin=Rk(10.0)); net.node('P', kind='junc', vessel=v)
    tk = None
    if end == 'res': net.node('E', kind='res', H=hE)
    elif end == 'demand': net.node('E', kind='junc', demand=('fixed', Q))
    elif end == 'oneway': net.node('E', kind='junc', demand=('oneway', Q, 44.8))
    else:
        tk = dict(A=math.pi*end**2/4, H=hE); net.node('E', kind='junc', demand=('fixed', Q), tank=tk)
    NM.run(net, T)
    p = net.pipes['m']
    return dict(end=end, max=round(float(p.Hmax.max()), 1), min=round(float(p.Hmin.min()), 1), end_min=round(float(p.Hmin[-1]), 2),
                gas=round(v['Vmax'], 2), level_min=round(tk['Hmin'], 2) if tk else None)
if __name__ == '__main__':
    for e in ('res', 'demand', 30, 10, 5, 'oneway'): print(run(e))
