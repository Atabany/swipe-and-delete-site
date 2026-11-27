# Website operations

Since 27 November 2026 swipeanddelete.app serves **Photo Cleaner: Swipe Cleanup** (App Store id 6746700862,
`com.atabany.PhotoCleaner`), the owner's one live iOS photo cleaner. The app this site was first built for, Photo Cleaner:
Swipe & Delete (6754815949, `com.atabany.Clarity`), was deleted from the App Store on 21 November 2026; `validate.py` fails on
its id, its bundle and its features ("personal cleanup plan", "Quick Sweep", "unlimited swipes").

Edit guide content in guides.json, comparisons in comparisons.json, the product page in product-pages.json, shared markup in
build.py, and base URL, app id and switches in config.json. Render with `python3 _ops/build.py` then require
`python3 _ops/validate.py` to print OK. This is a plain static site; no install or runtime build is needed by GitHub Pages.

The app repo's site/ directory is the source of truth. Preserve search verification files in the deployment checkout. Never
publish private app docs, keys, or analytics exports. App images (icon, App Store screenshots, preview video, OG image) are
copied from the live app's website, getphotocleaner.com (`~/indie/photo-cleaner-app-site/assets`); refresh them from there after
a new App Store release. Listing facts come from `python3 _ops/refresh_facts.py`.

## Google Play badge (off until the Android app is live)

`config.json` → `google_play`:

```json
"google_play": {"enabled": false, "url": "https://play.google.com/store/apps/details?id=com.atabany.photocleaner"}
```

While `enabled` is false, no page carries a Play link, badge or `.store-pair` wrapper (validate.py checks it), so the site looks
exactly as it does without the feature. To switch it on once the app is live on Google Play:

1. Open the Play URL in a browser and check it shows the published app.
2. Set `"enabled": true` in `_ops/config.json`.
3. `python3 _ops/build.py && python3 _ops/validate.py` (must print OK), check the home page and a guide at 390 px and 1280 px.
4. Read the visible copy that says "iPhone and iPad" (home FAQ, about, support) and decide what to say about Android; never
   name an Android app title until the owner confirms it. The fact block (one generic sentence: "An Android version is
   available on Google Play."), llms.txt and the privacy page's link note switch automatically; the JSON-LD stays the iOS app's.
5. Publish as usual and ping IndexNow for the changed URLs.

When enabled, every App Store badge (header, hero, every guide's closing call to action, the home page's last section) gets the
official Google Play badge beside it in one `.store-pair`, App Store first, same visible height, on every device (owner rule,
26 November 2026: every visitor sees both badges; a device flag may only reorder them or add a desktop QR code). The footer adds
Google's trademark line. Play links carry the page's campaign as the install referrer
(`referrer=utm_source=swipeanddelete.app&utm_medium=web&utm_campaign=web_<page>`), read in Play Console's acquisition reports.
validate.py then fails if any App Store badge lacks its Play badge, a pair is broken, the trademark line is missing, the URL is not
`com.atabany.photocleaner`, or style.css hides a store badge. The badge artwork is Google's official English badge
(`assets/google-play-badge.svg`, the same file as the Photo Print site), labelled only "Get it on Google Play"; the site is
English only. The Android app's Play title is not final, so no page names it.
