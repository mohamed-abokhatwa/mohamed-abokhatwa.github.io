#!/usr/bin/env python3
"""Pull readership numbers from GA4 and Search Console into one JSON file.

Runs daily in .github/workflows/stats.yml. The workflow signs in to Google
without a stored key (Workload Identity Federation) and passes a short-lived
access token in GOOGLE_TOKEN. The token belongs to the service account
site-stats-reader@abokhatwa-site-stats.iam.gserviceaccount.com, which is a
Viewer on the GA4 property and a restricted user in Search Console.

Bots: about 60 % of raw GA4 users are automated hits that arrive as Direct
traffic and leave after about 3 s. They never produce an engaged session, so
every reader figure here is built on engaged sessions and engagement time.

Usage:  GOOGLE_TOKEN=... python3 scripts/fetch_stats.py [out.json]
"""
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

PROPERTY = '538675185'
GSC_SITE = 'sc-domain:abokhatwa.com'
START = '2024-01-01'          # earlier than the property, so GA4 returns everything

TOKEN = os.environ.get('GOOGLE_TOKEN', '')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'readership.json'


def post(url, body):
    req = urllib.request.Request(
        url, data=json.dumps(body).encode(), method='POST',
        headers={'Authorization': 'Bearer ' + TOKEN,
                 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f'{url}\nHTTP {e.code}: {e.read().decode()[:800]}')


def ga(dims, mets, order=None, limit=None, filt=None, start=START):
    body = {'dateRanges': [{'startDate': start, 'endDate': 'yesterday'}],
            'dimensions': [{'name': d} for d in dims],
            'metrics': [{'name': m} for m in mets],
            'keepEmptyRows': False}
    if order:
        body['orderBys'] = [{'metric': {'metricName': order}, 'desc': True}]
    if limit:
        body['limit'] = limit
    if filt:
        body['dimensionFilter'] = filt
    res = post(f'https://analyticsdata.googleapis.com/v1beta/properties/{PROPERTY}:runReport', body)
    rows = []
    for r in res.get('rows', []):
        row = {d: v['value'] for d, v in zip(dims, r.get('dimensionValues', []))}
        for m, v in zip(mets, r['metricValues']):
            x = float(v['value'])
            row[m] = round(x, 1) if m == 'userEngagementDuration' else int(x)
        rows.append(row)
    return rows


def gsc(dims, start, end, limit=1000):
    site = urllib.parse.quote(GSC_SITE, safe='')
    res = post(f'https://www.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query',
               {'startDate': start, 'endDate': end, 'dimensions': dims,
                'rowLimit': limit, 'dataState': 'final'})
    out = []
    for r in res.get('rows', []):
        row = dict(zip(dims, r.get('keys', [])))
        row.update(clicks=int(r['clicks']), impressions=int(r['impressions']),
                   position=round(r['position'], 1))
        out.append(row)
    return out


def main():
    if not TOKEN:
        sys.exit('GOOGLE_TOKEN is not set')
    today = dt.date.today()

    # ── GA4 ───────────────────────────────────────────────────────────────
    eng = ['engagedSessions', 'userEngagementDuration']
    totals = ga([], ['sessions', 'engagedSessions', 'totalUsers', 'userEngagementDuration'])
    totals = totals[0] if totals else {}

    daily = ga(['date'], ['sessions'] + eng)
    daily.sort(key=lambda r: r['date'])
    first = next((r['date'] for r in daily if r['sessions'] > 0), None)

    countries = [r for r in ga(['country', 'countryId'], eng, order='engagedSessions', limit=60)
                 if r['engagedSessions'] > 0 and r['country'] != '(not set)']

    channels = [r for r in ga(['sessionDefaultChannelGroup'], ['sessions'] + eng,
                              order='engagedSessions', limit=20)
                if r['engagedSessions'] > 0]

    sources = [r for r in ga(['sessionSource', 'sessionMedium'], eng,
                             order='engagedSessions', limit=40)
               if r['engagedSessions'] > 0]

    # One row per path. GA4 splits a page into several rows when its title
    # changed, or when someone read it through a translation proxy.
    by_path = {}
    for r in ga(['pagePath', 'pageTitle'], ['screenPageViews'] + eng,
                order='userEngagementDuration', limit=1000):
        p = r['pagePath']
        if p.endswith('/index.html'):
            p = p[:-len('index.html')]
        if r['engagedSessions'] == 0 or not p.startswith('/') or p.startswith('/legacy'):
            continue
        t = by_path.setdefault(p, {'pagePath': p, 'pageTitle': '', 'screenPageViews': 0,
                                   'engagedSessions': 0, 'userEngagementDuration': 0.0, '_v': -1})
        if r['screenPageViews'] > t['_v']:
            t['_v'] = r['screenPageViews']
            t['pageTitle'] = r['pageTitle'].split(' | ')[0].split(' \u2014 ')[0].strip()
        for m in ('screenPageViews', 'engagedSessions', 'userEngagementDuration'):
            t[m] += r[m]
    pages = sorted(by_path.values(), key=lambda r: -r['userEngagementDuration'])
    for t in pages:
        t.pop('_v')
        t['userEngagementDuration'] = round(t['userEngagementDuration'], 1)

    devices = ga(['deviceCategory'], eng, order='engagedSessions')

    # ── Search Console ────────────────────────────────────────────────────
    # Final data lags about three days; 16 months is the most Google keeps.
    g_end = (today - dt.timedelta(days=3)).isoformat()
    g_start = (today - dt.timedelta(days=480)).isoformat()
    g_daily = gsc(['date'], g_start, g_end)
    g_tot = gsc([], g_start, g_end)
    def top(rows, n):
        return sorted(rows, key=lambda r: (-r['clicks'], -r['impressions']))[:n]
    g_queries = sorted(gsc(['query'], g_start, g_end, limit=5000),
                       key=lambda r: -r['impressions'])[:15]
    g_pages = top(gsc(['page'], g_start, g_end, limit=1000), 15)
    g_countries = top(gsc(['country'], g_start, g_end, limit=300), 40)

    data = {
        'generated': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'ga4': {
            'first_day': first,
            'last_day': (today - dt.timedelta(days=1)).strftime('%Y%m%d'),
            'totals': totals,
            'daily': daily,
            'countries': countries,
            'channels': channels,
            'sources': sources,
            'pages': pages,
            'devices': devices,
        },
        'search': {
            'start': g_start, 'end': g_end,
            'totals': g_tot[0] if g_tot else {},
            'daily': g_daily,
            'queries': g_queries,
            'pages': g_pages,
            'countries': g_countries,
        },
    }
    with open(OUT, 'w') as f:
        json.dump(data, f, separators=(',', ':'), ensure_ascii=False)
    print(f'wrote {OUT}: {totals.get("engagedSessions")} engaged sessions, '
          f'{len(countries)} countries, {len(pages)} pages, '
          f'{(g_tot[0] if g_tot else {}).get("impressions")} search impressions')


if __name__ == '__main__':
    main()
