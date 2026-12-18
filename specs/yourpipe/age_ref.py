"""Your-pipeline water age and chlorine: reference for yourpipe-age.js (check_age.py compares the two).

Plug flow along one bore. Travel time to station x at flow Q: t = x A / Q. When the pumps stop for `stop_h` hours a day,
the water in the line stands that long: the worst parcel arrives `stop_h` older.
Chlorine, first order: C = C0 exp(-k t), k = kb + 4 kw / D (bulk decay per day, wall decay velocity in m/day,
reaction-limited wall term). The lowest flow that still delivers `c_min` at the end, and the dose at the pump that would."""
import math
import steady_ref as S


def run(P, frac=1.0, c0=1.0, kb=0.5, kw=0.1, stop_h=0.0, c_min=0.2, n=60):
    Q1 = S.case(P, 1)['Q']; Q = frac * Q1; D, L = P['D'], P['L']; A = math.pi * D * D / 4
    k = kb + 4 * kw / D                                   # per day
    xs = [L * i / n for i in range(n + 1)]
    age = [x * A / Q / 3600 + stop_h for x in xs]          # hours
    c = [c0 * math.exp(-k * a / 24) for a in age]
    t_end = age[-1]
    # lowest flow fraction that keeps c_min at the end: c0 exp(-k (L A / Q / 3600 + stop) / 24) = c_min
    need_h = 24 * math.log(c0 / c_min) / k - stop_h       # hours of travel allowed
    frac_min = (L * A / 3600 / need_h) / Q1 if need_h > 0 else float('inf')
    dose = c_min * math.exp(k * t_end / 24)                # mg/L at the pump to deliver c_min
    return dict(Q=Q, k=k, x=xs, age=age, c=c, t_end=t_end, c_end=c[-1], frac_min=frac_min, dose=dose, vol=A * L)


if __name__ == '__main__':
    for f in (1.0, 0.5, 0.25, 0.1):
        r = run(S.DEFAULT, f, stop_h=8)
        print('%3.0f %%: age %.1f h, end %.2f mg/L, dose for 0.2 %.2f, min frac %.3f' % (f * 100, r['t_end'], r['c_end'], r['dose'], r['frac_min']))
