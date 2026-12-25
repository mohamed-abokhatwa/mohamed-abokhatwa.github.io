#!/usr/bin/env python3
"""Build one page per calculator from calculators.html.

calculators.html stays the single source: every card, the shared calculator
script and the toolbar/enhancement script are copied from it. Re-run this
script after any change to a calculator.

    python3 scripts/gen_calc_pages.py            # build pages, links, sitemap
    python3 scripts/gen_calc_pages.py --check    # fail if pages are stale

Worked examples come from scripts/calc_defaults.json, which is read back from
the live calculators in a browser (see the README note in that file's
"_how" key). Nothing in an example is typed by hand.
"""
import html, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import page_dates  # noqa: E402
import models3d  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'calculators.html')
DEFAULTS = os.path.join(ROOT, 'scripts', 'calc_defaults.json')
SITEMAP = os.path.join(ROOT, 'sitemap.xml')
BASE = 'https://abokhatwa.com/'

# id -> (file slug, page heading)
PAGES = {
 'calc-pp':   ('pump-power-calculator', 'Pump Power Calculator'),
 'calc-np':   ('npsh-available-calculator', 'NPSH Available Calculator'),
 'calc-sys':  ('system-head-curve-calculator', 'System Head Curve and Operating Point Calculator'),
 'calc-pe':   ('pump-energy-cost-calculator', 'Pump Energy and Specific Energy Cost Calculator'),
 'calc-aff':  ('pump-affinity-laws-calculator', 'Pump Affinity Laws Calculator'),
 'calc-ns':   ('pump-specific-speed-calculator', 'Pump Specific Speed Calculator'),
 'calc-hw':   ('hazen-williams-calculator', 'Hazen-Williams Friction Loss Calculator'),
 'calc-re':   ('reynolds-number-calculator', 'Flow Velocity and Reynolds Number Calculator'),
 'calc-ml':   ('minor-losses-k-factor-calculator', 'Minor Losses Calculator (K-Method)'),
 'calc-uc':   ('pressure-head-converter', 'Pressure and Head Converter'),
 'calc-dw':   ('darcy-weisbach-calculator', 'Darcy-Weisbach Friction Loss Calculator'),
 'calc-th':   ('thrust-block-calculator', 'Thrust Block Sizing Calculator'),
 'calc-cw':   ('colebrook-white-friction-factor-calculator', 'Colebrook-White Friction Factor Calculator'),
 'calc-bl':   ('barlow-formula-pipe-pressure-calculator', "Barlow's Formula Pipe Pressure Calculator"),
 'calc-df':   ('pipe-deflection-iowa-calculator', 'Flexible Pipe Deflection Calculator (Modified Iowa)'),
 'calc-fl':   ('pipe-flotation-buoyancy-calculator', 'Pipe Flotation and Buoyancy Calculator'),
 'calc-te':   ('pipe-thermal-expansion-calculator', 'Pipeline Thermal Expansion Calculator'),
 'calc-wh':   ('water-hammer-joukowsky-calculator', 'Water Hammer Calculator (Joukowsky)'),
 'calc-ws':   ('wave-speed-calculator', 'Pressure Wave Speed Calculator'),
 'calc-sv':   ('surge-vessel-sizing-calculator', 'Surge Vessel Sizing Calculator'),
 'calc-pc':   ('pipeline-critical-time-calculator', 'Pipeline Period and Critical Time Calculator'),
 'calc-mi':   ('michaud-slow-closure-surge-calculator', 'Slow Valve Closure Surge Calculator (Michaud)'),
 'calc-av':   ('air-valve-sizing-calculator', 'Air Valve Sizing Calculator'),
 'calc-pn':   ('pipe-pressure-class-check-calculator', 'Pipe Pressure Class (PN) Check Calculator'),
 'calc-mgp':  ('manning-gravity-pipe-calculator', "Manning's Equation Gravity Pipe Calculator"),
 'calc-moc':  ('manning-open-channel-calculator', "Manning's Equation Open Channel Calculator"),
 'calc-cr':   ('critical-depth-froude-number-calculator', 'Critical Depth and Froude Number Calculator'),
 'calc-dm':   ('water-demand-peak-factor-calculator', 'Water Demand and Peak Factor Calculator'),
 'calc-bs':   ('storage-reservoir-volume-calculator', 'Balancing Storage Volume Calculator'),
 'calc-tnk':  ('tank-sizing-calculator', 'Reservoir and Tank Sizing Calculator'),
 'calc-cl':   ('chlorine-dose-ct-calculator', 'Chlorine Dose and CT Calculator'),
 'calc-hrt':  ('hydraulic-retention-time-calculator', 'Hydraulic Retention Time Calculator'),
 'calc-cla':  ('clarifier-surface-overflow-rate-calculator', 'Clarifier Surface Overflow Rate and Weir Loading Calculator'),
 'calc-co':   ('coagulant-chemical-dose-calculator', 'Coagulant and Chemical Dose Calculator'),
 'calc-wf':   ('weir-flume-flow-calculator', 'Weir and Flume Flow Calculator'),
 'calc-epd':  ('economic-pipe-diameter-calculator', 'Economic Pipe Diameter Calculator'),
 'calc-cwf':  ('chilled-water-flow-calculator', 'Chilled Water Flow Calculator'),
 'calc-clr':  ('cooling-load-calculator', 'Cooling Load Calculator (Rule of Thumb)'),
 'calc-fan':  ('fan-power-calculator', 'Fan Power Calculator'),
 'calc-duct': ('duct-size-calculator', 'Duct Size Calculator (Velocity Method)'),
 'calc-vd':   ('cable-voltage-drop-calculator', 'Cable Voltage Drop Calculator'),
 'calc-flc':  ('motor-full-load-current-calculator', 'Motor Full-Load Current Calculator'),
 'calc-gen':  ('generator-transformer-sizing-calculator', 'Generator and Transformer Sizing Calculator'),
 'calc-spr':  ('sprinkler-demand-calculator', 'Sprinkler Demand Calculator'),
 'calc-fp':   ('fire-pump-storage-calculator', 'Fire Pump and Water Storage Calculator'),
 'calc-hu':   ('hunter-fixture-unit-calculator', 'Hunter Fixture Unit Demand Calculator'),
 'calc-hws':  ('hot-water-storage-calculator', 'Hot Water Storage Calculator'),
 'calc-lt':   ('lift-traffic-calculator', 'Lift Traffic Calculator (Handling Capacity and Interval)'),
 'calc-fab':  ('fire-alarm-battery-calculator', 'Fire Alarm Battery Calculator'),
}

