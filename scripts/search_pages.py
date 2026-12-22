#!/usr/bin/env python3
"""Titles, descriptions, the "In short" answers and the related links of the pages that bring most search visits.
Edit the text here and run:  python3 scripts/search_pages.py      (--check only reports)"""
import html, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
CHECK = '--check' in sys.argv
PAGES = {
 'surge-vessel': ('Surge Vessel Sizing and Design for Pumping Stations',
  'How to size a surge vessel for a pumping station, step by step: gas volume, pre-charge, trip runs and checks, worked on a 12 km DN800 main.',
  'How do you size a surge vessel?',
  'Find the gas pressure while pumping, in absolute terms. Set the lowest and highest pressure the line may reach. Estimate the gas volume from H&middot;V<sup>1.2</sup> = constant, then run a pump trip and adjust the gas, the shell and the connection until the whole line stays inside both limits with water left in the vessel. On the 12 km DN800 main below that gives a <strong>20&nbsp;m&sup3; vessel with 3.5&nbsp;m&sup3; of gas</strong>. For your own line, use the <a href="surge-vessel-sizing-calculator.html">surge vessel calculator</a> or enter the full profile in <a href="my-project.html">My Project</a>; both simulate the trip.'),
 'hammer-transient-simulation-workflow': (None,
  'Your first transient run in Bentley HAMMER: pump shutdown, wave speed, calculation options, starting conditions and how to read the envelope. PDF included.',
  'How do you run a transient simulation in Bentley HAMMER?',
  'Start from a working steady model and reduce it to an equivalent skeleton. Set the pump to shut down, enter its inertia and specific speed, and give every pipe a wave speed. Choose the run duration and report points, start from a time step with the pump on, define the profile, then validate and compute. Read the minimum and maximum envelope first.'),
 'pressure-management-dma': ('Pressure Management and DMA Design: PRVs and Leakage',
  'How pressure management and district metered areas cut leakage: the N1 leakage law, minimum night flow, DMA size, and fixed, time or flow-modulated PRVs.',
  'How much does lower pressure reduce leakage?',
  'Leakage changes with pressure to the power N<sub>1</sub>, usually between 0.5 and 1.5. With N<sub>1</sub>&nbsp;=&nbsp;1, lowering the average pressure from 55&nbsp;m to 38&nbsp;m removes about <strong>31&nbsp;% of the leakage</strong>. A district metered area of roughly 500 to 3,000 connections, with a metered inlet and a pressure reducing valve, is the usual way to do it.'),
 'distribution-network-looped-branched': ('Looped vs Branched Water Distribution Networks',
  'Looped or branched water network? Pressure, reliability, water quality, fire flow and cost compared, with worked numbers and three interactive charts.',
  'Looped or branched: which water network is better?',
  'Loop the supply mains wherever a break must not cut off customers or where hydrants need fire flow. Keep branches for short service connections and low-density edges. Feeding a point from two sides halves the flow in each pipe and cuts its head loss to about <strong>28&nbsp;%</strong>, for roughly 20 to 40&nbsp;% more pipe length in the supply mains.'),
 'chiller-plant-design': ('Chiller Plant Design: Configurations, Sizing, Low Delta-T',
  'Chiller plant design guide: primary-secondary or variable primary flow, how many chillers, part-load staging, low delta-T syndrome and installation faults.',
  'How do you design a chiller plant?',
  'Start from an honest load with diversity. Split it into several chillers with one spare, so the plant can follow part load near its best efficiency. Choose the piping: variable primary flow, or primary-secondary with a decoupler. Then protect the temperature difference, because flow = kW&nbsp;/&nbsp;(4.187&nbsp;&times;&nbsp;&Delta;T): 1,000&nbsp;kW needs <strong>43&nbsp;L/s at 5.5&nbsp;&deg;C</strong> and twice that if the difference falls by half.'),
 'mechanical-floors-tall-buildings': ('Mechanical Floors in Tall Buildings: Spacing and Design',
  'What is a mechanical floor, how many does a tall building need, and what sets the spacing? Zone heights by system, area cost and layout, with numbers.',
  'What is a mechanical floor?',
  'A mechanical floor is a storey given to building plant: tanks, pumps, heat exchangers and air handling units. Its main job is to break the water pressure, which grows by 0.0981&nbsp;bar for every metre of height. The spacing follows the system with the shortest zone: about <strong>36&nbsp;m</strong> for domestic water zoned on tap comfort alone, or about <strong>122&nbsp;m</strong> for a 12&nbsp;bar fire standpipe once pressure reducing valves serve the taps. Megatall towers usually have five to ten.'),
 'surge-scenarios-pump-stations': ('Surge Scenarios for Pumping Stations: Which One Governs?',
  'Pump trip, start-up, check valve slam or valve closure: which surge event governs a pumping station, why, and which protection each one sizes.',
  'Which surge scenario governs a pumping station?',
  'The loss of power to all pumps together almost always sets the <strong>lowest</strong> pressure, so it sizes the surge vessel. The <strong>highest</strong> pressure is a contest between the wave returning after that trip, check valve slam and an emergency valve closure. Run them all and design to the envelope.'),
 'refuse-chutes-waste-tall-buildings': ('Refuse Chute Design for High-Rise Buildings',
  'Refuse chute design for tall buildings: impact energy, fire protection, odour extract, noise, recycling and waste room sizing, with worked numbers.',
  'What does a refuse chute need in a tall building?',
  'A fire-rated shaft with self-closing rated hopper doors and sprinklers inside, a fan at the top that keeps the chute under negative pressure, a discharge built for the impact, resilient mounting away from bedrooms, and a waste room sized on real waste and collection intervals. Height adds little beyond the first 60&nbsp;m: a 5&nbsp;kg bag lands with about 1,560&nbsp;J from 60&nbsp;m and <strong>2,040&nbsp;J from 600&nbsp;m</strong>.'),
 'water-hammer-control-valve': ('Water Hammer and Valve Closure Time: Formula, Calculator',
  'How long should a valve take to close? The 2L/a rule, the Joukowsky equation, a slow-closure formula, a worked 2 km example and an interactive calculator.',
  'How long should a control valve take to close?',
  'Longer than the critical time 2L/a, and at least five times that as a first choice. On the 2&nbsp;km steel main below 2L/a is 4&nbsp;s: closing within 4&nbsp;s adds <strong>15&nbsp;bar</strong>, closing over 20&nbsp;s about <strong>3&nbsp;bar</strong>. Confirm it with the real valve curve, because on a long line most of the flow is cut in the last part of the stroke.'),
 'pump-life-cycle-cost': ('Pump Life Cycle Cost: Formula and Worked Example',
  'What does a pump cost over 20 years? The life cycle cost formula, energy cost, payback of a better pump and a worked 200 kW example with charts.',
  'What is the life cycle cost of a pump?',
  'It is everything the pump costs over its service life: purchase, installation, energy, operation, maintenance, downtime and disposal, in present value. A pump taking 200&nbsp;kW for 6,000&nbsp;hours a year at $0.08/kWh costs about <strong>$1.3&nbsp;million over 20 years</strong> at a 6&nbsp;% discount rate. Energy is 84&nbsp;% of it and the purchase price 6&nbsp;%.'),
 'hammer-transient-tips': ('HAMMER Transient Results Explained: Air Valves and Spikes',
  'Why do results get worse after adding air valves? Five puzzling Bentley HAMMER results explained, with the setting or model change that answers each one.',
  'Why does adding an air valve raise the surge in HAMMER?',
  'The valve lets air in when the pressure drops, and then lets it out too fast when the pressure returns. The two water columns meet at speed and make a second surge. A smaller outflow orifice, or a valve that releases the last air slowly, cushions it.'),
}
N = {'potable-pump-station-anatomy': 'potable water pumping station design', 'wastewater-pump-station-design': 'wastewater pump station design', 'chiller-plant-design': 'chiller plant design',
     'mechanical-floors-tall-buildings': 'mechanical floors in tall buildings', 'refuse-chutes-waste-tall-buildings': 'refuse chute design', 'pressure-management-dma': 'pressure management and DMAs',
     'distribution-network-looped-branched': 'looped and branched networks', 'pump-life-cycle-cost': 'pump life cycle cost', 'megatall-handbook': 'the Megatall MEP Handbook', 'surge-scenarios-pump-stations': 'surge scenarios for pumping stations'}
