"""Independent check for the PRV zone case of the control valve article: reservoir 150 m, 5 km DN600 main,
PRV locked at its steady opening (an in-line orifice taking the 93.1 m drop), 2 km DN500 zone, zone valve
(linear in area) closing into a 43 m reservoir. Series MOC, quasi-steady Darcy friction, a = 1100 m/s."""
import math
g = 9.81; a = 1100.0
def colebrook(D, V, eps=0.1e-3, nu=1.0e-6):
    Re = V*D/nu; f = 0.02
    for _ in range(50): f = (-2*math.log10(eps/D/3.7 + 2.51/(Re*math.sqrt(f))))**-2
    return f
def run(curve, T=200.0, Q0=0.2947):
    pipes = [dict(L=5000.0, D=0.6), dict(L=2000.0, D=0.5)]
    dx = 100.0; dt = dx/a
    for p in pipes:
        p['A'] = math.pi*p['D']**2/4; p['N'] = int(p['L']/dx); p['B'] = a/(g*p['A'])
        V = Q0/p['A']; p['f'] = colebrook(p['D'], V); p['R'] = p['f']*dx/(2*g*p['D']*p['A']**2)
    m, z = pipes
    HU = 150 - m['R']*m['N']*Q0*Q0; HD = 50.0; HZ = HD - z['R']*z['N']*Q0*Q0
    m['H'] = [150 - m['R']*i*Q0*Q0 for i in range(m['N']+1)]; z['H'] = [HD - z['R']*i*Q0*Q0 for i in range(z['N']+1)]
    for p in pipes: p['Q'] = [Q0]*(p['N']+1)
    Cp = Q0/math.sqrt(HU - HD); Cz = Q0/math.sqrt(HZ - 43.0)
    def tau(t):
        for (t0, s0), (t1, s1) in zip(curve, curve[1:]):
            if t <= t1: return s0 + (s1 - s0)*max(0.0, t - t0)/(t1 - t0)
        return curve[-1][1]
    hmax = {'U': HU, 'D': HD, 'Z': HZ}; zmax_line = 0.0
    n = int(T/dt)
    for k in range(1, n+1):
        t = k*dt
        new = []
        for p in pipes:
            H, Q, B, R, N = p['H'], p['Q'], p['B'], p['R'], p['N']
            Hn = H[:]; Qn = Q[:]
            for i in range(1, N):
                CP = H[i-1] + B*Q[i-1] - R*Q[i-1]*abs(Q[i-1]); CM = H[i+1] - B*Q[i+1] + R*Q[i+1]*abs(Q[i+1])
                Hn[i] = 0.5*(CP + CM); Qn[i] = (CP - CM)/(2*B)
            new.append((Hn, Qn))
        (Hm, Qm), (Hz, Qz) = new
        # upstream reservoir
        CM = m['H'][1] - m['B']*m['Q'][1] + m['R']*m['Q'][1]*abs(m['Q'][1]); Hm[0] = 150.0; Qm[0] = (150.0 - CM)/m['B']
        # PRV (locked orifice) between main end and zone start
        CP = m['H'][-2] + m['B']*m['Q'][-2] - m['R']*m['Q'][-2]*abs(m['Q'][-2])
        CMz = z['H'][1] - z['B']*z['Q'][1] + z['R']*z['Q'][1]*abs(z['Q'][1])
        dC = CP - CMz; Bs = m['B'] + z['B']; s = 1.0 if dC >= 0 else -1.0
        # Q = s*Cp*sqrt(|dC| - Bs*|Q|)  ->  Q^2 + Cp^2*Bs*|Q| - Cp^2*|dC| = 0
        qa = (-Cp*Cp*Bs + math.sqrt((Cp*Cp*Bs)**2 + 4*Cp*Cp*abs(dC)))/2; q = s*qa
        Hm[-1] = CP - m['B']*q; Qm[-1] = q; Hz[0] = CMz + z['B']*q; Qz[0] = q
        # zone valve into the 43 m reservoir
        CPz = z['H'][-2] + z['B']*z['Q'][-2] - z['R']*z['Q'][-2]*abs(z['Q'][-2])
        c = Cz*tau(t - 1.0) if t > 1.0 else Cz
        dCz = CPz - 43.0; s = 1.0 if dCz >= 0 else -1.0
        qa = (-c*c*z['B'] + math.sqrt((c*c*z['B'])**2 + 4*c*c*abs(dCz)))/2 if c > 0 else 0.0
        q = s*qa; Hz[-1] = CPz - z['B']*q; Qz[-1] = q
        m['H'], m['Q'] = Hm, Qm; z['H'], z['Q'] = Hz, Qz
        hmax['U'] = max(hmax['U'], Hm[-1]); hmax['D'] = max(hmax['D'], Hz[0]); hmax['Z'] = max(hmax['Z'], Hz[-1])
        zmax_line = max(zmax_line, max(Hz))
    return dict(HU=round(HU, 2), HZ=round(HZ, 2), f=[round(p['f'], 4) for p in pipes], U=round(hmax['U'], 1), D=round(hmax['D'], 1), Z=round(hmax['Z'], 1), zone=round(zmax_line, 1))
if __name__ == '__main__':
    print('5 s   ', run([(0, 1), (5, 0)]))
    print('60 s  ', run([(0, 1), (60, 0)]))
    print('2-stg ', run([(0, 1), (30, 0.05), (300, 0)], T=400))
    V1 = 0.2947/(math.pi*0.09); V2 = 0.2947/(math.pi*0.0625)
    print('Joukowsky main %.1f m (V %.3f), zone %.1f m (V %.3f)' % (a*V1/g, V1, a*V2/g, V2))
