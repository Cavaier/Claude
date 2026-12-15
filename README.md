# Private order tracking for Shopify stores

Customers follow their parcel on Shopify's own order status page and get Shopify's "out for delivery"
and "delivered" emails, without ever seeing the carrier's tracking number or route.

## How to fulfil an order
1. Shopify admin → the order → **Mark as fulfilled**. Leave Shopify's tracking number field **empty**
   (the Shop app reads that field).
2. On the order, under **Metafields**, fill in **Tracking number (private)**. 17TRACK detects the carrier
   from the number.

`server.py` runs all the time. Every 30 minutes it runs `tracker.py`, which registers new numbers with 17TRACK and posts each new status
(in transit, out for delivery, delivered, delayed...) to the order as a Shopify fulfilment event.
Progress is stored on the order in `private_shipping.registered` and `private_shipping.last_status`.

## Railway
Project `order-tracking`, deployed from branch `order-tracking` of this repo, as an always-on web service
with a public domain.
One service per store (e.g. `andersson-stone`), all running this same code with their own variables.
The order field "Tracking number (private)" (`private_shipping.tracking_number`) needs to be created
once in each store.
Variables per service: `SHOPIFY_STORE`, `SHOPIFY_CLIENT_ID`, `SHOPIFY_CLIENT_SECRET`, `TRACK17_KEY`,
optional `LOOKBACK_DAYS` (default 90) and `DRY_RUN=1` (log only).

## Tracking page lookup
The store's "Track your order" page calls `POST /lookup` with the order number and email address.
It answers only when the email matches the order, and returns the order's progress, the piece, the
delivery city and country, the order total and the documents, never the carrier, tracking number,
route or full address. Limits: 8 tries per visitor per 10 minutes, 300 per hour in total.
Only the store's own domains may call it (plus `ALLOWED_ORIGINS`, comma-separated).

### Documents
Order metafields in namespace `order_documents` (Orders → the order → Metafields):
**Diamond certificates** (`certificates`) and **Jewellery report card** (`jewellery_report`, the report for
the finished piece), each one or more files. Upload a PDF or image there and it appears as a download on
the tracking page.
