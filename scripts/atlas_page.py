"""water-atlas.html: published figures of the Kingdom's long water pipelines, with my own ground lines and energy estimates. Used by idea_pages.py.
Every published figure carries its source. No station positions and no surveyed routes. python3 scripts/atlas_page.py prints the table."""
import html, json, math, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G, RHO, NU = 9.80665, 998.2, 1.004e-6; WIRE = 0.8 * 0.95; DESAL = 3.5
# every source: short name, publisher, title, date, address. Public pages only. Facts are restated in my own words; nothing is copied.
S = {
 'wtco': ('WTCO, 2025', 'Water Transmission Company (WTCO)', 'Company presentation, marked Public', 'May 2025', 'https://www.watermeetsmoney.com/wp-content/uploads/2025/05/Saudi-roadshow-5-WTCO.pdf'),
 'gwr': ('Guinness, 2023', 'Guinness World Records', 'Largest network of water pipelines', '15 November 2023', 'https://guinnessworldrecords.com/world-records/496790-largest-network-of-water-pipelines'),
 'limak': ('Limak', 'Limak', 'Ras Al Khair-Riyadh Water Supply Line System', '', 'https://limak.com.tr/sectors/construction/projects/projects-completed/pipe-lines/ras-al-khair-riyadh-water-supply-line-system-saudi-arabia'),
 'meed09': ('MEED, 2009', 'MEED', 'Al-Rashid bids low for Ras al-Zour pipeline', '2009', 'https://www.meed.com/al-rashid-bids-low-for-ras-al-zour-pipeline/'),
 'sprak': ('Saudipedia', 'Saudipedia, Ministry of Media', 'Ras Al-Khair Desalination Plant', '2021', 'https://saudipedia.com/en/ras-al-khair-desalination-plant'),
 'sulzer': ('Sulzer, 2019', 'Sulzer', 'Fresh water for people in a desert city, Annual Report 2019', '2019', 'https://report.sulzer.com/ar19/en/fresh-water-for-people-in-a-desert-city/'),
 'ilf': ('WaterWorld, 2009', 'WaterWorld, text by ILF Consulting Engineers', 'Water transmission project to provide reliable water supply for residents of Riyadh', '29 July 2009', 'https://www.waterworld.com/home/article/16218128/water-transmission-project-to-provide-reliable-water-supply-for-residents-of-riyadh'),
 'swm': ('Smart Water Magazine', 'Smart Water Magazine', 'Jubail-Buraydah water project reaches $2.3 billion financial close', '2025', 'https://smartwatermagazine.com/news/saudi-water-partnership-company/jubail-buraydah-water-project-reaches-23-billion-financial'),
 'aleqt25': ('Al-Eqtisadiah, 2025', 'Al-Eqtisadiah, from the Saudi Press Agency', 'Signing of the Jubail to Buraydah pipeline agreements (in Arabic)', '3 March 2025', 'https://www.aleqt.com/2025/03/04/article_2757961.html'),
 'meed26a': ('MEED, June 2026', 'MEED', "Saudi's WTCO considers equity model for water schemes", '29 June 2026', 'https://guest.meed.com/saudis-wtco-considers-equity-model-for-water-schemes/'),
 'mgc': ('MGC', 'Mutlaq Al Ghowairi Contracting (MGC)', 'Khobar-Hofuf Water Transmission System Phase II', '', 'https://mgc.com.sa/projects/khobar-hofuf-water-transmission-system-phase-ii/'),
 'meed26b': ('MEED, December 2026', 'MEED', 'WTCO receives Jubail-Buraidah water transmission bids', '14 December 2026', 'https://guest.meed.com/wtco-receives-jubail-buraidah-water-transmission-bids/'),
 'watan': ('Al Watan, 2026', 'Al Watan', 'Water Authority: desalinated water reaches the west of Madinah for the first time (in Arabic)', '4 March 2026', 'https://www.alwatan.com.sa/ampArticle/1178120'),
 'spyan': ('Saudipedia', 'Saudipedia, Ministry of Media', 'Yanbu Water Desalination Plant', '2021', 'https://saudipedia.com/en/yanbu-water-desalination-plant'),
 'mewa45': ('Ministry, 2023', 'Ministry of Environment, Water and Agriculture', 'Signing of the Rayis to Rabigh pipeline agreement (in Arabic)', 'September 2023', 'https://www.mewa.gov.sa/ar/MediaCenter/News/Pages/News7062020.aspx'),
 'sgp': ('Saudi Gulf Projects', 'Saudi Gulf Projects', 'Rayis-Rabigh IWTP: $640M Water Pipeline Enters Operation', '18 December 2026', 'https://www.saudigulfprojects.com/2026/12/rayis-rabigh-iwtp-640-million-water-transmission-pipeline-operation-saudi-arabia/'),
 'aawsat': ('Asharq Al-Awsat, 2013', 'Asharq Al-Awsat', 'Shoaibah passes its first test with 27 million m\u00b3 for the holy sites (in Arabic)', '21 October 2013', 'https://aawsat.com/node/6867'),
 'bv': ('Black & Veatch', 'Black & Veatch', 'Shoaibah to Jeddah Water Transfer Project', '', 'https://www.bv.com/projects/shoaibah-to-jeddah-water-transfer-project-fulfills-critical-need-to-improve'),
 'an17': ('Arab News, 2017', 'Arab News', "Turkey's Mapa wins prestigious order for Arafat-Taif Water Transmission System", '29 October 2017', 'https://www.arabnews.com/saudi-arabia/turkeys-mapa-wins-prestigious-order-for-arafat-taif-water-transmission-system-1184781'),
 'alain': ('Al Ain News, 2020', 'Al Ain News', 'The longest water transmission line, through the Sarawat mountains (in Arabic)', '17 September 2020', 'https://al-ain.com/article/longest-water-transmission-sarawat-mountains-saudi'),
 'spsh': ('Saudipedia', 'Saudipedia, Ministry of Media', 'Shuqaiq Water Desalination Plant', '2021', 'https://saudipedia.com/en/article/2806/government-and-politics/water-and-agriculture/shuqaiq-water-desalination-plant'),
 'afry': ('AFRY', 'AFRY', 'Shuqaiq Phase 3 Water Transmission System, Saudi Arabia', '', 'https://afry.com/en/project/shuqaiq-phase-3-water-transmission-system-saudi-arabia'),
 'mewa44': ('Ministry, 2023', 'Ministry of Environment, Water and Agriculture', 'Opening of 27 water, environment and development projects in Asir (in Arabic)', 'February 2023', 'https://www.mewa.gov.sa/ar/MediaCenter/News/Pages/News5852020.aspx'),
 'swa': ('Water Authority, 2024', 'Saudi Water Authority', 'First Water Pump For Mecca Region Launched', '8 June 2024', 'https://www.swa.gov.sa/en/news/7'),
 'sabq': ('Sabq, 2018', 'Sabq', 'Opening of the Taif to Baha water transmission system (in Arabic)', '14 March 2018', 'https://sabq.org/article/9M_aVHJ'),
 'nespak': ('NESPAK', 'NESPAK', 'Hofuf Pipeline System, Saudi Arabia', '', 'https://nespak.com.pk/ajax/projects/hofuf.html'),
 'meed08': ('MEED, 2008', 'MEED', 'Turks sign water pipeline contract for Eastern Province', '3 March 2008', 'https://www.meed.com/turks-sign-water-pipeline-contract-for-eastern-province/'),
 'swmrq': ('Smart Water Magazine, 2025', 'Smart Water Magazine', 'Vision Invest named preferred bidder for Riyadh-Qassim IWTP', '26 December 2025', 'https://smartwatermagazine.com/news/saudi-water-partnership-company/vision-international-investment-company-named-preferred-bidder'),
 'okaz25': ('Okaz, 2025', 'Okaz', 'Water Transmission Company announces tenders for engineering and construction contractors (in Arabic)', '9 September 2025', 'https://www.okaz.com.sa/news/local/2212590'),
 'meed25': ('MEED, 2025', 'MEED', 'Transmission projects drive Saudi water sector growth', '16 September 2025', 'https://guest.meed.com/transmission-projects-drive-saudi-water-sector-growth/'),
 'g5': ('Smart Water Magazine, 2023', 'Smart Water Magazine', "Saudi Arabia's Group Five secures $800 million contract for water transmission pipeline", '6 November 2023', 'https://smartwatermagazine.com/news/smart-water-magazine/saudi-arabias-group-five-secures-800-million-contract-water-transmission'),
 'meed23': ('MEED, 2023', 'MEED', "Saudi's $6.7bn water transmission plan accelerates", '25 May 2023', 'https://guest.meed.com/utility-pushes-67bn-water-transmission-plan/'),
}
N = {k: i + 1 for i, k in enumerate(S)}
# key, name, from, to, km, m3/day, (diameter m, lines), end level if published, facts [(label, value, source)], one line about it
P = [
 ('ras', 'Ras Al-Khair to Riyadh', 'Ras Al-Khair', 'Riyadh', 481, 900000, (1.829, 2), None, [('Length', '268 km, then 213 km more to Riyadh', 'meed09'), ('Flow', '900,000 m³ a day', 'sprak'), ('Pipe', 'Two steel lines, 72 inch', 'limak'), ('Pumping stations', '3', 'sprak')], 'Friction costs more here than the climb. The city is only about 620 m above the sea, but the water has to travel 481 km.'),
 ('jubail', 'Jubail to Riyadh', 'Jubail', 'Riyadh', 412, 1200000, None, None, [('Newest line, phase 3', '412 km, twin pipes', 'sulzer'), ('Its flow', '1,200,000 m³ a day', 'sulzer'), ('Lines A and B', '466 km, 830,000 m³ a day, since 1983', 'ilf'), ('Line C', '390 km, 380,000 m³ a day, since 1995', 'ilf')], 'Riyadh has drunk from the Gulf since 1983. The estimate below is for the newest line only.'),
 ('qassim', 'Jubail to Buraydah', 'Jubail', 'Buraydah', 587, 650000, None, None, [('Length', '587 km', 'aleqt25'), ('Flow', '650,000 m³ a day', 'aleqt25'), ('Storage', '1,634,500 m³', 'aleqt25'), ('State', 'Financed, to start in 2029', 'swm')], 'The longest line drawn here. Its storage holds two and a half days of its flow.'),
 ('hafar', 'Ras Al-Khair to Hafar Al-Batin', 'Ras Al-Khair', 'Hafar Al-Batin', 384, 110000, (1.118, 1), None, [('Length', '384 km', 'sprak'), ('Flow', 'About 110,000 m³ a day', 'sprak'), ('Pipe', '4 to 44 inch', 'sprak'), ('Storage', '130,000 m³ in 11 tanks', 'sprak')], 'A long way for a small flow. The estimate uses the largest pipe, 44 inch, over the whole length.'),
 ('hofuf', 'Khobar to Hofuf', 'Khobar', 'Hofuf', 140, 530000, (2.032, 1), None, [('Length, phase 2', '140 km', 'meed26a'), ('Flow', 'More than 530,000 m³ a day', 'meed26a'), ('Pipe', '135.3 km of 80 inch steel', 'mgc'), ('Storage at Hofuf', 'Two tanks of 170,000 m³', 'mgc'), ('Completed', '2024', 'meed26b')], 'It takes Gulf water to Al-Ahsa. The land rises gently, so climb and friction are both small.'),
 ('yanbu', 'Yanbu to Madinah', 'Yanbu', 'Madinah', 230, 550000, None, None, [('Length, phase 4', '230 km', 'watan'), ('Flow', '550,000 m³ a day', 'watan'), ('Pumping stations, phase 4', '2', 'spyan'), ('Water first reached Madinah', '1981', 'spyan')], 'Madinah is about 630 m above the sea, with mountains on the way. Phase 4 brought water to the west of the city in 2026.'),
 ('rayis', 'Rayis to Rabigh', 'Ar Rayis', 'Rabigh', 150, 500000, None, None, [('Length', '150 km', 'mewa45'), ('Flow', '500,000 m³ a day, in either direction', 'mewa45'), ('Storage', '340,000 m³', 'mewa45'), ('In operation', 'December 2026', 'sgp')], 'It follows the coast, so there is almost nothing to climb. All of the energy goes into friction.'),
 ('makkah', 'Shoaibah to Makkah', 'Shoaibah', 'Makkah', 96, None, None, None, [('Length', 'Two lines of 96 km', 'aawsat'), ('All eight lines from Shoaibah', '2,235,000 m³ a day', 'aawsat'), ('Storage of the system', 'More than 4 million m³ in 34 tanks', 'aawsat')], 'The flow is published for all eight lines together, to Makkah, Mina, Taif and Jeddah. Only the climb is counted here.'),
 ('shoaibah', 'Shoaibah to Jeddah', 'Shoaibah', 'Jeddah', 122, 120000, (1.524, 1), None, [('Length', '30 km and 92 km', 'bv'), ('Flow', '120,000 m³ a day', 'bv'), ('Pipe', 'Steel, 1,524 mm', 'bv'), ('New booster stations', '2', 'bv')], 'A large pipe with a small flow: the water moves slowly and loses little.'),
 ('taif', 'Arafat to Taif', 'Arafat', 'Taif', 45, None, None, None, [('Length', '45 km', 'an17'), ('Pipe', '60 inch, two lines', 'an17'), ('Tunnel', '12.5 km long, 8.4 m wide', 'alain'), ('Storage at Taif', '1.53 million m³ in 9 tanks', 'alain')], 'The shortest line here, and one of the hardest: it goes up the wall of mountains behind Makkah. A tunnel saves it from climbing over the top.'),
 ('abha', 'Shuqaiq to Abha', 'Shuqaiq', 'Abha', 129, 500000, None, 2200, [('Distance', 'About 129 km', 'spsh'), ('Flow', '500,000 m³ a day to Asir', 'spsh'), ('Another published flow', '275,000 m³ a day for the phase 3 line', 'mewa44'), ('Pumping stations', '4, with 20 main pumps', 'mewa44'), ('Reservoirs at Abha', '212,000 m³, 2,200 m above the sea', 'spsh'), ('Climb', 'More than 2,000 m, with tunnels', 'afry')], 'The great climb. Lifting this water takes far more energy than making it from the sea.'),
]
# the wider network: name, km, flow m3/day, more, sources. Only what the source states.
IN = [
 ('Rabigh to Jeddah and Makkah', 'About 650 of pipe', 'Up to 1,300,000', 'More than 1 million m³ of storage', ['swa']),
 ('Taif to Baha', '221', '80,000', '8 tanks, 316,500 m³', ['sabq']),
 ('Shuqaiq to Al Majardah', '232', '105,000', '18 tanks, 426,000 m³. Pipes of 10 to 56 inch', ['mewa44']),
 ('Abha to Khamis Mushait', '57', '375,000', 'Runs by gravity. Pipes of 18 to 56 inch', ['mewa44']),
 ('Khobar to Hofuf, first line', '136', '40 million imperial gallons, about 182,000 m³', 'Steel, 1,422 mm', ['nespak']),
 ('Jubail to Dammam, Khobar, Ras Tanura and Safwa', '134', '110 million gallons, type of gallon not stated', 'Contract signed in 2008', ['meed08']),
]
NEXT = [
 ('Riyadh to Qassim', '859', '685,000', 'Preferred bidder named. 1.59 million m³ of storage. Start in 2030', ['swmrq']),
 ('Jubail to Buraydah, phase 2', '348', '840,650', 'One pumping station. Bids received in December 2026', ['okaz25', 'meed26b']),
 ('Ras Mohaisen to Baha and Makkah', '325', '542,000', '4 pumping stations. Tendered in 2025', ['okaz25']),
 ('Ras Mohaisen, phase 2', '408', '400,000', 'Planned', ['meed26a']),
 ('Shuqaiq to Jazan', '523 or 531', '600,000', 'Planned. The two sources differ on length', ['meed25', 'wtco']),
 ('Tabuk to AlUla', '450', '650,000', 'Planned', ['wtco']),
 ('Ras Al-Khair to Riyadh, new line', '391', '1,200,000', 'Pipe supply contract in 2023', ['g5']),
 ('Duwadimi to Afif', '450', '226,000', '3 pumping stations. Tendered in 2023', ['meed23']),
 ('Jubail to Riyadh, lines J and K', '', '1,200,000', 'Planned', ['wtco']),
 ('Riyadh ring', '235', '3,000,000', '2 pumping stations. Tendered in 2023. A later plan gives 1,628,000 m³ a day for the northern part', ['meed23', 'wtco']),
 ('Ras Al-Khair to Hafar Al-Batin, new line', '', '310,000', 'Planned', ['wtco']),
 ('Abha to Bisha', '', '325,880', 'Planned', ['wtco']),
 ('West of Riyadh region', '', '238,000', 'Planned', ['wtco']),
 ('South of the Eastern Region', '', '650,000', 'Planned', ['wtco']),
]
def slope(q, D):
    v = q / (math.pi * D * D / 4); l = math.log10(0.0005 / (3.7 * D) + 5.74 / max(v * D / NU, 4000) ** 0.9); return 0.25 / (l * l) / D * v * v / (2 * G)
