#!/usr/bin/env python3
"""Sitemap dates that follow the pages: <lastmod> moves only when a page's own text changes.

specs/page_dates.json keeps a fingerprint and a date per page. Menu, footer, scripts, picture labels and ?v= numbers do not count.
  python3 scripts/page_dates.py            give changed pages today's date and stamp sitemap.xml (run it last)
  python3 scripts/page_dates.py --check    report only (pre-commit)
  python3 scripts/page_dates.py --history  rebuild the dates from git history"""
import datetime, hashlib, html, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE, SITEMAP, BASE = os.path.join(ROOT, 'specs', 'page_dates.json'), os.path.join(ROOT, 'sitemap.xml'), 'https://abokhatwa.com/'


def read(p):
    return open(p, encoding='utf-8').read()


def path(url):
    p = url[len(BASE):]
    return p + 'index.html' if not p or p.endswith('/') else p


def fingerprint(s):
    head = ' '.join(re.findall(r'<title>.*?</title>|<meta name="description"[^>]*>', s, re.S))
    body = re.sub(r'<(nav|footer|script|style)\b.*?</\1>|<!--.*?-->|<p class="img-note">.*?</p>', ' ', s[s.find('<body'):], flags=re.S)
    text = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', body)))
    return hashlib.sha1((head + text).encode()).hexdigest()[:12]


def stamp(sm):
    """Put the stored date on every URL; the generators that rewrite parts of the sitemap call this too."""
    dates = json.load(open(STORE)) if os.path.exists(STORE) else {}
    def one(m):
        u, d = m.group(0), dates.get(path(re.search(r'<loc>(.*?)</loc>', m.group(0)).group(1)))
        if not d:
            return u
        if '<lastmod>' in u:
            return re.sub(r'<lastmod>[^<]*', '<lastmod>' + d['date'], u)
        return re.sub(r'(\s*)(<loc>.*?</loc>)', lambda k: k.group(0) + k.group(1) + '<lastmod>%s</lastmod>' % d['date'], u, count=1)
    return re.sub(r'<url>.*?</url>', one, sm, flags=re.S)


def history(p):
    git = lambda *a: subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True).stdout.decode('utf-8', 'replace')
    log = [l.split() for l in git('log', '--format=%H %cs', '--', p).splitlines()]
    now = fingerprint(read(os.path.join(ROOT, p)))
    if not log or fingerprint(git('show', log[0][0] + ':' + p)) != now:
        return datetime.date.today().isoformat()
    date = log[0][1]
    for h, d in log[1:]:
        if fingerprint(git('show', h + ':' + p)) != now:
            break
        date = d
    return date


def main():
    sm = read(SITEMAP); pages = [path(u) for u in re.findall(r'<loc>(.*?)</loc>', sm)]
    old = json.load(open(STORE)) if os.path.exists(STORE) else {}
    today, new = datetime.date.today().isoformat(), {}
    if '--history' in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(6) as ex:
            new = {p: {'fp': fingerprint(read(os.path.join(ROOT, p))), 'date': d} for p, d in zip(pages, ex.map(history, pages))}
    else:
        for p in pages:
            f = fingerprint(read(os.path.join(ROOT, p)))
            new[p] = old[p] if old.get(p, {}).get('fp') == f else {'fp': f, 'date': today}
    changed = [p for p in pages if new[p] != old.get(p)]
    if '--check' in sys.argv:
        if changed or stamp(sm) != sm:
            sys.exit('page_dates: sitemap dates out of date (%s). Run python3 scripts/page_dates.py' % ', '.join(changed[:4]))
        print('page_dates: %d sitemap dates up to date' % len(pages)); return
    open(STORE, 'w').write('{\n' + ',\n'.join(' %s: %s' % (json.dumps(p), json.dumps(new[p])) for p in sorted(new)) + '\n}\n')
    open(SITEMAP, 'w', encoding='utf-8').write(stamp(sm))
    print('page_dates: %d pages, %d dates changed' % (len(pages), len(changed)))


if __name__ == '__main__':
    main()
