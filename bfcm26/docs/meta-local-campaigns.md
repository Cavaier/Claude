# Meta country campaigns (Eli, Dec 28)

- **Attribution: standard, 7-day click + 1-day engaged view, no 1-day view (Eli, Jan 1, 2027; replaces the older "always Incremental" rule).** On every ad set in Cavaier SE, FI, NO, PL and NLB: `attribution_spec: [{CLICK_THROUGH, 7}, {ENGAGED_VIDEO_VIEW, 1}]` and `is_incremental_attribution_enabled: false`. Read it back after creating. Since Jan 1, 2027 this also covers every NEW campaign in Cavaier - EU and Cavaier - US (existing ones there stay as they are).
- **Links always use the country's own domain**, never cavaier.com:

| Campaign name | Ad account | Pixel | Country | Domain |
|---|---|---|---|---|
| 🇸🇪 TCPA \| Adv+ \| Sweden | `act_454061928942744` | `1626952465379610` | SE | cavaier.se |
| 🇳🇴 TCPA \| Adv+ \| Norway | `act_695088561182403` | `1139192245071609` | NO | cavaier.no |
| 🇫🇮 TCPA \| Adv+ \| Finland | `act_241111826` (Los Angeles time; Eli may replace it) | `1475638654542038` | FI | cavaier.fi |
| 🇵🇱 TCPA \| Adv+ \| Poland | `act_1585114409343909` | `1020892391066229` (not the Andersson Stone pixel) | PL | cavaier.pl |
| 🇳🇱 TCPA \| Adv+ \| Netherlands | `act_227440543146690` | `4191841874390859` | NL | cavaier.nl |
| 🇧🇪 TCPA \| Adv+ \| Belgium | `act_227440543146690` | `4191841874390859` | BE, **Flanders region only, Dutch ads only** (Eli, Dec 28) | cavaier.be |

- Other settings (not budget or attribution) copy campaign ⚫BF26 (`120250036004480617`) in Cavaier - EU. Create everything paused, read it back, then switch it on once Eli has said go. No Black Friday copy or offer.
- **Starting budget: 1,000 SEK a day per campaign, always one shared campaign-level budget, never per ad set** (Eli, Dec 28), 6,000 SEK a day across all six. Cost cap 500 SEK.

## Launched: W505 + M550, start 29 Dec 2026 00:00 Swedish time

| Country | Campaign | Women's ad set (W505) | Men's ad set (M550) |
|---|---|---|---|
| SE | `120257561119650242` | `120257561120920242` | `120257561182310242` |
| NO | `120252552402110593` | `120252552407400593` | `120252552407630593` |
| FI | `52625963155227` | `52625963360027` | `52625963372427` |
| PL | `120255514111570184` | `120255514121320184` | `120255514121690184` |
| NL | `120252673701800103` | `120252673709190103` | `120252673710080103` |
| BE | `120252673702030103` | `120252673710400103` | `120252673711060103` |

- 6 ads per ad set, named `W505C1-SE` and so on (72 in all). C1-C3 are localized; C4-C6 are logo-only films shared by every country.
- **Only share a video or cover between countries when the logo is its only text** (Eli, Dec 28).
- How it was built (`bfcm26/evergreen-local/src/meta_specs.py` writes the ad definitions):
  - All 12 ads of a country go in one `POST act_X/asyncadrequestsets` with `ad_specs`.
  - A video uploaded to one account works in ads in the others. Images are copied with `POST act_X/adimages` and `copy_from {source_account_id, hash}`.
  - Set `dsa_beneficiary` and `dsa_payor` to Cavaier AB (Norway does not keep them).
- **Shop always off (Eli, Dec 28):** Meta switches the Shop destination on by itself. Put `"destination_spec": {"destination_type": "WEBSITE_AND_SHOP_OPT_OUT"}` in every creative and read it back. An existing ad needs a full new creative: sending `creative_id` plus `destination_spec` returns success but changes nothing.
- **Finland paused (Eli, Dec 28):** campaign `52625963155227` was paused before its start because `act_241111826` runs on Los Angeles time. Eli creates a new account (SEK, Europe/Stockholm); rebuild the 12 FI ads there paused and get Eli's go before switching on. Don't switch the old one on again without asking. The Axel user cannot create ad accounts.
- **Budget change (Eli, Dec 29):** Norway raised from 1,000 to 3,000 kr/day after 2 orders from W505C3-NO on day one. The other live campaigns stay at 1,000 kr/day.

## Added Dec 31, 2026: W506 + M551 (TOF films, live)

New ad sets inside the same campaigns, same settings as W505/M550 (incremental attribution, Shop off). 30 ads, all active. Not in FI, EU or US.

| Country | W506 | M551 |
|---|---|---|
| SE | 120257588674970242 | 120257588675210242 |
| NO | 120252588474080593 | 120252588474300593 |
| PL | 120255549445400184 | 120255549445600184 |
| NL | 120252702007020103 | 120252702007260103 |
| BE | 120252702007500103 | 120252702007690103 |

- Specs: `python3 bfcm26/local-batches/src/tof/specs.py bfcm26/local-batches/src/tof/W506-M551.json`, one `asyncadrequestsets` call per country. Videos uploaded once work in every account; covers are copied with `adimages` `copy_from`.

## Added Dec 31, 2026: W507, W508, M552, M553 (TOF films, live)

60 ads in the same campaigns, same settings. Not in FI, EU or US.

| Country | W507 | W508 | M552 | M553 |
|---|---|---|---|---|
| SE | 120257588800700242 | 120257588800960242 | 120257588801090242 | 120257588801330242 |
| NO | 120252588725680593 | 120252588725920593 | 120252588726170593 | 120252588726380593 |
| PL | 120255549580350184 | 120255549580530184 | 120255549580750184 | 120255549580940184 |
| NL | 120252702110680103 | 120252702110930103 | 120252702111170103 | 120252702111490103 |
| BE | 120252702111780103 | 120252702112050103 | 120252702112320103 | 120252702112560103 |

