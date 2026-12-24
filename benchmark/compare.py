"""Runs both solvers on problems 3 and 8 to 12 and prints how far apart they are."""
import sys, time, numpy as np, solver_a as A, solver_b as B
from problems import P
from multiprocessing import Pool
def job(a):
    t0 = time.time(); k, pid, n = a; r = (A if k == 'A' else B).run(pid, n); return a, r['t'], r['h'], (r['rec'][:, 1:3] if k == 'A' else r['st']), r['Q0'], time.time() - t0
if __name__ == '__main__':
    J = [('A', 3, 8), ('A', 8, 2), ('A', 9, 4), ('A', 10, 8), ('A', 11, 8), ('A', 12, 4), ('B', 3, 800), ('B', 8, 200), ('B', 9, 200), ('B', 10, 400), ('B', 11, 300), ('B', 12, 200)]
    with Pool(6) as p: R = {(x[0][0], x[0][1]): x for x in p.imap_unordered(job, J)}
    for pid in (3, 8, 9, 10, 11, 12):
        a, b = R['A', pid], R['B', pid]; print(pid, P[pid]['name'], '| seconds %.0f %.0f' % (a[5], b[5]), '| steady flow %.6f %.6f' % (a[4], b[4]))
        for j, g in enumerate(P[pid]['gauges']):
            ha, hb = a[2][:, j], b[2][:, j]; d = np.abs(np.interp(a[1], b[1], hb) - ha); print('   gauge', g[0], 'max %.3f %.3f' % (ha.max(), hb.max()), 'at %.2f %.2f' % (a[1][ha.argmax()], b[1][hb.argmax()]), '| min %.3f %.3f' % (ha.min(), hb.min()), '| typical difference %.4f m, 99%% of the time under %.3f m' % (np.median(d), np.quantile(d, .99)))
        if pid in (9, 11, 12): print('   gas volume', a[3][:, 0].min(), b[3][:, 0].min(), a[3][:, 0].max(), b[3][:, 0].max())
