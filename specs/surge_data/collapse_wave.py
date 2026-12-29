"""Head line just after a cavity closes, for the column separation article (s20_colsep.py). Writes collapse_wave.json.
hill: the reference main with a 42 m hill at half way, power failure, water still drawn from the flooded sump
      (specs/yourpipe/moc_ref.py, vapour cavities). The pocket has water on both sides: the wave leaves both ways.
pump: the load case of the article, level main and station closed at once, vapour cavities (method of indep_moc.py).
      The pocket has water on one side only: the wave leaves one way.
Checked here: the jump against a dv / 2g and a dv / g, the travel of the front against a t, and a second grid."""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'yourpipe')]
import indep_moc as IM, moc_ref as MR
AR = math.pi * .8 ** 2 / 4; AW = 1050.; L = 12000.; TIMES = (1, 2, 4)
PROF = [(0, 0.), (5400, 10.), (6000, 42.), (6600, 10.), (12000, 10.)]

def hill(N):
    dt = L / N / AW; P = dict(MR.DEFAULT, prof=PROF); x = np.arange(N + 1) * L / N
    r = MR.run(P, dict(T=130, N=N, watch=list(range(N + 1)), hist_dt=dt, flows=N // 2)); z = np.interp(x, *zip(*PROF))
    return x, z, np.array(r['hist']['p']).T + z, np.array(r['hist']['t']), z + MR.HV, MR.G, (np.array(r['hist']['qu']) - np.array(r['hist']['qd'])) / AR

def pump(N):
    ln = IM.Line(N=N); dt, B, R = ln.dt, ln.B, ln.R; Hv = ln.z + IM.P_VAP; H = ln.H_steady.copy(); QU = np.full(N + 1, ln.Q0); QD = QU.copy(); c = np.zeros(N + 1); out = [H]; dv = [0.]
    for _ in range(int(150 / dt)):
        CP = np.empty(N + 1); CM = np.empty(N + 1); CP[1:] = H[:-1] + B * QD[:-1] - R * QD[:-1] * abs(QD[:-1]); CM[:-1] = H[1:] - B * QU[1:] + R * QU[1:] * abs(QU[1:]); CP[0] = CM[0]; CM[N] = 2 * ln.H_dn - CP[N]
        h = .5 * (CP + CM); q1 = (CP - Hv) / B; q2 = (Hv - CM) / B; q1[0] = 0.; ct = c + dt * (q2 - q1); k = ((c > 0) | (h < Hv)) & (ct > 0)
        qn = (CP - h) / B; qn[0] = 0.; H = np.where(k, Hv, h); QU = np.where(k, q1, qn); QD = np.where(k, q2, qn); c = np.where(k, ct, 0.); out.append(H); dv.append(-QD[0] / AR)
    return ln.x, ln.z, np.array(out), np.arange(len(out)) * dt, Hv, IM.G, np.array(dv)

def closing(H, t, hv, i, tmin):
    """first step at which the pocket at node i has closed for good for at least 3 s"""
    v = H[:, i] < hv[i] + .01; k = next(k for k in range(1, len(t)) if t[k] > tmin and v[k - 1] and not v[k] and not v[k:k + int(3 / (t[1] - t[0]))].any()); return k

if __name__ == '__main__':
    out = {}
    for name, fn, tmin, start in (('hill', hill, 20, 1.), ('pump', pump, 20, 0.)):
        res = {}
        for N in (240, 480):
            x, z, H, t, hv, g, dv = fn(N); i = N // 2 if name == 'hill' else 0; k = closing(H, t, hv, i, tmin); dt = t[1] - t[0]; b = H[k - 1]
            jump = H[k, i] - b[i]; fr = []
            for s in TIMES:
                j = k + round(s / dt); d = H[j] - b; hot = np.where(d > .5 * jump)[0]; hot = hot[(abs(x[hot] - x[i]) < 5500)]; fr.append((x[hot.min()] - x[i], x[hot.max()] - x[i]))
            want = AW * dv[k - 1] / g / (2 if name == 'hill' else 1); assert abs(want - jump) < .02 * jump, (want, jump)
            for s, (p, q) in zip(TIMES, fr): assert q == AW * s and p == (-AW * s if name == 'hill' else 0), (s, p, q)
            v0 = H[k:, 0] - z[0]; hit = round(6000 / AW / dt)
            pk = np.unravel_index((H - z)[k:].argmax(), H[k:].shape)
            res[N] = dict(closes=round(float(t[k] - start), 1), before=round(float(b[i] - z[i]), 1), after=round(float(H[k, i] - z[i]), 1), jump=round(float(jump), 1), dv=round(float(dv[k - 1]), 2), formula=round(float(want), 1), pump_before=round(float(v0[hit - 2]), 1), pump_after=round(float(v0[hit + 2]), 1), front=[[round(float(v)) for v in f] for f in fr], peak=round(float((H - z)[k:].max()), 1), peak_x=round(float(x[pk[1]])), peak_after=round(float(pk[0] * dt), 1), low=round(float((H - z).min()), 1))
            print(name, N, res[N])
            if N == 240: st = 2; keep = [b] + [H[k + round(s / dt)] for s in TIMES]; out[name] = dict(res[N], x=[round(float(v)) for v in x[::st]], z=[round(float(v), 1) for v in z[::st]], h=[[round(float(v), 1) for v in q[::st]] for q in keep])
    json.dump(out, open(os.path.join(HERE, 'collapse_wave.json'), 'w'), separators=(',', ':'))
