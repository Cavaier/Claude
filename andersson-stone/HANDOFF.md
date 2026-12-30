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
| **SH-SE \| Engagement Rings** (Standard Shopping) | 24666656098 | **ENABLED 22 Dec** (owner asked for it active, same budget as Germany) | Copy of SH-DE: Sweden presence, feed label `SEK_115939410251`, own budget `16201223752` 150 kr/day, manual CPC, shared negatives. Ad group `201352551525`: `forlovningsring` 8 kr, `ring` 4 kr, rest excluded. 1,560 + 4,418 variants eligible at launch. |
| PMAX | 23460547174 | Paused | Old campaign; leave it. |

- **Shared negative list:** "AS \| Shared negatives", ID 12269552252, about 245 phrase terms. Attached to all campaigns.
- **Conversions:** the Google & YouTube app actions. "Google Shopping App Purchase" is primary.
- **SH-DE | Engagement Rings, first days (20–22 Dec):** 3,015 impressions, 58 clicks, 343 kr, CPC about 5.9 kr, CTR 1.9%, 97% mobile, 1 add to cart, 0 sales. About 40% of search-term spend was Turkish searches from Germany → **22 Dec (owner approved): 24 Turkish phrase-match negatives added on this campaign only** (yüzük, tek taş, tektaş, pırlanta, baget, fiyat…, altın, nişan, alyans, elmas, markiz, kadın, bayan, modelleri, plus spellings without Turkish letters). Checked against the 548 real search terms: blocks only the 74 Turkish ones. Next check about 2 Jan. Also seen in search terms, not acted on: competitor "77 diamonds", Spanish/Italian searches.
- Google Ads API: v22 is retired, use v23 (`gads.py v23`; build_campaigns.py updated).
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

## Ring prices: website "From" price, no Google sync (decided 20 Dec, option B) – SUPERSEDED 30 Dec, see below
- **Owner's decision ("do B for now"):** no daily price sync. Google shows each ring's **setting price**, as the Shopify app sends it. The ring page shows the live "From" price (setting + cheapest lab diamond), read straight from the diamond selector in the visitor's own currency.
  - Revisit once sales come in. The sync code below still works if the owner wants Google to show "From" prices later.
- **Undone 20 Dec:**
  - The daily scheduled task `trig_01Ko5u9omxeJJtBBxNPvBynC` was deleted.
  - Synced prices were cleared from supplemental source `10805778141` (`build/price-sync/clear_prices.py`, all 65,758 ring items). Titles and other attributes stay.
- **Theme fix for the price flash** (test copy, **not published yet**): theme `215665836363` "Ring price fix (Claude) – test", a duplicate of live `208720036171`. The changed files are kept in `build/theme-ring-price/`.
  - Before: the page showed the setting price first and jumped to "From …" about 2 s later. It also dropped to the setting price for about 0.5 s on every shape change.
  - `snippets/as-ring.liquid`: an inline script starts the currency-factor and cheapest-lab-diamond lookups while the page is still loading.
  - `assets/as-ring.js`:
    - uses those early answers;
    - runs the factor and diamond lookups in parallel instead of one after the other;
    - keeps the price hidden until both are known;
    - on a shape change, keeps the previous "From" price until the new one is known;
    - falls back to the setting price after 4 s.
  - `sections/main-product.liquid`: CSS hides the ring price until it's ready. A pure-CSS fallback shows it after 4 s even if the script fails.
  - **Add-to-bag button** (`as-ring.js` + `as-ring.css`, 20 Dec): the button used the theme's `.loading` class, which makes the text transparent and expects a spinner this button doesn't have. During the few seconds the diamond app needs to build the ring, the button was a blank black bar. It now uses its own `is-adding` state: "Adding to bag…" with animated dots, and the price is hidden while adding.
  - **Tested 20 Dec,** live vs test in SE, DE, DK, CH, NO, GB, US, CA, AU, NZ:
    - same final price everywhere;
    - no setting-only price ever visible;
    - correct price at about 2.0–2.7 s instead of 2.7–3.4 s;
    - shape change, metal change, choosing a diamond, and the mobile price on the photo all behave as intended.