- Specs: `specs.py W507-M553.json` (same folder).
- W506C2, W506C3 and M551C3 got new sound the same day (music lasts to the end). A live ad is changed with `POST <ad id>` and a full new `creative`; it keeps its id and stays switched on, and goes through review again.
- **Music offsets:** `w-s13-tof` starts at 0 s, `m-s3-silver` at 3 s; later starts go silent before the film ends.
- Many calls to one account in a row hit a rate limit (code 17): do the other countries first, then retry.

## CURRENT campaigns: rebuilt Jan 1, 2027, start 2 Jan 2027 00:00 Swedish time

Eli asked for a rebuild with standard attribution and **exactly the same campaign names** (never add a suffix). The campaigns in the sections above were switched off first (campaign level, Jan 1 about 14:30) and stay off as history. Use these ids from now on:

| Country | Campaign | Budget/day | W505 | M550 | W506 | M551 | W507 | W508 | M552 | M553 |
|---|---|---|---|---|---|---|---|---|---|---|
| SE | 120257601279190242 | 1,000 | 120257601286380242 | 120257601286740242 | 120257601286990242 | 120257601287320242 | 120257601287580242 | 120257601287730242 | 120257601287970242 | 120257601288110242 |
| NO | 120252605094730593 | 3,000 | 120252605131890593 | 120252605132430593 | 120252605132790593 | 120252605133350593 | 120252605133830593 | 120252605134290593 | 120252605134610593 | 120252605134890593 |
| PL | 120255566426840184 | 1,000 | 120255566469800184 | 120255566470050184 | 120255566470240184 | 120255566470430184 | 120255566470640184 | 120255566470850184 | 120255566471120184 | 120255566471350184 |
| NL | 120252725703350103 | 1,000 | 120252725716260103 | 120252725716490103 | 120252725716670103 | 120252725716850103 | 120252725717110103 | 120252725717350103 | 120252725717820103 | 120252725718040103 |
| BE | 120252725703470103 | 1,000 | 120252725704150103 | 120252725718270103 | 120252725718480103 | 120252725718730103 | 120252725718930103 | 120252725719150103 | 120252725719440103 | 120252725719650103 |

- 30 ads per country (150), same names. Each ad reuses the old ad's creative with `creative: {creative_id}` in `asyncadrequestsets`, so likes, comments, links, Shop opt-out and UTM tags carry over.
- W508C3-NL was already off in the old campaign (not by Claude), so it is off here too.
- **Always set `"destination_type": "WEBSITE"` on the ad set.** Without it Meta saves it as UNDEFINED and Ads Manager shows "Purchase (website and in-app)" instead of "Website purchase". The first rebuild on Jan 1 missed it; those five campaigns never ran and were deleted, and the ids above are the second, correct build.
- Before building many ad sets, make one and compare every field with the original ad set.
- **Cost cap, all new campaigns (Eli, Jan 1, 2027):** 500 kr in the SEK accounts (`bid_amount` 50000), $50 in the US account (`bid_amount` 5000).
- EU account `act_2839236759622727` and US account `act_2019225751883422` (USD, New York time) share pixel `834945237778661`. Old EU ad sets target SE, NO, PL, NL and BE too, so a new EU campaign would overlap the country campaigns unless those are excluded (ask Eli).

## EU and US campaigns (created Jan 1, 2027, PAUSED)

| Campaign | Account | Id | Budget/day | Cost cap | Ad set start zone |
|---|---|---|---|---|---|
| 🇪🇺 TCPA \| Adv+ \| Europe | `act_2839236759622727` | `120251071749940617` | 5,000 kr | 500 kr | Stockholm |
| 🇺🇸 TCPA \| Adv+ \| US | `act_2019225751883422` | `120256955109120496` | $500 | $50 | New York |

- **All 30 weekly batches go to every country: EU, US, SE, NO, PL, NL, BE (Eli, Jan 1, 2027).** Finland is inactive: ignore it.
- EU ad sets, confirmed by Eli: the countries of ⚫ BF26 \| CBO (`120250500819030617`) minus SE, NO, PL, NL and BE: MO, IE, IT, JE, JP, IM, GG, MX, NZ, CA, SG, KR, ES, CH, AE, GB, IL, FI, DK, GR, AU, CL, PE, AT, KW, HK, HR, PT, LU, BG, CZ, SI, CO, IS, SK, LT, HU, CY, RO, QA, FR, BH, DE, MT, OM, EE, LV.
- Same ad set template as the country campaigns (website destination, 7-day click + 1-day engaged view), pixel `834945237778661`.
- **Check `destination_spec` on every ad, not one per account.** On Jan 1 W505C1-SE and all 12 PL ads in W505/M550 had no Shop opt-out (Meta had dropped it on the originals too, and reusing `creative_id` copied the gap). Fixed with new creatives on the rebuilt ads.
- **Never create a campaign without an ad set.** Website is an ad set setting, so an empty campaign shows "website and in-app" in Ads Manager. The first empty EU and US shells were deleted for this. The new ones hold one paused ad set each, ready for M555: EU `120251071759900617`, US `120256955114520496`.
- EU ad sets also need `regional_regulated_categories: ["SINGAPORE_UNIVERSAL","AUSTRALIA_UNIVERSAL"]` and `regional_regulation_identities` with id `848030894585650` for `singapore_universal_beneficiary`, `singapore_universal_payer`, `universal_beneficiary` and `universal_payer` (copied from ⚫ BF26 | CBO).
