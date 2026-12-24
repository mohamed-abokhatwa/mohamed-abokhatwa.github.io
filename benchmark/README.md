# The Open Surge Benchmark, version 1.0

24 water hammer problems with checked reference solutions, for testing any surge program or spreadsheet.
Live 3D models, the full text of every problem and a result checker: https://abokhatwa.com/surge-benchmark.html

## Files

- `problems.py`: the 24 problems in SI units. Heads are gauge heads in metres of water above the datum.
- `data/osb-01.json` to `osb-24.json`: the answers. In each file, `gauges` holds the head (`h`, m) against time (`t`, s) at each place, with the highest (`hi`) and lowest (`lo`) value and its time. `definition` and `pipes` repeat the problem, `check` says how the answer was confirmed, and `pm` is the uncertainty of the highest and lowest head in metres.
- `data/osb-XX-mistakes.json`: what the same problem gives with common input mistakes. The checker uses them to suggest a cause.
- `solver_a.py`, `events_a.py`: first solver, method of characteristics (problems 1 to 12 and 13 to 24).
- `solver_b.py`, `events_b.py`: second solver, finite volumes. It shares no code with the first.
- `exact.py`: exact solutions for the problems without friction (1, 2, 4 to 7, 20 and 24).
- `build.py`: calculates everything, checks the solvers against each other and writes `data/`.
- `../surge-benchmark-core.js` and `test_checker.js`: the result checker and its tests.

Run `python3 build.py --fresh` (Python 3 with NumPy) and `node test_checker.js`.

## Limits

Constant wave speed and constant Darcy friction factor. No unsteady friction, no air valves, no pump running backwards.
In problems 10, 13, 14, 16 and 21 the highest or lowest head is one sharp point, which the second solver reads 0.4 to 2.2 m differently. In all others the difference is below 0.3 m.

## Licence and citation

Creative Commons Attribution 4.0 (CC BY 4.0). Please cite:

Abokhatwa, M. (2026). The Open Surge Benchmark: 24 water hammer problems with reference solutions. Version 1.0. https://doi.org/10.5281/zenodo.25611663
