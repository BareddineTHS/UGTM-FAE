#!/usr/bin/env python3
"""Short GoatCounter report. Usage: GC_TOKEN=... python3 tools/stats.py [start-date YYYY-MM-DD] [end-date]
The token is read-only (Read statistics) and is NOT stored in the repo."""
import json, os, re, sys, urllib.request, datetime
T = os.environ['GC_TOKEN']; B = 'https://ugtmfae.goatcounter.com/api/v0'
start = sys.argv[1] if len(sys.argv) > 1 else (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
end = sys.argv[2] if len(sys.argv) > 2 else datetime.date.today().isoformat()
def get(p):
    # GoatCounter reads a bare end=YYYY-MM-DD as midnight, i.e. only the first hour of that day: ask for whole days.
    p = re.sub(r'start=(\d{4}-\d\d-\d\d)(?=&|$)', r'start=\1T00:00:00Z', p)
    p = re.sub(r'end=(\d{4}-\d\d-\d\d)(?=&|$)', r'end=\1T23:59:59Z', p)
    r = urllib.request.Request(B + p, headers={'Authorization': 'Bearer ' + T, 'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(r, timeout=20))
q = f'?start={start}&end={end}'
tot = get('/stats/total' + q)
print(f'PERIOD {start} → {end}  (total incl. events {tot["total"]}, events {tot["total_events"]})')
print('DAILY', ', '.join(f'{d["day"][5:]}:{d["daily"]}' for d in tot['stats'] if d['daily']))
hits = get('/stats/hits' + q + '&limit=100')['hits']
print('VISITS (page views, unique per session)', sum(h['count'] for h in hits if not h['event']))
print('PAGES', '; '.join(f'{h["path"]}={h["count"]}' for h in hits if not h['event']))
print('EVENTS', '; '.join(f'{h["path"]}={h["count"]}' for h in hits if h['event']))
for k in ['toprefs', 'browsers', 'systems', 'locations']:
    try: s = get(f'/stats/{k}' + q)['stats']; print(k.upper(), '; '.join(f'{x.get("name") or "(direct)"}={x["count"]}' for x in s[:8]))
    except Exception as e: print(k.upper(), 'n/a')
