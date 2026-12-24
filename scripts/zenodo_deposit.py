#!/usr/bin/env python3
"""zenodo_deposit.py: give articles a DOI on Zenodo (CERN's open repository) and record it in specs/dois.tsv.

Each article is printed to PDF from the live site with headless Chrome and deposited as an open-access technical note
under CC BY-NC 4.0, linked back to its page. Zenodo passes the record to Google Scholar, OpenAIRE and, with an ORCID,
to the author's ORCID profile. Afterwards run scripts/scholar_tags.py so the pages carry citation_doi.

Setup (once, by the site owner): create a Zenodo personal access token with deposit:write and deposit:actions, and save it
in ~/.config/abokhatwa/zenodo_token (chmod 600). Optional: your ORCID iD in ~/.config/abokhatwa/orcid.

Usage:
  python3 scripts/zenodo_deposit.py --dry-run [page.html ...]   # make the PDFs and show the metadata, send nothing
  python3 scripts/zenodo_deposit.py --sandbox page.html         # try it on sandbox.zenodo.org (needs a sandbox token)
  python3 scripts/zenodo_deposit.py --publish [page.html ...]   # deposit and publish; with no pages, every article without a DOI
  python3 scripts/zenodo_deposit.py --add-orcid                 # add the ORCID iD to records already published without it
  python3 scripts/zenodo_deposit.py --clean-drafts              # delete unpublished drafts left by an interrupted run
  python3 scripts/zenodo_deposit.py --new-version page.html ... # reprint and publish a new version of a deposited article
A published Zenodo record cannot be deleted, so --publish is required to publish; without it the deposits stay as drafts."""
import json, os, re, subprocess, sys, tempfile, time, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_feed import articles, ROOT, SITE
CFG = os.path.expanduser('~/.config/abokhatwa')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
DOIS = os.path.join(ROOT, 'specs', 'dois.tsv')

def api(method, url, token, data=None, file=None, ctype='application/json'):
    cmd = ['curl', '-s', '-X', method, '-H', 'Authorization: Bearer ' + token, '-w', '\n%{http_code}']
    if file:
        cmd += ['-H', 'Content-Type: application/octet-stream', '--upload-file', file]
    elif data is not None:
        cmd += ['-H', 'Content-Type: ' + ctype, '--data-binary', '@-']
    for wait in (5, 15, 30, 0):   # Zenodo's gateway sometimes times out; only reads and file uploads are safe to repeat
        r = subprocess.run(cmd + [url], input=json.dumps(data).encode() if data is not None and not file else None, capture_output=True)
        body, _, code = r.stdout.decode().rpartition('\n')
        if code.startswith('2') or not wait or not (file or method == 'GET') or code[:1] not in ('5', '0'):
            break
        print('zenodo: HTTP %s on %s, trying again in %d s' % (code, method, wait), flush=True); time.sleep(wait)
    if not code.startswith('2'):
        sys.exit('zenodo: %s %s -> HTTP %s %s' % (method, url, code, body[:400]))
    return json.loads(body) if body.strip() else {}

def pdf(url, out):
    # Wait for the page's own calculations (Web Workers) to finish: print_pdf.cjs does that through Playwright.
    # Without node/Playwright fall back to headless Chrome, which prints the Your Pipeline pages half computed.
    r = subprocess.run(['node', os.path.join(ROOT, 'scripts', 'print_pdf.cjs'), url, out], capture_output=True, timeout=420)
    if r.returncode != 0:
        print('zenodo: print_pdf.cjs failed (%s), falling back to headless Chrome' % r.stderr.decode().strip()[:200])
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--virtual-time-budget=15000',
                        '--run-all-compositor-stages-before-draw', '--print-to-pdf=' + out, url], capture_output=True, timeout=180)
    if not os.path.exists(out) or os.path.getsize(out) < 20000:
        sys.exit('zenodo: PDF for %s failed' % url)