# calculator category -> article category in article-features.js
ART_CAT = {
 'Pumps & Energy': 'pumps', 'Pump Engineering': 'pumps',
 'Pipe Hydraulics & Flow': 'hydraulic', 'Advanced Pipe Design': 'hydraulic', 'Open Channel & Gravity Flow': 'hydraulic',
 'Pipe Structural & Selection': 'pipeline', 'Economic Optimization': 'pipeline',
 'Transient Analysis & Surge Protection': 'surge',
 'Water Demand & Planning': 'desalination', 'Storage & Water Quality': 'desalination',
 'HVAC & Cooling': 'hvac', 'Electrical': 'tallmep', 'Vertical Transport & ELV': 'tallmep',
 'Fire Protection': 'fire', 'Plumbing & PHE': 'plumbing',
}

# Headline-result names where the card's own caption only makes sense beside the number
MAIN_LABEL = {
 'calc-lt': 'Five-minute handling capacity, % of population',
 'calc-vd': 'Voltage drop, % of nominal voltage',
 'calc-fab': 'Battery capacity with 25% margin',
 'calc-fp': 'Water storage for the duration',
 'calc-gen': 'Rated kVA with spare margin',
 'calc-fan': 'Fan power at the shaft',
 'calc-duct': 'Equivalent round duct diameter',
 'calc-df': 'Deflection Δy / D',
}

E = html.escape


def read(p):
    return open(p, encoding='utf-8').read()


