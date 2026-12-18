#!/usr/bin/env python3
"""scholar_tags.py: Google Scholar (Highwire) citation tags and the licence link in the <head> of every registered article.

Writes one marked block per page, between <!-- scholar --> and <!-- /scholar -->, from the page's own title and
datePublished. article-features.js reads the same tags to show the "Cite this article" box. --check fails if any is stale."""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_feed import articles, ROOT, SITE
LIC = 'https://creativecommons.org/licenses/by-nc/4.0/'

def block(a):
    e = lambda t: html.escape(t, quote=True); y, m, d = a['date'].split('-')
    doi = a.get('doi')
    return ('<!-- scholar -->\n'
            '    <meta name="citation_title" content="%s">\n'
            '    <meta name="citation_author" content="Abokhatwa, Mohamed">\n'
            '    <meta name="citation_publication_date" content="%s/%s/%s">\n'
            '    <meta name="citation_online_date" content="%s/%s/%s">\n'
            '    <meta name="citation_publisher" content="abokhatwa.com">\n'
            '    <meta name="citation_language" content="en">\n'
            '    <meta name="citation_fulltext_html_url" content="%s%s">\n'
            '%s'
            '    <meta name="DC.rights" content="CC BY-NC 4.0">\n'
            '    <link rel="license" href="%s">\n'
            '    <!-- /scholar -->') % (e(a['title']), y, m, d, y, m, d, SITE, a['url'],
                                       ('    <meta name="citation_doi" content="%s">\n' % e(doi)) if doi else '', LIC)

def dois():
    p = os.path.join(ROOT, 'specs', 'dois.tsv')
    return dict(l.rstrip('\n').split('\t')[:2] for l in open(p, encoding='utf-8') if '\t' in l) if os.path.exists(p) else {}

if __name__ == '__main__':
    check, stale, n, D = '--check' in sys.argv, [], 0, dois()
    for a in articles():
        a['doi'] = D.get(a['url'])
        p = os.path.join(ROOT, a['url']); s = open(p, encoding='utf-8').read(); b = block(a)
        if '<!-- scholar -->' in s:
            new = re.sub(r'<!-- scholar -->.*?<!-- /scholar -->', lambda _: b, s, count=1, flags=re.S)
        else:
            new = s.replace('</head>', '    ' + b + '\n</head>', 1)
        if new != s:
            stale.append(a['url'])
            if not check:
                open(p, 'w', encoding='utf-8').write(new)
        n += 1
    if check and stale:
        sys.exit('scholar_tags: %d pages stale (%s...). Run: python3 scripts/scholar_tags.py' % (len(stale), stale[0]))
    print('scholar_tags: %d articles, %d updated' % (n, 0 if check else len(stale)))
