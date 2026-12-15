# Private order tracking for Shopify stores

Customers follow their parcel on Shopify's own order status page and get Shopify's "out for delivery"
and "delivered" emails, without ever seeing the carrier's tracking number or route.

## How to fulfil an order
1. Shopify admin → the order → **Mark as fulfilled**. Leave Shopify's tracking number field **empty**
   (the Shop app reads that field).
2. On the order, under **Metafields**, fill in **Tracking number (private)**. **Carrier (private)** is
   optional; leave it empty to let 17TRACK detect it.

Every 30 minutes `tracker.py` registers new numbers with 17TRACK and posts each new status
(in transit, out for delivery, delivered, delayed...) to the order as a Shopify fulfilment event.
Progress is stored on the order in `private_shipping.registered` and `private_shipping.last_status`.

## Railway
Project `private-tracking`, deployed from branch `private-tracking` of this repo, run as a cron job.
One service per store (e.g. `andersson-stone`), all running this same code with their own variables.
The order fields "Tracking number (private)" and "Carrier (private)" (namespace `private_shipping`)
need to be created once in each store.
Variables per service: `SHOPIFY_STORE`, `SHOPIFY_CLIENT_ID`, `SHOPIFY_CLIENT_SECRET`, `TRACK17_KEY`,
optional `LOOKBACK_DAYS` (default 90) and `DRY_RUN=1` (log only).
