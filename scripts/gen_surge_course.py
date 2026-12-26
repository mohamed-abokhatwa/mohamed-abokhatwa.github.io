#!/usr/bin/env python3
"""Build surge-course.html: the surge articles in reading order, in modules, each with a SurgeSpace exercise.

Titles, descriptions and reading times come from the article pages and the registry, so the page follows
rewrites. Slugs in MODULES whose page does not exist yet are skipped (planned articles drop in when built).
Run after adding or rewriting a surge article:  python3 scripts/gen_surge_course.py
"""
import io, os, re, html, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

MODULES = [
    ('Why and when', 'What a surge study is for, which events to run, and the steps from data to a checked result.',
     ['surge-analysis-risk', 'surge-scenarios-pump-stations', 'hammer-transient-simulation-workflow', 'water-hammer-control-valve',
      'surgespace-vs-hammer-pump-trip'],
     ('surge-scenarios-pump-stations', 'Run the pump-station scenarios on a 5 km main with a ridge, and see which one governs.')),
    ('Building the model', 'The inputs that set the answer: wave speed, pump data, boundaries, network detail and the numerical settings.',
     ['wave-speed-surge-analysis', 'pump-trip-data-inertia-specific-speed', 'boundary-conditions-reservoir-tank', 'transient-model-demands-network-detail',
      'surge-model-time-step-convergence', 'drawings-to-surge-model', 'hdpe-pvc-viscoelastic-surge'],
     ('wave-speed-surge-analysis', 'Change the wave speed of the reference main and watch the surge move while the vessel hardly does.')),
    ('Column separation', 'What happens when the head reaches vapour, why collapse peaks are quoted as ranges, and how to read them.',
     ['column-separation-cavity-collapse'],
     ('column-separation-cavity-collapse', 'Trip the unprotected main and compare the cavity and its collapse across the model variants.')),
    ('Protection devices', 'Vessels, tanks, relief and anticipating valves and inertia: how each works, how to size it, and how to choose.',
     ['surge-vessel', 'pre-charge-pressure', 'surge-vessel-differential-orifice', 'surge-vessel-type-selection', 'one-way-surge-tank-design',
      'surge-tank-differential-surge-tank', 'surge-relief-valve-sizing', 'surge-anticipating-valve-vs-relief', 'pump-inertia-flywheel-surge',
      'choosing-surge-protection', 'least-cost-surge-protection-ga'],
     ('choosing-surge-protection', 'Protect the same main with a vessel, a one-way tank, a relief valve and a flywheel, and compare.')),
    ('Valves and air', 'Check valves, air valves, control valves and valve closure: the devices that can make a transient worse.',
     ['check-valve-hammer', 'air-admission-networks', 'control-valve-transients-hammer', 'valve-closure-gravity-main', 'hammer-transient-tips'],
     ('air-admission-networks', 'Have SurgeSpace draw the AWWA M51 air valve plan and test it with a pump trip.')),
    ('Systems', 'Boosters, networks, force mains, filling and normal operation, and special systems.',
     ['booster-stations-series-surge', 'looped-network-prv-transients', 'wastewater-force-main-surge', 'pipeline-filling-draining-restart-surge',
      'pump-start-stop-vfd-ramp-surge', 'daily-operation-governing-hour', 'swro-hp-pump-trip-surge', 'tower-pumped-riser-surge', 'hydropower-load-rejection-surge'],
     ('booster-stations-series-surge', 'Trip one booster in a series pair and see the surge arrive at both stations.')),
    ('Results, limits and evidence', 'Reading the envelope against the pipe, forces, uncertainty, field tests, live data and the report.',
     ['surge-envelope-pipe-pressure-limits', 'transient-forces-pipe-supports', 'surge-sensitivity-uncertainty', 'surge-model-field-validation',
      'transient-analysis-scada', 'surge-study-report-review-checklist'],
     ('surge-envelope-pipe-pressure-limits', 'Plot the envelope against PFA, PMA and the vacuum limit of the pipe, and find what governs.')),
]

