#!/usr/bin/env python3
"""Check generated pages before deployment; no third-party dependencies required."""
import html,json,re,sys,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,parse_qs,unquote
ROOT=Path(__file__).resolve().parent.parent
CONFIG=json.loads((ROOT/'_ops/config.json').read_text());BASE=CONFIG['base'].rstrip('/')+'/'
APP_ID=CONFIG['appId'];OLD_APP_ID='6754815949'  # Photo Cleaner: Swipe & Delete, deleted from the App Store on 2026-11-21
PLAY=CONFIG.get('google_play') or {};PLAY_ON=bool(PLAY.get('enabled'))
errors=[]
class Page(HTMLParser):
 def __init__(self):
  super().__init__();self.h1=0;self.title='';self.desc='';self.canon='';self.ids=set();self.links=[];self.images=[];self.ld=[];self.inTitle=False;self.inLd=False;self.buf='';self.text=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.add(a['id'])
  if t=='h1':self.h1+=1
  if t=='title':self.inTitle=True
  if t=='meta' and a.get('name')=='description':self.desc=a.get('content','')
  if t=='link' and a.get('rel')=='canonical':self.canon=a.get('href','')
  if t=='a':self.links.append(a.get('href',''))
  if t=='img':self.images.append(a)
  for k in ('src','poster','data-src'):
   if a.get(k):self.links.append(a[k])
  if t=='link' and a.get('rel') in ('stylesheet','icon'):self.links.append(a['href'])
  if t=='script' and a.get('type')=='application/ld+json':self.inLd=True;self.buf=''
 def handle_data(self,d):
  if self.inTitle:self.title+=d
  if self.inLd:self.buf+=d
  elif not self.inTitle:self.text.append(d)
 def handle_endtag(self,t):
  if t=='title':self.inTitle=False
  if t=='script' and self.inLd:self.inLd=False;self.ld.extend(json.loads(self.buf))
pages={}
raws={}
for f in ROOT.glob('*.html'):
 if re.match(r'google[0-9a-f]+\.html',f.name):continue
 p=Page();raws[f.name]=f.read_text()
 try:p.feed(raws[f.name])
 except Exception as e:errors.append(f'{f.name}: parse/JSON-LD error {e}')
 pages[f.name]=p
sitemap={x.text for x in ET.parse(ROOT/'sitemap.xml').getroot().findall('{*}url/{*}loc')};llms=(ROOT/'llms.txt').read_text();full=(ROOT/'llms-full.txt').read_text()
titles=set();descriptions=set();tags={}
defined_ids={node['@id'] for p in pages.values() for node in p.ld if '@id' in node}
for identity in [BASE+'#app',BASE+'#website',BASE+'about.html#author']:
 if identity not in defined_ids:errors.append('Missing defined entity '+identity)