def block_end(s, start):
    """Index just past the </div> that closes the <div ...> starting at start."""
    depth, i = 0, start
    tag = re.compile(r'<(/?)div\b[^>]*>', re.I)
    for m in tag.finditer(s, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise ValueError('unbalanced div at %d' % start)


def cards(src):
    out = []
    for m in re.finditer(r'<div class="calc-card" id="(calc-[a-z0-9]+)"[^>]*>', src):
        end = block_end(src, m.start())
        out.append((m.group(1), src[m.start():end]))
    return out


def strip_tags(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def split_primary(p):
    m = re.match(r'^([-+–]?[\d.,]+|–)\s*(.*)$', p.strip())
    return (m.group(1) + (' ' + m.group(2) if m.group(2) else '')) if m else p


def own_link(slug):
    return '<a class="calc-own" href="%s.html">Open this calculator on its own page &rarr;</a>' % slug


def main(check=False):
    src = read(SRC)
    defaults = {c['id']: c for c in json.load(open(DEFAULTS, encoding='utf-8'))['calcs']}
    found = cards(src)
    ids = [i for i, _ in found]
    missing = set(PAGES) ^ set(ids)
    if missing:
        sys.exit('calculator ids out of step with PAGES: %s' % sorted(missing))

    # ── 1. calculators.html: one "own page" link per card (idempotent) ──
    new_src = re.sub(r'\s*<a class="calc-own" href="[^"]*">[^<]*</a>', '', src)
    for cid, slug_title in PAGES.items():
        slug = slug_title[0]
        pat = re.compile(r'(<div class="calc-card" id="%s"[^>]*>.*?<div class="card-header-text">\s*<h2>.*?</h2>\s*<p>.*?</p>)' % cid, re.S)
        new_src, n = pat.subn(lambda m: m.group(1) + '\n        ' + own_link(slug), new_src, count=1)
        if n != 1:
            sys.exit('could not place own-page link in %s' % cid)
    src = new_src
    found = cards(src)
    card_html = dict(found)

    # template pieces
    head_end = src.index('</head>')
    head = src[:head_end]
    body_open = src[head_end:src.index('<!-- ═══ HERO ═══ -->')]
    tail = src[src.index('<!-- ═══ FOOTER ═══ -->'):]
    main_end = tail.index('<!-- ═══ CALCULATOR TOOLBAR')

    refs = {html.unescape(k): v for k, v in re.findall(r'^\s*"(.+?)": \{ref:"(.+?)", art:"[^"]*"\}', src, re.M)}
    cats = {}
    for cid in ids:
        cats.setdefault(defaults[cid]['cat'], []).append(cid)

    pages = {}
    for cid in ids:
        slug, h1 = PAGES[cid]
        d = defaults[cid]
        title = d['title']
        desc = d['desc'].strip().rstrip('.')
        url = BASE + slug + '.html'
        card = re.sub(r'\s*<a class="calc-own" href="[^"]*">[^<]*</a>', '', card_html[cid])
        artm = re.search(r'<a class="art-link" href="([^"]+)">(.*?)</a>', card, re.S)
        art_href = artm.group(1) if artm else ''
        art_text = strip_tags(artm.group(2)).replace('→', '').strip() if artm else ''
        ref = refs.get(title, '')
        meta_desc = '%s. Free online calculator with SI and US units, a worked example and the method behind it.' % (desc[0].upper() + desc[1:])

        # head
        h = head
        h = re.sub(r'<title>.*?</title>', '<title>%s | Mohamed Abokhatwa</title>' % E(h1), h, count=1, flags=re.S)
        h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % E(meta_desc), h, count=1)
        h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % E(h1), h, count=1)
        h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % E(meta_desc), h, count=1)
        h = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % url, h, count=1)
        h = re.sub(r'<meta property="og:image:alt" content="[^"]*">', '<meta property="og:image:alt" content="%s">' % E(h1), h, count=1)
        h = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, h, count=1)
        ld = {
            "@context": "https://schema.org",
            "@graph": [
                {"@type": "WebApplication", "name": h1, "url": url, "description": meta_desc,
                 "applicationCategory": "UtilitiesApplication", "operatingSystem": "All",
                 "isAccessibleForFree": True,
                 "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                 "author": {"@type": "Person", "name": "Mohamed Abokhatwa", "url": BASE + "about.html"},
                 "isPartOf": {"@type": "WebPage", "name": "Engineering Calculators", "url": BASE + "calculators.html"}},
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE},
                    {"@type": "ListItem", "position": 2, "name": "Calculators", "item": BASE + "calculators.html"},
                    {"@type": "ListItem", "position": 3, "name": h1, "item": url}]}
            ]}
        h = re.sub(r'<script type="application/ld\+json">.*?</script>',
                   '<script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=1) + '\n  </script>',
                   h, count=1, flags=re.S)
        h = re.sub(r'  <script id="ci-head">.*?</script>\n', '', h)   # the index is for calculators.html only
        h += SINGLE_CSS

        # worked example from the live calculator's defaults
        ins = ''.join('<li><span>%s</span><b>%s%s</b></li>' % (
            E(i['label']), E(i['value']), (' ' + E(i['unit'])) if i['unit'] else '') for i in d['inputs'])
        subs = re.findall(r'class="result-primary"[^>]*>.*?</div>\s*(?:<div[^>]*>(.*?)</div>)?', card, re.S)
        res = []
        for k, r in enumerate(d['results']):
            sub = strip_tags(subs[k]) if k < len(subs) and subs[k] else ''
            if k == 0 and cid in MAIN_LABEL:
                sub = MAIN_LABEL[cid]
            if sub and len(sub) < 70 and '–' not in sub:
                r = dict(r, label=sub)
            lines = []
            if r['primary']:
                lines.append('<li class="ce-main"><span>%s</span><b>%s</b></li>' % (E(r['label'] or 'Result'), E(split_primary(r['primary']))))
            for s2 in r['sec']:
                if ':' in s2:
                    k, v = s2.split(':', 1)
                    lines.append('<li><span>%s</span><b>%s</b></li>' % (E(k.strip()), E(v.strip())))
                else:
                    lines.append('<li><span></span><b>%s</b></li>' % E(s2))
            if r['pill'].strip() and r['pill'].strip() != '–':
                lines.append('<li class="ce-pill"><span>Check</span><b>%s</b></li>' % E(r['pill'].strip().lstrip('✓•✗ ').strip()))
            res.append(''.join(lines))
        siblings = [c for c in cats[d['cat']] if c != cid]
        sib_html = ''.join('<li><a href="%s.html">%s</a></li>' % (PAGES[c][0], E(PAGES[c][1])) for c in siblings)
        others = [c for c in ids if c not in siblings and c != cid]
        n_total = len(ids)

        body = []
        body.append('<div class="calc-hero calc-hero-single">')
        body.append('  <nav class="calc-crumbs" aria-label="Breadcrumb"><a href="calculators.html">Calculators</a><span>/</span>%s</nav>' % E(d['cat']))
        body.append('  <h1>%s</h1>' % E(h1))
        body.append('  <p>%s. Free, no sign-up, in SI or US units.</p>' % E(desc[0].upper() + desc[1:]))
        body.append(UNIT_TOGGLE)
        body.append('</div>\n')
        body.append('<div class="calc-page">')
        body.append('<div class="calc-grid calc-grid-single">\n  ' + card + '\n</div>')
        body.append('<section class="calc-explain">')
        if models3d.calc(slug): body.append(models3d.calc(slug).rstrip())
        if cid == 'calc-sv': body.append(VESSEL_PATH)
        body.append('  <h2>What it calculates</h2>')
        body.append('  <p>%s.%s Change any input and the results update at once; the buttons on the card copy, print, share or reset the calculation, and a shared link keeps your inputs.</p>' % (
            E(desc[0].upper() + desc[1:]), (' Method: ' + E(ref) + '.') if ref else ''))
        body.append('  <h2>Worked example</h2>')
        body.append('  <p>These are the calculator&rsquo;s default inputs and the results it returns for them, in SI units.</p>')
        body.append('  <div class="ce-grid"><div><h3>Inputs</h3><ul class="ce-list">%s</ul></div><div><h3>Results</h3><ul class="ce-list">%s</ul></div></div>' % (ins, ''.join(res)))
        if art_href:
            body.append('  <h2>The engineering behind it</h2>')
            body.append('  <p>The article <a href="%s">%s</a> explains the method, the assumptions and where the simple formula stops being enough.</p>' % (E(art_href), E(art_text.replace('Read the article ·', '').strip() or 'on this topic')))
        if sib_html:
            body.append('  <h2>Related calculators</h2>')
            body.append('  <ul class="ce-links">%s</ul>' % sib_html)
        body.append('  <p class="ce-all"><a href="calculators.html">All %d engineering calculators on one page &rarr;</a></p>' % n_total)
        body.append('  <p class="ce-disc"><strong>Engineering disclaimer:</strong> indicative results from standard formulas. Verify them against project-specific conditions, the applicable codes and the manufacturers&rsquo; data, and have a qualified engineer review them before use in design.</p>')
        body.append('</section>')
        body.append('</div>\n')

        t = tail[:main_end].replace('<script src="calc-index.js?v=1"></script>\n', '') + (SINGLE_JS % json.dumps(sorted(set(re.findall(r'on(?:input|change)="(calc[A-Z]+)\(', card))))) + tail[main_end:].replace('<script src="calc-index.js?v=1"></script>\n', '')
        if cid == 'calc-sv': t = t.replace('</body>', '<script src="vessel-check.js?v=1"></script>\n<script src="vessel-path.js?v=1"></script>\n</body>', 1)
        page = h + body_open.replace('<body>', '<body class="calc-single">', 1) + '\n'.join(body) + '\n' + t
        pages[slug + '.html'] = page

    # ── 3. sitemap ──
    sm = read(SITEMAP)
    sm = re.sub(r'\n  <!-- Calculator pages \(generated\) -->.*?<!-- /Calculator pages -->\n', '\n', sm, flags=re.S)
    block = '\n  <!-- Calculator pages (generated) -->\n' + ''.join(
        '  <url>\n    <loc>%s%s.html</loc>\n    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n' % (BASE, PAGES[c][0])
        for c in ids) + '  <!-- /Calculator pages -->\n'
    sm = sm.rstrip()
    assert sm.endswith('</urlset>')
    sm = sm[:-len('</urlset>')].rstrip() + '\n' + block + '</urlset>\n'

    # ── 4. article-features.js: the calculator list for "Calculators for this article" ──
    af_path = os.path.join(ROOT, 'article-features.js')
    af = read(af_path)
    calc_list = []
    for cid in ids:
        art = re.search(r'<a class="art-link" href="([^"#]+)', card_html[cid])
        calc_list.append({'slug': PAGES[cid][0], 'title': PAGES[cid][1], 'cat': ART_CAT[defaults[cid]['cat']],
                          'art': art.group(1) if art else ''})
    js = '  /* CALC_PAGES:START */\n  var CALC_PAGES = ' + json.dumps(calc_list, ensure_ascii=False).replace('}, {', '},\n    {') + ';\n  /* CALC_PAGES:END */'
    af = re.sub(r'  /\* CALC_PAGES:START \*/.*?/\* CALC_PAGES:END \*/', lambda m: js, af, count=1, flags=re.S)

    outputs = dict(pages)
    outputs['article-features.js'] = af
    outputs['calculators.html'] = src
    outputs['sitemap.xml'] = page_dates.stamp(sm)
    stale = [f for f, c in outputs.items() if not os.path.exists(os.path.join(ROOT, f)) or read(os.path.join(ROOT, f)) != c]
    if check:
        if stale:
            sys.exit('stale calculator pages: %s' % ', '.join(stale[:5]))
        print('calculator pages up to date (%d)' % len(pages))
        return
    for f in stale:
        open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(outputs[f])
    print('wrote %d files (%d calculator pages)' % (len(stale), len(pages)))


