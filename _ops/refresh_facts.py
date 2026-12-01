#!/usr/bin/env python3
"""Refresh public listing data without altering verified code claims or real reviews.

Since 27 November 2026 this site serves Photo Cleaner: Swipe Cleanup (App Store id 6746700862,
com.atabany.PhotoCleaner). The earlier app, Photo Cleaner: Swipe & Delete (6754815949), was deleted
from the App Store on 21 November 2026 and must never come back here.

The visible rating is the worldwide one (owner, 1 December 2026: "the global number for all users"): every App Store
storefront is looked up and the counts summed (`worldRatingCount`), the average weighted by each storefront's count
(`worldAverageRating`). The US listing still supplies the text fields and the quoted review."""
import json,ssl,urllib.error,urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
root=Path(__file__).resolve().parent
app_id=json.loads((root/'config.json').read_text())['appId']
ctx=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
# Every App Store storefront the iTunes lookup answers for (checked 1 December 2026; codes it rejects with 400 are left out).
STOREFRONTS=('ae af ag ai al am ao ar at au az ba bb be bf bg bh bj bm bn bo br bs bt bw by bz ca cd cg ch ci cl cm cn co '
 'cr cv cy cz de dk dm do dz ec ee eg es fi fj fm fr ga gb gd ge gh gm gn gr gt gw gy hk hn hr hu id ie il in iq is it jm '
 'jo jp ke kg kh kn kr kw ky kz la lb lc lk lr lt lu lv ly ma md me mg mk ml mm mn mo mr ms mt mu mv mw mx my mz na ne ng '
 'ni nl no np nr nz om pa pe pg ph pk pl pt pw py qa ro rs ru rw sa sb sc se sg si sk sl sn sr st sv sz tc td th tj tm tn '
 'to tr tt tw tz ua ug us uy uz vc ve vg vn vu ws xk ye za zm zw').split()

def lookup(country):
 '''The listing in one storefront, or None when the app is not offered there. Any other failure stops the refresh,
 so a partial worldwide count is never written.'''
 last=None
 for _ in range(3):
  try:
   with urllib.request.urlopen(f'https://itunes.apple.com/lookup?id={app_id}&country={country}',context=ctx,timeout=30) as r:
    results=json.load(r)['results']
   return results[0] if results else None
  except (urllib.error.URLError,TimeoutError,json.JSONDecodeError) as e:last=e
 raise SystemExit(f'Lookup failed for storefront {country}: {last}; nothing written.')

p=root/'facts.json';old=json.loads(p.read_text())
with ThreadPoolExecutor(12) as pool:listings=dict(zip(STOREFRONTS,pool.map(lookup,STOREFRONTS)))
new=listings['us']
if not new or new['bundleId']!='com.atabany.PhotoCleaner':raise SystemExit('Unexpected app identity; stop and inspect.')
if new['trackName']!=old['trackName']:raise SystemExit('The public name changed; review copy and URLs before refreshing.')
offered=[x for x in listings.values() if x]
if any(x['bundleId']!='com.atabany.PhotoCleaner' for x in offered):raise SystemExit('A storefront answered with another app; stop and inspect.')
for k in old:
 if k in new:old[k]=new[k]
count=sum(x.get('userRatingCount',0) for x in offered)
old['worldRatingCount']=count
old['worldAverageRating']=round(sum(x.get('userRatingCount',0)*x.get('averageUserRating',0) for x in offered)/count,5) if count else 0
old['worldStorefronts']=len(offered)
old['checkedDate']=datetime.now(ZoneInfo('Asia/Dubai')).date().isoformat()
p.write_text(json.dumps(old,ensure_ascii=False,indent=2)+'\n')
print(f"Worldwide: {count} ratings, {old['worldAverageRating']} average, {len(offered)} storefronts (US: {new.get('userRatingCount')}).")
print('Updated verified public listing data; render and validate before publishing.')
