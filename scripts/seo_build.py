#!/usr/bin/env python3
"""Search and AI-assistant helpers, rebuilt from the site itself.

1. A BreadcrumbList (JSON-LD) in every article, taken from its visible
   breadcrumb (Articles > topic > article).
2. llms.txt, the plain-text guide that AI assistants read: what the site is,
   its topic hubs, every article with its description, every calculator page
   and the apps.

    python3 scripts/seo_build.py           # write
    python3 scripts/seo_build.py --check   # fail if anything is stale
"""
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://abokhatwa.com/'
TAG = '<script type="application/ld+json" data-gen="breadcrumb">'


def read(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def meta(s, name):
    m = re.search(r'<meta name="%s" content="([^"]*)"' % name, s)
    return html.unescape(m.group(1)).strip() if m else ''


def title_of(s):
    m = re.search(r'<title>(.*?)</title>', s, re.S)
    t = clean(m.group(1)) if m else ''
    return re.sub(r'\s*\|\s*(Mohamed Abokhatwa|محمد أبوخطوة)\s*$', '', t)


def articles():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        name = os.path.basename(f)
        s = read(name)
        if 'class="article-body"' not in s:
            continue
        out.append((name, s))
    return out


def with_breadcrumb(name, s):
    s = re.sub(r'\n?\s*' + re.escape(TAG) + r'.*?</script>', '', s, flags=re.S)
    m = re.search(r'<div class="breadcrumb">(.*?)</div>', s, re.S)
    if not m:
        return s
    links = re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', m.group(1))
    items = [{"@type": "ListItem", "position": 1, "name": "Home", "item": BASE}]
    for href, text in links:
        if href in ('/', 'index.html', 'index-ar.html'):
            continue
        items.append({"@type": "ListItem", "position": len(items) + 1, "name": clean(text), "item": BASE + href.lstrip('/')})
    items.append({"@type": "ListItem", "position": len(items) + 1, "name": title_of(s), "item": BASE + name})
    block = '\n  ' + TAG + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                                       "itemListElement": items}, ensure_ascii=False) + '</script>'
    i = s.index('</head>')
    return s[:i].rstrip() + block + '\n' + s[i:]


HUBS = [
    ('surge-transients.html', 'Surge and transients'),
    ('courses.html', 'Courses: surge analysis, and MEP for megatall buildings'),
    ('surge-course.html', 'Surge analysis: a self-paced course in reading order, with a SurgeSpace exercise in each module'),
    ('hydraulic-design.html', 'Hydraulic design'),
    ('pipeline-design.html', 'Pipeline design'),
    ('pump-engineering.html', 'Pump engineering'),
    ('desalination-swro.html', 'Desalination and SWRO'),
    ('leadership-sustainability.html', 'Leadership and sustainability'),
    ('megatall-handbook.html', 'Megatall building MEP handbook'),
    ('one-tower.html', 'One Tower: the 1,006 m water route, from sea intake to the top of a megatall tower'),
    ('mep-course/', 'MEP for megatall buildings: a self-paced course'),
    ('calculators.html', 'All engineering calculators on one page'),
    ('ai-calculators.html', 'Calculators for ChatGPT and Claude: connect an assistant to the tested calculators over MCP at https://ai.abokhatwa.com/mcp, free and with no sign-in'),
    ('excel-functions.html', 'Engineering functions for Excel: 47 functions in one workbook, no macros, same answers as the calculators'),
    ('ai-exam.html', 'The Engineering Exam for AI: 100 checked questions, with every answer Claude gave'),
    ('break-the-tower.html', 'Break My Tower: an open challenge to find a mistake in the 1,006 m tower model'),
    ('hammer-doctor.html', 'HAMMER Model Doctor: checks a Bentley HAMMER surge model and its results in the browser, the files are not uploaded'),
    ('surge-benchmark.html', 'The Open Surge Benchmark: 24 water hammer problems with checked reference solutions, 3D models, open data, and a checker for the results of any surge program'),
    ('pump-station-walk.html', 'Walk Through a Pump Station: a 3D station at eye height, with a running pump opened and a power failure shown with and without its surge vessel'),
    ('pump-nameplate.html', 'The Living Nameplate: a QR sticker for a pump that shows if it is losing head'),
    ('water-atlas.html', 'The Saudi Water Atlas: more than thirty water transmission systems, eleven drawn on one scale, with a public reference for every figure'),
    ('famous-towers.html', 'Famous Towers, Cut Open: the mechanical floors of eleven tall buildings and why they are there'),
    ('signed-check.html', 'Checked and Signed: ask Mohamed Abokhatwa to check a surge study, pipeline, pump or design report'),
    ('my-project.html', 'My Project: describe a pumped main once and print its full calculation report'),
    ('pipeline-anywhere.html', 'Pipeline Anywhere: choose two places on a map and get a first water pipeline design between them'),
    ('never-sleeps.html', 'The Pipeline That Never Sleeps: a simulated water main with a new fault to find every three hours, and its data'),
]


