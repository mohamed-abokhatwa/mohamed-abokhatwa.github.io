# -*- coding: utf-8 -*-
"""Ten Costly Mistakes in Pressure Pipeline Design: the free field guide.
Builds pipeline-checklist.html (the web page, URL kept) and fieldguide-print.html (A4, printed to pipeline-checklist.pdf
by print_pdf.py). Every number is read from:
  specs/surgespace/data/fieldguide.json     SurgeSpace (fieldguide.ts): MOC, column separation, unsteady friction
  specs/surgespace/data/fieldguide_qs.json  the same with quasi-steady friction
  specs/surge_data/fg_check.json            independent MOC written for this guide (fg_check.py)
  specs/surge_data/fg_static.json           hand calculations, each done two ways (fg_static.py)
Run from the site root:  python3 specs/fieldguide/build.py
"""
import io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import svgplot as P

J = lambda *p: json.load(open(os.path.join(ROOT, 'specs', *p)))
SS = {r['label']: r for r in J('surgespace', 'data', 'fieldguide.json')['runs']}
QS = {r['label']: r for r in J('surgespace', 'data', 'fieldguide_qs.json')['runs']}
CK = {}
for r in J('surge_data', 'fg_check.json'):
    CK.setdefault(r['label'], {})[r['N']] = r
ST = J('surge_data', 'fg_static.json')

def n(x, d=1):
    s = ('{:,.%df}' % d).format(x)
    return s.replace('-', '&minus;')
km = lambda m: n(m / 1000, 1)
VAP = -10.1

TRIP = SS['Trip, unprotected']; NOCAV = SS['Trip, unprotected, no column separation']
AV1 = SS['Air valves DN200, double, 200/200']; AV2 = SS['Air valves DN200, double, 200/50']
VES = lambda pre: SS['Vessel VSEL m3, pre-charge %d m' % pre]
PROF = TRIP['profile']
S_KM = [s / 1000 for s in PROF['s']]
Z = PROF['z']; H0 = PROF['h0']

def tbl(caption, head, rows, cls=''):
    h = ''.join('<th>%s</th>' % c for c in head)
    b = '\n'.join('    <tr>%s</tr>' % ''.join('<td>%s</td>' % c for c in r) for r in rows)
    return ('<div class="tbl-wrap%s"><table>\n  <caption>%s</caption>\n  <thead><tr>%s</tr></thead>\n  <tbody>\n%s\n  </tbody>\n</table></div>'
            % (' ' + cls if cls else '', caption, h, b))

def fig(title, sub, svg):
    return ('<figure class="fig fg-fig">\n  <div class="fig-head"><div class="ftitle">%s</div><div class="fsub">%s</div></div>\n  %s\n</figure>'
            % (title, sub, svg))

def check(html):
    return '<div class="callout fg-check"><span class="lbl">Independent check</span>\n%s\n</div>' % html

# ───────────────────────────────────────────── charts
def ch_profile():
    st = [('M0', 0, 0, 'start'), ('HP1', 3, 30, 'middle'), ('LP1', 5.5, 12, 'middle'), ('HP2', 8, 38, 'middle'), ('VE', 12, 25, 'end')]
    notes = [(x, z - 6, lab, a, 'grey') for lab, x, z, a in st]
    notes += [(0.25, 89, 'HGL 85.1 m', 'start', 'water'), (11.9, 50, 'HGL 44.8 m', 'end', 'water')]
    return P.chart([dict(x=S_KM, y=H0, label='Hydraulic grade line, steady', color='water', width=2.4),
                    dict(x=S_KM, y=Z, label='Pipe', color='ink', width=2.2, fill_to=-20, fill_opacity=0.06)],
                   (0, 12), (-20, 100), 'Chainage, km', 'Level, m', h=300, title='The one pipeline: long section and steady grade line',
                   notes=notes)

def ch_cost():
    c = ST['M1']['curve']
    d = [r['d'] * 1000 for r in c]
    k = lambda key: [r[key] / 1000 for r in c]
    opt = ST['M1']['optimum_mm']['golden_sj']
    return P.chart([dict(x=d, y=k('energy'), label='Energy', color='fire'), dict(x=d, y=k('capital'), label='Capital (annualised)', color='air'),
                    dict(x=d, y=k('total'), label='Total', color='ink', width=2.8)],
                   (500, 1200), (0, 3000), 'Internal diameter, mm', 'Annual cost, USD thousand', h=320,
                   vlines=[(opt, 'Lowest total, %d mm' % round(opt), 'water', '5 4')], title='Annual cost against diameter')

def ch_envelope():
    hmin = PROF['hmin']
    vap = [z + VAP for z in Z]
    return P.chart([dict(x=S_KM, y=H0, label='Steady grade line', color='water', width=2.2),
                    dict(x=S_KM, y=hmin, label='Lowest head after a pump trip', color='danger', width=2.2),
                    dict(x=S_KM, y=Z, label='Pipe', color='ink', width=2.2),
                    dict(x=S_KM, y=vap, label='Vapour pressure at the pipe', color='grey', width=1.4, dash='5 4')],
                   (0, 12), (-15, 100), 'Chainage, km', 'Head, m', h=320, title='Steady grade line and the minimum envelope of a pump trip',
                   bands=[dict(x=S_KM, ylo=[min(a, b) for a, b in zip(hmin, Z)], yhi=Z, color='danger', opacity=0.16)])

def ch_jouk():
    h, hn = TRIP['hist'], NOCAV['hist']
    j = ST['M3']
    return P.chart([dict(x=h['t'], y=h['M0'], label='With column separation', color='fire', width=2.2),
                    dict(x=hn['t'], y=hn['M0'], label='Without column separation', color='air', width=1.8, dash='6 4')],
                   (0, 300), (-70, 250), 'Time after the trip, s', 'Pressure head at the pump, m', h=330,
                   hlines=[(j['up'], 'Joukowsky, up: %.0f m' % j['up'], 'grey', '3 3'), (136, 'Pipe class 136 m', 'danger', '6 3'),
                           (VAP, 'Vapour', 'grey', '2 3'), (j['down'], 'Joukowsky, down: %.0f m' % j['down'], 'grey', '3 3')],
                   title='Pressure at the pump after a trip')

def ch_airvalves():
    p = lambda r: [hm - z for hm, z in zip(r['profile']['hmin'], r['profile']['z'])]
    return P.chart([dict(x=S_KM, y=p(TRIP), label='No air valves', color='grey', width=1.8),
                    dict(x=S_KM, y=p(AV1), label='DN200 in, DN200 out', color='fire', width=2.2),
                    dict(x=S_KM, y=p(AV2), label='DN200 in, DN50 out', color='water', width=2.2)],
                   (0, 12), (-12, 22), 'Chainage, km', 'Lowest pressure head, m', h=300,
                   hlines=[(0, 'Atmospheric', 'grey', '3 3'), (VAP, 'Vapour', 'danger', '5 3')],
                   vlines=[(3, 'HP1', 'grey', '2 3'), (8, 'HP2', 'grey', '2 3')], title='Lowest pressure along the line with air valves at the summits')