def page_info(slug):
    p = slug + '.html'
    if not os.path.exists(p): return None
    t = io.open(p, encoding='utf-8').read()
    title = html.unescape(re.search(r'<title>(.*?)</title>', t, re.S).group(1)).split(' | ')[0].strip()
    desc = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
    first = re.split(r'(?<=\.)\s', desc, maxsplit=1)[0]
    if len(first) > 200: first = first[:197].rsplit(' ', 1)[0].rstrip(',;:') + '&hellip;'
    first = esc(first).replace('&amp;hellip;', '&hellip;')
    reg = io.open('article-features.js', encoding='utf-8').read()
    m = re.search(r"url:'%s\.html'[^}]*?mins:(\d+)" % re.escape(slug), reg)
    has_box = 'id="run-in-surgespace"' in t
    thumb = 'thumbs/%s.webp' % slug if os.path.exists('thumbs/%s.webp' % slug) else None
    return dict(slug=slug, title=title, desc=first, mins=int(m.group(1)) if m else None, box=has_box, thumb=thumb)

def esc(s): return html.escape(s, quote=True)

def active(page):     # mark Courses in the top menu
    return page.replace('<li><a href="courses.html">Courses</a></li>', '<li><a href="courses.html" class="active">Courses</a></li>', 1)

def build():
    shell = io.open('surge-transients.html', encoding='utf-8').read()
    head_end = shell.index('</head>'); nav_end = shell.index('</script>', shell.index('</nav>')) + len('</script>')
    foot = shell.index('<footer>')
    mods_html = []; n_art = 0; n_min = 0; ld_parts = []
    for k, (name, intro, slugs, ex) in enumerate(MODULES):
        rows = []
        for s in slugs:
            i = page_info(s)
            if not i: continue
            n_art += 1; n_min += i['mins'] or 0
            ld_parts.append(i)
            img = (f'<img src="{i["thumb"]}" alt="" width="160" height="90" loading="lazy">' if i['thumb']
                   else '<span class="sc-noimg" aria-hidden="true"></span>')
            rows.append(f'''      <li class="sc-item">
        <a href="{s}.html" class="sc-link">{img}<span class="sc-text"><span class="sc-title">{esc(i["title"])}</span>
          <span class="sc-desc">{i["desc"]}</span></span><span class="sc-min">{i["mins"]} min</span></a>
      </li>''')
        if not rows: continue
        ei = page_info(ex[0])
        exr = ''
        if ei and ei['box']:
            exr = f'''    <div class="sc-ex"><span class="sc-ex-k">SurgeSpace exercise</span>
      <p>{esc(ex[1])} <a href="{ex[0]}.html#run-in-surgespace">Open the script &rarr;</a></p></div>'''
        if name == 'Protection devices':     # the course teaches; the calculator page sizes one vessel
            exr += '''\n    <div class="sc-ex"><span class="sc-ex-k">For your own main</span>
      <p>This module explains the devices. When you need a vessel for a real main, the <a href="surge-vessel-sizing-calculator.html#vessel-path">surge vessel calculator</a> takes you through type, size, gas and checks in five decisions.</p></div>'''
        mods_html.append(f'''  <section class="sc-mod" id="module-{len(mods_html) + 1}">
    <div class="sc-mod-head"><span class="sc-num">Module {len(mods_html) + 1}</span><h2>{esc(name)}</h2><p>{esc(intro)}</p></div>
    <ol class="sc-list">
{chr(10).join(rows)}
    </ol>
{exr}
    <div id="check-{len(mods_html) + 1}" data-quiz="surge" data-module="{len(mods_html)}"></div>
  </section>''')
    hours = round(n_min / 60)
    title = 'Surge Analysis Course: Water Hammer from First Principles to a Checked Design'
    desc = (f'A free self-study course in surge analysis for water and wastewater pipelines: {n_art} articles in {len(mods_html)} modules, '
            'from Joukowsky and wave speed to vessels, air valves, control valves, field tests and the surge report, '
            'each module with a SurgeSpace exercise.')
    css = '''  <style>
    .sc-hero{padding:120px 24px 48px;max-width:var(--max-w);margin:0 auto;border-bottom:1px solid var(--border);}
    .sc-hero .back{display:inline-flex;gap:6px;font-size:13px;color:var(--text-tertiary);text-decoration:none;margin-bottom:28px;}
    .sc-hero h1{font-family:var(--font-display);font-size:clamp(30px,4.6vw,50px);font-weight:700;letter-spacing:-.03em;margin-bottom:14px;text-wrap:balance;}
    .sc-hero p{font-size:17px;color:var(--text-secondary);max-width:680px;line-height:1.7;}
    .sc-kicker{font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);margin-bottom:16px;}
    .sc-facts{display:flex;flex-wrap:wrap;gap:28px;margin-top:28px;font-variant-numeric:tabular-nums;}
    .sc-facts div{display:flex;flex-direction:column;gap:2px;}
    .sc-facts b{font-size:26px;font-family:var(--font-display);}
    .sc-facts span{font-size:12px;color:var(--text-tertiary);letter-spacing:.06em;text-transform:uppercase;}
    .sc-body{max-width:var(--max-w);margin:0 auto;padding:24px 24px 100px;display:grid;gap:8px;}
    .sc-mod{padding:40px 0 32px;border-bottom:1px solid var(--border);display:grid;grid-template-columns:280px 1fr;gap:12px 40px;}
    .sc-mod-head h2{font-family:var(--font-display);font-size:24px;letter-spacing:-.02em;margin:6px 0 8px;}
    .sc-mod-head p{font-size:14px;color:var(--text-secondary);line-height:1.6;}
    .sc-num{font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);}
    .sc-list{list-style:none;margin:0;padding:0;display:grid;gap:8px;counter-reset:sc;}
    .sc-item{counter-increment:sc;}
    .sc-link{display:grid;grid-template-columns:96px 1fr auto;gap:16px;align-items:center;padding:10px;border:1px solid var(--glass-border);border-radius:var(--radius);background:var(--glass);text-decoration:none;color:inherit;transition:border-color .2s;}
    .sc-link:hover{border-color:var(--accent);}
    .sc-link:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}
    .sc-link img,.sc-noimg{width:96px;height:54px;object-fit:cover;border-radius:2px;display:block;filter:grayscale(60%);}
    .sc-noimg{background:var(--bg-4);}
    .sc-text{display:flex;flex-direction:column;gap:4px;min-width:0;}
    .sc-title{font-weight:600;font-size:15px;line-height:1.4;color:var(--text-primary);}
    .sc-desc{font-size:13px;color:var(--text-secondary);line-height:1.5;}
    .sc-min{font-size:12px;color:var(--text-tertiary);white-space:nowrap;font-variant-numeric:tabular-nums;}
    .sc-ex{grid-column:2;margin-top:8px;padding:14px 16px;border-left:3px solid var(--accent);background:var(--bg-2, transparent);}
    .sc-ex-k{display:block;font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);margin-bottom:4px;}
    .sc-ex p{font-size:14px;line-height:1.6;margin:0;color:var(--text-secondary);}
    .sc-ex a{color:var(--accent);}
    .sc-how{max-width:var(--max-w);margin:0 auto;padding:32px 24px 0;font-size:15px;color:var(--text-secondary);line-height:1.7;}
    .sc-how p{max-width:760px;}
    @media(max-width:860px){.sc-mod{grid-template-columns:1fr;}.sc-ex{grid-column:1;}.sc-link{grid-template-columns:72px 1fr;}.sc-link img,.sc-noimg{width:72px;height:41px;}.sc-min{grid-column:2;}}
    @media(max-width:768px){.sc-hero{padding:100px 20px 40px;}.sc-body,.sc-how{padding-left:20px;padding-right:20px;}}
  </style>'''
    import json
    ld = {"@context": "https://schema.org", "@type": "Course", "name": title, "description": desc,
          "url": "https://abokhatwa.com/surge-course.html", "isAccessibleForFree": True, "inLanguage": "en",
          "provider": {"@type": "Person", "name": "Mohamed Abokhatwa", "url": "https://abokhatwa.com/about.html"},
          "hasPart": [{"@type": "Article", "name": i['title'], "url": "https://abokhatwa.com/%s.html" % i['slug']} for i in ld_parts]}
    head = shell[:head_end]
    head = re.sub(r'<title>.*?</title>', '<title>%s | Mohamed Abokhatwa</title>' % esc(title), head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), head)
    head = head.replace('https://abokhatwa.com/surge-transients.html', 'https://abokhatwa.com/surge-course.html')
    head = re.sub(r'  <style>.*?</style>', lambda m: css, head, count=1, flags=re.S)
    head = re.sub(r'  <script type="application/ld\+json">.*?</script>', lambda m: '  <script type="application/ld+json">\n' + json.dumps(ld, ensure_ascii=False, indent=1) + '\n  </script>', head, count=1, flags=re.S)
    og = ('  <meta property="og:title" content="%s">\n  <meta property="og:description" content="%s">\n  <meta property="og:type" content="website">\n'
          '  <meta property="og:url" content="https://abokhatwa.com/surge-course.html">\n  <meta property="og:image" content="https://abokhatwa.com/og-surge-vessel.jpg">\n'
          '  <meta name="twitter:card" content="summary_large_image">\n') % (esc(title), esc(desc))
    head = head.replace('  <link rel="canonical"', og + '  <link rel="canonical"', 1)
    body = f'''
<header class="sc-hero">
  <a href="surge-transients.html" class="back">&#8592; Surge &amp; Transients</a>
  <div class="sc-kicker">Free course &middot; self-paced</div>
  <h1>Surge Analysis: Water Hammer from First Principles to a Checked Design</h1>
  <p>The surge articles of this site in the order to read them. Each module ends with a SurgeSpace exercise: a script you paste into the program, with the numbers it should print, so you can check your model against the article, and with five questions. Pass all seven modules and you can print a certificate of completion.</p>
  <div class="sc-facts"><div><b>{len(mods_html)}</b><span>modules</span></div><div><b>{n_art}</b><span>articles</span></div><div><b>{hours}</b><span>hours of reading</span></div></div>
</header>
<div class="sc-how"><p>Read a module, then run its exercise in <a href="https://surgespace.engspace.app/">SurgeSpace</a> (the free plan runs every exercise). Every article also carries its own exercise near the end, under <em>Run it in SurgeSpace</em>, with the matching steps in Bentley HAMMER and links to the calculators for the hand checks.</p></div>
<main class="sc-body">
<div data-progress="surge"></div>
{chr(10).join(mods_html)}
</main>
'''
    tail = shell[foot:]; i = tail.rindex('<script src="theme.js')
    tail = tail[:i] + '<script src="course-quiz-data.js?v=1"></script>\n<script src="course-quiz.js?v=1"></script>\n' + tail[i:]
    out = head + '  <link rel="stylesheet" href="course-quiz.css?v=1">\n</head>\n<body>\n' + shell[shell.index('<nav class="nav">'):nav_end] + '\n' + body + '\n' + tail
    return active(out), n_art

