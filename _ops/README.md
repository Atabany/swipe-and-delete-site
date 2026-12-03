# swipeanddelete.app: redirect mode

Since 3 December 2026 this site only sends visitors and search engines to **getphotocleaner.com**, the one official
website of Photo Cleaner: Swipe Cleanup (App Store id 6746700862). The owner, asked whether swipeanddelete.app should
send its visitors and search credit to getphotocleaner.com or keep its own design, answered "do the best": two official
sites for one app split ranking signals and repeated the same guide topics, so they were merged. Every old URL has a
precise new home; four guides that had no twin there were rewritten on getphotocleaner.com first (Live Photos storage,
storage still full after deleting, Limited Photo Access, organizing photos).

## Files

- `_ops/redirects.json`: the map. One entry per old URL: `from` (path here), `to` (getphotocleaner.com URL), `kind`
  (home, same topic, ported guide, closest page, 404 fallback), the target's `title` and `why`.
- `_ops/build_redirects.py`: writes every page from the map (a minimal page each: canonical, `meta refresh` 0,
  `location.replace`, one visible line with a link, no noindex), `404.html` (to the home page), `sitemap.xml` (the old
  URLs, so crawlers revisit and see the redirects), `robots.txt` (allow all), `llms.txt` / `llms-full.txt` (a short note
  that the official site is getphotocleaner.com, plus where each page went) and `_ops/cloudflare-bulk-redirects.csv`.
- `_ops/validate.py`: must print OK before every push. It checks that every page redirects to the getphotocleaner.com
  URL the map lists, that every target is in getphotocleaner.com's live sitemap, that generated files are current,
  that the verification files are intact, and that nothing names the deleted sibling app (ids and phrases are listed
  in the script). `--sitemap PATH` checks targets against a local sitemap; `--live` also fetches every old URL and
  every target.
- Kept byte for byte, never generated: `CNAME`, `BingSiteAuth.xml`, the IndexNow key file
  `45ff1669ebad41f381f6174b5f3b0c873.txt`, `.nojekyll`. `index.html` keeps the Google site verification tag
  (value in `_ops/config.json`).
- `_ops/indexnow.sh` / `indexnow.py`: ping IndexNow for URLs on this host, e.g. every old URL:
  `sh _ops/indexnow.sh $(python3 -c "import re;print(' '.join(re.findall(r'<loc>(.*?)</loc>',open('sitemap.xml').read())))")`.

## Change a redirect

Edit `_ops/redirects.json` (the target must already be live on getphotocleaner.com and in its sitemap), then
`python3 _ops/build_redirects.py && python3 _ops/validate.py`, commit, push, and check with `python3 _ops/validate.py --live`
once GitHub Pages has deployed (a minute or two). If the Cloudflare 301 is on, re-import
`_ops/cloudflare-bulk-redirects.csv` into the Bulk Redirect list too.

## The real 301 (Cloudflare, not done yet)

GitHub Pages can't send a 301, so these pages redirect with `meta refresh` + JavaScript, which Google and Bing treat as a
redirect but weaker. The domain's DNS is on Cloudflare (A/AAAA records to GitHub Pages and `www` CNAME to
atabany.github.io, all DNS only). To serve a true 301: proxy the records, set SSL/TLS to Full (not Flexible, not
strict), and add a Bulk Redirect list imported from `_ops/cloudflare-bulk-redirects.csv` (301, preserve query string,
include subdomains) with a Bulk Redirect rule. The verification files are not in the list, so they keep being served
from GitHub Pages. Exact steps: `docs/HANDOFF.md` in the iOS app repo (`~/indie/PhotoCleaner`).

## Undo redirect mode

The full site this domain served until 3 December 2026 is in git: commit `d91fda1` ("Show the worldwide rating with its
count"). To bring it back, `git revert` the redirect commit (or `git checkout d91fda1 -- .` and remove the redirect
files), run that version's `python3 _ops/build.py && python3 _ops/validate.py`, push, and turn off any Cloudflare Bulk
Redirect rule. Its source copy also lives in `~/indie/PhotoCleaner-2/site/` (not updated for redirect mode; don't
mirror it here while redirect mode is on). Restoring it would bring back two official sites for one app; ask the owner
first.

This repo is public and carries no handoff: its state is written in the iOS app repo's `docs/HANDOFF.md`.
