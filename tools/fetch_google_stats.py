#!/usr/bin/env python3
"""Henter GA4- og Google Search Console-data via Service Account (GOOGLE_SA_JSON)
og lagrer en kompakt JSON-oppsummering til data/google_stats.json for /stats/.
Kjøres i GitHub Actions (feiler aldri bygget hvis secret mangler)."""
import datetime, json, os, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'data/google_stats.json'
SA_RAW = os.environ.get('GOOGLE_SA_JSON', '').strip()
GA4_PROP = os.environ.get('GA4_PROPERTY_ID', '').strip() or '366779318'

SCOPES = [
    'https://www.googleapis.com/auth/analytics.readonly',
    'https://www.googleapis.com/auth/webmasters.readonly',
]


def get_token(sa_info):
    from google.oauth2 import service_account
    from google.auth.transport.requests import Request
    creds = service_account.Credentials.from_service_account_info(sa_info, scopes=SCOPES)
    creds.refresh(Request())
    return creds.token


def api_post(url, token, payload):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'},
        method='POST',
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode('utf-8'))


def ga4_report(token, prop_id, days, metrics, dimensions=None, limit=25, order_metric=None, order_dim=None):
    url = f'https://analyticsdata.googleapis.com/v1beta/properties/{prop_id}:runReport'
    body = {
        'dateRanges': [{'startDate': f'{days}daysAgo', 'endDate': 'today'}],
        'metrics': [{'name': m} for m in metrics],
        'limit': limit,
    }
    if dimensions:
        body['dimensions'] = [{'name': d} for d in dimensions]
    if order_metric:
        body['orderBys'] = [{'metric': {'metricName': order_metric}, 'desc': True}]
    elif order_dim:
        body['orderBys'] = [{'dimension': {'dimensionName': order_dim}, 'desc': False}]
    data = api_post(url, token, body)
    rows = []
    for row in data.get('rows', []):
        dvals = [v['value'] for v in row.get('dimensionValues', [])]
        mvals = [v['value'] for v in row.get('metricValues', [])]
        rows.append((dvals, mvals))
    return rows


