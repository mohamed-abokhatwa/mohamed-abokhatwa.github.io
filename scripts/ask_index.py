#!/usr/bin/env python3
"""ask-index.json: what the question box (ask.js) can find. Everything is read from the pages, nothing is typed twice.
  python3 scripts/ask_index.py [--check]
Record: k kind (a article, c calculator, m 3D model, p solved problem, t tool), u address, n name, d one line, w more words,
q and s the short answer, h sections [[title, id]], i calculator inputs [[id, label, unit]], an ad Arabic name and line."""
import glob, html, io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import nav_menu as nm, models3d, benchmark_page as bt
from gen_calc_pages import PAGES as CALC
R = lambda f: io.open(os.path.join(ROOT, f), encoding='utf-8').read()
T = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).replace(' ;', ';').strip()
def cut(s, n=170):
    if len(s) <= n: return s
    m = re.match(r'.{60,%d}?[.!?](?= )(?!.{0,1}\d)' % n, s); return m.group(0) if m and len(m.group(0)) > 60 else s[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'
def cards(page):
    out = {}
    for m in re.finditer(r'<a href="([^"]+\.html)" class="article-card[^"]*"([^>]*)>(.*?)</a>', R(page), re.S):
        g = lambda c: T((re.search(r'class="%s">(.*?)</(?:div|p)>' % c, m.group(3), re.S) or [0, ''])[1])
        out[m.group(1)] = dict(w=T((re.search(r'data-search="([^"]*)"', m.group(2)) or [0, ''])[1]), n=g('article-card-title'), d=g('article-card-excerpt'))
    return out
def build():
    rec, en, ar = [], cards('index.html'), cards('index-ar.html')
    for u, c in en.items():
        s = R(u); r = dict(k='a', u=u, n=c['n'], d=cut(c['d']), w=c['w'])
        m = re.search(r'<aside class="in-short"[^>]*><p class="is-q">(.*?)</p><p>(.*?)</p></aside>', s, re.S)
        if m: r['q'], r['s'] = T(m.group(1)), T(re.sub(r'<sup>(.*?)</sup>', r'^\1', m.group(2)))
        skip = re.compile(r'^(introduction|references?|engineering insights|conclusion|in short|related|.*bentley hammer|design checklist|.*surgespace|.*references)', re.I); h = []
        for g in re.finditer(r'<h2([^>]*)>(.*?)</h2>', s, re.S):
            t = re.sub(r'^\d+(\.|\s*·)?\s*', '', T(g.group(2))); i = re.search(r'id="([^"]+)"', g.group(1))
            if t and not skip.match(t) and len(t) < 90: h.append([t, i.group(1) if i else ''])
        r['h'] = h
        if u in ar and re.search('[\u0600-\u06ff]', ar[u]['n']): r['an'], r['ad'] = ar[u]['n'], cut(ar[u]['d']); r['w'] += ' ' + ar[u]['w']
        rec.append(r)
    dv = {c['id']: c for c in json.loads(R('scripts/calc_defaults.json'))['calcs']}
    for cid, (slug, name) in CALC.items():
        c = dv[cid]; res = ' '.join(re.sub(r':.*', '', x) for q in c['results'] for x in q['sec'])
        rec.append(dict(k='c', u=slug + '.html', n=name, d=c['desc'].strip().rstrip('.') + '.', w=' '.join([c['title'], c['cat'], res] + [i['label'] for i in c['inputs']]), i=[[i['id'], i['label'], i['unit']] for i in c['inputs'] if i['type'] == 'INPUT']))
    seen = set()
    for p, fs in models3d.PAGES.items():
        for key, _b, scene, data, pic, alt, cap in fs:
            v = (scene, data.get('valve') or data.get('mode') or data.get('type') or '', key)
            if v in seen: continue
            seen.add(v); rec.append(dict(k='m', u=p + '.html#m3-' + key, n=T(alt), d=cut(T(cap)), w='3D model'))
    for i, (text, test, _trap) in bt.TXT.items(): rec.append(dict(k='p', u='surge-benchmark.html#osb-%02d' % i, n=bt.D[i]['name'], d=cut(T(bt.fill(i, text))), w=T(test) + ' solved problem benchmark water hammer surge'))
    for _g, _a, ts in nm.TOOLS:
        for u, n, e, a in ts:
            m = re.search(r'<meta name="description" content="([^"]*)"', R(u)); rec.append(dict(k='t', u=u, n=n, d=e + '.' if e[-1] not in '.?' else e, w=T(m.group(1)) if m else '', ad=a))
    for u, n, d, w in EXTRA: rec.append(dict(k='t', u=u, n=n, d=d, w=w))
    return json.dumps(rec, ensure_ascii=False, separators=(',', ':')) + '\n'
EXTRA = [('surge-course.html', 'Surge Analysis Course', 'Free, seven modules with exercises and a certificate.', 'learn water hammer training study lessons quiz'),
         ('mep-course/', 'MEP for Megatall Buildings, the course', 'Free, seven modules with a certificate.', 'learn high rise tall building training study lessons quiz HVAC plumbing'),
         ('megatall-handbook.html', 'The Megatall MEP Handbook', 'All the tall building articles in one document.', 'pdf book download high rise'),
         ('pipeline-checklist.html', 'Pipeline Design Checklist', 'One printable page.', 'pdf download check list transmission main'),
         ('services.html', 'Hire Mohamed', 'Design, review and surge studies.', 'consultant consultancy service price review study hire engineer contact')]
if __name__ == '__main__':
    s, f = build(), os.path.join(ROOT, 'ask-index.json')
    if '--check' in sys.argv:
        if not os.path.exists(f) or R('ask-index.json') != s: sys.exit('ask_index: out of date, run python3 scripts/ask_index.py')
    else: io.open(f, 'w', encoding='utf-8').write(s)
    print('ask_index: %d entries, %d KB' % (s.count('{"k"'), len(s.encode()) // 1024))