# the surge vessel page goes on from the size to a decision; vessel-path.js fills it
VESSEL_PATH = '''  <link rel="stylesheet" href="vessel-path.css?v=1">
  <div class="vp wait" id="vessel-path" hidden>
    <h2>Your vessel, in five decisions</h2>
    <p class="vp-lead">Enter your main in the calculator above. The answers below change with it.</p>
    <nav class="vp-rail" aria-label="The five decisions"><a href="#vp-need" data-k="need">Do you need one?<b>&hellip;</b></a><a href="#vp-type" data-k="type">Which type?<b>&hellip;</b></a><a href="#vp-size" data-k="size">How big, how many?<b>&hellip;</b></a><a href="#vp-gas" data-k="gas">How much gas?<b>&hellip;</b></a><a href="#vp-check" data-k="check">Will it hold on a bad day?<b>&hellip;</b></a></nav>
    <section class="vp-s" id="vp-need"><h3><span>1 of 5</span>Do you need one?</h3><div class="vp-b"><p class="vp-a" data-v="need-a"></p><div data-v="need"></div></div></section>
    <section class="vp-s" id="vp-type"><h3><span>2 of 5</span>Which type?</h3><div class="vp-b"><p class="vp-a" data-v="type-a"></p><div class="vp-q" hidden><div>Is there power and someone to look after a compressor?<i><button type="button" data-site="yes" aria-pressed="true">Yes</button><button type="button" data-site="no" aria-pressed="false">No</button></i></div><div>Or choose it yourself<i><button type="button" data-type="air" aria-pressed="true">Air over water</button><button type="button" data-type="bag" aria-pressed="false">Bladder</button></i></div></div><div data-v="type"></div></div></section>
    <section class="vp-s" id="vp-size"><h3><span>3 of 5</span>How big, how many?</h3><div class="vp-b"><p class="vp-a" data-v="size-a"></p><div data-v="size"></div></div></section>
    <section class="vp-s" id="vp-gas"><h3><span>4 of 5</span>How much gas?</h3><div class="vp-b"><p class="vp-a" data-v="gas-a"></p><div data-v="gas"></div></div></section>
    <section class="vp-s" id="vp-check"><h3><span>5 of 5</span>Will it hold on a bad day?</h3><div class="vp-b"><p class="vp-a" data-v="check-a"></p><div data-v="check"></div></div></section>
    <div class="vp-end"><button type="button" class="go" hidden>Print the sheet for a supplier</button><p class="vp-learn">This page sizes a vessel for one main. To learn the subject from the beginning, with exercises and a certificate, take the free <a href="surge-course.html">Surge Analysis Course</a>.</p></div>
  </div>'''