def pipe(q):   # my choice when no diameter is published: the biggest flow of about 1.8 m/s, one line up to 2.4 m
    n = max(1, math.ceil(q / (1.8 * math.pi * 2.4 ** 2 / 4))); d = math.sqrt(4 * q / n / math.pi / 1.8); return math.ceil(d * 10 - 1e-9) / 10, n
def rows():
    gr = json.load(open(os.path.join(ROOT, 'specs', 'atlas_ground.json')))['lines']; out = []
    for k, name, a, b, km, cap, dia, lev, facts, txt in P:
        g = gr[k]; z = [max(0, v) for v in g['z']]; up = max(0, (lev or z[-1]) - z[0]); e = lambda h: RHO * G * h / 3.6e6 / WIRE; fr = None; d = dia
        if cap: q = cap / 86400; d = dia or pipe(q); fr = slope(q / d[1], d[0]) * km * 1000
        out.append(dict(k=k, n=name, a=a, b=b, km=km, cap=cap, up=round(up), fr=None if fr is None else round(fr), el=round(e(up), 2), ef=None if fr is None else round(e(fr), 2), dia=None if not d else [round(d[0], 3), d[1], bool(dia)], z=z, p=[g['a'], g['b']], t=txt, f=[[l, v, S[r][0], S[r][4], N[r]] for l, v, r in facts], kw=None if fr is None else round(e(up + fr) * cap / 24 / 1000)))
    return out
