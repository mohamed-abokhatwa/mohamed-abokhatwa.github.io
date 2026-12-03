#!/usr/bin/env python3
"""
indexnow.py: tell Bing (and the other IndexNow engines: Yandex, Seznam, Naver) about pages on abokhatwa.com.
Usage:
  python3 scripts/indexnow.py            # every URL in sitemap.xml
  python3 scripts/indexnow.py a.html b.html
The key file <key>.txt sits at the site root; it must be live before the first submission.
"""
import glob, json, os, re, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = 'abokhatwa.com'
keys = [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, '*.txt'))
        if re.fullmatch(r'[0-9a-f]{32}\.txt', os.path.basename(p))]
if len(keys) != 1:
    sys.exit(f'expected one IndexNow key file at the site root, found {len(keys)}')
key = keys[0]
if sys.argv[1:]:
    urls = [f'https://{HOST}/' + a.lstrip('/') for a in sys.argv[1:]]
else:
    urls = re.findall(r'<loc>([^<]+)</loc>', open(os.path.join(ROOT, 'sitemap.xml'), encoding='utf-8').read())
body = json.dumps({'host': HOST, 'key': key, 'keyLocation': f'https://{HOST}/{key}.txt', 'urlList': urls}).encode()
req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body,
                             headers={'Content-Type': 'application/json; charset=utf-8'})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f'IndexNow: {r.status} for {len(urls)} URLs')
except urllib.error.HTTPError as e:
    sys.exit(f'IndexNow: HTTP {e.code} {e.read()[:300]!r}')