PRES = [10, 15, 20, 25, 35, 50, 65, 80, 90]
def ch_precharge():
    y = [VES(p)['min_m'] for p in PRES]
    return P.chart([dict(x=PRES, y=y, label='Lowest pressure in the line, 100 m³ vessel', color='air', width=2.2, marker=True)],
                   (0, 95), (-12, 5), 'Pre-charge, m (gauge)', 'Lowest pressure head, m', h=290, xticks=[0, 10, 20, 30, 40, 50, 60, 70, 80, 90],
                   hlines=[(0, 'Atmospheric', 'grey', '3 3'), (VAP, 'Vapour', 'danger', '5 3')],
                   bands=[dict(x=[42.5, 95], ylo=[-12, -12], yhi=[5, 5], color='danger', opacity=0.07)],
                   notes=[(66, -6, 'The bladder empties: no protection', 'middle', 'danger')], title='Lowest pressure against vessel pre-charge')

def ch_travel():
    tr = ST['M6']['travel']
    xs = lambda law: [p[0] * 100 for p in tr[law]['points']]
    ys = lambda law: [p[1] * 100 for p in tr[law]['points']]
    return P.chart([dict(x=xs('gate'), y=ys('gate'), label='Gate valve', color='fire', width=2.2),
                    dict(x=xs('butterfly'), y=ys('butterfly'), label='Butterfly valve', color='air', width=2.2)],
                   (0, 100), (0, 100), 'Valve opening, % of stroke', 'Flow, % of the full-open flow', h=300,
                   hlines=[(90, '90 % of the flow', 'grey', '3 3')], title='Flow against valve travel on this line')

def ch_twostage():
    a = SS['Valve butterfly, 23 s']['hist']; b = SS['Valve butterfly, two-stage 30 s to 15 %, then 210 s']['hist']
    return P.chart([dict(x=a['t'], y=a['M0'], label='Butterfly, 23 s stroke', color='fire', width=2.0),
                    dict(x=b['t'], y=b['M0'], label='Butterfly, 30 s to 15 %, then 210 s', color='water', width=2.2)],
                   (0, 300), (60, 240), 'Time from the start of closure, s', 'Pressure head at the pump, m', h=300,
                   hlines=[(136, 'Pipe class 136 m', 'danger', '6 3')], title='Closing the end valve: one stage against two')

RAMPS = [(0, 'Trip, unprotected', 'Power failure (no ramp)'), (30, 'Stop ramp 30 s', '30 s ramp'), (60, 'Stop ramp 60 s', '60 s ramp'),
         (120, 'Stop ramp 120 s', '120 s ramp'), (240, 'Stop ramp 240 s', '240 s ramp')]
def ch_ramps():
    x = [t for t, _, _ in RAMPS]
    return P.chart([dict(x=x, y=[SS[k]['max_m'] for _, k, _ in RAMPS], label='Highest head at the pump', color='fire', width=2.2, marker=True),
                    dict(x=x, y=[SS[k]['cav_sum_L'] / 100 for _, k, _ in RAMPS], label='Vapour volume, all cavities, hundreds of litres', color='air', width=2.0, marker=True, dash='5 3')],
                   (0, 250), (0, 160), 'Drive stop ramp, s', 'm  /  hundreds of litres', h=300, xticks=[0, 30, 60, 120, 240],
                   hlines=[(136, 'Pipe class 136 m', 'danger', '6 3')], title='Controlled stops of different lengths')

