# Andersson Stone – handoff (state as of 24 Oct 2026)

Read this first when continuing Andersson Stone work in a new session or channel. Account states may have changed since this was written; re-check them before acting.

## Ground rules from the owner
- **Google Ads:** Andersson Stone only, customer ID **842-044-6950** (`8420446950`).
  - Login customer ID `9574419833` (Cavaier MCC). Ignore `GOOGLE_ADS_CUSTOMER_ID`, which points to a different account. Never touch other accounts.
  - Don't send a developer token. API access runs through Google Cloud project "cavaier-ads" with Explorer access: 2,880 operations a day, shared with another chat. Keyword Planner is not available through the API.
  - API v22 is deprecated; use **v23**.
- **No changes without the owner's approval.** Propose first, then apply.
- **Shopify:** store `tdngxf-ev.myshopify.com` (anderssonstone.com).
  - Admin GraphQL `2025-07`, using a client-credentials token from `ANDERSSON_CLIENT_ID` / `ANDERSSON_CLIENT_SECRET`.
  - Keep tokens in memory only; writing them to disk is blocked.
- **Merchant Center:** account `5710276899`, read through the Merchant API (`merchantapi.googleapis.com`) with the same OAuth token. Writes to Merchant Center were blocked by the permission classifier, so the owner made those changes in the UI.
- No brand campaign for now; the store is too new.
- The jewellery is for women; don't target men's terms.

## Google Ads – current state
| Campaign | ID | Status | Notes |
|---|---|---|---|
| S-SE / S-DE / S-NL / S-DK \| Non-brand (Search) | 24348441967 / 24342394688 / 24342393722 / 24342393731 | **Paused 22 Oct** | Manual CPC, exact + phrase. Budgets when paused: DE 200, SE 150, DK 100, NL 50 kr/day. |
| SH-DE \| Earrings (Standard Shopping) | 24380363469 | Paused (by someone else, late Oct) | Lifetime 7 impressions, 0 clicks. Earrings were deleted 23 Oct and are back in Shopify since mid-Dec. Leave it paused. |
| **SH-DE \| Engagement Rings** (Standard Shopping) | 24660920308 | **ENABLED 20 Dec** (owner chose to start now rather than 2 Jan) | Germany presence, feed label `EUR_106462478667`, budget `16186845104` 150 kr/day, manual CPC, shared negatives attached. Ad group `206808501590`: custom_label_0 `forlovningsring` 8 kr, `ring` 4 kr (raised from 6/2 on 20 Dec), everything else excluded. |
| PMAX | 23460547174 | Paused | Old campaign; leave it. |

- **Shared negative list:** "AS \| Shared negatives", ID 12269552252, about 245 phrase terms. Attached to all campaigns.
- **Conversions:** the Google & YouTube app actions. "Google Shopping App Purchase" is primary.
- **Known bug in SH-DE price tiers:** the item-ID listing groups were built as `shopify_zz_<productId>_<variantId>` from Shopify IDs. These **don't match** the feed's real offer IDs, so the tier nodes matched nothing and everything fell into the 7 kr "everything else" node. If you rebuild tiers, read the real `offerId` values from Merchant Center.

### Results 11–24 Oct
- About 8,300 kr spent (all on Search), about 575 clicks, **0 orders**.
- About 4 add-to-carts and 3 checkout starts: Germany 18 Oct (engagement ring), Netherlands 21 Oct, one more on 22 Oct with unknown source.
- **Germany:** most add-to-carts and checkouts, all on the engagement ring.
- **Sweden:** most engaged visitors, but the owner says Swedish data may be inflated by family visits.
- **Netherlands:** weakest at first, then produced a checkout.
- **Denmark:** 0 add-to-carts, visits of about 1 second.
- Shopping spent 0 kr: 7 impressions in total.
- Likely reasons nothing sold: new store with no reviews or trust signals, a small budget spread too thin, and the delivery time on the site not matching the ads.