LINKS = {
 'wastewater-pump-station-design': ['potable-pump-station-anatomy'], 'pump-life-cycle-cost': ['potable-pump-station-anatomy'], 'strategic-water-storage-sizing': ['potable-pump-station-anatomy'],
 'npsh-water-infrastructure': ['potable-pump-station-anatomy'], 'parallel-series-pump-operation': ['potable-pump-station-anatomy', 'pump-life-cycle-cost'], 'surge-scenarios-pump-stations': ['potable-pump-station-anatomy', 'wastewater-pump-station-design'],
 'potable-pump-station-anatomy': ['wastewater-pump-station-design', 'pump-life-cycle-cost'], 'wastewater-force-main-surge': ['wastewater-pump-station-design'], 'wet-well-vortex-design': ['wastewater-pump-station-design', 'potable-pump-station-anatomy'],
 'basement-dewatering-drainage-tall-buildings': ['wastewater-pump-station-design', 'megatall-handbook'], 'cooling-towers-heat-rejection-tall-buildings': ['chiller-plant-design', 'megatall-handbook'], 'thermal-energy-storage-tall-buildings': ['chiller-plant-design', 'megatall-handbook'],
 'district-cooling-ets-tall-buildings': ['chiller-plant-design', 'megatall-handbook'], 'chilled-water-diversity-megatall': ['chiller-plant-design'], 'cooling-load-modelling-tall-buildings': ['chiller-plant-design'], 'refrigerant-systems-tall-buildings': ['chiller-plant-design'],
 'domestic-water-tall-buildings': ['mechanical-floors-tall-buildings', 'megatall-handbook'], 'firefighting-tall-buildings': ['mechanical-floors-tall-buildings', 'megatall-handbook'], 'chilled-water-pumps-tall-buildings': ['mechanical-floors-tall-buildings', 'megatall-handbook'],
 'stack-effect-tall-buildings': ['refuse-chutes-waste-tall-buildings', 'mechanical-floors-tall-buildings', 'megatall-handbook'], 'building-movement-mep-tall-buildings': ['mechanical-floors-tall-buildings'],
 'kitchen-exhaust-grease-risers-tall-buildings': ['refuse-chutes-waste-tall-buildings'], 'mechanical-floors-tall-buildings': ['refuse-chutes-waste-tall-buildings', 'chiller-plant-design', 'megatall-handbook'], 'vibration-noise-control-tall-buildings': ['refuse-chutes-waste-tall-buildings', 'mechanical-floors-tall-buildings'],
 'drainage-stormwater-tall-buildings': ['refuse-chutes-waste-tall-buildings', 'megatall-handbook'], 'distribution-network-looped-branched': ['pressure-management-dma'], 'looped-network-prv-transients': ['distribution-network-looped-branched', 'pressure-management-dma'],
 'cavitation-prvs-fcvs': ['pressure-management-dma'], 'transient-model-demands-network-detail': ['distribution-network-looped-branched'], 'reading-pump-curves': ['pump-life-cycle-cost', 'potable-pump-station-anatomy'],
 'vfd-myth-hydraulic-design': ['pump-life-cycle-cost'], 'system-head-curve-operating-point': ['pump-life-cycle-cost'], 'booster-stations-series-surge': ['surge-scenarios-pump-stations', 'potable-pump-station-anatomy'], 'check-valve-hammer': ['surge-scenarios-pump-stations'],
}
A, B = '<!-- in-short -->', '<!-- /in-short -->'; C, D = '<!-- see-also -->', '<!-- /see-also -->'
stale = []
def save(p, old, new):
    if new == old: return
    stale.append(p)
    if not CHECK: open(p, 'w', encoding='utf-8').write(new)