def fetch_ga4_period(token, prop_id, days):
    ov = ga4_report(
        token, prop_id, days,
        ['totalUsers', 'newUsers', 'sessions', 'screenPageViews', 'averageSessionDuration', 'engagementRate', 'screenPageViewsPerSession'],
        limit=1,
    )
    if ov:
        m = ov[0][1]
        summary = {
            'users': int(float(m[0])),
            'new_users': int(float(m[1])),
            'sessions': int(float(m[2])),
            'views': int(float(m[3])),
            'avg_sec': round(float(m[4]), 1),
            'eng_rate': round(float(m[5]) * 100, 1),
            'pages_per_session': round(float(m[6]), 2),
        }
    else:
        summary = {'users': 0, 'new_users': 0, 'sessions': 0, 'views': 0, 'avg_sec': 0, 'eng_rate': 0, 'pages_per_session': 0}

    by_day_raw = ga4_report(token, prop_id, days, ['totalUsers', 'sessions', 'screenPageViews'], ['date'], limit=100, order_dim='date')
    by_day = [
        {'day': f'{d[0][:4]}-{d[0][4:6]}-{d[0][6:8]}', 'users': int(float(m[0])), 'sessions': int(float(m[1])), 'views': int(float(m[2]))}
        for d, m in by_day_raw
    ]

    channels_raw = ga4_report(
        token, prop_id, days,
        ['totalUsers', 'sessions', 'averageSessionDuration'],
        ['sessionDefaultChannelGroup', 'sessionSource'],
        limit=15, order_metric='sessions',
    )
    channels = [
        {'channel': d[0], 'source': d[1], 'users': int(float(m[0])), 'sessions': int(float(m[1])), 'avg_sec': round(float(m[2]), 1)}
        for d, m in channels_raw
    ]

    countries_raw = ga4_report(token, prop_id, days, ['totalUsers', 'sessions'], ['country'], limit=12, order_metric='totalUsers')
    countries = [{'country': d[0], 'users': int(float(m[0])), 'sessions': int(float(m[1]))} for d, m in countries_raw]

    devices_raw = ga4_report(token, prop_id, days, ['totalUsers', 'sessions'], ['deviceCategory'], limit=5, order_metric='totalUsers')
    devices = [{'device': d[0], 'users': int(float(m[0])), 'sessions': int(float(m[1]))} for d, m in devices_raw]

    pages_raw = ga4_report(
        token, prop_id, days,
        ['screenPageViews', 'totalUsers', 'averageSessionDuration'],
        ['pagePath'],
        limit=20, order_metric='screenPageViews',
    )
    pages = [
        {'path': d[0], 'views': int(float(m[0])), 'users': int(float(m[1])), 'avg_sec': round(float(m[2]), 1)}
        for d, m in pages_raw
    ]

    events_raw = ga4_report(token, prop_id, days, ['eventCount'], ['eventName'], limit=30, order_metric='eventCount')
    keep = {'save_recipe', 'share_recipe', 'rate_recipe'}
    events = [{'event': d[0], 'count': int(float(m[0]))} for d, m in events_raw if d[0] in keep]

    # Handlinger (favoritt/deling/stjerner) per side
    ev_page_raw = ga4_report(token, prop_id, days, ['eventCount'], ['eventName', 'pagePath'], limit=200, order_metric='eventCount')
    events_by_page = [{'event': d[0], 'path': d[1], 'count': int(float(m[0]))} for d, m in ev_page_raw if d[0] in keep][:40]

    # Pinterest: besøk per landingsside (én pin per oppskrift og språk)
    pin = []
    try:
        url = f'https://analyticsdata.googleapis.com/v1beta/properties/{prop_id}:runReport'
        body = {
            'dateRanges': [{'startDate': f'{days}daysAgo', 'endDate': 'today'}],
            'dimensions': [{'name': 'landingPage'}],
            'metrics': [{'name': 'sessions'}, {'name': 'totalUsers'}, {'name': 'averageSessionDuration'}],
            'dimensionFilter': {'filter': {'fieldName': 'sessionSource', 'stringFilter': {'matchType': 'CONTAINS', 'value': 'pin'}}},
            'orderBys': [{'metric': {'metricName': 'sessions'}, 'desc': True}],
            'limit': 25,
        }
        for row in api_post(url, token, body).get('rows', []):
            pin.append({'path': row['dimensionValues'][0]['value'], 'sessions': int(float(row['metricValues'][0]['value'])),
                        'users': int(float(row['metricValues'][1]['value'])), 'avg_sec': round(float(row['metricValues'][2]['value']), 1)})
    except Exception as exc:
        print('Pinterest-landingssider feilet:', exc)

    return {
        'summary': summary,
        'by_day': by_day,
        'channels': channels,
        'countries': countries,
        'devices': devices,
        'pages': pages,
        'events': events,
        'events_by_page': events_by_page,
        'pinterest': pin,
    }


def gsc_query(token, site_url, start_date, end_date, dimensions, row_limit=30):
    enc = urllib.parse.quote(site_url, safe='')
    url = f'https://www.googleapis.com/webmasters/v3/sites/{enc}/searchAnalytics/query'
    body = {
        'startDate': start_date,
        'endDate': end_date,
        'dimensions': dimensions,
        'rowLimit': row_limit,
    }
    return api_post(url, token, body).get('rows', [])


