#!/usr/bin/env python3
"""Checks every calculator against answers worked out independently, before each publish.

The left side is what calculators.html returns (run by scripts/calc_run.cjs); the right side is
written here from the textbook formula, not copied from the page. Each case is also run in US
units, where the first result must be the same quantity converted.

  python3 scripts/test_calcs.py                  run the checks (pre-commit does this)
  python3 scripts/test_calcs.py --write-defaults refresh the worked examples in calc_defaults.json
"""
import datetime, json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_calc_pages as gen

HERE = os.path.dirname(os.path.abspath(__file__))
pi, g, sqrt = math.pi, 9.81, math.sqrt
area = lambda d: pi * d * d / 4


def colebrook(re_, k):
    x = 8.0
    for _ in range(100):
        x = -2 * math.log10(k / 3.7 + 2.51 * x / re_)
    return 1 / x ** 2


def darcy(q_m3h, dmm, L, emm, nu=1.004e-6):
    d = dmm / 1000; v = q_m3h / 3600 / area(d)
    return colebrook(v * d / nu, emm / dmm) * L / d * v * v / 2 / g


def hazen(q_m3h, dmm, L, c):
    # from the velocity form V = 0.849 C R^0.63 S^0.54
    d = dmm / 1000; v = q_m3h / 3600 / area(d)
    return L * (v / (0.849 * c * (d / 4) ** 0.63)) ** (1 / 0.54)


def crf(i, n):
    return i / (1 - (1 + i) ** -n)


def econ(q, f, ce, eta, hop, i, n, k):
    # numerical minimum of the annual cost, not the closed form
    q /= 3600; best = None
    for mm in range(500, 20000):
        d = mm / 10000
        v = q / area(d); s = f / d * v * v / 2 / g
        cost = crf(i, n) * k * d * 1000 + 1000 * g * q * s / eta / 1000 * hop * ce
        if best is None or cost < best[0]:
            best = (cost, d * 1000)
    return best[1]


def ycrit(q, b):
    lo, hi = 1e-6, 100
    for _ in range(80):
        y = (lo + hi) / 2
        lo, hi = (y, hi) if (q / b) ** 2 / (g * y ** 3) > 1 else (lo, y)
    return y


# IPC Appendix E, Table E103.3(3): WSFU -> US gpm
HUNTER = {'ft': {10: 14.6, 100: 43.5, 200: 65, 500: 124, 1000: 208, 3000: 433, 5000: 593},
          'fv': {10: 27, 100: 67.5, 200: 90, 500: 143, 1000: 208, 3000: 433, 5000: 593}}