- **Diamond price finding (not fixed, the owner's call; the owner hit it too on 20 Dec, "€10 less in the cart"):**
  - The diamond app's list (`/v2/feed` and the detail call) prices a stone at e.g. €146, but its add-to-cart step creates the diamond product at **about 6.3% less** (€137). The cart line is setting + that lower price.
  - **Likely cause: currency, not markup.** The diamond list returns the stone price as a **USD number**, and the page shows it as EUR (the shop currency).
    - At add-to-cart, the app converts USD → EUR with Shopify's rates (`Currency.rates`, which the theme sends; 1 EUR = 1.06697 USD on 20 Dec).
    - Evidence: €146 ÷ 1.06697 = €136.8 → €137 charged. The SE and DE cart tests show a ratio of 0.937 = 1/1.067.
    - The owner's markups (lab-grown $0–300: +130% = 2.30×) apply on both paths and are not the cause.
  - **Fix to check:** the currency of the Shopify feed in the diamond app's Setup (feed configuration). If it is USD and is set to EUR, the list and the cart should agree. Page prices would then drop to what customers are already charged.
  - Other currencies have a further ~2% gap: the cart's "Completed Ring" is one EUR product that Shopify converts and rounds, while the page adds the market's setting price plus the converted diamond.
  - Every add-to-bag also creates **two ACTIVE products**: a "… Lab Grown Diamond" product and a "Completed Ring (Europe Size …)" product.
- **Test products from the cart QC:** 10 "Completed Ring (Europe Size 54.00)" products, handles `completed-ring-europe-size-54-00` and `-54-1` … `-54-9`, IDs 16401559552331 … 16401561616715. The owner may delete them.
  - Each add-to-cart makes the diamond app create such a product, so run cart QC sparingly.
- **Diamond-app products (owner approved, 20 Dec):** every add-to-bag makes the app create a "Completed Ring (Europe Size …)" product (type `ring`) and sometimes a "… Lab Grown/Natural Diamond (…)" product (type `diamond`, reused for the same stone).
  - They must stay published to the Online Store, because the cart needs that.
  - They are hidden from search with metafield `seo.hidden = 1`. The app did this itself until about 10 Dec; on 20 Dec 48 more were hidden.
  - On 20 Dec, 15 Completed Rings older than 30 days that were in no order were deleted.
  - Diamond products are never deleted: the app reuses them, and orders #1001, #1002, #1006 and #1007 contain diamond products.
  - **Weekly scheduled task** runs `build/price-sync/cleanup_app_products.py`. It hides new app products and deletes unordered Completed Rings older than 30 days (`--dry-run` to preview).
- **Sync code (dormant):** `build/price-sync/` holds `collect.js`, `sync.py` (with safety checks), `qc_cart.js`, `qc_report.py`, `run_daily.sh` and `clear_prices.py`.
  - The Google price would equal the page "From" price: setting price + `round(cheapest lab diamond × Shopify.currency.rate × diamond-app factor × 100)`.
  - A full run takes about 35 minutes.

## Ring ads and pages use the full "from" price (LIVE since 30 Dec 2026, owner approved)
Replaces the 20 Dec "option B" (setting price in the ads).
- **Price everywhere** = setting price + cheapest lab diamond for the shape. Page, hidden search-engine data and Google feed come from the same readings.
- **Theme** (live `208720036171`): new `snippets/as-ring-structured-data.liquid`, one line in `sections/main-product.liquid`, the `og:price` part of `snippets/meta-tags.liquid`. Applied with `build/theme-hidden-price/apply.py`, which edits the theme's current files. If the live theme is replaced, run it on the new theme too, or the hidden price falls back to the setting price and Google will see a mismatch. Theme copy used for testing: `216363368779`.
- **Diamond prices:** shop metafield `andersson.ring_diamond_from` (json, cents per currency and shape).
- **Google feed:** supplemental source `10805778141`, all 22 country/language feeds, 65,758 ring items: price, title ("Förlovningsring med oval labbodlad diamant, 14K gult guld – ...") and description (`build/price-sync/titles.py`). Labels and product types unchanged, so the bids are too.
- **Daily update:** `build/price-sync/run_daily.sh <workdir>`; the last line must be `DAILY UPDATE OK`. Price moves under 0.3% are not rewritten in the feed.
- **Railway (LIVE since 30 Dec, owner approved):** service `ring-price-sync-google` `729632f6-88ff-437c-a156-0bef44f84003` in the Andersson Stone project, cron `43 */3 * * *`, `build/price-sync/Dockerfile` + `job.sh` (two tries, exit 1 if both fail). Shopify login is referenced from `nivoda-diamonds`; the three `GOOGLE_ADS_*` logins are set on the service. First real run 30 Dec 11:14-11:26 UTC: OK (12 min). The service is pinned to one commit (connect-service-source with commitSha), because a variable change otherwise builds the repo default branch, which belongs to another chat; pin the new commit after changing the job. `TEST_FAILURE=1` = fail on purpose, prices untouched; 0 = normal. The old daily task in the chat (`trig_01Y6aemeH3zJqfRcqiZAjvKk`) is turned off. If the setting price is lower than its diamond, the job stops for all rings (safety check in `sync.py`).
- **To undo:** put back `{{ product | structured_data }}` in the theme and clear the feed prices (`clear_prices.py` clears prices only, and needs the old `collect.js` output; titles would need the old wording from `build/feed/`).
- **Google Ads 20-30 Dec, before the change:** 507 clicks, 2,964 kr, 3 add to carts, 0 sales. Bids and budgets unchanged.

## Bag text and card prices for rings (LIVE since 30 Dec)
- **Applied to live** `208720036171` on 30 Dec; test copy: `216422056267` "Bag text and card prices (Claude) - test", from live on 30 Dec. Apply to live with `build/theme-bag-cards/apply.py <theme> <backup dir>` (edits the current files in place).
- **Bag, bag popup, cart page:** rings show the ring's own name, metal, diamond and size in the visitor's language instead of "Completed Ring (Europe Size ..)" (`snippets/as-cart-ring.liquid`, finds the ring through `_detail_page_url` + `_as_item`).
- **Checkout and order:** the visible ring details are translated in `as-ring.js`; English originals are kept as hidden properties `_Setting` (handle), `_Variant`, `_Diamond`. The line title "Completed Ring ..." and the two items under it come from the diamond app and stay English until the shop's own diamond service is live.
- **Cards:** `snippets/price.liquid` adds the cheapest lab diamond (`snippets/as-ring-from.liquid`, metafield `andersson.ring_diamond_from`) for the variant the ring page opens with; whole units where the currency shows no decimals. Sorting and the price filter in collections still use the setting price (Shopify).
- **QC:** 17 rings x SE/DE/GB/US: card = page; bag to checkout in SE and DE; earring lines unchanged.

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

## Diamond API service (replaces the supplier's Shopify app) – built on STAGING 20 Dec, live shop untouched
* **Rule (from the theme snippet): the supplier's name must never appear on the storefront, not even in page source.** Service domain, SKUs, tags, image hosts, asset comments and the test theme's name are all neutral. Check any change for it.
* Railway project **Andersson Stone** (`7b2e46ca-bba3-485d-96e6-3541d399e5c0`): services `andersson-stone` (tracking) and `nivoda-diamonds` (`5a88adc6-1faa-4bce-bd41-c8cceace73c2`), public domain **https://as-diamonds.up.railway.app**. Code: `andersson-stone/nivoda-diamonds/` (README there). Deploys on push to `claude/kind-mayer-5ozhf3` (watch path `andersson-stone/nivoda-diamonds/**`). Admin key is in the service's Railway variables (ADMIN_KEY). Test search page: `/try?key=<ADMIN_KEY>`.
* Deploy-branch issue: the service once followed another chat's branch (sharp-franklin) and a variable-change deploy failed. Fixed 20 Dec by reconnecting the source to `claude/kind-mayer-5ozhf3`; if a deploy builds the wrong branch again, redeploy with this branch's commit SHA and reconnect the source.
* Speed (20 Dec, owner said loading was much slower than the app): fresh supplier searches take 1–8 s, so the service now keeps the 120 default ring-page searches (10 shapes × lab/natural × All + 5 carat buttons) ready and refreshes them every 10 min in the background (`src/warm.js`); other customer searches are learned and kept ready for 3 days. Answers 0.1–0.4 s (app: about 0.7 s). After a restart all 120 are ready within about 2 min (`/health?key=…` shows `searches.ready`). If the theme's carat range, carat buttons or colour/clarity/certificate settings change, update `ringPageQueries()` in `src/server.js` to match.
* **Orders = HOLD, not buy (owner decided 20 Dec).** Paid order → the stone is put on hold at the supplier (about 1–2 days; test: placed Sun 20:25 UTC, ended Tue 10:00 UTC). Shopify order gets tag `diamond-on-hold` + a note (stone, cert, hold end, "buy it on the supplier portal with delivery to the Hong Kong office"). Owner reviews (fraud check etc.) and buys on the portal. Seller refuses holds (about 13–25% of stock) → tag `diamond-buy-now` + note (still available, buy soon). Hold failed (sold) → `diamond-hold-failed`. Direct purchase kept behind `NIVODA_ORDER_MODE=buy` (off). Later idea (owner liked it): auto-buy low-risk orders, hold the rest. Open: whether to show only stones whose seller accepts holds (filter `accept_holds:true`).
* Compare-view mock-up (table + side-by-side 360) was tried 20 Dec and rejected by the owner: the grid picker stays.
* Pictures (20 Dec, owner: "only show diamonds with video or image"): the service checks each stone's 360 frame (else its still photo) once and leaves out stones with neither (`src/media.js`); it pages on through the supplier to fill 20 and returns `next_offset`/`done`, which the page uses. The live app shows no broken pictures (re-checked 20 Dec: 0 refused; an earlier claim of 12 broken was my counting error: lazy pictures not yet loaded). The supplier's staging stock has many stones with no pictures, which the check now hides.
* Deploys: pushes did NOT start a deploy twice on 20 Dec (6da0519, f971a3b); reconnecting the source (`connect-service-source`, branch `claude/kind-mayer-5ozhf3`) deployed it. Check after each push that the new commit is live.
* Runs against the supplier's **staging** system (public sample login). Shopify credentials on Railway (owner approved 20 Dec). `orders/paid` webhook registered 20 Dec → `/webhooks/orders-paid` (signed check verified; forged → 401).
* Flow: ring page searches `/diamonds` → on add, `/cart-line` re-checks the stone and returns a variant of the one hidden **Centre diamond** product (`centre-diamond`, SKU `AS-STONE-<id>`, seo.hidden, Online Store only) → bag = setting + stone, shown as one ring → `orders/paid` → supplier `create_order` once per stone, to `NIVODA_DESTINATION_ID` (Hong Kong office; production refuses to order without it), reference = Shopify order number. State on the order: metafield `nivoda.orders`, tags `nivoda-ordered`/`nivoda-failed`. Reconcile every 6 h, unbought stone variants deleted after 30 days.
* Markups: owner's "By price" brackets in `src/pricing.js`, smoothed between bracket midpoints (owner asked 20 Dec) so a dearer stone never shows a lower price (about ±7% lab / ±12% natural near boundaries, average about -0.6%). The "Diamonds And Gemstones" tab is not used. In production compare with the supplier's `markup_price`.
* **Test theme 215673340235 "Ring – diamond API (Claude) – test"** (copy of 215665836363 + API): ring page reads the service directly; bag shows setting + diamond as one line ("Centre diamond: …", no quantity box, count 1, remove takes both; stray halves are tidied); "sold out" message if the stone went meanwhile; adds/removes retry briefly if Shopify answers 429 (busy). QC 20 Dec, 10 markets (DE SE DK CH NO GB US CA AU NZ) + phone: From = page = button = bag = checkout, second press opens bag, remove empties it, no supplier name in page or requests. Copies of changed files: `andersson-stone/theme-api-test/`.
* Cleanup 20 Dec: app-made "Completed Ring" products – 43 deleted (none in orders), 3 kept (2026-12-10, two from 2026-12-18); weekly cleanup task deleted (owner asked). After switching, delete the 3 kept ones.
* Still to do: owner tests theme 215673340235 (a full test purchase places a supplier order on staging only); production keys from the supplier once their review is done; HK location id (`/admin/locations`) → `NIVODA_DESTINATION_ID`; publish theme; cancel the $200 app (copy app-owned `nivoda` caratsMin/Max metafields first if uninstalling).