def strip(s, a, b): return re.sub(re.escape(a) + '.*?' + re.escape(b) + r'\n?', '', s, flags=re.S)
for slug, (title, desc, q, ans) in PAGES.items():
    p = slug + '.html'; s0 = s = open(p, encoding='utf-8').read(); s = strip(s, A, B)
    assert len(desc) <= 160 and (not title or len(title) <= 60), (slug, len(desc), title and len(title))
    if title: s = re.sub(r'<title>.*?</title>', lambda m: '<title>%s | Mohamed Abokhatwa</title>' % html.escape(title, quote=False), s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc), s, count=1)
    box = f'{A}<aside class="in-short" aria-label="In short"><p class="is-q">{q}</p><p>{ans}</p></aside>{B}\n'
    i = s.index('<div class="article-body">') + len('<div class="article-body">'); lead = re.compile(r'\s*<p class="lead">.*?</p>\n?', re.S).match(s, i)
    if lead: i = lead.end()
    else:
        nl = s.index('\n', i) + 1; i = nl if not s[i:nl].strip() else i
    save(p, s0, s[:i] + box + s[i:])
for slug, to in LINKS.items():
    p = slug + '.html'; s0 = s = open(p, encoding='utf-8').read(); s = strip(s, C, D)
    m = list(re.finditer(r'<h2[^>]*>\s*(?:\d+\W*)?References', s)); assert len(m) == 1 and slug not in to, slug
    links = ['<a href="%s.html">%s</a>' % (t, N[t]) for t in to]; txt = links[0] if len(links) == 1 else ', '.join(links[:-1]) + ' and ' + links[-1]
    save(p, s0, s[:m[0].start()] + f'{C}<p class="see-also">Read next: {txt}.</p>{D}\n' + s[m[0].start():])
if CHECK and stale: print('search_pages: out of date:', ', '.join(stale), '\nrun python3 scripts/search_pages.py'); sys.exit(1)
print(f'search_pages: {len(PAGES)} answers, {len(LINKS)} pages with related links, {len(stale)} updated')