def fetch_gsc(token):
    end = datetime.date.today() - datetime.timedelta(days=1)
    start = end - datetime.timedelta(days=27)
    s_str, e_str = start.isoformat(), end.isoformat()

    site_url = None
    last_err = None
    for cand in ('sc-domain:oppskrift.sandvold.as', 'https://oppskrift.sandvold.as/', 'http://oppskrift.sandvold.as/'):
        try:
            gsc_query(token, cand, s_str, e_str, ['date'], row_limit=1)
            site_url = cand
            break
        except Exception as exc:
            last_err = str(exc)

    if not site_url:
        raise RuntimeError(f'Fant ingen tilgjengelig Search Console-property ({last_err})')

    by_day_raw = gsc_query(token, site_url, s_str, e_str, ['date'], row_limit=40)
    by_day = [
        {'day': r['keys'][0], 'clicks': int(r['clicks']), 'impressions': int(r['impressions']), 'ctr': round(r['ctr'] * 100, 1), 'pos': round(r['position'], 1)}
        for r in by_day_raw
    ]
    tot_clicks = sum(x['clicks'] for x in by_day)
    tot_impr = sum(x['impressions'] for x in by_day)
    avg_pos = round(sum(x['pos'] * x['impressions'] for x in by_day) / tot_impr, 1) if tot_impr else 0

    queries_raw = gsc_query(token, site_url, s_str, e_str, ['query'], row_limit=100)
    queries = [
        {'query': r['keys'][0], 'clicks': int(r['clicks']), 'impressions': int(r['impressions']), 'ctr': round(r['ctr'] * 100, 1), 'pos': round(r['position'], 1)}
        for r in queries_raw
    ]
    queries.sort(key=lambda x: (-x['clicks'], -x['impressions']))

    pq_raw = gsc_query(token, site_url, s_str, e_str, ['page', 'query'], row_limit=300)
    pq_map = {}
    for r in pq_raw:
        pg = r['keys'][0].replace('https://oppskrift.sandvold.as', '') or '/'
        pq_map.setdefault(pg, []).append({
            'q': r['keys'][1],
            'clicks': int(r['clicks']),
            'impressions': int(r['impressions']),
            'pos': round(r['position'], 1),
        })
    for lst in pq_map.values():
        lst.sort(key=lambda x: (-x['clicks'], -x['impressions']))

    pages_raw = gsc_query(token, site_url, s_str, e_str, ['page'], row_limit=60)
    pages = []
    for r in pages_raw:
        pg = r['keys'][0].replace('https://oppskrift.sandvold.as', '') or '/'
        pages.append({
            'page': pg,
            'clicks': int(r['clicks']),
            'impressions': int(r['impressions']),
            'ctr': round(r['ctr'] * 100, 1),
            'pos': round(r['position'], 1),
            'queries': pq_map.get(pg, [])[:5],
        })
    pages.sort(key=lambda x: (-x['clicks'], -x['impressions']))

    return {
        'site': site_url,
        'range': f'{s_str} – {e_str}',
        'summary': {
            'clicks': tot_clicks,
            'impressions': tot_impr,
            'ctr': round((tot_clicks / tot_impr) * 100, 1) if tot_impr else 0,
            'pos': avg_pos,
        },
        'by_day': by_day,
        'queries': queries,
        'pages': pages,
    }


def main():
    result = {
        'updated_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),
        'ga4': None,
        'gsc': None,
        'errors': [],
    }
    if not SA_RAW:
        result['errors'].append('GOOGLE_SA_JSON er ikke satt')
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print('GOOGLE_SA_JSON mangler, skrev tom google_stats.json')
        return

    try:
        sa_info = json.loads(SA_RAW)
        token = get_token(sa_info)
    except Exception as exc:
        result['errors'].append(f'Auth-feil: {exc}')
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        print('Google auth feilet:', exc)
        return

    try:
        result['ga4'] = {
            '7': fetch_ga4_period(token, GA4_PROP, 7),
            '30': fetch_ga4_period(token, GA4_PROP, 30),
        }
        print('Hentet GA4-data (7d og 30d)')
    except urllib.error.HTTPError as exc:
        msg = exc.read().decode('utf-8', 'ignore')[:240]
        result['errors'].append(f'GA4 ({exc.code}): {msg}')
        print('GA4 feilet:', exc.code, msg)
    except Exception as exc:
        result['errors'].append(f'GA4: {exc}')
        print('GA4 feilet:', exc)

    try:
        result['gsc'] = fetch_gsc(token)
        print('Hentet Search Console-data:', result['gsc']['summary'])
    except urllib.error.HTTPError as exc:
        msg = exc.read().decode('utf-8', 'ignore')[:240]
        result['errors'].append(f'Search Console ({exc.code}): {msg}')
        print('Search Console feilet:', exc.code, msg)
    except Exception as exc:
        result['errors'].append(f'Search Console: {exc}')
        print('Search Console feilet:', exc)

    OUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