for name,p in pages.items():
 expected=BASE+('' if name=='index.html' else name)
 if p.h1!=1:errors.append(f'{name}: expected one H1')
 if len(p.title)>60 or not p.title:errors.append(f'{name}: title length {len(p.title)}')
 if len(p.desc)>155 or not p.desc:errors.append(f'{name}: description length {len(p.desc)}')
 if p.title in titles:errors.append(f'{name}: duplicate title')
 if p.desc in descriptions:errors.append(f'{name}: duplicate description')
 titles.add(p.title);descriptions.add(p.desc)
 if p.canon!=expected:errors.append(f'{name}: canonical mismatch')
 if name!='404.html' and (expected not in sitemap or expected not in llms or expected not in full):errors.append(f'{name}: missing sitemap or LLM coverage')
 text=' '.join(p.text)
 # The site serves Photo Cleaner: Swipe Cleanup since 2026-11-27. Nothing may describe the deleted Swipe & Delete app:
 # its name, id, bundle, its "personal cleanup plan", "Quick Sweep" or "unlimited swipes" (Swipe Cleanup's Pro is
 # unlimited deletions). The Android app's Play title is not final: no page names one; the Play badge stays generic.
 old=[r'Photo Cleaner: Swipe (?:&|and) Delete',r'6754815949',r'com\.atabany\.Clarity',r'(?-i:\bClarity\b)',r'personal cleanup plan',r'Quick Sweep',r'unlimited swipes']
 for banned in [r'\$\d',r'\b#1\b',r'guaranteed (?:storage|ranking)',r'\bSwiftSweep\b',r'no data (?:is )?collected']+old:
  if re.search(banned,text,re.I):errors.append(f'{name}: unsupported or sibling claim {banned}')
 for img in p.images:
  if any(k not in img for k in ['alt','width','height']):errors.append(f'{name}: image missing alt/dimensions')
 for link in p.links:
  u=urlsplit(link)
  if u.scheme:
   if u.netloc=='apps.apple.com' and OLD_APP_ID in link:errors.append(f'{name}: link to the deleted Swipe & Delete app {link}')
   if u.netloc=='apps.apple.com' and APP_ID in u.path:
    q=parse_qs(u.query)
    if q.get('pt')!=[CONFIG['providerToken']] or q.get('mt')!=['8'] or not q.get('ct'):errors.append(f'{name}: invalid campaign link')
    else:tags.setdefault(q['ct'][0],set()).add(name)
   continue
  if not u.path:
   if u.fragment and u.fragment not in p.ids:errors.append(f'{name}: missing anchor {link}')
   continue
  target=ROOT/unquote(u.path)
  if target.is_dir():target/= 'index.html'
  if not target.exists():errors.append(f'{name}: missing target {link}')
  elif u.fragment and target.name in pages and u.fragment not in pages[target.name].ids:errors.append(f'{name}: target anchor missing {link}')
 for ld in p.ld:
  if ld.get('@type')=='Article':
   if ld.get('author',{}).get('@id')!=BASE+'about.html#author':errors.append(f'{name}: inconsistent author identity')
   if ld.get('about',{}).get('@id')!=BASE+'#app':errors.append(f'{name}: inconsistent app identity')
  if ld.get('@type')=='Person' and ld.get('@id')!=BASE+'about.html#author':errors.append(f'{name}: inconsistent person identifier')
  if ld.get('@type')=='FAQPage':
   for q in ld['mainEntity']:
    if q['name'] not in text or q['acceptedAnswer']['text'] not in text:errors.append(f'{name}: FAQ markup differs from visible text')
  if ld.get('@type')=='MobileApplication':
   f=json.loads((ROOT/'_ops/facts.json').read_text());r=ld['aggregateRating']
   if r['ratingValue']!=f['worldAverageRating'] or r['ratingCount']!=f['worldRatingCount']:errors.append(f'{name}: rating mismatch')
   if f"from {f['worldRatingCount']} ratings on the App Store worldwide" not in text:errors.append(f'{name}: visible rating lacks the worldwide count')
   if ld.get('identifier',{}).get('value')!=CONFIG['appId']:errors.append(f'{name}: incorrect app-store identity')
   if ld.get('@id')!=BASE+'#app':errors.append(f'{name}: inconsistent application identifier')
for name,raw in raws.items():
 if f'name="apple-itunes-app" content="app-id={APP_ID},' not in raw:errors.append(f'{name}: Smart App Banner does not point at app {APP_ID}')
 if OLD_APP_ID in raw:errors.append(f'{name}: mentions the deleted app id {OLD_APP_ID}')
