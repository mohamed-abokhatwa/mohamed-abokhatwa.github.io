#!/usr/bin/env python3
"""build_feed.py: write feed.xml (RSS 2.0) from the article registry in article-features.js.

Every registered article, newest first, with its real publish date, description, category and image, so feed
readers, aggregators and the Mailchimp RSS campaign see each new article. --check fails if feed.xml is stale."""
import html, os, re, sys
from datetime import datetime, timezone, timedelta
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://abokhatwa.com/'
TZ = timezone(timedelta(hours=3))

def meta(s, prop):
    m = re.search(r'<meta (?:name|property)="%s" content="([^"]*)"' % re.escape(prop), s)
    return html.unescape(m.group(1)) if m else ''

def articles():
    reg = open(os.path.join(ROOT, 'article-features.js'), encoding='utf-8').read()
    out = []
    rows = re.findall(r"""\{ url:'([^']+)',\s*title:(?:'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)")""", reg)
    for i, (url, t1, t2) in enumerate(rows):
        title = t1 or t2
        p = os.path.join(ROOT, url)
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        if 'class="article-body"' not in s:
            continue
        d = re.search(r'"datePublished": *"(\d{4}-\d{2}-\d{2})', s)
        cat = re.search(r'class="breadcrumb-current">([^<]*)<', s)
        out.append(dict(url=url, title=re.sub(r'\\u([0-9a-fA-F]{4})', lambda m: chr(int(m.group(1), 16)), title).replace("\\'", "'"), i=i, date=d.group(1) if d else '2026-01-01',
                        desc=meta(s, 'description'), img=meta(s, 'og:image'), cat=html.unescape(cat.group(1)) if cat else ''))
    out.sort(key=lambda a: (a['date'], -a['i']), reverse=True)
    return out

def rfc822(d):
    return datetime.strptime(d, '%Y-%m-%d').replace(tzinfo=TZ).strftime('%a, %d %b %Y 00:00:00 +0300')

def build():
    arts = articles(); e = lambda t: html.escape(t, quote=False)
    items = []
    for a in arts:
        link = SITE + a['url']
        items.append('  <item>\n    <title>%s</title>\n    <link>%s</link>\n    <guid isPermaLink="true">%s</guid>\n'
                     '    <dc:creator>Mohamed Abokhatwa</dc:creator>\n    <category>%s</category>\n    <pubDate>%s</pubDate>\n'
                     '    <description>%s</description>\n%s  </item>\n' % (
                         e(a['title']), link, link, e(a['cat']), rfc822(a['date']), e(a['desc']),
                         ('    <media:content url="%s" medium="image" width="1200" height="630"/>\n' % e(a['img'])) if a['img'] else ''))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:media="http://search.yahoo.com/mrss/">\n'
            '  <channel>\n    <title>Mohamed Abokhatwa | Engineering Insights</title>\n    <link>%s</link>\n'
            '    <atom:link href="%sfeed.xml" rel="self" type="application/rss+xml"/>\n'
            '    <description>Technical articles and interactive tools on hydraulic systems, surge analysis, pipeline design, pump engineering, desalination and tall-building water systems.</description>\n'
            '    <language>en</language>\n    <copyright>Mohamed Abokhatwa. Articles licensed CC BY-NC 4.0.</copyright>\n    <lastBuildDate>%s</lastBuildDate>\n'
            '    <image>\n      <url>%sog-cover.jpg</url>\n      <title>Mohamed Abokhatwa | Engineering Insights</title>\n      <link>%s</link>\n    </image>\n'
            '%s  </channel>\n</rss>\n') % (SITE, SITE, rfc822(arts[0]['date']), SITE, SITE, ''.join(items))

if __name__ == '__main__':
    new, path = build(), os.path.join(ROOT, 'feed.xml')
    old = open(path, encoding='utf-8').read() if os.path.exists(path) else ''
    if '--check' in sys.argv:
        if new != old:
            sys.exit('build_feed: feed.xml is stale. Run: python3 scripts/build_feed.py')
        sys.exit(0)
    if new != old:
        open(path, 'w', encoding='utf-8').write(new)
    print('build_feed: %d articles%s' % (new.count('<item>'), '' if new != old else ' (unchanged)'))