# ───────────────────────────────────────────── body
def build_body(web=True):
    M1, M3, M6, M8, M9, M10 = (ST[k] for k in ('M1', 'M3', 'M6', 'M8', 'M9', 'M10'))
    c = lambda lab, N=240: CK[lab][N]
    o = []
    A = o.append

    A('<p class="lead">Most costly mistakes in pressure pipelines are ordinary ones, made early and on reasonable-looking numbers. '
      'This guide takes one pipeline and makes ten of them on purpose, one at a time, with the numbers each one produces. '
      'Every result comes from a surge model and is checked a second, independent way; where the two differ, the result is given as a range.</p>')
    if web:
        A('__GET1__')
    A('<h2 id="pipeline">The one pipeline</h2>')
    A('<p>A pumped transmission main, 12&nbsp;km long, rising over two summits to a reservoir. It is the reference main of the '
      '<a href="surge-course.html">surge course</a> on this site, so every case below can be compared with the articles there.</p>')
    A(tbl('The pipeline as data', ['Item', 'Data'], [
        ['Pipe', 'DN800 ductile iron, 12.0&nbsp;km, wave speed 1,050&nbsp;m/s, roughness 2.7&nbsp;mm (Darcy&ndash;Weisbach), pressure class 136&nbsp;m'],
        ['Profile (chainage: pipe level)', '0: 0&nbsp;m; 3.0&nbsp;km: 30&nbsp;m (HP1); 5.5&nbsp;km: 12&nbsp;m (LP1); 8.0&nbsp;km: 38&nbsp;m (HP2); 12.0&nbsp;km: 25&nbsp;m'],
        ['Pump', 'one pump, 80&nbsp;m at 700&nbsp;L/s, 100&nbsp;m at no flow, 1,480&nbsp;rpm, inertia 44&nbsp;kg&middot;m&sup2;, non-return valve; sump level 5&nbsp;m'],
        ['Delivery', 'end valve (loss coefficient 0.2 open) into a reservoir at 44.8&nbsp;m'],
        ['Steady state', 'Q = 698.7&nbsp;L/s, velocity 1.39&nbsp;m/s, head 85.1&nbsp;m at the pump, lowest pressure 19.8&nbsp;m (at the delivery end)'],
        ['Wave travel', 'L/a = 11.4&nbsp;s; one return trip 2L/a = 22.9&nbsp;s'],
    ]))
    A(fig('The one pipeline', 'Long section with the steady hydraulic grade line. The grade line is above the pipe everywhere when the pump runs.', ch_profile()))
    A('<h3>How the numbers were made</h3>')
    A('<p>The transients were run in <a href="https://surgespace.engspace.app" rel="noopener">SurgeSpace</a> (method of characteristics with a discrete vapour cavity model and unsteady friction). '
      'A second program was written for this guide alone: a method-of-characteristics solver in Python with its own pump run-down, vessel, air valve and valve laws, '
      'quasi-steady friction and its own cavity model, run at 240 and 480 reaches. The hand calculations sit in a third script, each done two different ways. '
      'All three scripts are published with the <a href="https://github.com/mohamed-abokhatwa/mohamed-abokhatwa.github.io/tree/main/specs" rel="noopener">site source</a>.</p>')

    # 1
    r = {round(x['d'] * 1000): x for x in M1['rows']}
    tot = lambda d: r[d]['total']
    A('<h2 id="m1">1 &middot; Fixing the diameter on velocity or capital cost alone</h2>')
    A('<p><strong>The mistake.</strong> The diameter is picked from a velocity rule, or as the smallest pipe that passes the flow, and the surge study starts after the pipe is ordered.</p>')
    A('<p><strong>On the one pipeline.</strong> For 700&nbsp;L/s, energy at USD&nbsp;0.08/kWh for 8,000&nbsp;hours a year, a wire-to-water efficiency of 75&nbsp;&#37;, '
      'money at 8&nbsp;&#37; over 30 years (capital recovery factor %s) and an installed pipe cost of USD&nbsp;1,200 per metre at DN800, varying with the diameter to the power 1.4:</p>'
      % ('%.4f' % M1['assumptions']['crf']))
    A(tbl('Annual cost and surge by diameter', ['Bore (mm)', 'Velocity (m/s)', 'Friction loss (m)', 'Pump head (m)', 'Power (kW)', 'Energy (USD k/yr)', 'Capital (USD k/yr)', 'Total (USD k/yr)', 'Joukowsky (m)'],
          [[str(d), n(x['v'], 2), n(x['hf']), n(x['head']), n(x['kw'], 0), n(x['energy'] / 1000, 0), n(x['capital'] / 1000, 0), '<strong>%s</strong>' % n(x['total'] / 1000, 0), n(x['jouk'], 0)]
           for d, x in sorted(r.items())]))
    A(fig('Annual cost against diameter', 'Energy falls and capital rises with the diameter; the total is flat near its lowest point.', ch_cost()))
    sens = M1['sensitivity_mm']
    A('<p>The lowest total cost is at a bore of %d&nbsp;mm, and the nearest standard size is DN800. The curve is flat there: DN700 costs only %s&nbsp;&#37; more a year than DN800. '
      'Change the energy price from USD&nbsp;0.05 to 0.12 per kWh and the best bore moves from %d to %d&nbsp;mm; change the pipe cost by 30&nbsp;&#37; either way and it moves between %d and %d&nbsp;mm. '
      'The economics give a band of sizes.</p>'
      % (round(M1['optimum_mm']['golden_sj']), n((tot(700) / tot(800) - 1) * 100), sens['energy 0.05'], sens['energy 0.12'], sens['pipe cost +30 %'], sens['pipe cost -30 %']))
    A('<p>What separates DN700 from DN800 is the transient. The DN700 needs %s&nbsp;m of pump head in steady running, most of a 136&nbsp;m class before any surge, and its Joukowsky head is %s&nbsp;m against %s&nbsp;m. '
      'The 1&nbsp;&#37; saved on paper would be spent on a higher pressure class and a larger vessel.</p>' % (n(r[700]['head'], 0), n(r[700]['jouk'], 0), n(r[800]['jouk'], 0)))
    A(check('<p>The best bore was found by a 5&nbsp;mm grid search (%d&nbsp;mm) and by golden-section search (%s&nbsp;mm), with the Swamee&ndash;Jain friction factor; '
            'with the Colebrook&ndash;White equation solved by iteration it is %s&nbsp;mm. At DN800 the two friction factors are %s and %s.</p>'
            % (M1['optimum_mm']['grid'], n(M1['optimum_mm']['golden_sj']), n(M1['optimum_mm']['golden_colebrook']), M1['check_sj_vs_cw_800']['sj'], M1['check_sj_vs_cw_800']['cw'])))
    A('<p><strong>Do instead.</strong> Take the economic band from the energy and capital costs, then let the surge, the pressure class and the cost of protection choose within it. '
      'The <a href="economic-pipe-diameter-calculator.html">economic diameter calculator</a> gives the first step.</p>')

    # 2
    cav_ck = c('Trip, unprotected', 480)
    A('<h2 id="m2">2 &middot; Checking the profile against the steady grade line only</h2>')
    A('<p><strong>The mistake.</strong> The long section is checked against the steady hydraulic grade line. It clears every summit, so the profile is signed off.</p>')
    A('<p><strong>On the one pipeline.</strong> In steady running the lowest pressure anywhere is 19.8&nbsp;m. Then the pump loses power. Within ten seconds the pressure at HP1 falls to vapour pressure, '
      'and the minimum envelope lies on the vapour line over most of the 12&nbsp;km. The largest vapour cavity forms at HP1 and reaches %s&nbsp;m&sup3;; '
      'the cavities along the line hold %s&nbsp;m&sup3; together.</p>' % (n(TRIP['cav_L'] / 1000), n(TRIP['cav_sum_L'] / 1000)))
    A(fig('Steady grade line and minimum envelope', 'SurgeSpace, pump trip with no protection. Shaded: pressure below atmospheric. Where the red line meets the dashed one, the water has turned to vapour.', ch_envelope()))
    A(check('<p>The independent program puts the largest cavity at the same place, HP1 at 3&nbsp;km, with %s&nbsp;m&sup3; (480 reaches) against SurgeSpace&rsquo;s %s&nbsp;m&sup3;. '
            'Cavity volumes depend on the cavity model and the grid; the location and the order of size are what to read from them.</p>' % (n(cav_ck['cav_L'] / 1000), n(TRIP['cav_L'] / 1000))))
    A('<p><strong>Do instead.</strong> Draw the minimum envelope of the worst event on the long section at every design review. The steady grade line describes normal running only. '
      '<a href="drawings-to-surge-model.html">From drawings to a surge model</a> shows how to read the long section for it.</p>')

    # 3
    jr = [SS['Trip, unprotected']['max_m'], QS['Trip, unprotected']['max_m'], SS['Trip, unprotected, gas 0.000001']['max_m'], SS['Trip, unprotected, gas 0.00001']['max_m'],
          c('Trip, unprotected', 240)['max_m'], c('Trip, unprotected', 480)['max_m']]
    A('<h2 id="m3">3 &middot; Trusting Joukowsky, or a model without column separation</h2>')
    A('<p><strong>The mistake.</strong> The surge is taken as the Joukowsky head, &Delta;H = a&nbsp;&Delta;V&nbsp;/&nbsp;g, added to and taken from the working head. Or a model is run with column separation switched off because it runs faster and gives smooth curves.</p>')
    A('<p><strong>On the one pipeline.</strong> &Delta;H = 1,050 &times; %s / 9.81 = %s&nbsp;m, so the formula says %s&nbsp;m up and %s&nbsp;m down at the pump. Neither happens. '
      'Water cannot go below its vapour pressure, about &minus;10.1&nbsp;m, so the downsurge stops there and cavities form. '
      'A model without column separation lets the pressure fall to %s&nbsp;m, which is impossible, and shows no rise above the running head at all. '
      'With column separation the highest pressure at the pump is %s&nbsp;m, above the 136&nbsp;m class, and it comes about %d&nbsp;s after the trip, when the cavity at HP1 collapses.</p>'
      % (n(M3['v0'], 2), n(M3['dH']), n(M3['up'], 0), n(M3['down'], 0), n(NOCAV['min_m']), n(TRIP['max_m']), round(SS['Trip, unprotected']['hist']['t'][SS['Trip, unprotected']['hist']['M0'].index(max(SS['Trip, unprotected']['hist']['M0']))])))
    A(fig('Pressure at the pump after a trip', 'SurgeSpace. The dashed line is the same run without column separation; the grey lines are the Joukowsky estimate.', ch_jouk()))
    A(check('<p>The collapse peak depends on the model, so it is given as a range: %s&nbsp;m with unsteady friction, %s&nbsp;m with quasi-steady friction, %s and %s&nbsp;m with a little free gas in the water, '
            'and %s / %s&nbsp;m from the independent program at 240 and 480 reaches. Without column separation, the independent program gives %s&nbsp;m at 8&nbsp;km against SurgeSpace&rsquo;s %s&nbsp;m. '
            '<strong>Highest pressure after the trip: %d&ndash;%d&nbsp;m.</strong></p>'
            % (n(jr[0]), n(jr[1]), n(jr[2]), n(jr[3]), n(jr[4]), n(jr[5]), n(c('Trip, unprotected, no column separation')['min_m']), n(NOCAV['min_m']), int(min(jr)), round(max(jr)))))
    A('<p><strong>Do instead.</strong> Use Joukowsky to judge whether a study is needed, never to set the class. Run the model with column separation on, check the result on a finer grid, '
      'and quote collapse peaks as ranges. More in <a href="column-separation-cavity-collapse.html">column separation and cavity collapse</a>; the <a href="water-hammer-joukowsky-calculator.html">Joukowsky calculator</a> gives the first estimate.</p>')

    # 4
    ck1, ck2 = c('Air valves DN200, double, 200/200'), c('Air valves DN200, double, 200/50')
    sl = max((s for s in AV1['slams'] if s['id'] == 'HP2'), key=lambda s: s['surge'])
    A('<h2 id="m4">4 &middot; Fitting air valves at the summits and calling the line protected</h2>')
    A('<p><strong>The mistake.</strong> Large double-acting air valves go on every summit, the drawing says &ldquo;surge protection: air valves&rdquo;, and no transient run is made with them in.</p>')
    A('<p><strong>On the one pipeline.</strong> DN200 double-acting valves at HP1 and HP2 draw in %s&nbsp;m&sup3; and %s&nbsp;m&sup3; of air. The summits are held near atmospheric, but most of the line between and beyond them still falls to vapour pressure, '
      'and the largest cavity, %s&nbsp;m&sup3;, sits at 7&nbsp;km. Worse, a DN200 outflow orifice lets the air out so fast that the columns meet at speed: the highest pressure rises from %s&nbsp;m with no valves to %s&nbsp;m, '
      'and the valve at HP2 closes on a %s&nbsp;m slam. A DN50 outflow orifice keeps a cushion of air while the columns close, and the peak falls to %s&nbsp;m.</p>'
      % (n(AV1['air']['HP1'] / 1000), n(AV1['air']['HP2'] / 1000), n(AV1['cav_L'] / 1000), n(TRIP['max_m']), n(AV1['max_m']), n(sl['surge'], 0), n(AV2['max_m'])))
    A(tbl('Air valves at HP1 and HP2', ['Case', 'Highest (m)', 'Largest cavity', 'All cavities (m&sup3;)', 'Air drawn in, HP1 / HP2 (m&sup3;)'], [
        ['No air valves', n(TRIP['max_m']), '%s&nbsp;m&sup3; at %s&nbsp;km' % (n(TRIP['cav_L'] / 1000), km(TRIP['cav_at_m'])), n(TRIP['cav_sum_L'] / 1000), '&ndash;'],
        ['DN200 in, DN200 out', n(AV1['max_m']), '%s&nbsp;m&sup3; at %s&nbsp;km' % (n(AV1['cav_L'] / 1000), km(AV1['cav_at_m'])), n(AV1['cav_sum_L'] / 1000), '%s / %s' % (n(AV1['air']['HP1'] / 1000), n(AV1['air']['HP2'] / 1000))],
        ['DN200 in, DN50 out', n(AV2['max_m']), '%s&nbsp;L at %s&nbsp;km' % (n(AV2['cav_L'], 0), km(AV2['cav_at_m'])), n(AV2['cav_sum_L'] / 1000), '%s / %s' % (n(AV2['air']['HP1'] / 1000), n(AV2['air']['HP2'] / 1000))],
    ]))
    A(fig('Lowest pressure along the line', 'SurgeSpace, pump trip. The valves hold the summits; the line between them still reaches vapour.', ch_airvalves()))
    A(check('<p>The independent program uses the isothermal air valve model of Wylie and Streeter. DN200/DN200: highest %s&nbsp;m, cavity %s&nbsp;m&sup3; at 7&nbsp;km, air %s and %s&nbsp;m&sup3;. '
            'DN200/DN50: highest %s&nbsp;m, cavity %s&nbsp;L. SurgeSpace with quasi-steady friction gives %s and %s&nbsp;m.</p>'
            % (n(ck1['max_m']), n(ck1['cav_L'] / 1000), n(ck1['air_L'][0] / 1000), n(ck1['air_L'][1] / 1000), n(ck2['max_m']), n(ck2['cav_L'], 0),
               n(QS['Air valves DN200, double, 200/200']['max_m']), n(QS['Air valves DN200, double, 200/50']['max_m']))))
    A('<p><strong>Do instead.</strong> Treat air valves as one part of a scheme. Size the outflow orifice for the transient as well as for filling, and add a device that holds the pressure up between the summits. '
      'See <a href="air-valves-pipeline-safety.html">air valves on pipelines</a>.</p>')

    # 5
    A('<h2 id="m5">5 &middot; Setting the vessel pre-charge high &ldquo;to be safe&rdquo;</h2>')
    A('<p><strong>The mistake.</strong> A bladder vessel is sized, and its pre-charge is set high on the reasoning that more gas pressure means more protection. Or the pre-charge is left to the supplier.</p>')
    A('<p><strong>On the one pipeline.</strong> A 100&nbsp;m&sup3; bladder vessel at the pump, run with pre-charges from 10 to 90&nbsp;m:</p>')
    rows = []
    for p in PRES:
        v = VES(p); g = v['vessel']['M0']
        rows.append(['%d' % p, n(g['gas0']), n(g['maxGas']) + (' (empty)' if g['emptied'] else ''), n(v['min_m']), n(v['cav_sum_L'] / 1000) if v['cav_sum_L'] > 5 else '0', n(v['max_m'])])
    A(tbl('100 m&sup3; vessel, pump trip', ['Pre-charge (m)', 'Gas when running (m&sup3;)', 'Largest gas volume (m&sup3;)', 'Lowest pressure (m)', 'All cavities (m&sup3;)', 'Highest (m)'], rows))
    A(fig('Lowest pressure against pre-charge', 'SurgeSpace, 100 m³ bladder vessel at the pump.', ch_precharge()))
    A('<p>A bladder can only push water out while the gas expands. With a high pre-charge the bladder starts with more gas and reaches its full size, with no water left, before the flow in the main has stopped. '
      'From then on the line behaves as if there were no vessel: at 50&nbsp;m pre-charge the vapour cavities come back, and at 80&nbsp;m the highest pressure climbs back to %s&nbsp;m. '
      'At 35&nbsp;m the vessel just copes, with its largest gas volume at %s&nbsp;m&sup3; of 100, a margin nobody should accept. Too low is also worse: at 10&nbsp;m there is too little gas and the line falls to %s&nbsp;m.</p>'
      % (n(VES(80)['max_m'], 0), n(VES(35)['vessel']['M0']['maxGas']), n(VES(10)['min_m'])))
    sz = []
    for vol in (75, 100, 125, 150):
        cells = [str(vol)]
        for pre in (15, 20, 25):
            v = SS['Vessel %d m3, pre-charge %d m' % (vol, pre)] if vol != 100 else VES(pre)
            g = (v.get('vessel') or {}).get('M0')
            cells.append('%s' % n(v['min_m']) + (' <span class="fg-dim">(%d&nbsp;&#37;)</span>' % round(100 * g['maxGas'] / vol) if g else ''))
        sz.append(cells)
    A(tbl('Lowest pressure (m) by vessel size and pre-charge, with the largest gas volume as a share of the vessel', ['Vessel (m&sup3;)', 'Pre-charge 15&nbsp;m', 'Pre-charge 20&nbsp;m', 'Pre-charge 25&nbsp;m'], sz))
    v20, v35, v50 = c('Vessel 100 m3, pre-charge 20 m'), c('Vessel 100 m3, pre-charge 35 m'), c('Vessel 100 m3, pre-charge 50 m')
    v80 = [c('Vessel 100 m3, pre-charge 80 m')['max_m'], SS['Vessel VSEL m3, pre-charge 80 m']['max_m'], QS['Vessel VSEL m3, pre-charge 80 m']['max_m']]
    A(check('<p>The independent program computes the gas volume from the pre-charge on its own. At 20&nbsp;m: gas %s&nbsp;m&sup3; when running, largest %s&nbsp;m&sup3;, lowest pressure %s&nbsp;m (SurgeSpace: %s, %s, %s). '
            'At 35&nbsp;m: largest gas %s&nbsp;m&sup3;, lowest %s&nbsp;m (SurgeSpace: %s, %s). At 50&nbsp;m both programs empty the vessel and return to vapour. '
            'Once a vessel has emptied the peak is a collapse peak again: at 80&nbsp;m it is %d&ndash;%d&nbsp;m across the programs and grids.</p>'
            % (n(v20['vessel']['gas0']), n(v20['vessel']['maxGas']), n(v20['min_m']), n(VES(20)['vessel']['M0']['gas0']), n(VES(20)['vessel']['M0']['maxGas']), n(VES(20)['min_m']),
               n(v35['vessel']['maxGas']), n(v35['min_m']), n(VES(35)['vessel']['M0']['maxGas']), n(VES(35)['min_m']), int(min(v80)), round(max(v80)))))
    A('<p><strong>Do instead.</strong> Specify the pre-charge together with the size, and check the largest gas volume stays well below the vessel volume. Here 125&nbsp;m&sup3; at 20&nbsp;m keeps the whole line above atmospheric '
      'with the bladder at two thirds of its size. Put the pre-charge on the commissioning sheet and in the maintenance schedule: nitrogen leaks, and a vessel that has lost its pre-charge has lost its gas. '
      'More in <a href="surge-vessel-type-selection.html">choosing the vessel type</a> and the <a href="surge-vessel-sizing-calculator.html">vessel sizing calculator</a>.</p>')

    # 6
    lab = lambda law, T: 'Valve %s, %d s' % (law, T)
    A('<h2 id="m6">6 &middot; Specifying a valve closing time and not how it closes</h2>')
    A('<p><strong>The mistake.</strong> The specification says &ldquo;closing time not less than 60&nbsp;s&rdquo; (or 120, or 240), the stroke is linear, and the time is checked against 2L/a.</p>')
    A('<p><strong>On the one pipeline.</strong> The end valve is closed with the pump running. The pressure at the pump end, by valve type and stroke time:</p>')
    rows = []
    for law in ('gate', 'butterfly'):
        rows.append(['%s valve' % law.capitalize()] + [n(SS[lab(law, T)]['max_m']) if lab(law, T) in SS else '&ndash;' for T in (10, 23, 60, 120, 240, 600)])
    A(tbl('Highest pressure head at the pump (m), linear stroke', ['Valve', '10&nbsp;s', '23&nbsp;s', '60&nbsp;s', '120&nbsp;s', '240&nbsp;s', '600&nbsp;s'], rows))
    bt, gt = M6['travel']['butterfly']['s90'], M6['travel']['gate']['s90']
    A('<p>Even a 240&nbsp;s stroke, ten times 2L/a, leaves both valves above the 136&nbsp;m class. The reason is in the valve&rsquo;s characteristic on this line. '
      'A long, high-friction main takes most of the head, so the valve controls almost nothing until it is nearly shut: the butterfly still passes 90&nbsp;&#37; of the flow at %d&nbsp;&#37; open, the gate at %d&nbsp;&#37; open. '
      'The flow is stopped in the last part of the stroke only.</p>' % (round(bt * 100), round(gt * 100)))
    A(fig('Flow against valve travel', 'Quasi-steady flow through the line and the end valve at each opening, from the pump curve, the pipe friction and the valve&rsquo;s area law.', ch_travel()))
    e = M6['effective']
    A('<p>The effective closing time is that last part. For the butterfly at 240&nbsp;s it is about %s&nbsp;s, and Michaud&rsquo;s formula, &Delta;H = 2LV&nbsp;/&nbsp;(gT), gives %s&nbsp;m of rise for it; '
      'the model gives %s&nbsp;m. For the gate it is about %s&nbsp;s, shorter than one wave return, so the gate closes suddenly whatever its stroke time says.</p>'
      % (n(e['butterfly']['240']['T_eff'], 0), n(e['butterfly']['240']['michaud'], 0), n(SS[lab('butterfly', 240)]['max_m'] - 85.05, 0), n(e['gate']['240']['T_eff'], 0)))
    two = SS['Valve butterfly, two-stage 30 s to 15 %, then 210 s']
    A('<p>The fix costs nothing but a setting: close fast to 15&nbsp;&#37; in 30&nbsp;s, while the valve controls nothing, then slowly over the remaining 210&nbsp;s. Same total time, highest pressure %s&nbsp;m.</p>' % n(two['max_m']))
    A(fig('One stage against two', 'SurgeSpace, butterfly valve at the delivery end, pump running.', ch_twostage()))
    A(check('<p>The independent program uses the same area laws and its own valve boundary. Butterfly 23&nbsp;s: %s&nbsp;m (SurgeSpace %s); butterfly 240&nbsp;s: %s (%s); gate 240&nbsp;s: %s (%s); two-stage: %s (%s); butterfly 600&nbsp;s: %s (%s).</p>'
            % tuple(n(x) for x in (c('Valve butterfly, 23 s')['max_m'], SS[lab('butterfly', 23)]['max_m'], c('Valve butterfly, 240 s')['max_m'], SS[lab('butterfly', 240)]['max_m'],
                                    c('Valve gate, 240 s')['max_m'], SS[lab('gate', 240)]['max_m'], c([k for k in CK if 'two-stage' in k][0])['max_m'], two['max_m'],
                                    c('Valve butterfly, 600 s')['max_m'], SS['Valve butterfly, 600 s']['max_m']))))
    A('<p><strong>Do instead.</strong> Specify the closing curve as well as the time, and check it with the valve maker&rsquo;s flow-against-opening data on your line. A two-stage actuator or a programmed curve is cheaper than a higher pressure class. '
      'See <a href="valve-closure-gravity-main.html">valve closure on a gravity main</a> and the <a href="michaud-slow-closure-surge-calculator.html">Michaud calculator</a>.</p>')

    # 7
    A('<h2 id="m7">7 &middot; Designing for the stop you plan, not the one you get</h2>')
    A('<p><strong>The mistake.</strong> The pumps have variable speed drives, so the station will always ramp down, and the surge study models a ramped stop.</p>')
    rows = []
    for T, k, name in RAMPS:
        x = SS[k]; ck = c(k)
        rows.append([name, n(x['max_m']), n(x['min_m']), n(x['cav_sum_L'] / 1000) if x['cav_sum_L'] > 5 else '0', '%s / %s' % (n(ck['max_m']), n(ck['min_m']))])
    A('<p><strong>On the one pipeline.</strong> Stopping the pump by ramping its speed down, without any protection:</p>')
    A(tbl('Controlled stops and a power failure', ['Stop', 'Highest (m)', 'Lowest (m)', 'All cavities (m&sup3;)', 'Check: highest / lowest (m)'], rows))
    A(fig('Controlled stops of different lengths', 'SurgeSpace, no protection. Ramp 0 is a power failure.', ch_ramps()))
    A('<p>A 240&nbsp;s ramp keeps this line out of vapour, and a 120&nbsp;s ramp nearly does. A 30&nbsp;s &ldquo;soft stop&rdquo; still makes %s&nbsp;m&sup3; of vapour and %s&nbsp;m. '
      'But a power failure, a drive fault or an emergency stop stops the pump at once, and on this line that gives %s&nbsp;m. The ramp is the operating procedure; the protection has to be designed for the trip.</p>'
      % (n(SS['Stop ramp 30 s']['cav_sum_L'] / 1000), n(SS['Stop ramp 30 s']['max_m'], 0), n(TRIP['max_m'], 0)))
    A(check('<p>The independent program ramps the pump speed directly and agrees within 1&nbsp;m on every ramped row (last column of the table). The power failure row is the collapse peak of section 3, where it is given as a range.</p>'))
    A('<p><strong>Do instead.</strong> Write the stop and start ramps into the control philosophy, and size the protection for the power failure. '
      'See <a href="choosing-surge-protection.html">choosing surge protection</a> for the options on this line.</p>')

    # 8
    th = M8['thrust']
    A('<h2 id="m8">8 &middot; Sizing thrust blocks on the working pressure</h2>')
    A('<p><strong>The mistake.</strong> Thrust blocks are sized for the working pressure, the number on the hydraulic drawings.</p>')
    A('<p><strong>On the one pipeline.</strong> A 45&deg; horizontal bend at LP1 (5.5&nbsp;km, pipe at 12&nbsp;m). The resultant thrust is F = 2&nbsp;p&nbsp;A&nbsp;sin(&theta;/2), with A over the outside diameter, '
      '842&nbsp;mm for DN800 ductile iron (A = %s&nbsp;m&sup2;). The bearing area is for an allowable soil bearing pressure of 150&nbsp;kPa, assumed here; use the site&rsquo;s soil data.</p>' % n(3.14159265 * 0.842 ** 2 / 4, 3))
    names = [('working', 'Working pressure, steady running'), ('test', 'System test pressure, EN&nbsp;805 (%s&nbsp;bar)' % n(M8['STP_bar'])),
             ('trip_no_vessel', 'Pump trip with the vessel out of service'), ('valve_23s', 'End valve closed in 23&nbsp;s')]
    A(tbl('Thrust at the 45&deg; bend at LP1', ['Load case', 'Pressure (bar)', 'Thrust (kN)', 'Ratio to working', 'Bearing area at 150&nbsp;kPa (m&sup2;)'],
          [[lbl, n(th[k]['bar'], 2), n(th[k]['kN'], 0), n(M8['ratio'][k], 2), n(th[k]['block_m2_150kPa'], 2)] for k, lbl in names]))
    A('<p>The system test comes first, before the pipe has carried any water, and it loads the block %s times as hard as normal running. EN&nbsp;805 sets it, where the surge has been estimated rather than calculated, at the lower of '
      '1.5&nbsp;&times;&nbsp;MDP and MDP&nbsp;+&nbsp;5&nbsp;bar, with MDP the working pressure plus at least 2&nbsp;bar (%s&nbsp;bar here). The surge cases are higher still if the protection is out of service or a valve is closed too fast.</p>'
      % (n(M8['ratio']['test'], 1), n(M8['MDPa_bar'], 2)))
    A(check('<p>The thrust was also found as the vector sum of the two end forces, p&nbsp;A&nbsp;(1&nbsp;&minus;&nbsp;cos&nbsp;&theta;) and p&nbsp;A&nbsp;sin&nbsp;&theta;: %s&nbsp;kN at the test pressure, the same as the formula.</p>' % n(th['test']['kN_vector'], 0)))
    A('<p><strong>Do instead.</strong> Size each block for the highest of the test pressure and the surge envelope at that fitting, with measured soil properties, and say on the drawing which pressure it was sized for. '
      'The <a href="thrust-block-calculator.html">thrust block calculator</a> does the arithmetic.</p>')

    # 9
    A('<h2 id="m9">9 &middot; Leaving thermal movement off an above-ground crossing</h2>')
    A('<p><strong>The mistake.</strong> Where the main crosses a wadi on supports, it is drawn as a straight run between two anchor blocks, with no allowance for temperature.</p>')
    A('<p><strong>On the one pipeline.</strong> Suppose a %d&nbsp;m crossing in steel, %d&nbsp;&times;&nbsp;%s&nbsp;mm, which can be %d&nbsp;K hotter in the sun when empty than when it was fixed. '
      'With &alpha; = 12&nbsp;&times;&nbsp;10<sup>&minus;6</sup>/K and E = 207&nbsp;GPa:</p>' % (M9['L'], round(M9['OD'] * 1000), n(M9['wt'] * 1000), M9['dT']))
    A(tbl('Thermal movement of the crossing', ['Quantity', 'Formula', 'Value'], [
        ['Free expansion', '&Delta;L = &alpha;&nbsp;L&nbsp;&Delta;T', '%s&nbsp;mm' % n(M9['dL_mm'], 0)],
        ['Stress if fully restrained', '&sigma; = E&nbsp;&alpha;&nbsp;&Delta;T', '%s&nbsp;MPa' % n(M9['stress_MPa'])],
        ['Force on each anchor if fully restrained', 'F = &sigma;&nbsp;A, A = %s&nbsp;m&sup2;' % n(M9['area_m2'], 4), '%s&nbsp;MN (about %d&nbsp;t)' % (n(M9['force_MN'], 2), M9['force_t'])],
        ['Pressure end thrust at a sleeve or bellows joint, test pressure', 'F = p&nbsp;&pi;&nbsp;D<sub>o</sub>&sup2;/4', '%d&nbsp;kN' % M9['end_thrust_kN']],
    ]))
    A('<p>A pipe that cannot move pushes on its anchors with %s&nbsp;MN. A pipe that can move needs %s&nbsp;mm of room at a joint or a loop, guides that let it slide, and anchors that take the joint&rsquo;s pressure thrust and the support friction.</p>'
      % (n(M9['force_MN'], 1), n(M9['dL_mm'], 0)))
    A(check('<p>The anchor force was found a second way, from the strain the restraint removes: F = E&nbsp;A&nbsp;&Delta;L&nbsp;/&nbsp;L = %s&nbsp;MN. The end thrust from p&nbsp;&pi;&nbsp;r&sup2; is %d&nbsp;kN.</p>' % (n(M9['force_MN_check'], 2), M9['end_thrust_kN_check'])))
    A('<p><strong>Do instead.</strong> Decide for each exposed run whether it moves or is restrained, and design the anchors, guides and joints for that choice. '
      'The <a href="pipe-thermal-expansion-calculator.html">pipe thermal expansion calculator</a> covers the first step.</p>')

    # 10
    rw = M10['rows']; base = rw[0]
    A('<h2 id="m10">10 &middot; Hydrotesting with air in the line</h2>')
    A('<p><strong>The mistake.</strong> The section is filled quickly from the low end, the air valves are left shut or blocked, and the test starts as soon as the gauge reaches pressure.</p>')
    A('<p><strong>On the one pipeline.</strong> A 1&nbsp;km test section of DN800 holds %s&nbsp;m&sup3;. With the water and the pipe wall both elastic (bulk modulus 2.15&nbsp;GPa; ductile iron wall 11.7&nbsp;mm, E = 170&nbsp;GPa), '
      'raising it to the test pressure of %s&nbsp;bar takes %s&nbsp;m&sup3; of water. Trapped air changes everything:</p>' % (n(M10['volume_m3'], 0), n(M10['STP_bar']), n(base['water_m3'], 2)))
    A(tbl('1 km of DN800 at %s bar' % n(M10['STP_bar']), ['Air left in (% of volume)', 'Water to reach test pressure (m&sup3;)', 'Pressure drop from a 20&nbsp;L leak (bar)'],
          [[n(x['air_pct']), n(x['water_m3'], 2), n(x['drop_bar_20L'], 2)] for x in rw]))
    A('<p>With 1&nbsp;&#37; air the pump has to put in %s&nbsp;times the water, so the make-up water measured during the test means little, and a 20&nbsp;L leak drops the pressure by %s&nbsp;bar instead of %s: the air hides the leak. '
      'EN&nbsp;805 has a check for this. Drain water to drop the pressure by 1&nbsp;bar and measure it; the allowed volume is 1.2&nbsp;V&nbsp;&Delta;p&nbsp;(1/E<sub>w</sub> + D/(e&nbsp;E<sub>R</sub>)), here %s&nbsp;L. '
      'An airless section gives %s&nbsp;L; from about %s&nbsp;&#37; air it fails, which tells you to vent and start again.</p>'
      % (n(rw[2]['water_m3'] / base['water_m3'], 1), n(rw[2]['drop_bar_20L'], 2), n(base['drop_bar_20L'], 2), n(M10['air_check'][0]['allowed_L'], 0), n(M10['air_check'][0]['drained_L'], 0), n(M10['air_check_limit_pct'], 2)))
    A(check('<p>The water volume was found in closed form and again by integrating the compressibility of water, pipe and air over the pressure rise in 2,000 steps: %s and %s&nbsp;m&sup3; with 1&nbsp;&#37; air.</p>'
            % (n(rw[2]['water_m3'], 3), n(rw[2]['water_m3_check'], 3))))
    A('<p><strong>Do instead.</strong> Fill slowly from the low end with every air valve working, let the section stand, and run the air check before the main test.</p>')

    # close
    A('<h2 id="list">The ten, as a checklist</h2>')
    A('<ol class="fg-list">'
      '<li>Diameter chosen from the economic band, with the surge and the class deciding within it.</li>'
      '<li>Minimum envelope of the worst event drawn on the long section.</li>'
      '<li>Transient model with column separation; collapse peaks quoted as ranges.</li>'
      '<li>Air valves sized for the transient, with the outflow orifice checked for slam.</li>'
      '<li>Vessel pre-charge specified with the size; largest gas volume well inside the vessel.</li>'
      '<li>Valve closing curve specified, checked against flow-against-opening on this line.</li>'
      '<li>Protection designed for the power failure; ramps written into the control philosophy.</li>'
      '<li>Thrust blocks sized for the test pressure and the surge envelope at each fitting.</li>'
      '<li>Exposed runs either free to move or restrained, with anchors designed for the choice.</li>'
      '<li>Test sections filled slowly, vented, and air-checked before the pressure test.</li>'
      '</ol>')
    if web:
        A('__GET2__')
        A('<div class="callout green">\n  <span class="lbl">Related</span>\n  <ul class="clean">\n'
          '    <li><a href="surge-course.html">Surge analysis course</a>: the full reading order, on the same pipeline.</li>\n'
          '    <li><a href="choosing-surge-protection.html">Choosing surge protection</a>: vessel, flywheel, relief valve and air valves compared.</li>\n'
          '    <li><a href="https://surgespace.engspace.app" rel="noopener">SurgeSpace</a>: run every case in this guide yourself.</li>\n  </ul>\n</div>')
    A('<h2 id="refs">References &amp; standards</h2>\n<ol class="refs">'
      '<li>AWWA. <em>M11 Steel Pipe: A Guide for Design and Installation</em>, 5th ed. 2017 (thrust restraint, thermal movement).</li>'
      '<li>AWWA. <em>M51 Air Valves: Air-Release, Air/Vacuum, and Combination</em>, 2nd ed. 2016.</li>'
      '<li>EN&nbsp;805:2000. <em>Water supply. Requirements for systems and components outside buildings</em> (system test pressure, pressure test, air check).</li>'
      '<li>DIPRA. <em>Thrust Restraint Design for Ductile Iron Pipe</em>, 7th ed.</li>'
      '<li>Wylie, E.B. &amp; Streeter, V.L. <em>Fluid Transients in Systems</em>. Prentice Hall, 1993.</li>'
      '<li>Thorley, A.R.D. <em>Fluid Transients in Pipeline Systems</em>, 2nd ed. Professional Engineering Publishing, 2004.</li>'
      '<li>Bergant, A., Simpson, A.R. &amp; Tijsseling, A.S. Water hammer with column separation: a historical review. <em>Journal of Fluids and Structures</em> 22 (2006) 135&ndash;171.</li>'
      '</ol>')
    return '\n\n'.join(o)