def keywords(page):
    # the article's topic tag in the registry, e.g. 'Surge Analysis · Pump Trip · Written for your main', plus its hashtags
    reg = open(os.path.join(ROOT, 'article-features.js'), encoding='utf-8').read()
    m = re.search(r"url:'%s'[^}]*?tag:'([^']*)'" % re.escape(page), reg)
    tag = re.sub(r'\\u([0-9a-fA-F]{4})', lambda x: chr(int(x.group(1), 16)), m.group(1)) if m else ''
    ks = [k.strip() for k in re.split(r'[\u00b7|]', tag) if k.strip() and 'your main' not in k.lower()]
    s = open(os.path.join(ROOT, page), encoding='utf-8').read()
    ks += [re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', h) for h in re.findall(r'#([A-Z][A-Za-z0-9]+)', re.sub(r'<[^>]+>', ' ', s.split('class="article-body"', 1)[-1]))]
    out = []
    for k in ks + ['water engineering', 'hydraulics']:
        if k.lower() not in [o.lower() for o in out]:
            out.append(k)
    return out[:12]

def meta(a, orcid):
    creator = {'name': 'Abokhatwa, Mohamed', 'affiliation': 'Independent engineer, abokhatwa.com'}
    if orcid:
        creator['orcid'] = orcid
    url = SITE + a['url']
    return {'metadata': {
        'upload_type': 'publication', 'publication_type': 'technicalnote', 'title': a['title'], 'creators': [creator],
        'description': '<p>%s</p><p>The interactive version, with live calculations and charts, is at <a href="%s">%s</a>.</p>' % (html.escape(a['desc']), url, url),
        'access_right': 'open', 'license': 'cc-by-nc-4.0', 'publication_date': a['date'], 'language': 'eng',
        'keywords': keywords(a['url']),
        'related_identifiers': [{'identifier': url, 'relation': 'isIdenticalTo', 'scheme': 'url', 'resource_type': 'publication-technicalnote'}],
        'notes': 'Published on abokhatwa.com. Free to use in teaching, study and other non-commercial work, with credit.'}}

def add_orcid(token, orcid, base):
    for line in open(DOIS, encoding='utf-8'):
        page, doi = line.split('\t')[:2]; rid = doi.rsplit('.', 1)[1]
        d = api('GET', base + '/deposit/depositions/' + rid, token)
        if all(c.get('orcid') == orcid for c in d['metadata']['creators']):
            continue
        api('POST', base + '/deposit/depositions/%s/actions/edit' % rid, token, {})
        m = d['metadata']
        for c in m['creators']:
            c['orcid'] = orcid
        keep = {k: m[k] for k in ('upload_type', 'publication_type', 'title', 'creators', 'description', 'access_right', 'license',
                                  'publication_date', 'language', 'keywords', 'related_identifiers', 'notes', 'doi') if k in m}
        api('PUT', base + '/deposit/depositions/' + rid, token, {'metadata': keep})
        api('POST', base + '/deposit/depositions/%s/actions/publish' % rid, token, {})
        print('%s  ORCID added' % page)

def new_version(token, pages, base, tmp):
    """Publish a new version of each page's record with a fresh PDF; the concept DOI keeps resolving, dois.tsv gets the new one."""
    rows = [l.rstrip('\n').split('\t') for l in open(DOIS, encoding='utf-8') if '\t' in l]
    for row in rows:
        if row[0] not in pages or row[0] == 'surge-benchmark.html':   # the benchmark has its own script
            continue
        rid = row[1].rsplit('.', 1)[1]
        f = os.path.join(tmp, row[0][:-5] + '.pdf'); pdf(SITE + row[0], f)
        d = api('POST', base + '/deposit/depositions/%s/actions/newversion' % rid, token, {})
        draft = api('GET', d['links']['latest_draft'], token)
        for old in draft.get('files', []):
            api('DELETE', draft['links']['files'] + '/' + old['id'], token)
        api('PUT', draft['links']['bucket'] + '/' + os.path.basename(f), token, file=f)
        m = draft['metadata']
        keep = {k: m[k] for k in ('upload_type', 'publication_type', 'title', 'creators', 'description', 'access_right', 'license',
                                  'publication_date', 'language', 'keywords', 'related_identifiers', 'notes') if k in m}
        art = next((x for x in articles() if x['url'] == row[0]), None)
        if art:   # the page may have been corrected, so the description comes from it and not from the old record
            keep['description'] = meta(art, '')['metadata']['description']
        api('PUT', draft['links']['self'], token, {'metadata': keep})
        r = api('POST', draft['links']['publish'], token, {})
        row[1] = r.get('doi') or r['metadata']['doi']
        if len(row) > 2:
            row[2] = r['links'].get('record_html', r['links'].get('html', row[2]))
        print('%s  new version, DOI %s' % (row[0], row[1]))
    with open(DOIS, 'w', encoding='utf-8') as fh:
        fh.writelines('\t'.join(r) + '\n' for r in rows)

def clean_drafts(token, base):
    for d in api('GET', base + '/deposit/depositions?status=draft&size=100', token):
        if not d.get('submitted'):
            api('DELETE', base + '/deposit/depositions/%s' % d['id'], token)
            print('deleted draft', d['id'], d.get('title', ''))

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry, sandbox, publish = '--dry-run' in sys.argv, '--sandbox' in sys.argv, '--publish' in sys.argv
    base = 'https://sandbox.zenodo.org/api' if sandbox else 'https://zenodo.org/api'
    done = dict(l.rstrip('\n').split('\t')[:2] for l in open(DOIS, encoding='utf-8') if '\t' in l) if os.path.exists(DOIS) else {}
    todo = [a for a in articles() if (a['url'] in args if args else a['url'] not in done)]
    if not todo and not ('--add-orcid' in sys.argv or '--clean-drafts' in sys.argv or '--new-version' in sys.argv):
        print('zenodo: nothing to deposit'); return
    tokf = os.path.join(CFG, 'zenodo_sandbox_token' if sandbox else 'zenodo_token')
    token = '' if dry else open(tokf).read().strip()
    orcid = open(os.path.join(CFG, 'orcid')).read().strip() if os.path.exists(os.path.join(CFG, 'orcid')) else ''
    if '--add-orcid' in sys.argv:
        add_orcid(token, orcid, base); return
    if '--clean-drafts' in sys.argv:
        clean_drafts(token, base); return
    tmp = tempfile.mkdtemp(prefix='zenodo-')
    if '--new-version' in sys.argv:
        new_version(token, args, base, tmp); return
    for a in todo:
        f = os.path.join(tmp, a['url'][:-5] + '.pdf'); pdf(SITE + a['url'], f); m = meta(a, orcid)
        if dry:
            print('%s  %d KB  %s' % (a['url'], os.path.getsize(f) // 1024, json.dumps(m['metadata'])[:300])); continue
        d = api('POST', base + '/deposit/depositions', token, m)
        api('PUT', d['links']['bucket'] + '/' + os.path.basename(f), token, file=f)
        if not publish:
            print('%s  draft %s' % (a['url'], d['links']['html'])); continue
        r = api('POST', d['links']['publish'], token, {})
        doi = r.get('doi') or r['metadata']['doi']
        if not sandbox:
            with open(DOIS, 'a', encoding='utf-8') as fh:
                fh.write('%s\t%s\t%s\n' % (a['url'], doi, r['links'].get('record_html', r['links'].get('html', ''))))
        print('%s  DOI %s' % (a['url'], doi))
    print('PDFs in', tmp)

if __name__ == '__main__':
    main()
