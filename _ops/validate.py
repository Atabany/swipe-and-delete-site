#!/usr/bin/env python3
"""Check swipeanddelete.app in redirect mode before publishing. Prints OK or the problems (exit 1).

    python3 _ops/validate.py                      targets checked against https://getphotocleaner.com/sitemap.xml
    python3 _ops/validate.py --sitemap PATH       ... against a local sitemap.xml (before getphotocleaner.com is pushed)
    python3 _ops/validate.py --live               also fetch every old URL from the live site and every target:
                                                  the old URL must serve this repo's redirect page, the target 200

Checks: every HTML page is a redirect page (canonical, meta refresh, location.replace and a visible link, all to the
same target, no noindex) whose target is the one _ops/redirects.json lists for that path; every map entry has its
page and every page has an entry; every target is a getphotocleaner.com URL in that site's sitemap; generated files
match _ops/build_redirects.py; the sitemap lists exactly the old URLs; robots.txt allows all; the search
verification files (CNAME, BingSiteAuth.xml, the IndexNow key file, the Google tag on index.html) are intact; no
file names the deleted sibling app (Photo Cleaner: Swipe & Delete) by its App Store id, bundle id or features; no
page references a local file that doesn't exist.
"""
import csv
from concurrent.futures import ThreadPoolExecutor
import hashlib
import html.parser
import json
import pathlib
import re
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "_ops"))
import build_redirects  # noqa: E402

MAP = build_redirects.MAP
CONFIG = build_redirects.CONFIG
SITE, OFFICIAL = MAP["site"], MAP["official_site"]
# Search verification files: kept byte for byte (sha256 recorded when redirect mode started, 2026-12-03).
VERIFY = {
    "CNAME": "0effb94dc5cde20102e6d11fba6312eafbd639214499bdc2ff5dc9ccc8c6bc65",
    "BingSiteAuth.xml": "1df836eb81ef96e28b491cf023488976f5b50e1a0823481f936b230b5ddece7d",
    CONFIG["indexNowKey"] + ".txt": "874081d1a7a4292d6c8cbee6c0f03d0aee7aeee5dadfc3cf6ba3a41724f6146c",
}
# The deleted sibling app, Photo Cleaner: Swipe & Delete (removed from the App Store 2026-11-21): its App Store id,
# bundle id, name and the features Swipe Cleanup never had. None may come back on this domain.
OLD_APP = [r"6754815949", r"com\.atabany\.Clarity", r"(?-i:\bClarity\b)", r"Photo Cleaner: Swipe (?:&|&amp;|and) Delete",
           r"personal cleanup plan", r"Quick Sweep", r"unlimited swipes"]
CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem")
problems = []


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "AtabanySiteAudit/1.0"})
    with urllib.request.urlopen(req, context=CTX, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "replace")


class Page(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.canon, self.refresh, self.robots, self.links, self.refs, self.scripts = None, None, "", [], [], []
        self.in_script = False

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "link" and a.get("rel") == "canonical": self.canon = a.get("href")
        if tag == "meta" and (a.get("http-equiv") or "").lower() == "refresh": self.refresh = a.get("content", "")
        if tag == "meta" and (a.get("name") or "").lower() in ("robots", "googlebot", "bingbot"): self.robots += a.get("content", "")
        if tag == "a": self.links.append(a.get("href", ""))
        for k in ("src", "href", "poster"):
            if a.get(k) and tag != "a" and not (tag == "link" and a.get("rel") == "canonical"): self.refs.append(a[k])
        if tag == "script": self.in_script = True

    def handle_endtag(self, tag):
        if tag == "script": self.in_script = False

    def handle_data(self, d):
        if self.in_script: self.scripts.append(d)


def target_sitemap():
    if "--sitemap" in sys.argv:
        text = pathlib.Path(sys.argv[sys.argv.index("--sitemap") + 1]).read_text()
    else:
        status, text = fetch(OFFICIAL + "sitemap.xml")
    return {x.text.strip() for x in ET.fromstring(text.encode()).iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}


# The map itself
entries = {}
for r in MAP["redirects"]:
    if r["from"] in entries: problems.append(f"redirects.json: {r['from']} listed twice")
    entries[r["from"]] = r
    if not r["to"].startswith(OFFICIAL): problems.append(f"redirects.json: {r['from']} -> {r['to']} is not on {OFFICIAL}")
    if urlsplit(r["to"]).fragment or urlsplit(r["to"]).query: problems.append(f"redirects.json: {r['to']} must have no query or fragment")
    if r["kind"] not in MAP["kinds"]: problems.append(f"redirects.json: {r['from']} has unknown kind {r['kind']}")
if entries.get("/404.html", {}).get("to") != OFFICIAL: problems.append("redirects.json: /404.html must send to the home page")
try:
    official = target_sitemap()
    for r in MAP["redirects"]:
        if r["to"] not in official: problems.append(f"{r['from']}: target {r['to']} is not in {OFFICIAL}sitemap.xml")
except Exception as e:  # noqa: BLE001
    problems.append(f"could not read the target sitemap: {e}")

# Every page is a redirect page for its own map entry
pages = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.html")
               if not p.relative_to(ROOT).as_posix().startswith(("_ops/", ".git/")) and not re.match(r"google[0-9a-f]+\.html$", p.name))
