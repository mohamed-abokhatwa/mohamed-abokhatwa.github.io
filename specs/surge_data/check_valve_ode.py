"""Independent check of the parallel-pump trip in the check valve article (s20 rewrite of check-valve-hammer).
One of three equal pumps trips while two run on. Until the first reflection returns (2L/a = 22.9 s) the main
acts on the header as a fixed impedance B = a/(gA). Pump rundown: torque of a radial pump, T/T0 = w^2 (0.45 + 0.55 q/(q0 w)) (45 % of the duty power at zero flow).
Prints the time of flow reversal in the tripped pump, the deceleration of the flow at reversal (m/s^2 in a DN400
bore), and the header head; then the header jump when a reverse flow Qr is stopped at once."""
import math
g, rho = 9.81, 998.0
a, D = 1050.0, 0.80; A = math.pi*D*D/4; B = a/(g*A)
Hs, Hsh = 5.0, 100.0; Q0p = 0.2333; k = 20/Q0p**2; eta = 0.80
H0 = 85.06; Qm0 = 3*Q0p
I = 9.62; w0 = 1480*2*math.pi/60
A4 = math.pi*0.4**2/4

def header(w):
    """head at the header for pump-1 speed fraction w (forward flow only), by bisection"""
    def resid(H):
        d1 = Hs + Hsh*w*w - H; q1 = math.copysign(math.sqrt(abs(d1)/k), d1)
        q2 = math.sqrt(max(Hs + Hsh - H, 0)/k)
        return (q1 + 2*q2) - (Qm0 + (H - H0)/B), q1
    lo, hi = 0.0, 110.0
    for _ in range(100):
        m = 0.5*(lo+hi)
        if resid(m)[0] > 0: lo = m
        else: hi = m
    return 0.5*(lo+hi), resid(0.5*(lo+hi))[1]

def run(dt=1e-4):
    w, t = 1.0, 0.0; H, q1 = header(w); hist = [(t, q1, H, w)]
    T0 = rho*g*Q0p*80/eta/w0
    while q1 > 0 and t < 10:
        T = T0*w*w*(0.45 + 0.55*q1/(Q0p*w))
        w = max(w - T/(I*w0)*dt, 0.0); t += dt
        H, q1 = header(w); hist.append((t, q1, H, w))
    return hist

if __name__ == '__main__':
    h = run()
    t, q, H, w = h[-1]
    # deceleration just before reversal, over the last 0.02 s
    j = max(0, len(h) - 1 - 200)
    dec = (h[j][1] - h[-1][1])/(h[-1][0] - h[j][0])/A4
    print('reversal %.3f s after the trip, speed %.3f, header %.2f m, deceleration %.2f m/s2' % (t, w, H, dec))
    # header admittance when the tripped pump's reverse flow is stopped
    q2 = math.sqrt((Hs + Hsh - H)/k); Y = 1/B + 2/(2*k*q2)
    for vr in (0.27, 0.55, 1.29):
        print('stop V_R %.2f m/s (Q %.0f L/s): header jump %.1f m' % (vr, vr*A4*1000, vr*A4/Y))