## Shopify – changes made (all approved)
- **Theme:** scroll-reveal animation and page transitions turned off.
- **Engagement ring rename:** "Solitaire ring 1" became "Classic 4-Prong Solitaire Engagement Ring", with translations into sv/de/da/nl.
- **Other ring renames:** 23 numbered ring settings got descriptive names.
  - "…Marquise and Round Accents" became "…Marquise and Brilliant Accents", to keep it out of the automatic "Round Diamonds" collection.
  - All 51 ring titles are translated into sv/de/da/nl.
- **New collection "Engagement Rings":** handle `engagement-rings`, manual, 16 rings, template suffix `rings`, translated into 7 languages. The products are the same ones, not duplicates.
- **Main menu:** Earrings · Tennis Bracelets · Engagement Rings · Rings · Contact, translated. The owner wants Rings kept alongside Engagement Rings.
- **Theme snippet `as-label-text.liquid`:** products in `engagement-rings` show the label "Engagement ring", localised, instead of "Ring". A backup of the old snippet existed only in the session scratchpad.
- **Theme `templates/product.json`:** earring delivery estimate changed from 7–14 to 7–10 days. Default (rings) is 7–14; tennis bracelets are 25–35.

## Open issues (as of 24 Oct)
1. **Earrings and tennis bracelets were deleted** from Shopify on 23 Oct around 09:20 UTC, by a user in Shopify admin.
   - The store now has 67 products: 51 settings, 10 "Completed Ring" and 6 diamonds.
   - The owner hasn't yet said whether this was intentional.
   - The Earrings and Tennis Bracelets menu links now go to empty collections.
2. **Merchant Center business info:**
   - Customer service email is a Cavaier address, not an Andersson Stone one.
   - Phone is unverified.
   - Town and region are swapped (should be locality Järfälla, region Stockholm).
   - The return policy has an empty return window (the site says 30 days).
3. **Delivery promise:** Merchant Center says at most 10 days, rings show 7–14 on the site, tennis 25–35.
4. **No reviews, launch offer or trust proof** on the site. Payment methods for Germany (PayPal, Klarna) haven't been checked.
5. **Buy-in prices for rings** are unknown, so ring ROAS targets can't be set.

## Suggested next step (as of 20 Dec)
- Owner: skip reviews for now; payments for Germany work. Launch SH-DE | Engagement Rings when the owner says go. After a week, check search terms, the CPC level and which rings get clicks.

## Older next steps (Oct, superseded)
- **If earrings are gone for good:** pause SH-DE \| Earrings and build a Germany engagement-ring Shopping campaign (the 16 rings in `engagement-rings`, about 150 kr/day, real offer IDs). Show it to the owner paused before enabling. Tidy the menu.
- **If earrings come back:** re-import them, then fix the SH-DE price tiers using real offer IDs.

## Merchant Center feed fixes (18 Dec 2026, approved)
- **Supplemental data source** "AS supplemental – feed fixes (Claude)", ID `10805778141` (API input).
  - Linked to the Swedish primary source `10767753812` (SEK_115939410251 / sv) **ahead of** `self`, so it wins over the Shopify app's values. (With `self` first, it only filled empty fields and titles didn't change.)
  - Holds all 2,989 Swedish ring-setting variants:
    - Swedish title, e.g. "Klassisk solitär förlovningsring med 4 klor i 950 platina, för radiantslipad diamant – labbodlad eller naturlig".
    - Description opens with "Priset avser ringfattningen…": the feed price is the setting only, and the centre diamond is chosen on the PDP.
    - google_product_category 200 (Rings), gender FEMALE, age ADULT, condition NEW, color, material.
    - product_type "Ringar" / "Ringar > Förlovningsringar".
    - custom_label_0 `forlovningsring` / `ring`, custom_label_1 = product handle.
  - Option values (Metal/Shape) must **not** be translated in Shopify, because the theme JS (`assets/as-pdp.js`) parses the English names. Translate them in the feed only.
  - The 12 "Vehicles" disapprovals in SE cleared after the new titles. 64 more remain in other countries' feeds.
  - **Also covers Germany** (primary `10767711056`, EUR_106462478667 / de, linked the same way) **for all 3,440 variants**: rings, earrings, tennis bracelets and the 1 loose diamond. Swedish earrings, tennis bracelets and the diamond were added too (451 variants).
    - Earrings: category 194, custom_label_0 `orhangen`. Tennis bracelets: category 191, custom_label_0 `tennisarmband`. custom_label_2 is `lab` / `natural`.
  - Build script logic: rebuild from a fresh Merchant API product dump. Titles are parsed as product title + variant suffix from `productDetails`.
  - **All 22 country/language feeds are now covered** (18 Dec). The other 20 feeds (EUR en/es/fr/it/nl, CHF de/en/fr/it, DKK da/en, CAD en/fr, USD en/es, AUD, NZD, GBP, NOK, SEK en) were linked the same way, with 68,801 variants uploaded.
    - Titles over 150 characters drop their last " – …" part.
    - Scripts are in `build/feed/`. To re-run: `mc_pull.py` (dump), then `build_all.py` (it skips de/sv; edit `done` to include them), then `push_all.py supp_rest.json`.
  - **Shopify changes are not picked up automatically.** New products or edited titles keep the app's default title until the supplemental source is re-pushed for them.