GET = r"""<div class="fg-get" id="__ID__">
  <div class="fg-get-text">
    <p class="fg-get-t">The field guide as a PDF</p>
    <p class="fg-get-d">The same ten mistakes on A4, with every table and chart, to keep or print. Free: enter your email and the download appears at once. You will also get new articles; unsubscribe at any time.</p>
  </div>
  <form class="fg-get-f" action="https://abokhatwa.us20.list-manage.com/subscribe/post?u=645cde9278168c77168879d6b&amp;id=1891a44d03&amp;f_id=003dc2e1f0" method="post" target="mc_fg_hidden" onsubmit="return fgSubmit(this)">
    <input type="email" name="EMAIL" placeholder="name@domain.com" autocomplete="email" required aria-label="Email address">
    <div aria-hidden="true" style="position:absolute;left:-5000px;width:0;height:0;overflow:hidden;"><input type="text" name="b_645cde9278168c77168879d6b_1891a44d03" tabindex="-1" value=""></div>
    <button type="submit">Get the PDF</button>
  </form>
  <p class="fg-get-m" role="status"></p>
  <p class="fg-get-ok" hidden><a class="fg-get-dl" href="pipeline-checklist.pdf" download>Download the field guide (PDF, __SIZE__)</a></p>
</div>"""