by_file = {build_redirects.file_for(k): v for k, v in entries.items()}
for name in pages:
    if name not in by_file:
        problems.append(f"{name}: no entry in redirects.json")
        continue
    to = by_file[name]["to"]
    raw = (ROOT / name).read_text()
    p = Page(); p.feed(raw)
    if p.canon != to: problems.append(f"{name}: canonical {p.canon} != {to}")
    if not p.refresh or not re.fullmatch(r"0;\s*url=" + re.escape(to), p.refresh.strip()): problems.append(f"{name}: meta refresh is not '0; url={to}'")
    if f"location.replace({json.dumps(to)})" not in "".join(p.scripts): problems.append(f"{name}: no location.replace to {to}")
    if to not in p.links: problems.append(f"{name}: no visible link to {to}")
    if "noindex" in p.robots.lower() or "none" in p.robots.lower(): problems.append(f"{name}: must not be noindex")
    for ref in p.refs:
        u = urlsplit(ref)
        if not u.scheme and not (ROOT / u.path.lstrip("/")).exists(): problems.append(f"{name}: references missing file {ref}")
for name in by_file:
    if name not in pages: problems.append(f"{name}: listed in redirects.json but the page is missing")

# Generated files are current; the sitemap names exactly the old URLs; robots allows all
for name, text in build_redirects.outputs().items():
    if not (ROOT / name).exists() or (ROOT / name).read_text() != text:
        problems.append(f"{name}: out of date (python3 _ops/build_redirects.py)")
locs = {x.text for x in ET.parse(ROOT / "sitemap.xml").getroot().iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
want = {SITE + ("" if f == "index.html" else f) for f in by_file if f != "404.html"}
if locs != want: problems.append(f"sitemap.xml: differs from the old URLs ({sorted(locs ^ want)})")
robots = (ROOT / "robots.txt").read_text()
if "User-agent: *\nAllow: /" not in robots or "Disallow" in robots or f"Sitemap: {SITE}sitemap.xml" not in robots:
    problems.append("robots.txt: must allow all and name the sitemap")
for txt in ("llms.txt", "llms-full.txt"):
    if OFFICIAL not in (ROOT / txt).read_text(): problems.append(f"{txt}: does not name {OFFICIAL}")

# Search verification files
for name, digest in VERIFY.items():
    f = ROOT / name
    if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != digest: problems.append(f"{name}: missing or changed (search verification)")
if (ROOT / (CONFIG["indexNowKey"] + ".txt")).exists() and (ROOT / (CONFIG["indexNowKey"] + ".txt")).read_text() != CONFIG["indexNowKey"]:
    problems.append("IndexNow key file does not match _ops/config.json")
gtag = f'<meta name="google-site-verification" content="{CONFIG["googleSiteVerification"]}">'
if gtag not in (ROOT / "index.html").read_text(): problems.append("index.html: Google site verification tag missing")
if not (ROOT / ".nojekyll").exists(): problems.append(".nojekyll missing (GitHub Pages would hide _ops)")

# The deleted sibling app never comes back
tracked = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
for name in tracked:
    if name == "_ops/validate.py" or not (ROOT / name).is_file(): continue
    try: text = (ROOT / name).read_text()
    except UnicodeDecodeError: continue
    for pat in OLD_APP:
        if re.search(pat, text, re.I): problems.append(f"{name}: names the deleted Swipe & Delete app ({pat})")

# Derive the expected addresses independently of the Cloudflare export.
expected = {}
for path, entry in entries.items():
    if entry["kind"] == "fallback":
        continue
    for host in (urlsplit(SITE).hostname, "www." + urlsplit(SITE).hostname):
        for variant in (("/", "/index.html") if path == "/" else (path, path.removesuffix(".html"))):
            expected[host + variant] = entry["to"]

with (ROOT / "_ops/cloudflare-bulk-redirects.csv").open(newline="") as csvfile:
    rows = list(csv.reader(csvfile))
    if len(rows) != len(expected) or any(
        len(row) != 7 or row[2:] != ["301", "TRUE", "FALSE", "FALSE", "FALSE"] for row in rows
    ) or {row[0]: row[1] for row in rows} != expected:
        problems.append("Cloudflare CSV must match the map exactly and preserve queries on both hosts")


class FirstHop(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def check_live(check):
    url, destination, local = check
    opener = urllib.request.build_opener(FirstHop, urllib.request.HTTPSHandler(context=CTX))
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "AtabanySiteAudit/1.0"})
        with opener.open(request, timeout=20) as response:
            if destination or response.status != 200:
                return f"{url}: unexpected HTTP {response.status}"
            if local and response.read() != (ROOT / local).read_bytes():
                return f"{url}: live file differs from repository"
    except urllib.error.HTTPError as error:
        with error:
            if not destination or error.code != 301 or error.headers.get("Location") != destination:
                return f"{url}: got HTTP {error.code} to {error.headers.get('Location')}, expected {destination or '200'}"
    except OSError as error:
        return f"{url}: {error}"


if "--live" in sys.argv:
    query = "?utm_source=check&utm_campaign=old%20links&v=2"
    checks = [("https://" + src + query, dst + query, None) for src, dst in expected.items()]
    checks.extend((dst, None, None) for dst in set(expected.values()))
    checks.extend((SITE + f, None, f) for f in
                  ["robots.txt", "sitemap.xml", "llms.txt", "llms-full.txt", "BingSiteAuth.xml", CONFIG["indexNowKey"] + ".txt"])
    with ThreadPoolExecutor(max_workers=5) as pool:
        problems.extend(error for error in pool.map(check_live, checks) if error)

if problems:
    print("\n".join(problems)); sys.exit(1)
print(f"OK — {len(pages)} redirect pages, {len(set(r['to'] for r in MAP['redirects']))} targets on {OFFICIAL}, verification files intact"
      + (f", {len(expected)} direct 301s and live destinations checked" if "--live" in sys.argv else ""))