P = 101325.0
# (calculator, inputs that differ from the defaults, {result id: (expected, relative tolerance)})
C = [
 ('pp', {}, {'pp-r-motor': (9.81 * 500 / 3600 * 80 / .78 / .93, .002), 'pp-r-std': ('160 kW', None)}),   # 1.1 x 139.7 kW at the shaft
 ('pp', {'pp-Q': 120, 'pp-H': 35}, {'pp-r-motor': (9.81 * 120 / 3600 * 35 / .78 / .93, .002), 'pp-r-std': ('18.5 kW', None)}),
 ('np', {}, {'np-r-npsha': ((P - 2339) / 9810 + 2 - hazen(300, 300, 20, 140), .003)}),
 ('np', {'np-alt': 1500, 'np-T': 40, 'np-Zs': -3}, {'np-r-npsha': ((84556 - 7384) / 9810 - 3 - hazen(300, 300, 20, 140), .005)}),
 ('sys', {}, {'sys-r-Q': (500 * sqrt((95 - 30) / (20 + 25)), .001)}),
 ('pe', {}, {'pe-r-cost': (9.81 * 500 / 3600 * 80 / .78 / .93 * 7000 * .18, .001), 'pe-r-spec': (9.81 * 80 / 3600 / .78 / .93, .004)}),
 ('aff', {}, {'aff-r-Q2': (500 * 1100 / 1480, .001), 'aff-r-H2': (80 * (1100 / 1480) ** 2, .001), 'aff-r-P2': (150 * (1100 / 1480) ** 3, .001)}),
 ('ns', {}, {'ns-r-Nq': (1480 * sqrt(500 / 3600) / 80 ** .75, .002), 'ns-r-type': 'Radial-flow centrifugal'}),
 ('ns', {'ns-Q': 7200, 'ns-H': 8, 'ns-N': 485}, {'ns-r-Nq': (485 * sqrt(2) / 8 ** .75, .002), 'ns-r-type': 'Mixed-flow pump'}),
 ('ns', {'ns-Q': 18000, 'ns-H': 3, 'ns-N': 300}, {'ns-r-type': 'Axial-flow (propeller) pump'}),
 ('hw', {}, {'hw-r-hf': (hazen(500, 400, 1000, 140), .004), 'hw-r-v': (500 / 3600 / area(.4), .004)}),
 ('hw', {'hw-Q': 2520, 'hw-D': 800, 'hw-L': 12000, 'hw-C': 120}, {'hw-r-hf': (hazen(2520, 800, 12000, 120), .004)}),
 ('re', {}, {'re-r-v': (300 / 3600 / area(.35), .006), 're-r-re': (300 / 3600 / area(.35) * .35 / 1.004e-6 / 1000, .015)}),
 ('ml', {}, {'ml-r-h': (3.9 * 4 / 2 / g, .01)}),
 ('uc', {}, {'uc-r-bar': (80 * .0980665, .002), 'uc-r-psi': (80 * .0980665 * 14.5038, .001), 'uc-r-ft': (80 / .3048, .001)}),
 ('uc', {'uc-val': 100, 'uc-unit': 'psi'}, {'uc-r-bar': (6.89476, .002), 'uc-r-m': (70.307, .001)}),
 ('dw', {}, {'dw-r-hf': (darcy(500, 400, 1000, .046), .015), 'dw-r-f': (.0149, .01)}),
 ('dw', {'dw-Q': 2520, 'dw-D': 800, 'dw-L': 12000}, {'dw-r-hf': (darcy(2520, 800, 12000, .046), .015)}),
 ('th', {}, {'th-r-F': (1000 * area(.4) * 2 * math.sin(math.radians(22.5)), .002)}),
 ('th', {'th-fit': 'tee', 'th-P': 16}, {'th-r-F': (1600 * area(.4), .002)}),
 ('cw', {}, {'cw-r-f': (colebrook(5e5, .045 / 400), .004)}),
 ('cw', {'cw-Re': 1200}, {'cw-r-f': (64 / 1200, .002)}),
 ('bl', {}, {'bl-r-bar': (2 * 250 * 9.5 / 609.6 * .6 / 1.5 * 10, .002)}),
 ('df', {}, {'df-r-pct': (1.5 * .1 * 36 / (.149 * 200 + .061 * 7000) * 100, .01)}),
 ('fl', {}, {'fl-r-fos': ((3 + (20 - 9.81) * 1.5) / (9.81 * area(1)), .005)}),
 ('te', {}, {'te-r-dl': (12e-6 * 100 * 25 * 1000, .001), 'te-r-stress': (210e3 * 12e-6 * 25, .002)}),
 ('wh', {}, {'wh-r-bar': (1000 * 1050 * 500 / 3600 / area(.4) / 1e5, .002), 'wh-r-tc': (2000 / 1050, .01)}),
 ('ws', {}, {'ws-r-a': (1 / sqrt(1000 * (1 / 2.1e9 + .6 / (.8e9 * .036))), .002)}),
 ('ws', {'ws-mat': '210e9', 'ws-D': 800, 'ws-t': 8}, {'ws-r-a': (1 / sqrt(1000 * (1 / 2.1e9 + .8 / (210e9 * .008))), .002)}),
 ('pc', {}, {'pc-r-tc': (10, .001)}),
 ('mi', {}, {'mi-r-dh': (2 * 5000 * 1.5 / 9.81 / 20, .002), 'mi-r-jou': (1500 / 9.81, .002)}),
 ('mi', {'mi-T': 5}, {'mi-r-dh': (1500 / 9.81, .002)}),
 ('av', {}, {'av-r-do': (1000 * sqrt(4 / pi * .3 * area(.6) / .6 / sqrt(2 * 35000 / 1.2)), .003)}),
 ('pn', {}, {'pn-r-tot': (22, 0), 'pn-r-util': (88, .001)}),
 ('mgp', {}, {'mgp-r-Q': (1000 * area(.6) * .15 ** (2 / 3) * sqrt(.002) / .011, .003)}),
 ('moc', {}, {'moc-r-Q': (2 * (2 / 4) ** (2 / 3) * sqrt(.001) / .016, .003)}),
 ('cr', {}, {'cr-r-yc': (ycrit(2, 2), .002), 'cr-r-fr': (1.25 / sqrt(9.81 * .8), .002)}),
 ('dm', {}, {'dm-r-md': (12500 / .85 * 1.5, .001), 'dm-r-ph': (12500 / .85 * 2.5 / 24, .001)}),
 ('bs', {}, {'bs-r-tot': (18750 * .25 + 18750 / 3, .001)}),
 ('bs', {'bs-ff': 50, 'bs-fd': 2}, {'bs-r-tot': (18750 * .25 + 18750 / 3 + 360, .001)}),
 ('tnk', {}, {'tnk-r-V': (1250 + 6000 + 200, .001)}),
 ('cl', {}, {'cl-r-rate': (1.5, .001), 'cl-r-CT': ('CT achieved = 33.8', None), 'cl-r-CTreq': ('CT required = 174', None)}),
 # required CT read from the USEPA tables: residual 1.0, 3.0, 0.4 and 1.2 mg/L
 ('cl', {'cl-dose': 2.5}, {'cl-r-CTreq': ('CT required = 162', None)}),
 ('cl', {'cl-dose': 4.5, 'cl-T': 80}, {'cl-r-CTreq': ('CT required = 201', None), 'cl-pill': ('CT deficit', None)}),
 ('cl', {'cl-dose': 1.9}, {'cl-r-CTreq': ('CT required = 149', None)}),
 ('cl', {'cl-dose': 2.7, 'cl-CT': '45'}, {'cl-r-CTreq': ('CT required = 46', None)}),
 ('cl', {'cl-dose': 2.7, 'cl-CT': '72'}, {'cl-r-CTreq': ('CT required = 69', None)}),
 ('cl', {'cl-dose': 6, 'cl-T': 90}, {'cl-pill': ('outside the CT table', None)}),
 ('cl', {'cl-CT': '6'}, {'cl-r-CTreq': ('CT required = 6', None), 'cl-pill': ('CT satisfied', None)}),
 ('cl', {'cl-dose': 1.8, 'cl-T': 90, 'cl-CT': '20'}, {'cl-pill': ('below the WHO minimum', None)}),
 ('hrt', {}, {'hrt-r-t': (2, .001)}),
 ('cla', {}, {'cla-r-sor': (12000 / (pi * 100), .003), 'cla-r-weir': (12000 / 63, .003)}),
 ('co', {}, {'co-r-kg': (720, .001), 'co-r-sold': (720 / .48 / 1.33, .002)}),
 ('wf', {}, {'wf-r-q': (1000 * 8 / 15 * .584 * sqrt(2 * g) * .2 ** 2.5, .005)}),
 ('wf', {'wf-type': 'cipo'}, {'wf-r-q': (1860 * .2 ** 1.5, .002)}),
 ('epd', {}, {'epd-r-D': (econ(200, .018, .12, .75, 6000, .08, 30, 5), .003)}),
 ('cwf', {}, {'cwf-r-flow': (200 * 3.517 / 4.187 / 5.5, .002)}),
 ('clr', {}, {'clr-r-tr': (60 / 3.517, .002)}),
 ('fan', {}, {'fan-r-kw': (10000 / 3600 * 500 / .65 / 1000, .003), 'fan-r-motor': ('3 kW', None)}),
 ('duct', {}, {'duct-r-d': (1000 * sqrt(4 / pi * 5000 / 3600 / 6), .002)}),
 ('vd', {}, {'vd-r-pct': (100 * sqrt(3) * 100 * 80 * .0225 / 95 / 400, .006)}),
 ('flc', {}, {'flc-r-i': (55000 / (sqrt(3) * 400 * .85 * .93), .002)}),
 ('gen', {}, {'gen-r-kva': (800 * .7 / .8 * 1.25, .001), 'gen-r-pick': ('1000 kVA', None)}),
 ('spr', {}, {'spr-r-total': (18, .001)}),
 ('fp', {}, {'fp-r-stor': (180, .001), 'fp-r-q150': (75, .001), 'fp-r-kw': (9.81 * .05 * 90 / .7, .002)}),
 ('hws', {}, {'hws-r-vol': (2, .001), 'hws-r-kw': (2000 * 4.187 * 45 / 7200, .002)}),
 ('lt', {}, {'lt-r-hc': (100 * 300 * .8 * 13 * 4 / 120 / 1000, .001), 'lt-r-int': (30, .001)}),
 ('fab', {}, {'fab-r-ah': (1.25 * (12 + .25), .002)}),
 # the reference main of the surge practice series: SurgeSpace and the series code give a 20 m3 vessel with 3.5 m3 of gas
 ('sv', {'sv-Q': 2520, 'sv-D': 800, 'sv-L': 12000, 'sv-eps': 2.7, 'sv-suc': 5, 'sv-hs': 44.8, 'sv-pmax': 13.3},
        {'sv-r-vol': (20, .11), 'sv-r-gas': (3.5, .15), 'sv-calc-bare': 'vapour'}),
 # a short main with a high allowable pressure and little flow needs no vessel
 ('sv', {'sv-Q': 60, 'sv-L': 300, 'sv-pmax': 16}, {'sv-r-vol': (0, 0)}),
] + [('hu', {'hu-lu': k, 'hu-sys': sy}, {'hu-r-q': (v / 15.850323, .003)}) for sy in HUNTER for k, v in HUNTER[sy].items()]