STYLE = r"""<style>
.fg-fig{margin:28px 0;padding:16px 16px 10px;border:1px solid var(--border);border-radius:3px;background:var(--sheet,var(--bg-2));}
.fg-fig svg{max-width:100%;}
.pdf-btn{display:none !important;}
.fg-check{border-inline-start:3px solid var(--air);}
.fg-dim{color:var(--text-tertiary);font-size:.92em;}
.fg-list li{margin:0 0 6px;}
.fg-get{margin:30px 0;padding:20px;border:1px solid var(--border);border-inline-start:3px solid var(--water);border-radius:3px;background:var(--sheet,var(--bg-2));}
.fg-get-t{font-weight:600;color:var(--text-primary);font-size:17px;margin:0 0 4px;}
.fg-get-d{color:var(--text-secondary);font-size:14.5px;line-height:1.55;margin:0 0 12px;}
.fg-get-f{display:flex;gap:10px;flex-wrap:wrap;margin:0;}
.fg-get-f input[type=email]{flex:1 1 220px;min-width:0;padding:11px 14px;border-radius:3px;border:1px solid var(--border);background:var(--bg);color:var(--text-primary);font:inherit;font-size:15px;}
.fg-get-f button,.fg-get-dl{padding:11px 18px;border-radius:3px;border:0;background:var(--accent);color:var(--on-accent);font:inherit;font-weight:600;font-size:15px;cursor:pointer;text-decoration:none;display:inline-block;}
.fg-get-f button:focus-visible,.fg-get-dl:focus-visible{outline:2px solid var(--text-primary);outline-offset:2px;}
.fg-get-m{font-size:13px;color:var(--text-tertiary);margin:8px 0 0;min-height:1em;}
.fg-get-m.err{color:var(--danger);}
.fg-get-ok{margin:4px 0 0;}
@media print{.fg-get{display:none;}}
</style>"""