- **Business info:** locality Järfälla, region Stockholms län, customer service info@anderssonstone.com plus the contact page. Phone is still unverified (needs the owner's SMS code).
- **Autofeed** (website crawl, data source `10801508425`) switched off. It only created duplicate free listings without prices.
- **Return policies** were recreated (with the owner's OK) as 30 days after delivery, NEW items only, label download-and-print, free return shipping: SE `9656192821` and the 93-country policy `9657692058`. They replace the old `8393131736` / `8397598565`, which had an empty return window.

## Ring price sync (built 20 Dec, runs daily)
- **What it does:** each ring's Google price = the ring page's "From" price, which is:
  - the setting price in that market (`/products/<handle>.js` on the storefront), plus
  - `round(cheapest in-stock lab diamond for the shape × Shopify.currency.rate × diamond-app currency-factor × 100)` cents.
  - This is the same arithmetic as `assets/as-ring.js`.
  - Covers all 51 rings × 22 feeds = 65,758 items.
  - Only changed prices are PATCHed (`productAttributes.price`) into supplemental source `10805778141`, so titles etc. stay intact.
- **Code:** `andersson-stone/build/price-sync/`
  - `collect.js` reads the 10 markets with Playwright.
  - `sync.py` has safety checks: aborts if markets, variants or diamond minimums are missing, or a price is implausible.
  - `qc_cart.js` does page and cart QC.
  - `qc_report.py` checks within ±0.3% because of FX drift.
  - `run_daily.sh` runs everything.
- **Schedule:** scheduled task `trig_01Ko5u9omxeJJtBBxNPvBynC`, daily 04:17 Stockholm, fresh session with a push notification.
  - A full first run takes about 35 minutes. Daily runs only touch prices whose FX rate or cheapest diamond moved.
- **QC 20 Dec:**
  - Feed = page "From" in all 10 currencies (20 random pages, PASS).
  - Cart test, cheapest lab diamond + size 54, in all 10 currencies.
- **Finding (not fixed, the owner's call):** the cart charges the **diamond 6–9% below the price shown on its card** (DE €146 shown → €137 charged; the setting is charged correctly). This is a diamond-app pricing setting and gives away margin on every ring.
- **Test products created by the cart QC:** 10 "Completed Ring (Europe Size 54.00)" products, handles `completed-ring-europe-size-54-00` and `-54-1` … `-54-9`, IDs 16401559552331 … 16401561616715. The owner may delete them.
- Each add-to-cart makes the diamond app create such a product, so don't run the cart QC daily. `run_daily.sh` uses `--no-cart`.

## Margins (buy-in, SEK, median per variant)
| Category | Margin excl. VAT | Break-even ROAS |
|---|---|---|
| Earrings, lab-grown | 71% | about 180% |
| Earrings, natural | 41% | about 300% |
| Tennis bracelets | about 60% | about 210% |

## Files in this folder
- `search-plan.md`: the original Search plan.
- `search-keywords.csv`, `negative-keywords.txt`, `keyword-planner/`, `research-autocomplete-queries.csv`: keyword research.
- `build/`: build scripts for the Search campaigns.
