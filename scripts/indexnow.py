#!/usr/bin/env python3
"""
indexnow.py: tell Bing (and the other IndexNow engines: Yandex, Seznam, Naver) about pages on abokhatwa.com.
Usage:
  python3 scripts/indexnow.py            # every URL in sitemap.xml
  python3 scripts/indexnow.py a.html b.html
The key file <key>.txt sits at the site root; it must be live before the first submission.
"""
import glob, json, os, re, subprocess, sys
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
# curl, not urllib: the python.org build of Python on this Mac has no certificate store
r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'POST',
                    '-H', 'Content-Type: application/json; charset=utf-8', '--data-binary', '@-',
                    'https://api.indexnow.org/indexnow'], input=body, capture_output=True)
code = r.stdout.decode().strip()
print(f'IndexNow: HTTP {code} for {len(urls)} URLs (200 or 202 means accepted)')
sys.exit(0 if code in ('200', '202') else 1)
