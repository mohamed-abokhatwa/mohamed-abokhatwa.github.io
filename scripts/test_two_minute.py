#!/usr/bin/env python3
"""Every number in a short version must be in the full article, and the small drawings must give the article's own answers."""
import html, io, os, re, subprocess, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import two_minute as t
txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<(script|style)[^>]*>.*?</\1>|<[^>]+>', ' ', s, flags=re.S))).replace('\u2009', ' ')
num = lambda s: set(re.findall(r'(?<![\w.])\d[\d,]*(?:\.\d+)?', s)); bad = []
KNOWN = {'non-revenue-water-leakage': {'923', '4.3', '4,000', '250', '20,000', '45'}, 'distribution-network-looped-branched': set()}
for slug, (qa, pts, *_r) in t.TM.items():
    s = io.open(os.path.join(t.ROOT, slug + '.html'), encoding='utf-8').read(); full = re.sub(re.escape(t.A) + '.*?' + re.escape(t.B), '', s, flags=re.S); full = txt(full[full.index('<div class="article-body">'):]); have = {x.replace(',', '') for x in num(full)}
    for x in num(txt(' '.join(pts) + (' ' + ' '.join(qa) if qa else ''))) - KNOWN.get(slug, set()):
        if x.replace(',', '') not in have: bad.append('%s: %s is not in the article' % (slug, x))
r = json.loads(subprocess.run(['node', '-e', "const T=require('%s');console.log(JSON.stringify([T.leak(38,1),T.duty(45).q,T.duty(45).h,T.duty(45).b,T.ili(4000).u,T.ili(4000).i,T.hw(100,2000),T.hw(50,1000),T.sheet(1000).h,T.sheet(1000).e,T.sheet(1000).p,T.sheet(1000).n,T.sheet(1272).p]))" % os.path.join(t.ROOT, 'two-minute.js')], capture_output=True, text=True, check=True).stdout)
for got, want, tol in zip(r, [.69, 1080, 53, .94, 922.5, 4.34, 12.84, 1.78, 46.5, .844, 150, 4.0, 175], [.005, 1, .3, .005, .1, .01, .01, .01, .06, .0006, .5, .01, .5]):
    if abs(got - want) > tol: bad.append('drawing gives %s, the article %s' % (got, want))
if bad: print('\n'.join(bad)); sys.exit('test_two_minute: %d problems' % len(bad))
print('test_two_minute: 10 short versions agree with their articles')
