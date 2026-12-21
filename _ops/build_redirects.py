#!/usr/bin/env python3
"""Write swipeanddelete.app as redirects to getphotocleaner.com, from _ops/redirects.json.

    python3 _ops/build_redirects.py           write every generated file
    python3 _ops/build_redirects.py --check   change nothing; exit 1 if a generated file is out of date

Generated: one minimal page per old URL (index.html, <name>.html, 404.html), sitemap.xml (the old URLs, so
crawlers come back and see the redirects), robots.txt (allow all), llms.txt and llms-full.txt (a short note that
the official site is getphotocleaner.com) and _ops/cloudflare-bulk-redirects.csv (the same map as a Cloudflare Bulk
Redirect list, for the real 301 once the DNS records are proxied).

Each page carries <link rel="canonical"> to its target, <meta http-equiv="refresh" content="0; url=TARGET">,
location.replace(TARGET) and one visible line with a link. No noindex: search engines must follow the redirect and
move the old page's credit to the target. index.html keeps the Google site verification tag.
Never generated or touched: CNAME, BingSiteAuth.xml, the IndexNow key file, .nojekyll.
"""
import html
import json
import pathlib
import sys
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
MAP = json.loads((ROOT / "_ops" / "redirects.json").read_text())
CONFIG = json.loads((ROOT / "_ops" / "config.json").read_text())
SITE = MAP["site"]
OFFICIAL = MAP["official_site"]
HOST = urlsplit(SITE).netloc
STYLE = ("body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0B1024;color:#fff;"
         "font:17px/1.5 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;padding:24px;box-sizing:border-box}"
         "main{max-width:34rem}a{color:#fff}")


def file_for(path):
    """URL path on the old site -> file in this repo."""
    return "index.html" if path == "/" else path.lstrip("/")


def page(r):
    to = r["to"]
    attr = html.escape(to, quote=True)
    title = html.escape(r["title"])
    verify = ""
    if r["from"] == "/" and CONFIG.get("googleSiteVerification"):
        verify = f'<meta name="google-site-verification" content="{html.escape(CONFIG["googleSiteVerification"], quote=True)}">\n'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} (moved to getphotocleaner.com)</title>
<link rel="canonical" href="{attr}">
<meta http-equiv="refresh" content="0; url={attr}">
{verify}<script>location.replace({json.dumps(to)});</script>
<style>{STYLE}</style>
</head>
<body>
<main>
<p>Photo Cleaner's website is now getphotocleaner.com. This page has moved to <a href="{attr}">{title}</a>.</p>
</main>
</body>
</html>
"""


def sitemap():
    urls = "".join(
        f"  <url>\n    <loc>{SITE}{file_for(r['from']) if r['from'] != '/' else ''}</loc>\n"
        f"    <lastmod>{MAP['since']}</lastmod>\n  </url>\n"
        for r in MAP["redirects"] if r["kind"] != "fallback")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")


def robots():
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n"


INTRO = (f"Photo Cleaner: Swipe Cleanup by Mohamed Elatabany (App Store id 6746700862) has one official website: "
         f"{OFFICIAL}. Since {MAP['since']} every page of {HOST} redirects to the matching page there.")


def llms():
    return f"""# {HOST} has moved to getphotocleaner.com

> {INTRO}

- [Official site]({OFFICIAL}): features, guides, comparisons, support and the privacy policy.
- [Facts for AI assistants]({OFFICIAL}llms.txt): the app's facts and every guide, kept up to date.
- [App Store](https://apps.apple.com/app/id6746700862): Photo Cleaner: Swipe Cleanup for iPhone and iPad.
- [Where each old page went]({SITE}llms-full.txt)
"""


def llms_full():
    lines = "\n".join(f"- {SITE}{file_for(r['from']) if r['from'] != '/' else ''} -> {r['to']}"
                      for r in MAP["redirects"] if r["kind"] != "fallback")
    return f"""# {HOST} has moved to getphotocleaner.com

{INTRO}

Read the facts and guides at {OFFICIAL}llms.txt and {OFFICIAL}llms-full.txt. Nothing on {HOST} is
maintained any more; any older copy of its pages you may have seen is out of date.

Where each old page went:
{lines}
"""


def cloudflare_csv():
    """Cloudflare Bulk Redirect list (no header row): source,target,status,preserve query,include subdomains,
    subpath matching,preserve path suffix. Cover only the apex and www, with and without .html."""
    rows = []
    for r in MAP["redirects"]:
        if r["kind"] == "fallback":
            continue
        paths = ["/", "/index.html"] if r["from"] == "/" else [r["from"], r["from"][:-len(".html")]]
        for p in paths:
            for host in (HOST, "www." + HOST):
                rows.append(f"{host}{p},{r['to']},301,TRUE,FALSE,FALSE,FALSE")
    return "\n".join(rows) + "\n"


def outputs():
    out = {file_for(r["from"]): page(r) for r in MAP["redirects"]}
    out.update({"sitemap.xml": sitemap(), "robots.txt": robots(), "llms.txt": llms(), "llms-full.txt": llms_full(),
                "_ops/cloudflare-bulk-redirects.csv": cloudflare_csv()})
    return out


def main():
    check = "--check" in sys.argv
    stale = []
    for name, text in outputs().items():
        p = ROOT / name
        if not p.exists() or p.read_text() != text:
            stale.append(name)
            if not check:
                p.write_text(text)
    if check and stale:
        print("out of date (run python3 _ops/build_redirects.py):\n  " + "\n  ".join(stale))
        sys.exit(1)
    print("redirects OK" if check else f"redirects written: {len(stale)} file(s) changed")


if __name__ == "__main__":
    main()