def build_hub(n_art, n_mod):
    shell = io.open('surge-transients.html', encoding='utf-8').read()
    head_end = shell.index('</head>'); nav_end = shell.index('</script>', shell.index('</nav>')) + len('</script>')
    foot = shell.index('<footer>')
    title = 'Courses: Surge Analysis and MEP for Megatall Buildings'
    desc = 'Two free self-study courses by Mohamed Abokhatwa: surge analysis for water and wastewater pipelines, and MEP engineering for megatall buildings.'
    css = """  <style>
    .co-hero{padding:120px 24px 40px;max-width:var(--max-w);margin:0 auto;border-bottom:1px solid var(--border);}
    .co-hero h1{font-family:var(--font-display);font-size:clamp(30px,4.6vw,50px);font-weight:700;letter-spacing:-.03em;margin-bottom:12px;}
    .co-hero p{font-size:17px;color:var(--text-secondary);max-width:640px;line-height:1.7;}
    .co-grid{max-width:var(--max-w);margin:0 auto;padding:48px 24px 100px;display:grid;grid-template-columns:1fr 1fr;gap:20px;}
    .co-card{display:flex;flex-direction:column;border:1px solid var(--glass-border);border-radius:var(--radius);background:var(--glass);overflow:hidden;text-decoration:none;color:inherit;transition:border-color .2s;}
    .co-card:hover{border-color:var(--accent);} .co-card:focus-visible{outline:2px solid var(--accent);outline-offset:2px;}
    .co-card img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;display:block;filter:grayscale(50%);}
    .co-body{padding:22px 24px 26px;display:flex;flex-direction:column;gap:10px;flex:1;}
    .co-k{font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;color:var(--accent);}
    .co-body h2{font-family:var(--font-display);font-size:24px;letter-spacing:-.02em;line-height:1.25;}
    .co-body p{font-size:15px;color:var(--text-secondary);line-height:1.65;flex:1;}
    .co-more{grid-column:1/-1;font-size:15px;color:var(--text-secondary);line-height:1.7;} .co-more a{color:var(--accent);font-weight:600;}
    .co-go{font-weight:600;color:var(--accent);font-size:14px;}
    @media(max-width:860px){.co-grid{grid-template-columns:1fr;}.co-hero{padding:100px 20px 32px;}}
  </style>"""
    head = shell[:head_end]
    head = re.sub(r'<title>.*?</title>', '<title>%s | Mohamed Abokhatwa</title>' % esc(title), head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), head)
    head = head.replace('https://abokhatwa.com/surge-transients.html', 'https://abokhatwa.com/courses.html')
    head = re.sub(r'  <style>.*?</style>', lambda m: css, head, count=1, flags=re.S)
    head = re.sub(r'"@type":"CollectionPage",\s*"name":"[^"]*",\s*"description":"[^"]*"', lambda m: '"@type":"CollectionPage",\n    "name":"%s",\n    "description":"%s"' % (title, desc), head, count=1)
    body = f"""
<header class="co-hero">
  <h1>Courses</h1>
  <p>Two free, self-paced courses built from the articles of this site, in the order to read them, with worked numbers and interactive charts. Each module ends with a short check, and passing all seven gives you a certificate of completion.</p>
</header>
<main class="co-grid">
  <a href="surge-course.html" class="co-card">
    <img src="surge-vessel.webp" alt="Surge vessels at a water pumping station" width="800" height="447" loading="lazy">
    <div class="co-body"><span class="co-k">{n_mod} modules &middot; {n_art} articles</span>
      <h2>Surge Analysis: Water Hammer from First Principles to a Checked Design</h2>
      <p>Wave speed, pump trips, vessels, air valves, control valves, field tests and the surge report, for water and wastewater pipelines. Each module ends with a SurgeSpace exercise with the numbers it should print.</p>
      <span class="co-go">Open the surge course &rarr;</span></div>
  </a>
  <a href="mep-course/" class="co-card">
    <img src="mep-course/mep-course-hero.webp" alt="Cutaway of a megatall tower showing its MEP systems" width="800" height="447" loading="lazy">
    <div class="co-body"><span class="co-k">7 modules</span>
      <h2>MEP Engineering for Megatall Buildings</h2>
      <p>HVAC, plumbing, fire, electrical, ELV/BMS and vertical transport for super-tall towers, from first principles to real design, with every key figure tied to a code.</p>
      <span class="co-go">Open the MEP course &rarr;</span></div>
  </a>
  <p class="co-more">Practise on real numbers: <a href="my-project.html">My Project</a> works out your own pumped main, <a href="one-tower.html">One Tower</a> couples every system of a 1,006 m building, and the <a href="calculators.html">calculators</a> cover the steps in between.</p>
</main>
"""
    return active(head + '</head>\n<body>\n' + shell[shell.index('<nav class="nav">'):nav_end] + '\n' + body + '\n' + shell[foot:])

if __name__ == '__main__':
    out, n = build()
    n_mod = out.count('class="sc-mod"')
    files = {'surge-course.html': out, 'courses.html': build_hub(n, n_mod)}
    check = '--check' in sys.argv
    stale = [f for f, s in files.items() if not os.path.exists(f) or io.open(f, encoding='utf-8').read() != s]
    if check:
        if stale: print('%s stale: run python3 scripts/gen_surge_course.py' % ', '.join(stale)); sys.exit(1)
        sys.exit(0)
    for f, s in files.items(): io.open(f, 'w', encoding='utf-8').write(s)
    print('surge-course.html: %d articles in %d modules; courses.html' % (n, n_mod))