SCRIPT = r"""<iframe name="mc_fg_hidden" style="display:none;width:0;height:0;border:0;" aria-hidden="true" tabindex="-1"></iframe>
<script>
function fgSubmit(f){
  var box=f.parentNode, msg=box.querySelector('.fg-get-m'), v=f.EMAIL.value.trim(), p=v.split('@');
  var ok=p.length===2&&p[0].length>=1&&p[1].indexOf('.')>0&&p[1].split('.').pop().length>=2;
  if(!ok){msg.textContent='Please enter a valid email address, for example name@domain.com.';msg.className='fg-get-m err';return false;}
  msg.className='fg-get-m';msg.textContent='Sending…';
  setTimeout(function(){f.hidden=true;msg.textContent='Thank you. Your download is ready.';box.querySelector('.fg-get-ok').hidden=false;
    if(window.gtag)gtag('event','lead_magnet_download',{event_category:'engagement',event_label:'pipeline_field_guide_pdf'});},700);
  return true;
}
</script>"""

SPEC = dict(
    slug='pipeline-checklist', cat='pipeline', mins=24,
    date_iso='2026-12-11', date_human='December 2026', date_ar='ديسمبر 2026',
    title='Ten Costly Mistakes in Pressure Pipeline Design: A Field Guide, Worked on One Pipeline',
    breadcrumb='Free Field Guide', tag_line='Free Field Guide &middot; Pipelines &middot; Surge',
    desc='Ten design mistakes made on purpose on one 12 km DN800 pumped main, with the numbers each one produces: diameter, profile, Joukowsky, air valves, vessel pre-charge, valve closure, controlled stops, thrust blocks, thermal movement and the hydrotest. Every result checked twice. Free PDF.',
    og_desc='Ten pipeline design mistakes made on purpose on one 12 km main, with the numbers each produces and an independent check of every result. Free to read, free PDF.',
    ld_desc='A field guide to ten costly mistakes in pressure pipeline design, each worked on the same 12 km DN800 pumped main with surge model results and independent checks.',
    img_alt='Long section of the 12 km DN800 main with its steady hydraulic grade line',
)


