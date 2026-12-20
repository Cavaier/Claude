# nivoda-diamonds

Railway service (project **Andersson Stone**) that replaces the Nivoda Shopify app.
Nivoda supplies only the loose centre stone; settings come from our factory in China.

## What it does
| Route | |
|---|---|
| `GET /health` | `{ok:true}`; with `?key=ADMIN_KEY` also env, shop connected, ordering on, HK destination set |
| `GET /diamonds?lab=1&shape=ROUND,OVAL&carat_min&carat_max&color=D,E&clarity=VS1&cut=EX&cert=IGI&image=1&video=1&sort=price&dir=asc&limit=24&offset=0` | search (retail prices only; our cost is never sent to the browser) |
| `GET /diamonds/<id>` | one stone, live availability |
| `POST /cart-line {diamond_id}` | checks the stone is available, then returns the Shopify `variant_id` of that stone on the single hidden **Centre diamond** product (created/reused per stone, price in EUR). The page adds it to the cart next to the setting. |
| `POST /webhooks/orders-paid` | Shopify webhook (HMAC-checked). For each `AS-STONE-<id>` line in a **paid** order it calls Nivoda `create_order` once, delivered to `NIVODA_DESTINATION_ID` (Hong Kong office), with the Shopify order number as reference. |
| `GET /admin/locations` | your Nivoda delivery addresses (to find the HK office id) |
| `POST /admin/reconcile?days=14` | re-check recent paid orders (also runs every 6 h) |
| `POST /admin/cleanup?days=30&dry=1` | delete stone variants older than 30 days that are in no order (also runs daily) |
| `GET /admin/nivoda-order/<id>` | read a Nivoda order |

Admin routes need header `x-admin-key: $ADMIN_KEY`.

## Supplier name stays hidden
The storefront must never show the supplier's name, not even in page source or cart JSON: the service lives at `as-diamonds.up.railway.app`, SKUs are `AS-STONE-<id>`, the supplier's own image/PDF hosts are dropped from responses, `/health` is bare without the admin key and `/try` needs `?key=ADMIN_KEY`.

## Order safety
* No hold before payment; the stone is re-checked when added to the bag and ordered the moment Shopify marks the order paid.
* State lives on the Shopify order: metafield `nivoda.orders` = `{stone id: Nivoda order id}`, tag `nivoda-ordered` (or `nivoda-failed` + alert). Saved after each stone, so retries never double-order.
* In production, nothing is ordered unless `NIVODA_DESTINATION_ID` is set.
* Missed webhooks are picked up by the 6-hourly reconcile.

## Variables
| | |
|---|---|
| `NIVODA_ENV` | `staging` (default) or `production` |
| `NIVODA_USERNAME`, `NIVODA_PASSWORD` | API login (staging test login is Nivoda's public sample account) |
| `NIVODA_DESTINATION_ID` | Hong Kong office location id |
| `NIVODA_ORDERING_ENABLED` | `true` to place orders |
| `SHOPIFY_CLIENT_ID`, `SHOPIFY_CLIENT_SECRET` | Andersson Stone app (client credentials); secret also verifies webhooks |
| `MARKUPS_JSON` | e.g. `{"lab":[[300,2.3],[null,2.0]],"natural":[[null,1.5]]}` — `[up to USD cost, multiplier]` |
| `ADMIN_KEY`, `ALERT_WEBHOOK_URL`, `ALLOWED_ORIGINS` | optional |

Pricing: retail USD = Nivoda price × bracket multiplier, rounded; shop price EUR = round(USD × rates.USD / rates.EUR) using Shopify's `currencies.js`, the same formula the ring page uses.

## Test
`npm test` (unit) · `node scripts/e2e-staging.mjs` (fake Shopify + real Nivoda staging; places one staging order).