E = lambda s: html.escape(str(s), quote=True)
CSS = """
    .wa-climb { margin-top: 40px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 16px 14px 12px; } .wa-climb svg { display: block; width: 100%; height: auto; } .wa text, .wa-climb text { font: 13px var(--font-body); fill: var(--text-secondary); } .wa-climb .gr { stroke: var(--border-light); } .wa-climb .ln { fill: none; stroke: var(--text-tertiary); stroke-width: 1.6; cursor: pointer; } .wa-climb .hit { fill: none; stroke: transparent; stroke-width: 20; cursor: pointer; } .wa-climb .ar { fill: var(--accent); fill-opacity: .14; } .wa-climb .on { stroke: var(--accent); stroke-width: 3.4; } .wa-climb text { paint-order: stroke; stroke: var(--sheet); stroke-width: 4px; } .wa-climb text.on { fill: var(--accent); font-weight: 600; stroke: var(--sheet); stroke-width: 4px; } .wa-climb p { margin: 8px 4px 0; font-size: 14px; }
    .wa-pick { display: flex; flex-wrap: wrap; gap: 8px; margin: 18px 0 26px; } .wa-pick button { min-height: 42px; padding: 0 15px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); color: var(--text-primary); font: 500 15px var(--font-body); cursor: pointer; } .wa-pick button[aria-pressed=true] { background: var(--accent); border-color: var(--accent); color: var(--on-accent); }
    .wa-one { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr); gap: 20px; } .wa-card, #waMap { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); } .wa-card { padding: 26px 28px; } .wa-card h2 { margin: 0 0 8px; } .wa-card > p { margin: 0; } #waMap { min-height: 400px; z-index: 0; } [data-theme=dark] .wa-osm { filter: invert(1) hue-rotate(180deg) brightness(.85) contrast(.9) saturate(.5); } #waMap .leaflet-control-attribution a { color: #0b5c50; }
    .wa-card dl { margin: 18px 0 0; } .wa-card dl div { padding: 10px 0; border-top: 1px solid var(--border); display: grid; grid-template-columns: 130px 1fr; gap: 4px 14px; } .wa-card dt { color: var(--text-secondary); font-size: 15px; } .wa-card dd { margin: 0; font-weight: 600; color: var(--text-primary); } .wa-card dd a { font-weight: 400; font-size: 14px; white-space: nowrap; } .wa-est { margin-top: 16px !important; padding-top: 14px; border-top: 1px solid var(--border); }
    .wa-bars { display: grid; gap: 14px; margin-top: 24px; } .wa-bar { display: grid; grid-template-columns: 190px 1fr 74px; gap: 14px; align-items: center; } .wa-bar span { font-size: 15px; } .wa-bar b { font: 500 15px var(--font-mono); text-align: right; } .wa-bar i { display: flex; height: 22px; } .wa-bar i u { display: block; height: 100%; text-decoration: none; } .wa-up { background: var(--fire); } .wa-fr { background: var(--accent); } .wa-ds { background: var(--text-tertiary); }
    .wa-key { display: flex; flex-wrap: wrap; gap: 8px 22px; margin: 18px 0 0; font-size: 14px; color: var(--text-secondary); } .wa-key span::before { content: ''; display: inline-block; width: 14px; height: 14px; margin-right: 7px; vertical-align: -2px; background: var(--c); }
    .wa-num { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 30px; } .wa-num div { border: 1px solid var(--border); border-radius: var(--radius); background: var(--sheet); padding: 16px 18px; color: var(--text-secondary); font-size: 15px; } .wa-num b { display: block; font: 600 27px/1.2 var(--font-display); color: var(--text-primary); }
    .wa-tab { width: 100%; border-collapse: collapse; margin-top: 18px; background: var(--sheet); border: 1px solid var(--border); font-size: 15px; } .wa-tab th, .wa-tab td { text-align: left; vertical-align: top; padding: 11px 14px; border-top: 1px solid var(--border); } .wa-tab thead th { color: var(--text-secondary); font: 500 14px var(--font-body); letter-spacing: 0; } .wa-tab tbody th { font: 600 15px/1.6 var(--font-body); letter-spacing: 0; color: var(--text-primary); width: 27%; } .wa-tab td:nth-child(2) { width: 13%; } .wa-tab td:nth-child(3) { width: 20%; } .wa-tab td:last-child { white-space: nowrap; }
    .wa-ref { margin-top: 16px; padding-left: 30px; font-size: 15px; } .wa-ref li { margin: 0 0 9px; padding-left: 4px; overflow-wrap: anywhere; scroll-margin-top: 100px; } .wa-ref li:target { outline: 2px solid var(--accent); outline-offset: 4px; }
    @media (max-width: 720px) { .wa-num { grid-template-columns: 1fr 1fr; gap: 10px; } .wa-num div { padding: 14px; } .wa-num b { font-size: 20px; } .wa-tab, .wa-tab tbody, .wa-tab tr, .wa-tab th, .wa-tab td { display: block; width: auto !important; } .wa-tab thead { display: none; } .wa-tab tr { border-top: 1px solid var(--border); padding: 12px 16px; } .wa-tab tbody tr:first-child { border-top: 0; } .wa-tab tbody th, .wa-tab td { border: 0; padding: 2px 0; } .wa-tab td:empty { display: none; } .wa-tab td[data-l]::before { content: attr(data-l) ': '; color: var(--text-secondary); } }
    @media (max-width: 860px) { .wa-one { grid-template-columns: minmax(0, 1fr); } #waMap { min-height: 320px; } } @media (max-width: 720px) { .ip { padding-top: 110px; } .wa-card { padding: 22px 18px; } .wa-card dl div { grid-template-columns: 1fr; } .wa-bar { grid-template-columns: 1fr 74px; gap: 4px 10px; } .wa-bar span { grid-column: 1 / -1; } }
"""
JS = r"""
(function () {
var D = __D__, $ = function (i) { return document.getElementById(i); }, cur = 'abha', W, H, map, group;
var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }, n0 = function (x) { return Math.round(x).toLocaleString('en-GB'); }, tot = function (d) { return d.el + (d.ef || 0); };
function climb() {
  W = Math.max(300, $('waClimb').clientWidth); H = W < 600 ? 330 : 440; var l = 46, r = W < 600 ? 14 : 96, t = 18, b = 34, KM = 600, Z = 2700, X = function (k) { return l + (W - l - r) * k / KM; }, Y = function (z) { return t + (H - t - b) * (1 - z / Z); }, s = '', v;
  for (v = 0; v <= 2500; v += 500) s += '<line class="gr" x1="' + l + '" x2="' + (W - r) + '" y1="' + Y(v) + '" y2="' + Y(v) + '"/><text x="' + (l - 8) + '" y="' + (Y(v) + 4) + '" text-anchor="end">' + n0(v) + '</text>'; for (v = 0; v <= KM; v += W < 600 ? 200 : 100) s += '<text x="' + X(v) + '" y="' + (H - 10) + '" text-anchor="' + (v === KM && W < 600 ? 'end' : v ? 'middle' : 'start') + '">' + v + ' km</text>';
  var pts = function (d) { return d.z.map(function (z, i) { return X(d.km * i / 160).toFixed(1) + ' ' + Y(z).toFixed(1); }); }, o = D.slice().sort(function (a, b) { return (a.k === cur) - (b.k === cur); });
  var OFF = { ras: [8, -10], jubail: [-6, -26], qassim: [8, 4], hafar: [8, 14], hofuf: [8, 0], yanbu: [8, -10], rayis: [8, 2], makkah: [6, -10], shoaibah: [8, -8], taif: [10, 2], abha: [10, 2] };
  o.forEach(function (d) { var p = pts(d), on = d.k === cur, e = OFF[d.k]; if (on) s += '<path class="ar" d="M' + X(0) + ' ' + Y(0) + 'L' + p.join('L') + 'L' + X(d.km) + ' ' + Y(0) + 'Z"/>'; s += '<path class="ln' + (on ? ' on' : '') + '" d="M' + p.join('L') + '"/><path class="hit" data-k="' + d.k + '" d="M' + p.join('L') + '"/>'; if (W >= 600 && !(d.k === 'shoaibah' && !on) && !(d.k === 'rayis' && cur === 'shoaibah') || on) { var x = X(d.km) + e[0], end = W < 600 && x > W * 0.6; s += '<text class="' + (on ? 'on' : '') + '" x="' + (end ? W - 8 : x) + '" y="' + (Y(d.z[160]) + (end ? -14 : e[1])) + '" text-anchor="' + (end || e[0] < 0 && d.k === 'jubail' ? 'end' : 'start') + '">' + (d.k === 'jubail' ? 'Riyadh, from Jubail' : d.k === 'rayis' && !on ? 'Jeddah and Rabigh' : d.b) + '</text>'; } });
  $('waClimb').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Ground level from the sea to each city, on one scale">' + s + '</svg>';
}
function card() {
  var d = D.filter(function (x) { return x.k === cur; })[0]; document.querySelectorAll('#waPick button').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.k === cur); });
  $('waCard').innerHTML = '<h2>' + esc(d.n) + '</h2><p>' + esc(d.t) + '</p><dl>' + d.f.map(function (f) { return '<div><dt>' + esc(f[0]) + '</dt><dd>' + esc(f[1]) + ' <a href="' + esc(f[3]) + '" rel="noopener" target="_blank">' + esc(f[2]) + '</a> <a href="#ref-' + f[4] + '" aria-label="Reference ' + f[4] + '">[' + f[4] + ']</a></dd></div>'; }).join('') + '</dl><p class="wa-est"><b>My estimate:</b> ' + (d.ef == null ? 'at least ' : 'about ') + tot(d).toFixed(1) + ' kWh for each m³. The climb is ' + n0(d.up) + ' m' + (d.ef == null ? '.' : ' and friction adds ' + n0(d.fr) + ' m' + (d.dia[2] ? '' : ', with ' + (d.dia[1] > 1 ? d.dia[1] + ' pipes' : 'a pipe') + ' of ' + d.dia[0].toFixed(1) + ' m that I assumed') + '. At full flow that is about ' + n0(d.kw) + ' MW.') + '</p><div class="ip-act" style="margin-top:20px"><a class="ip-btn" href="pipeline-anywhere.html#r=' + d.p.map(function (q) { return q[0].toFixed(4) + ',' + q[1].toFixed(4); }).join(';') + '&p=' + (d.cap ? Math.min(1e7, Math.round(d.cap * 4)) : 1000000) + '&n=' + encodeURIComponent(d.a) + '|' + encodeURIComponent(d.b) + '">Design it yourself</a></div>';
  if (map) { group.clearLayers(); D.forEach(function (x) { var on = x.k === cur; L.polyline(x.p, { color: on ? '#c2560a' : '#085f53', weight: on ? 5 : 3, opacity: on ? 1 : .55, dashArray: '9 8' }).addTo(group).on('click', function () { pick(x.k); }); }); d.p.forEach(function (q, i) { L.circleMarker(q, { radius: 6, color: '#c2560a', weight: 3, fillColor: '#fff', fillOpacity: 1 }).bindTooltip(i ? d.b : d.a, { permanent: true, direction: (i ? d.p[1][1] < d.p[0][1] : d.p[0][1] < d.p[1][1]) ? "left" : "right", offset: [0, 0] }).addTo(group); }); map.invalidateSize(); map.fitBounds(d.p, { padding: [70, 70], maxZoom: 8, animate: !matchMedia('(prefers-reduced-motion: reduce)').matches }); }
}
function pick(k) { cur = k; climb(); card(); }
$('waPick').onclick = function (e) { var b = e.target.closest('button'); if (b) pick(b.dataset.k); }; $('waClimb').onclick = function (e) { var k = e.target.dataset && e.target.dataset.k; if (k) pick(k); };
if (window.L) { map = L.map('waMap', { scrollWheelZoom: false, minZoom: 4, maxZoom: 9 }); map.attributionControl.setPrefix(''); L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 9, className: 'wa-osm', attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(map); group = L.layerGroup().addTo(map); }
pick(cur); var tm; window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(climb, 150); });
})();
"""
def cite(ks): return ' '.join('<a href="#ref-%d" aria-label="Reference %d">[%d]</a>' % (N[k], N[k], N[k]) for k in ks)
def table(T): return '<table class="wa-tab"><thead><tr><th>System</th><th>Length, km</th><th>Flow, m³ a day</th><th>Also published</th><th>Source</th></tr></thead><tbody>' + ''.join('<tr><th scope="row">%s</th><td data-l="Length, km">%s</td><td data-l="Flow, m³ a day">%s</td><td>%s</td><td data-l="Source">%s</td></tr>' % (E(n), E(k) or 'Not published', E(q), E(m), cite(r)) for n, k, q, m, r in T) + '</tbody></table>'
def refs(): return '<ol class="wa-ref">' + ''.join('<li id="ref-%d">%s. <a href="%s" rel="noopener" target="_blank">%s</a>%s</li>' % (N[k], E(v[1]), E(v[4]), E(v[2]), (', ' + E(v[3]) + '.') if v[3] else '. No date shown.') for k, v in S.items()) + '</ol>'
def page(shell):
    D = rows(); top = max(d['el'] + (d['ef'] or 0) for d in D); w = lambda x: '%.2f%%' % (100 * x / top)
    bars = ''.join('<div class="wa-bar"><span>%s</span><i><u class="wa-up" style="width:%s"></u><u class="wa-fr" style="width:%s"></u></i><b>%s%.1f</b></div>' % (E(d['n']), w(d['el']), w(d['ef'] or 0), '&ge; ' if d['ef'] is None else '', d['el'] + (d['ef'] or 0)) for d in sorted(D, key=lambda d: -(d['el'] + (d['ef'] or 0))))
    bars += '<div class="wa-bar"><span>Making the water from the sea</span><i><u class="wa-ds" style="width:%s"></u></i><b>%.1f</b></div>' % (w(DESAL), DESAL)
    main = """
  <h1>The Saudi Water Atlas</h1>
  <p class="lead">Many Saudi cities are far from the sea or high above it, so their water is pumped across the desert and up the mountains. Here are eleven of those lines on one scale, then the wider network, with a public reference for every figure.</p>
  <div class="wa-num"><div><b>10,000+ km</b>of transmission pipe</div><div><b>80+</b>pumping stations</div><div><b>13 million m³</b>a day, or more</div><div><b>400+</b>tanks</div></div>
  <p class="ip-note" style="margin-top:12px">The Water Transmission Company's own totals for its seven systems """ + cite(['wtco']) + """. Guinness World Records lists 14,217 km for the whole desalinated water network in 2023 """ + cite(['gwr']) + """.</p>
  <div class="wa-climb"><div id="waClimb"></div><p>Ground level in metres along each line, from its start to its city. Choose a line.</p></div>
  <div class="wa-pick" id="waPick">""" + ''.join('<button type="button" data-k="%s">%s</button>' % (d['k'], E(d['n'])) for d in D) + """</div>
  <div class="wa-one"><div class="wa-card" id="waCard" aria-live="polite"></div><div id="waMap" aria-label="Map of the lines"></div></div>
  <h2>Energy to move one cubic metre, in kWh</h2>
  <div class="wa-bars">""" + bars + """</div>
  <div class="wa-key"><span style="--c:var(--fire)">Climb</span><span style="--c:var(--accent)">Friction</span><span style="--c:var(--text-tertiary)">Desalination, a modern reverse osmosis plant</span></div>
  <p class="ip-note" style="margin-top:16px">&ge; means the flow is not published in the sources I read, so friction is missing and the real number is higher. Desalination at 3.5 kWh is a typical figure that I assumed.</p>
  <h2>More lines in service</h2>
  <p style="max-width:68ch">These are published too, but as a total of many branches or without enough to draw them.</p>
  """ + table(IN) + """
  <h2>On the way</h2>
  <p style="max-width:68ch">Plans change. Each row says what its source said on its date.</p>
  """ + table(NEXT) + """
  <h2>How to read this atlas</h2>
  <ul>
    <li><b>Published figures only.</b> Each has its source beside it. Nothing comes from a client or from project files, and no drawing, map or picture was copied.</li>
    <li><b>Sources differ.</b> Some count the route, some count every pipe and branch. Where two published figures disagree, I show both or name the one I used.</li>
    <li><b>The lines are straight.</b> They join two places on the map. They are not the real routes, and I show no station positions on purpose. The ground under a straight line is often rougher than under the real pipe.</li>
    <li><b>The energy is my estimate:</b> the climb from start to end plus friction over the published length, with pumps at 80 % and motors at 95 %. Where no diameter is published I assumed a pipe for about 1.8 m/s. Hills in between are left out, and so is energy recovered on the way down.</li>
    <li>Ground levels come from open elevation data. If you know a better public source for any figure, <a href="mailto:mohamed@abokhatwa.com?subject=Water%20Atlas">write to me</a>.</li>
    <li>This is my own page. It is not an official page of any authority or company named here.</li>
  </ul>
  <h2 id="references">References</h2>
  <p>All of them are public pages, read in December 2026.</p>
  """ + refs() + """
  <link rel="stylesheet" href="vendor/leaflet-1.9.4.min.css">
  <script src="vendor/leaflet-1.9.4.min.js"></script>
"""
    return shell('water-atlas.html', 'The Saudi Water Atlas', 'More than thirty water transmission systems of Saudi Arabia: length, flow, climb and energy per cubic metre, with a public reference for every figure.', CSS, main, JS.replace('__D__', json.dumps(D, ensure_ascii=False, separators=(',', ':'))))
if __name__ == '__main__':
    for d in rows(): print(d['k'], d['km'], d['cap'], 'climb', d['up'], 'friction', d['fr'], 'kWh/m3', d['el'], d['ef'], d['dia'], 'MW', d['kw'])