# Google Play (config.json google_play). Off: no Play link, badge or pair anywhere, so publishing changes nothing visible.
# On (owner rule 2026-11-26): every App Store badge has its Google Play badge beside it in one .store-pair, on every page
# and device, with Google's trademark line; nothing in style.css may hide a store badge.
for name,raw in raws.items():
 apple=re.findall(r'<a class="download(?: nav-download)?" href="https://apps\.apple\.com/',raw)
 play=re.findall(r'<a class="download play(?: nav-download)?" href="https://play\.google\.com/store/apps/details\?id=com\.atabany\.photocleaner',raw)
 if not PLAY_ON:
  if 'play.google.com' in raw or 'google-play-badge' in raw or 'store-pair' in raw:errors.append(f'{name}: Google Play shown while google_play.enabled is false')
  continue
 if len(apple)!=len(play):errors.append(f'{name}: {len(apple)} App Store badges but {len(play)} Google Play badges; every App Store badge needs its Google Play badge')
 pairs=re.findall(r'<div class="store-pair[^"]*"><a class="download(?: nav-download)?" href="https://apps\.apple\.com/[^>]*>.*?</a><a class="download play',raw)
 if len(pairs)!=len(apple):errors.append(f'{name}: an App Store badge is not paired with its Google Play badge')
 if 'Google Play and the Google Play logo are trademarks of Google LLC.' not in raw:errors.append(f'{name}: Google Play badge without the trademark line')
if PLAY_ON:
 if urlsplit(PLAY.get('url','')).netloc!='play.google.com' or 'id=com.atabany.photocleaner' not in PLAY.get('url',''):errors.append('google_play.url is not com.atabany.photocleaner on Google Play')
 if not (ROOT/'assets/google-play-badge.svg').exists():errors.append('missing assets/google-play-badge.svg')
 if 'play.google.com' not in llms:errors.append('llms.txt does not name the Google Play listing')
elif 'play.google.com' in llms or 'play.google.com' in full:errors.append('llms files name Google Play while google_play.enabled is false')
css=(ROOT/'style.css').read_text()
for sels,body in re.findall(r'([^{}]+)\{([^{}]*)\}',css):
 if re.search(r'display:\s*none|visibility:\s*hidden',body):
  for sel in sels.split(','):
   last=re.sub(r':not\([^)]*\)','',re.split(r'\s*[\s>+~]\s*',sel.strip())[-1])
   if re.search(r'\.(?:play|play-badge|store-pair|download|badge)(?![\w-])',last):errors.append(f'style.css: {sel.strip()} hides a store badge; every visitor sees both')
for tag,names in tags.items():
 if len(names)>1:errors.append(f'Campaign tag reused across pages: {tag}: {names}')
for path in sitemap:
 if path not in {BASE+('' if n=='index.html' else n) for n in pages if n!='404.html'}:errors.append(f'Unknown sitemap URL {path}')
robots=(ROOT/'robots.txt').read_text()
for bot in ['OAI-SearchBot','Claude-SearchBot','PerplexityBot','Googlebot','Bingbot']:
 group=next((g for g in robots.split('\n\n') if 'User-agent: '+bot+'\n' in g+'\n'),None)
 if not group or 'Allow: /' not in group:errors.append('Missing crawler allowance '+bot)
 elif 'Disallow:' not in group or '_ops/' not in group:errors.append('Missing operations exclusion '+bot)
if CONFIG.get('googleSiteVerification') and ('name="google-site-verification" content="'+CONFIG['googleSiteVerification']+'"') not in (ROOT/'index.html').read_text():errors.append('Missing Google verification tag')
for page in ('index.html','how-it-works.html'):
 if 'FAQPage' not in {x.get('@type') for x in pages[page].ld}:errors.append(f'{page}: missing matching FAQ structured data')
key=CONFIG['indexNowKey']
if (ROOT/(key+'.txt')).read_text()!=key:errors.append('IndexNow key mismatch')
for g in json.loads((ROOT/'_ops/guides.json').read_text()) if (ROOT/'_ops/guides.json').exists() else []:
 words=len(re.findall(r'\b\w+\b',re.sub('<[^>]+>',' ',g['intro']+' '.join(s['html'] for s in g['sections'])+' '.join(f['answer'] for f in g['faqs']))))
 if not 800<=words<=1300:errors.append(f'{g["slug"]}: guide length {words}, expected 800–1300')
if errors:print('\n'.join(errors));sys.exit(1)
print(f'OK — {len(pages)} pages, links, campaigns, structured data, sitemap and guide lengths checked')