def main():
    import gen_article as GA
    os.chdir(ROOT)
    pdf = os.path.join(ROOT, 'pipeline-checklist.pdf')
    size = '%.1f MB' % (os.path.getsize(pdf) / 1e6) if os.path.getsize(pdf) > 1e6 else '%d KB' % (os.path.getsize(pdf) // 1024)
    body = build_body(web=True)
    get = lambda i: GET.replace('__ID__', 'get-pdf' if i == 1 else 'get-pdf-2').replace('__SIZE__', size)
    body = body.replace('__GET1__', get(1)).replace('__GET2__', get(2))
    s = dict(SPEC, body=STYLE + '\n' + body + '\n' + SCRIPT, charts='')
    html = GA.build_html(s)
    # the hero is the long section itself, drawn, instead of a photograph
    html = re.sub(r'<div class="hero-img-wrap">.*?</div>', '<div class="hero-img-wrap fg-hero" style="padding:18px 16px 8px;background:var(--sheet,var(--bg-2));border:1px solid var(--border);border-radius:3px;">\n  %s\n</div>' % ch_profile(), html, count=1, flags=re.S)
    import surgespace_boxes as ssb
    BX = ssb.boxes()
    if SPEC['slug'] in BX:
        html = ssb.place(html, ssb.render(SPEC['slug'], BX))
    io.open('pipeline-checklist.html', 'w', encoding='utf-8').write(html)
    p = 'sitemap.xml'; t = io.open(p, encoding='utf-8').read()
    t = re.sub(r'(<loc>https://abokhatwa\.com/pipeline-checklist\.html</loc>\s*<lastmod>)[^<]*', r'\g<1>' + SPEC['date_iso'], t, count=1)
    io.open(p, 'w', encoding='utf-8').write(t)
    io.open(os.path.join(HERE, 'body_print.html'), 'w', encoding='utf-8').write(build_body(web=False))
    print('pipeline-checklist.html', len(html) // 1024, 'KB; print body written')


if __name__ == '__main__':
    main()