UNIT_F = {'m': 3.28084, 'mm': .0393701, 'm³': 264.172, 'm³/h': 4.402868, 'L/s': 15.850323, 'm³/s': 22.824465, 'm³/d': .000264172, 'm/s': 3.28084,
          'bar': 14.503774, 'kN': .2248089, 'kW': 1.341022}
# (calculator, inputs, result id): what the page must show in US units. Motors come in NEMA sizes, not converted kW
US_TEXT = [('pp', {}, 'pp-r-std', '250 HP'), ('pp', {'pp-Q': 120, 'pp-H': 35}, 'pp-r-std', '25 HP'), ('fan', {}, 'fan-r-motor', '5 HP')]
US_LABEL = {'ft', 'in', 'gal', 'GPM', 'MGD', 'ft/s', 'psi', 'kip', 'HP', 'CFM'}


def run(cases):
    p = subprocess.run(['node', os.path.join(HERE, 'calc_run.cjs')], input=json.dumps({'cases': cases, 'file': os.environ.get('CALC_FILE')}), capture_output=True, text=True)
    if p.returncode:
        sys.exit('calc_run.cjs failed:\n' + p.stderr[-1500:])
    return json.loads(p.stdout)


def num(t):
    """the first number after the label (text after ':' or '=' when there is one)"""
    t = re.sub(r'^[^:=]*[:=]\s*', '', t) if re.match(r'^[^\d]*[:=]', t) or re.match(r'^[^:=]{0,40}[:=]\s*[-\d]', t) else t
    m = re.search(r'-?\d[\d,]*\.?\d*', t)
    return float(m.group().replace(',', '')) if m else float('nan')


