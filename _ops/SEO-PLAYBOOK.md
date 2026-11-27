# swipeanddelete.app website playbook

**Since 27 November 2026 this site serves Photo Cleaner: Swipe Cleanup**: App Store id 6746700862, bundle com.atabany.PhotoCleaner, developer Mohamed Elatabany, app repo ~/indie/PhotoCleaner (its own website is getphotocleaner.com). Owner, 27 November 2026: "since we already removed the ios app and only have one app for ios let's use this domain to navigate to photocleaner". Source of truth: site/ in ~/indie/PhotoCleaner-2. Public deployment: Atabany/swipe-and-delete-site. The earlier app, Photo Cleaner: Swipe & Delete (6754815949, com.atabany.Clarity), was deleted from the App Store on 21 November 2026: never link it, describe it or reuse its creative (charcoal and amber). No public notice to its former users (owner, 21 November 2026). An Android app (package com.atabany.photocleaner) is being built; its Google Play title is not final, so no page names one. Its badge is generic ("Get it on Google Play") and behind `google_play.enabled` in config.json (see README.md).

## Facts and user decisions

Read _ops/facts.json, ~/indie/PhotoCleaner/docs/KB.md and the live listing before writing product copy. Brand on the page: "Photo Cleaner", with "Swipe & Delete" kept as the domain's tagline; identity lines use the App Store name "Photo Cleaner: Swipe Cleanup". This site keeps its own guides; never copy getphotocleaner.com's pages word for word.

App facts (checked in the code at 2.6.0): swipe left marks for deletion and right keeps, Undo; marked items wait in the Trash Bin (Recover, then Delete and the iOS confirmation; Recently Deleted keeps them 30 days); Similars / Duplicates groups with the best shot marked (dHash candidates, Vision feature prints, best shot from sharpness, face quality and aesthetics); Blurry Photos ranked by detection confidence; Largest Files (top 100 by estimated size), Videos, Screenshots, Live Photos, Bursts, Favorites, messaging-app albums, days/weeks/months; Memory Lane by month, Today's Throwback, streaks and estimated storage freed; Settings shows the Photos permission and Restore purchases; iPhone and iPad, iOS 17 or later. Free: 100 deletions, one-time (counted when deleting from the Trash Bin); the cleanup tools work without Pro; Pro adds unlimited deletions and 12 weeks of stats, weekly / monthly / yearly or one-time lifetime, no free trial. Photo analysis is on-device; Apple processes payments; RevenueCat receives purchase records, an app user id, device information and the AdServices attribution token. Do not claim Data Not Collected, video compression, guaranteed space, system cleaning, rankings, endorsements or invented review counts. Never publish prices. Use only real review text, quoted as written.

The owner asked on October 4, 2026 for a visible rating without its low count (then 2 ratings for the old app). The rule is kept: omit rating count from visible copy and LLM summaries; keep actual rating/count accurate in MobileApplication structured data and facts.json. Revisit with the owner now that the app has 35 ratings (getphotocleaner.com shows its count).

## Weekly routine — Monday 09:00 Asia/Dubai

1. Check live HTTPS, home, sitemap, crawler rules and the app destination. Read app docs/KB.md and docs/TASKS.md where available.
2. Read real Search Console queries/positions and Bing AI Performance citations/cited pages/grounding queries, App Store Connect web referrals/campaign attribution, and RevenueCat aggregate conversion data when available. Missing data is unavailable, never zero. Record aggregate dated evidence in the private app docs, not this public repository. Do not publish customer identifiers or private dashboard screenshots.
3. Check sitemap processing, page indexing and the launch Bing Site Scan on the verified domain. Preserve the owned domain, Google/GitHub DNS TXT records and BingSiteAuth.xml. Never buy another domain, log in for the user, grant OAuth permissions, or accept terms. Use DNS/HTML verification. Keep all existing URLs.
4. Choose one focused improvement informed by data or one useful guide from topics.md. Research primary sources. Provide the built-in iOS method first; identify edition-specific menu paths and iCloud syncing consequences. Guides: 800–1,300 original words, direct answer in first two sentences, real author, visible FAQ, correction link, sources and updated date.
5. Update guides.json/comparisons.json and render with python3 _ops/build.py. If facts change, update every visible rating and fact statement while preserving the user preference. Update config date and CSS cache version only as warranted; do not pretend unchanged guides were newly reviewed.
6. Run python3 _ops/validate.py and require OK. Inspect mobile and desktop layout for changed UI; test any changed tool logic with useful boundary cases. Publish only site files to this public repository; never sync the app repo or private documentation.
7. Ping IndexNow using _ops/indexnow.py for changed URLs. Record response status; accepted submission is not proof of indexing. Preserve prior verification files during synchronization.
8. Record the outcome and next question in private KB/tasks. Stay quiet if nothing meaningful changed or an already-reported blocker is unchanged. Notify only a useful published improvement, meaningful results, failure, or required user action.

