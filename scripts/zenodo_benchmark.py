#!/usr/bin/env python3
"""zenodo_benchmark.py: the DOI of the Open Surge Benchmark. One dataset record under CC BY 4.0 with a zip of benchmark/ and the checker.
  python3 scripts/zenodo_benchmark.py --draft      make a draft, reserve its DOI, write the DOI in README.md, LICENSE.txt and specs/dois.tsv, upload the zip
  python3 scripts/zenodo_benchmark.py --publish    publish that draft (cannot be undone)
The token is read from ~/.config/abokhatwa/zenodo_token and never shown."""
import json, os, sys, zipfile, tempfile
from zenodo_deposit import api, CFG, DOIS, ROOT, SITE
PAGE = 'surge-benchmark.html'; BASE = 'https://zenodo.org/api'; NAME = 'open-surge-benchmark-1.0.zip'; B = os.path.join(ROOT, 'benchmark'); STATE = os.path.join(CFG, 'benchmark_draft.json')
def files():
    for f in sorted(os.listdir(B)):
        if f.endswith(('.py', '.js', '.md', '.txt')): yield os.path.join(B, f), 'open-surge-benchmark/benchmark/' + f
    for f in sorted(os.listdir(os.path.join(B, 'data'))):
        if f.endswith('.json'): yield os.path.join(B, 'data', f), 'open-surge-benchmark/benchmark/data/' + f
    yield os.path.join(ROOT, 'surge-benchmark-core.js'), 'open-surge-benchmark/surge-benchmark-core.js'
def meta():
    c = {'name': 'Abokhatwa, Mohamed', 'affiliation': 'Independent engineer, abokhatwa.com'}; o = os.path.join(CFG, 'orcid')
    if os.path.exists(o): c['orcid'] = open(o).read().strip()
    u = SITE + PAGE
    return {'metadata': {'upload_type': 'dataset', 'title': 'The Open Surge Benchmark: 24 water hammer problems with reference solutions', 'creators': [c], 'version': '1.0', 'publication_date': '2026-12-24', 'language': 'eng', 'access_right': 'open', 'license': 'cc-by-4.0',
        'description': '<p>24 hydraulic transient (water hammer) problems with reference solutions, for testing surge analysis programs and spreadsheets. They run from a single wave in one pipe to critical events: check valve slam, column separation on a hill, one-way tank, booster trip, parallel pumps, relief valve, main burst, resonance, mid-line valve closure, hydropower load rejection, early pump restart and failure of a pressure-reducing valve.</p>'
            '<p>Problems without friction (1, 2, 4 to 7, 20 and 24) have exact solutions. The others were solved with the method of characteristics and again with a separate finite volume program. The files hold the head against time at each gauge, the uncertainty, the results of common input mistakes, both solvers, and a checker with its tests.</p>'
            '<p>Live 3D models and an online result checker: <a href="%s">%s</a>.</p>' % (u, u),
        'keywords': ['water hammer', 'hydraulic transients', 'surge analysis', 'benchmark', 'verification', 'method of characteristics', 'finite volume method', 'column separation', 'pumping main', 'pipeline'],
        'related_identifiers': [{'identifier': u, 'relation': 'isDocumentedBy', 'scheme': 'url'}],
        'references': ['Tijsseling, A. S. and Bergant, A. (2007). Meshless computation of water hammer.']}}
def main():
    token = open(os.path.join(CFG, 'zenodo_token')).read().strip()
    if '--draft' in sys.argv:
        if os.path.exists(STATE): st = json.load(open(STATE)); api('PUT', st['self'], token, meta())
        else:
            d = api('POST', BASE + '/deposit/depositions', token, meta()); st = dict(id=d['id'], self=d['links']['self'], bucket=d['links']['bucket'], publish=d['links']['publish'], html=d['links']['html'], doi=d['metadata']['prereserve_doi']['doi']); json.dump(st, open(STATE, 'w'))
        link = 'https://doi.org/' + st['doi']
        for f, old in (('README.md', '@DOI@'), ('LICENSE.txt', 'https://abokhatwa.com/surge-benchmark.html')):
            p = os.path.join(B, f); s = open(p).read()
            if link not in s: assert old in s; open(p, 'w').write(s.replace(old, link))
        t = open(DOIS, encoding='utf-8').read()
        if PAGE not in t: open(DOIS, 'a', encoding='utf-8').write('%s\t%s\thttps://zenodo.org/record/%s\n' % (PAGE, st['doi'], st['id']))
        z = os.path.join(tempfile.mkdtemp(prefix='osb-'), NAME)
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as q: [q.write(a, b) for a, b in files()]
        api('PUT', st['bucket'] + '/' + NAME, token, file=z); d = api('GET', st['self'], token)
        print('draft', st['id'], 'DOI', st['doi'], 'state', d['state'], 'submitted', d['submitted'], [(f['filename'], f['filesize']) for f in d['files']]); print('zip', z)
    elif '--publish' in sys.argv:
        st = json.load(open(STATE)); r = api('POST', st['publish'], token, {}); assert r['doi'] == st['doi']; os.remove(STATE); print('published', r['doi'], r['links'].get('record_html') or r['links'].get('html'))
    else: print(__doc__)
if __name__ == '__main__': main()