def close(a, b, tol, text):
    dp = len((re.search(r'\d\.(\d+)', text) or [0, ''])[1])
    return abs(a - b) <= max(abs(b) * (tol or 0), 0.5 * 10 ** -dp + 1e-9)


def tests():
    bad = []
    names = {cid.split('-')[1] for cid in gen.PAGES}
    todo = names - {c[0] for c in C}
    if todo:
        bad.append('no test for: ' + ', '.join(sorted(todo)))
    cases = [{'fn': 'calc' + c[0].upper(), 'set': c[1]} for c in C]
    # six node processes side by side: the simulated vessel cases take most of the time
    todo = cases + [dict(c, us=True) for c in cases]
    order = [i for i, c in enumerate(todo) if c['fn'] == 'calcSV'] + [i for i, c in enumerate(todo) if c['fn'] != 'calcSV']
    parts = [order[k::6] for k in range(6)]; res = [None] * len(todo)
    with ThreadPoolExecutor(6) as ex:
        for idx, out in zip(parts, ex.map(lambda ix: run([todo[i] for i in ix]), parts)):
            for i, r in zip(idx, out): res[i] = r
    si, us = res[:len(cases)], res[len(cases):]
    n = 0
    for (cid, inp, exp), r, u in zip(C, si, us):
        for rid, e in exp.items():
            n += 1; got = r.get(rid, '')
            if isinstance(e, str) or e[1] is None:
                want = e if isinstance(e, str) else e[0]
                if want not in got: bad.append('%s %s: "%s" should contain "%s"' % (cid, inp or 'defaults', got, want))
            elif not close(num(got), e[0], e[1], got):
                bad.append('%s %s %s: page says "%s", expected %.5g' % (cid, inp or 'defaults', rid, got, e[0]))
        first = next(iter(exp)); a, b = r.get(first, ''), u.get(first, '')
        ua = re.search(r'[A-Za-z³/]+$', a.strip()); ub = re.search(r'[A-Za-z³/]+$', b.strip())
        if cid != 'uc' and ua and ub and ub.group() in US_LABEL and ua.group() in UNIT_F:
            n += 1
            f = .588578 if ub.group() == 'CFM' else UNIT_F[ua.group()]
            if not close(num(b), num(a) * f, .015, b):
                bad.append('%s %s in US units: "%s" does not match "%s"' % (cid, inp or 'defaults', b, a))
    for cid, inp, rid, want in US_TEXT:
        got = us[next(i for i, c in enumerate(C) if c[0] == cid and c[1] == inp)].get(rid, ''); n += 1
        if not got.endswith(': ' + want): bad.append('%s %s in US units: "%s" should be "%s"' % (cid, inp or 'defaults', got, want))
    return n, bad


