"""Your-pipeline part flow: reference for yourpipe-vsd.js (check_vsd.py compares the two).

One pump (the duty pump of steady_ref) delivering a reduced flow Qt three ways:
  throttle : full speed, a valve burns the surplus head; pump head H0 - K Qt^2, efficiency at Qt on the full-speed curve
  drive    : speed ratio r from r^2 H0 - K Qt^2 = Hsys(Qt) (affinity: the parabolic curve scales exactly), efficiency at
             the matching point Qt / r, drive efficiency 0.97
  on/off   : full speed at the duty point, for a fraction Qt / Q1 of the time, with storage to cover the rest
Pump efficiency eta_bep (2x - x^2), motor 0.95. Below the minimum speed the drive cannot lift the static head at all."""
import math
import steady_ref as S

G, RHO, ETA_M, ETA_D = S.G, S.RHO, S.ETA_M, 0.97


def strategies(P, frac):
    c1 = S.case(P, 1); Q1 = c1['Q']; Qt = frac * Q1
    K = (P['h_shut'] - P['h_duty']) / P['q_duty'] ** 2; H0 = P['h_shut']
    hs = S.system_head(P, Qt)
    # throttle
    Hp = H0 - K * Qt * Qt; e_t = S.eff(P, Qt)
    thr = dict(H=Hp, eta=e_t, kwh=RHO * G * Qt * Hp / e_t / ETA_M / (Qt * 3.6e6), burnt=Hp - hs)
    # drive
    r = math.sqrt((hs + K * Qt * Qt) / H0); e_d = S.eff(P, Qt / r)
    drv = dict(r=r, rpm=r * P.get('rpm', 1480.0), eta=e_d, H=hs, kwh=RHO * G * Qt * hs / e_d / ETA_M / ETA_D / (Qt * 3.6e6))
    onf = dict(kwh=c1['kwh_m3'], share=frac)
    r_min = math.sqrt((P['h_res'] - P['h_sump']) / H0)
    return dict(Q1=Q1, Qt=Qt, throttle=thr, drive=drv, onoff=onf, r_min=r_min)


def curves(P, fracs):
    return [strategies(P, f) for f in fracs]


if __name__ == '__main__':
    for f in (1.0, 0.8, 0.6, 0.4):
        s = strategies(S.DEFAULT, f)
        print('%.0f %%: throttle %.3f (eta %.2f, burns %.1f m)  drive %.3f (r %.2f, eta %.2f)  on/off %.3f kWh/m3' % (
            f * 100, s['throttle']['kwh'], s['throttle']['eta'], s['throttle']['burnt'], s['drive']['kwh'], s['drive']['r'], s['drive']['eta'], s['onoff']['kwh']))
    print('min speed', round(s['r_min'], 3))