def llms_txt(arts):
    af = read('article-features.js')
    calcs = json.loads(re.search(r'var CALC_PAGES = (\[.*?\]);', af, re.S).group(1))
    cats = dict(re.findall(r"url:'([^']+)'[^}]*?cat:'([a-z]+)'", af))
    order = ['surge', 'hydraulic', 'pipeline', 'pumps', 'desalination', 'hvac', 'plumbing', 'fire', 'tallmep', 'leadership']
    names = {'surge': 'Surge and water hammer', 'hydraulic': 'Hydraulic design', 'pipeline': 'Pipelines',
             'pumps': 'Pumps', 'desalination': 'Desalination and water treatment', 'hvac': 'HVAC and cooling',
             'plumbing': 'Plumbing and drainage', 'fire': 'Fire protection', 'tallmep': 'Tall-building MEP',
             'leadership': 'Leadership and sustainability'}
    L = ['# Mohamed Abokhatwa: water, infrastructure and MEP engineering', '',
         '> Engineering articles, design calculators and software by Mohamed Abokhatwa, a mechanical engineering '
         'manager (MSc, PMP) working on water transmission, desalination, surge analysis and the MEP of megatall '
         'buildings. Articles carry worked numbers, interactive charts checked against the underlying equations, '
         'and references to standards (AWWA, EN, ISO, NFPA, CIBSE, ASHRAE). Calculators are free, run in the '
         'browser and work in SI or US units.', '',
         'Results on this site are indicative engineering guidance. Design values must be checked against the '
         'project specification, the applicable codes and manufacturers’ data.', '',
         '## Topic hubs', '']
    for href, label in HUBS:
        L.append('- [%s](%s%s)' % (label, BASE, href))
    by, ar = {}, []
    for name, s in arts:
        if 'data-translation-of=' in s:
            ar.append((title_of(s), name, meta(s, 'description')))
            continue
        by.setdefault(cats.get(name, 'other'), []).append((title_of(s), name, meta(s, 'description')))
    for c in order + [k for k in by if k not in order]:
        if c not in by:
            continue
        L += ['', '## Articles: %s' % names.get(c, c.title()), '']
        for t, name, d in sorted(by[c]):
            L.append('- [%s](%s%s)%s' % (t, BASE, name, (': ' + d) if d else ''))
    if ar:
        L += ['', '## Articles in Arabic', '',
              'Full Arabic translations of the most-read articles, with the same interactive charts.', '']
        for t, name, d in sorted(ar, key=lambda x: x[1]):
            L.append('- [%s](%s%s)%s' % (t, BASE, name, (': ' + d) if d else ''))
    L += ['', '## Calculators', '',
          'One page per calculator, each with a worked example taken from the live calculator.', '']
    for c in calcs:
        L.append('- [%s](%s%s.html)' % (c['title'], BASE, c['slug']))
    L += ['', '## Software and apps', '',
          '- [Planet of Engineers](https://abokhatwa.com/planet-of-engineers/): free app for engineers and '
          'students with offline calculators, on the App Store (https://apps.apple.com/app/id6831519575) and '
          'Google Play (https://play.google.com/store/apps/details?id=com.abokhatwa.planetofengineers)',
          '- [SurgeSpace](https://surgespace.engspace.app): water hammer and surge analysis for Windows',
          '- [Engineering Workspace](https://engspace.app): project-document checking for engineers',
          '', '## About', '',
          '- [About Mohamed Abokhatwa](%sabout.html)' % BASE,
          '- [Consulting services](%sservices.html)' % BASE,
          '- [Arabic home page](%sindex-ar.html)' % BASE, '']
    return '\n'.join(L)


def main(check=False):
    arts = articles()
    outputs = {}
    for name, s in arts:
        new = with_breadcrumb(name, s)
        if new != s:
            outputs[name] = new
    arts2 = [(n, outputs.get(n, s)) for n, s in arts]
    txt = llms_txt(arts2)
    if not os.path.exists(os.path.join(ROOT, 'llms.txt')) or read('llms.txt') != txt:
        outputs['llms.txt'] = txt
    if check:
        if outputs:
            sys.exit('seo_build: stale %s. Run python3 scripts/seo_build.py' % ', '.join(sorted(outputs)[:5]))
        print('seo_build: up to date')
        return
    for f, c in outputs.items():
        open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(c)
    print('seo_build: wrote %d files' % len(outputs))


if __name__ == '__main__':
    main(check='--check' in sys.argv)
