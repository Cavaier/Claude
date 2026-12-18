# Cavaier order tracking (our own, replaces Track123)

Customers get only Shopify's own Cavaier-design emails (shipping confirmation, out for delivery, delivered, in
their language) and follow their parcel on our own tracking page, `cavaier.com/pages/track`. They never see
the carrier, the tracking number's route, or 17TRACK / Track123.

Same idea and code base as the Andersson Stone tracker (`astone-tracking`), adapted for Cavaier:

| | Andersson Stone | Cavaier |
|---|---|---|
| Tracking number | private order metafield, typed by staff | Shopify's own tracking field, written by the fulfilment app (SIHI in EU, FFOrder in US) |
| Shipments per order | one | one or more (each fulfilment followed on its own) |
| Tracking page | order number + email | order number + email, or a signed link from the emails (`?o=66505&t=…`) |
| Languages | English | all store languages (en, sv, da, nb, fi, de, nl, fr, es, it, pl, pt, ar, he, ja, zh, th, id) |
| Tracking links | none | optional: each fulfilment's link is pointed at our page (`REWRITE_LINKS=1`) |

## How it works
`server.py` runs all the time. Every 30 minutes it runs `tracker.py`, which for every shipped order of the last
60 days:
1. registers each new tracking number with 17TRACK once (this is the only thing that costs: 1 quota per number;
   17TRACK detects the carrier: Wanb, 4PX, YunExpress, …),
2. reads its status from 17TRACK (free),
3. posts each new status (in transit, out for delivery, delivered, delayed, …) to the Shopify fulfilment as a
   fulfilment event. Shopify then sends its own "Out for delivery" and "Delivered" emails.
   A status Shopify already shows (posted by Track123 before the switch) is not posted again, so nobody gets
   the same email twice.

Progress is stored on the order in the metafield `cavaier_tracking.state` (json, one entry per fulfilment).

`DRY_RUN=1` is shadow mode: it reads Shopify and 17TRACK and registers numbers, but writes **nothing** to
Shopify. What it would have posted is shown on `GET /status` (header `X-Admin-Token`), to compare with Track123.

## Railway
Project `cavaier-tracking`, one service per store, all running this folder (root directory
`cavaier-tracking`):

| Service | Store | Tracking page |
|---|---|---|
| `cavaier-eu` | cavaierwatch.myshopify.com | https://cavaier.com/pages/track |
| `cavaier-us` | d3d79e.myshopify.com | https://us.cavaier.com/pages/track |

The five new stores (SE, FI, NO, PL, NLB) get a service each when they launch.

Variables per service:
- `SHOPIFY_STORE`, `SHOPIFY_CLIENT_ID`, `SHOPIFY_CLIENT_SECRET` (the store's admin app; needs `read_orders`,
  `write_orders` (metafields), `read_fulfillments`, `write_fulfillments`, `write_merchant_managed_fulfillment_orders`,
  `write_third_party_fulfillment_orders`)
- `TRACK17_KEY` (one 17TRACK account for all stores, so the quota is shared)
- `TRACK_PAGE_URL`, `LINK_SECRET` (random, 32+ characters; the same value goes in the email templates),
  `ADMIN_TOKEN` (random, 32+ characters, for `/status`)
- `DRY_RUN=1` until the switch-over, `REWRITE_LINKS=1` from the switch-over
- optional: `LOOKBACK_DAYS` (60), `SYNC_MINUTES` (30), `MAX_REGISTER` (cap new numbers per run while testing),
  `REGISTER=0` (never use quota), `ALLOWED_ORIGINS`

## Theme
Copy `theme/sections/cavaier-track-order.liquid` and `theme/templates/page.track.json` into each store's
theme, create a page "Track your order" with handle `track` and template `page.track`, and set the section's
"Tracking service URL" to the store's Railway service.

## Email templates (at the switch-over)
In the 8 Cavaier notification templates (and their translations) the tracking button points at
`{{ shop.url }}/apps/track` (Track123). Change it to the signed link:

```liquid
{%- capture track_url -%}{{ shop.url }}/pages/track?o={{ name | remove: '#' }}&t={{ name | remove: '#' | hmac_sha256: 'LINK_SECRET' | slice: 0, 24 }}{%- endcapture -%}
```

## Switch-over checklist
1. Shadow mode (`DRY_RUN=1`) runs for about a week next to Track123; compare `/status` with Track123 for a
   sample of orders, including Wanb, 4PX and YunExpress parcels.
2. Tracking page tested on a real order in several languages, on phone and desktop, from the signed link and by
   typing order number + email.
3. Track123: turn off "Send shipping tracking events to Shopify" (if it was on) and its tracking-link rewrite.
4. Railway: `DRY_RUN=0`, `REWRITE_LINKS=1`.
5. Email templates: new `track_url` (above), in all languages.
6. Watch one order go out for delivery and get delivered: Shopify timeline shows the events and the emails.
7. Uninstall Track123. Add a URL redirect `/apps/track` → `/pages/track` for links in emails already sent.

## Tests
`python3 -I test_tracker.py` (offline: Shopify and 17TRACK are faked).