## Quarterly review

Review stale Apple menus and competitor features, rating accuracy, campaigns, broken sources, privacy statements and crawlability. Training crawler controls and search crawlers have different roles. llms.txt is an optional reference aid, not evidence of ranking or AI citations. An allowed crawler is not an endorsement.

## Deployment

Canonical website: https://swipeanddelete.app/. Registered October 4, 2026, with DNS-only GitHub Pages records and HTTPS enforced. Keep CNAME, config base, sitemap, app links and verification files synchronized. The initial https://atabany.github.io/swipe-and-delete-site/ address redirects each existing path to this domain. Preserve those paths. Google Domain property swipeanddelete.app and Bing property https://swipeanddelete.app/ are verified; do not use OAuth imports.

## Growth batch — 18 October 2026

Prepared `deleted-photos-storage-still-full.html`, distinguishing the app review queue, Recently Deleted, optimized local copies and actual iPhone storage. Linked it from the planner, iCloud article and guide hub. Refreshed the verified listing to 1.13.0. New articles now support their actual publication date instead of inheriting the site launch date.

## Growth batch — 22 October 2026

Added `limited-photo-access-iphone.html` from the permissions backlog, with Apple primary sources, built-in Photos first, selected-library limits, accurate app behavior, matching FAQs and its actual publication date. Linked from Support and the guide hub. Fixed article contents lists inheriting the header navigation flex layout; `.toc` now stacks its heading and links, including on phones. Refreshed actual listing facts to 1.14.0 and retained visible rating-without-count preference.

## Growth batch — 4 November 2026

Owner asked for one new guide. Added `live-photos-storage-iphone.html` from the backlog, narrowed to Live Photos. No page on this site mentioned them. The Duplicates-missing idea at the top of `topics.md` was rejected because the duplicates guide already answers it in a section and an FAQ. Bursts were rejected because the code comment in `FilteredPhotosView` says only burst representatives are caught, so frame-by-frame review can't be promised. The choice is editorial judgment: no Search Console query or search volume was read for this run.

Contents: what a Live Photo stores, how to measure your own result, turning Live off per iOS version, Preserve Settings, a table separating what each action does from its storage effect, finding them in Photos, what is worth keeping, exact app path (Home, Browse library, All Categories, Photo types, Live Photos), limits, a worked session plan (1,200 ÷ 50 = 24 sessions; 24 ÷ 3 a week = 8 weeks, labelled as an example). No megabytes-per-Live-Photo figure is given because Apple publishes none. The page says a storage saving from turning Live off in Edit is undocumented, rather than asserting there is or isn't one.

Sources checked 4 November against the iOS 27, 26, 18 and 17 editions where they exist: Apple's iPhone guide (Take Live Photos, Edit Live Photos, Save camera settings, Undo and revert, Media types, Delete or hide) and PhotoKit `PHAssetResourceType.pairedVideo`. The iOS 17 Media Types path is not on an Apple page we could load, so it follows the Albums route used elsewhere. App behavior checked in `LivePhotosView`, `HomeView`, `PhotoCardView`, `TrashBinScreen`, `PHAsset+Size` (storage figures are estimates) and `Localizable.strings` at 1.14.0, which matches the live listing. Facts and rating were not refreshed; the visible rating still follows the no-count preference.

Linked from the guide hub, the swipe plan, large-video and storage-still-full guides, sitemap and LLM files. Those three guides keep their dates because only one sentence was added, and the hub's lastmod stays tied to `config.updated`, so only the new URL has a new lastmod. Byline shows "Updated November 2026" because the template is month-only.

Verified: validator OK (20 pages), desktop 1280 and true 390 px read, no horizontal overflow. Commit `b80be52` deployed through pages-build-deployment; 7 changed resources return 200 and match the commit byte for byte. IndexNow HTTP 200 for 5 URLs (received, not proof of indexing).

## Repointed to Photo Cleaner: Swipe Cleanup — 27 November 2026

Owner's go-ahead the same day (above). Every App Store link, the Smart App Banner, campaign links (same provider token, ct tags unchanged), the MobileApplication JSON-LD (name, id, version 2.6.0, rating 4.57 from 35, free offer), facts.json, llms files, home, about, support, privacy, terms, planner, how-it-works, both comparisons and the app paragraphs of all 10 guides now describe Photo Cleaner: Swipe Cleanup. Old imagery removed (icon, three screenshots, onboarding film and OG card); the live app's icon, three App Store screenshots, App Store preview video and OG card copied from getphotocleaner.com; palette switched from charcoal and amber to the app's navy and purple. Guides changed only in their app paragraphs, so their Apple steps were not re-checked; their dateModified is 27 November because the page changed. Validator now bans the deleted app's id, bundle and features, checks the Smart App Banner id, and runs the Google Play checks (off). Visual check: true 390, 320 and 1280 px in headless Chrome, no horizontal overflow, no broken image, both switch states.
