# -*- coding: utf-8 -*-
"""
Run it in SurgeSpace: the exercise box at the end of each surge article.

Every box is built from three files, so nothing in it is typed by hand twice:
  specs/surgespace/<script>.js            the Script console exercise the reader pastes (written by make_scripts.py)
  specs/surgespace/results/<script>.json  what SurgeSpace printed for it, from scripts/surgespace_run.ts
  specs/surgespace/boxes.py               the words around it: lead, steps, columns, HAMMER line, links

usage:
  python3 scripts/surgespace_boxes.py            # rebuild every box and write it into its article
  python3 scripts/surgespace_boxes.py --check    # exit 1 if a page's box differs from what the files give
  python3 scripts/surgespace_boxes.py slug ...   # only these articles

The box sits between <!-- surgespace:start --> and <!-- surgespace:end --> markers. A page without markers gets
the box after its "Setting it up in Bentley HAMMER" section, or failing that before its references.
"""
import html, io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = os.path.join(ROOT, 'specs', 'surgespace')
START, END = '<!-- surgespace:start -->', '<!-- surgespace:end -->'
SITE = 'https://surgespace.engspace.app/'

sys.path.insert(0, SS)


def boxes():
    import importlib
    import boxes as B          # specs/surgespace/boxes.py
    importlib.reload(B)
    return B.BOXES


def result(script):
    p = os.path.join(SS, 'results', script + '.json')
    r = json.load(io.open(p, encoding='utf-8'))
    if r.get('error'):
        sys.exit(f'FATAL: {script}.js failed in SurgeSpace: {r["error"]}')
    if not r.get('tables'):
        sys.exit(f'FATAL: {script}.js printed no table')
    return r


def fmt(v, spec):
    if isinstance(v, bool):
        return 'yes' if v else 'no'
    if v is None or v == '-':
        return '&ndash;'
    if isinstance(v, (int, float)):
        d = spec if isinstance(spec, int) else 1
        s = f'{v:,.{d}f}'
        return s.replace('-', '&minus;') if v < 0 else s
    return html.escape(str(v))


def render(slug, B=None):
    B = B or boxes()
    b = B.get(slug)
    if not b:
        return None
    r = result(b['script'])
    code = io.open(os.path.join(SS, b['script'] + '.js'), encoding='utf-8').read().rstrip()
    rows = r['tables'][-1]
    pipes = r.get('model', {}).get('pipes')
    if pipes is not None and pipes > 25 and 'licence' not in b.get('plan', ''):
        sys.exit(f'FATAL: {slug}: {pipes} pipes is over the free plan limit of 25')
    plan = b.get('plan') or 'Free plan'
    if pipes is not None:
        plan += f' &middot; {pipes} pipe' + ('s' if pipes != 1 else '')
    plan += ' &middot; SurgeSpace 3.0'

    cols = b['cols']
    th = ''.join(f'<th{" class=\"n\"" if i else ""}>{h}</th>' for i, (k, h, d) in enumerate(cols))
    trs = ''
    for row in rows:
        tds = ''
        for i, (k, h, d) in enumerate(cols):
            v = row.get(k)
            tds += f'<td class="n">{fmt(v, d)}</td>' if i else f'<td>{fmt(v, d)}</td>'
        trs += f'    <tr>{tds}</tr>\n'

    steps = ''.join(f'    <div class="ss-step"><span>{s}</span></div>\n' for s in b.get('steps', []))
    meta = ''
    if b.get('hammer'):
        meta += f'    <p><span>In HAMMER</span><span>{b["hammer"]}</span></p>\n'
    if b.get('calcs'):
        links = ' '.join(f'<a class="calc-link" href="{c}-calculator.html">{lab} &rarr;</a>' for c, lab in b['calcs'])
        meta += f'    <p><span>Hand check</span><span>{links}</span></p>\n'
    docs = b.get('docs', [])
    if docs:
        dl = ', '.join(f'<a href="{SITE}{u}">{lab}</a>' for u, lab in docs)
        meta += f'    <p><span>Manual</span><span>{dl}</span></p>\n'
    meta += (f'    <p><span>Get it</span><span><a href="{SITE}download.html">Download SurgeSpace</a> (Windows, from the '
             f'Microsoft Store). The free plan runs the built-in examples and your own models up to 25 pipes; '
             f'<a href="{SITE}plans.html">plans</a>.</span></p>\n')

    out = (f'{START}\n<section class="ss-run" id="run-in-surgespace" aria-labelledby="ss-h-{slug}">\n'
           f'  <div class="ss-bar"><span class="ss-k" id="ss-h-{slug}">Run it in SurgeSpace</span><span class="ss-plan">{plan}</span></div>\n'
           f'  <div class="ss-in">\n    <p>{b["lead"]}</p>\n'
           + (f'  <div class="ss-steps">\n{steps}  </div>\n' if steps else '')
           + f'  <div class="ss-code">\n    <div class="ss-code-bar"><span>Tools &rarr; Script console&hellip; &rarr; paste &rarr; Run</span>'
             f'<button type="button" class="ss-copy">Copy script</button></div>\n'
             f'    <pre><code>{html.escape(code)}</code></pre>\n  </div>\n'
           + f'  <table class="ss-exp">\n    <caption>{b.get("caption", "What SurgeSpace prints")}</caption>\n'
             f'    <thead><tr>{th}</tr></thead>\n    <tbody>\n{trs}    </tbody>\n  </table>\n'
           + (f'    <p>{b["note"]}</p>\n' if b.get('note') else '')
           + f'  <div class="ss-meta">\n{meta}  </div>\n  </div>\n</section>\n{END}')
    return out


def place(page_html, box):
    if START in page_html:
        return re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: box, page_html, count=1, flags=re.S)
    m = re.search(r'<h2[^>]*>[^<]*Setting (?:it|It) (?:up|Up) in Bentley HAMMER[^<]*</h2>', page_html)
    if m:
        n = re.search(r'\n<h2', page_html[m.end():])
        if n:
            k = m.end() + n.start() + 1
            return page_html[:k] + box + '\n\n' + page_html[k:]
    for pat in (r'<div class="callout green">\s*<span class="lbl">Surge analysis practice series', r'<h2 id="refs"',
                r'<div class="references">', r'<div class="refs">', r'<section[^>]*class="[^"]*refs', r'<h2[^>]*>\s*(?:References|Source)\b', r'<hr class="article-divider">'):
        m = re.search(pat, page_html)
        if m:
            k = page_html.rfind('\n', 0, m.start()) + 1
            return page_html[:k] + box + '\n\n' + page_html[k:]
    raise SystemExit('FATAL: no place for the box')


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    check = '--check' in sys.argv
    B = boxes()
    bad = 0
    for slug in (args or list(B)):
        page = os.path.join(ROOT, slug + '.html')
        t = io.open(page, encoding='utf-8').read()
        new = place(t, render(slug, B))
        if new != t:
            if check:
                print('stale box:', slug); bad += 1
            else:
                io.open(page, 'w', encoding='utf-8').write(new); print('box written:', slug)
    if check and bad:
        sys.exit(1)


if __name__ == '__main__':
    main()