UNIT_TOGGLE = '''  <div class="unit-toggle calc-units" role="group" aria-label="Unit system">
    <button type="button" id="ut-si" onclick="setUnits('si')">SI</button>
    <button type="button" id="ut-us" onclick="setUnits('us')">US</button>
  </div>'''

SINGLE_CSS = '''  <style>
    .calc-hero.calc-hero-single { display: block; padding: 100px 24px 10px; }
    .calc-hero-single h1 { font-size: clamp(28px, 4.4vw, 44px); text-wrap: balance; max-width: 900px; }
    .calc-hero-single p { max-width: 640px; }
    .calc-crumbs { font-family: var(--font-mono); font-size: 12px; letter-spacing: .06em; color: var(--text-tertiary); margin-bottom: 14px; display: flex; gap: 8px; flex-wrap: wrap; }
    .calc-crumbs a { color: var(--accent); text-decoration: none; }
    .calc-units { display: inline-flex; margin-top: 18px; border: 1px solid var(--border); border-radius: 3px; overflow: hidden; background: var(--bg-3, var(--bg-2)); }
    .calc-units button { border: 0; background: transparent; padding: 5px 16px; font-size: 14px; font-weight: 800; cursor: pointer; color: var(--text-tertiary); font-family: inherit; }
    .calc-units button.active { background: var(--accent); color: var(--on-accent); }
    .calc-grid.calc-grid-single { grid-template-columns: minmax(0, 1fr); max-width: 1180px; margin-top: 24px; }
    .calc-explain { max-width: 1180px; margin: 44px auto 0; padding: 0 24px; color: var(--text-secondary); line-height: 1.7; font-size: 16px; }
    .calc-explain h2 { font-size: 22px; color: var(--text-primary); margin: 34px 0 10px; letter-spacing: -.01em; }
    .calc-explain h3 { font-family: var(--font-mono); font-size: 12px; letter-spacing: .1em; text-transform: uppercase; color: var(--text-tertiary); margin: 0 0 8px; font-weight: 500; }
    .calc-explain a { color: var(--accent); }
    .ce-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-top: 14px; }
    .ce-list { list-style: none; margin: 0; padding: 0; border: 1px solid var(--border); border-radius: 3px; background: var(--sheet, var(--bg-2)); }
    .ce-list li { display: flex; justify-content: space-between; gap: 14px; padding: 9px 14px; border-top: 1px solid var(--border); font-size: 14.5px; }
    .ce-list li:first-child { border-top: 0; }
    .ce-list span { color: var(--text-secondary); min-width: 0; }
    .ce-list b { color: var(--text-primary); font-weight: 600; text-align: end; font-variant-numeric: tabular-nums; }
    .ce-list li.ce-main b { color: var(--accent); }
    .ce-list li.ce-pill b { font-weight: 500; font-size: 13.5px; color: var(--text-secondary); }
    .ce-links { columns: 2; column-gap: 28px; padding-left: 18px; margin: 0; }
    .ce-links li { margin: 0 0 6px; break-inside: avoid; }
    .ce-all { margin-top: 26px; font-weight: 600; }
    .ce-disc { margin-top: 30px; font-size: 12.5px; color: var(--text-tertiary); border-top: 1px solid var(--border); padding-top: 16px; }
    @media (max-width: 700px) { .ce-grid { grid-template-columns: 1fr; } .ce-links { columns: 1; } }
  </style>
'''

SINGLE_JS = '''<script>
/* Single-calculator page: run only this card's calculator. */
(function(){ var fns = %s;
  window.runAllCalcs = function(){ fns.forEach(function(f){ try { if (typeof window[f] === 'function') window[f](); } catch(e) {} }); };
})();
</script>

'''

if __name__ == '__main__':
    main(check='--check' in sys.argv)