def write_defaults():
    path = gen.DEFAULTS; d = json.load(open(path, encoding='utf-8')); src = gen.read(gen.SRC); by = {c['id']: c for c in d['calcs']}
    cs = gen.cards(src); res = run([{'fn': 'calc' + i.split('-')[1].upper()} for i, _ in cs])
    for (cid, card), r in zip(cs, res):
        c = by[cid]; ins = []
        for m in re.finditer(r'<div class="field"[^>]*>', card):
            f = card[m.start():gen.block_end(card, m.start())]
            el = re.search(r'<(input|select)\b[^>]*\bid="([^"]+)"[^>]*>', f)
            if not el or 'display:none' in m.group().replace(' ', ''): continue
            if el.group(1) == 'select':
                o = re.search(r'<option[^>]*\bselected\b[^>]*>(.*?)</option>', f, re.S) or re.search(r'<option[^>]*>(.*?)</option>', f, re.S); val = gen.strip_tags(o.group(1))
            else:
                val = re.search(r'value="([^"]*)"', el.group()).group(1)
            u = re.search(r'<span class="unit"[^>]*>(.*?)</span>', f, re.S)
            ins.append({'label': gen.strip_tags(re.search(r'<label[^>]*>(.*?)</label>', f, re.S).group(1)), 'value': val, 'unit': gen.strip_tags(u.group(1)).replace('bar_g', 'bar(g)') if u else '', 'id': el.group(2), 'type': el.group(1).upper()})
        keep = {i['id'] for i in c['inputs']}
        c['inputs'] = ins if cid in FULL_REFRESH else [i for i in ins if i['id'] in keep]
        c['title'] = gen.strip_tags(re.search(r'<h2>(.*?)</h2>', card, re.S).group(1)); c['desc'] = gen.strip_tags(re.search(r'</h2>\s*<p>(.*?)</p>', card, re.S).group(1))
        out = []
        for m in re.finditer(r'<div class="result-box"[^>]*>', card):
            b = card[m.start():gen.block_end(card, m.start())]
            live = lambda tag: r.get((re.search(r'id="([^"]+)"', tag) or [0, ''])[1], None)
            pr = re.search(r'<div class="result-primary"[^>]*>', b); pill = re.search(r'<(?:div|span)[^>]*class="pill[^"]*"[^>]*>', b)
            sec = b[b.index('result-secondaries'):] if 'result-secondaries' in b else ''
            secs = [live(x) for x in re.findall(r'<span id="[^"]+"[^>]*>', sec)]
            out.append({'label': gen.strip_tags((re.search(r'class="result-label"[^>]*>(.*?)</div>', b, re.S) or [0, ''])[1]), 'primary': (live(pr.group()) or '') if pr else '',
                        'sec': [s for s in secs if s], 'pill': (live(pill.group()) or '') if pill else ''})
        c['results'] = out
    d['_how'] = 'Written by scripts/test_calcs.py --write-defaults from calculators.html at SI units. Run it after changing a default or a formula, then gen_calc_pages.py.'
    d['read_on'] = datetime.date.today().isoformat()
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('calc_defaults.json refreshed')


FULL_REFRESH = {'calc-sv'}
if __name__ == '__main__':
    if '--write-defaults' in sys.argv:
        write_defaults()
    count, errors = tests()
    if errors:
        print('CALCULATOR CHECKS FAILED (%d of %d)' % (len(errors), count))
        print('\n'.join('  ' + e for e in errors)); sys.exit(1)
    print('calculators OK: %d answers checked' % count)
