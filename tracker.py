#!/usr/bin/env python3
"""Private order tracking for Shopify stores (one Railway service per store, same code).

Runs on a schedule (Railway cron). For every fulfilled order that has a private tracking number in the
order metafield private_shipping.tracking_number it:
  1. registers the number with 17TRACK once,
  2. reads the latest carrier status from 17TRACK,
  3. posts a neutral status (in transit, out for delivery, delivered, ...) to the Shopify fulfilment as a
     fulfilment event, once per status change.

The customer only ever sees Shopify's own status steps on the order status page and in Shopify's
shipping update emails: never the carrier's tracking number, route or place names.

Environment:
  SHOPIFY_STORE            e.g. tdngxf-ev.myshopify.com
  SHOPIFY_CLIENT_ID        Admin API app credentials (client credentials grant)
  SHOPIFY_CLIENT_SECRET
  TRACK17_KEY              17TRACK API key
  LOOKBACK_DAYS            orders created in the last N days are checked (default 90)
  DRY_RUN                  "1" = log only, change nothing
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

STORE = os.environ["SHOPIFY_STORE"]
API = f"https://{STORE}/admin/api/2026-10/graphql.json"
T17 = "https://api.17track.net/track/v2.2"
NS = "private_shipping"
DRY = os.environ.get("DRY_RUN") == "1"
LOOKBACK = int(os.environ.get("LOOKBACK_DAYS", "90"))

# 17TRACK main status -> Shopify fulfilment event status (None = don't post)
STATUS = {
    "NotFound": None,
    "InfoReceived": None,
    "InTransit": "IN_TRANSIT",
    "AvailableForPickup": "READY_FOR_PICKUP",
    "OutForDelivery": "OUT_FOR_DELIVERY",
    "DeliveryFailure": "ATTEMPTED_DELIVERY",
    "Delivered": "DELIVERED",
    "Exception": "DELAYED",
    "Expired": None,
}
ORDER = ["IN_TRANSIT", "DELAYED", "READY_FOR_PICKUP", "OUT_FOR_DELIVERY", "ATTEMPTED_DELIVERY", "DELIVERED"]


def log(*a):
    print(datetime.now(timezone.utc).strftime("%H:%M:%S"), *a, flush=True)


def http(url, body, headers):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
    for attempt in range(4):
        try:
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < 3:
                time.sleep(2 ** attempt * 2); continue
            raise


def shopify_token():
    data = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": os.environ["SHOPIFY_CLIENT_ID"],
                                   "client_secret": os.environ["SHOPIFY_CLIENT_SECRET"]}).encode()
    return json.load(urllib.request.urlopen(f"https://{STORE}/admin/oauth/access_token", data, timeout=60))["access_token"]


TOKEN = None
TOKEN_AT = 0.0


def gql(q, v=None):
    global TOKEN, TOKEN_AT
    if not TOKEN or time.time() - TOKEN_AT > 12 * 3600:  # tokens last 24 h; the web service runs for days
        TOKEN, TOKEN_AT = shopify_token(), time.time()
    for attempt in range(5):
        r = http(API, {"query": q, "variables": v or {}}, {"X-Shopify-Access-Token": TOKEN})
        if "errors" in r and "THROTTLED" in json.dumps(r["errors"]):
            time.sleep(3); continue
        if "errors" in r:
            raise RuntimeError(r["errors"])
        return r["data"]


def t17(path, body):
    r = http(f"{T17}/{path}", body, {"17token": os.environ["TRACK17_KEY"]})
    if r.get("code") != 0:
        raise RuntimeError(f"17TRACK {path}: {r}")
    return r["data"]


ORDERS_Q = """query($q:String,$c:String){orders(first:50,after:$c,query:$q,sortKey:CREATED_AT,reverse:true){
 pageInfo{hasNextPage endCursor}
 nodes{id name
  number:metafield(namespace:"%s",key:"tracking_number"){value}
  registered:metafield(namespace:"%s",key:"registered"){value}
  posted:metafield(namespace:"%s",key:"last_status"){value}
  fulfillments(first:10){id status createdAt}}}}""" % (NS, NS, NS)


def orders_to_track():
    since = (datetime.now(timezone.utc) - timedelta(days=LOOKBACK)).strftime("%Y-%m-%d")
    q = f"created_at:>={since} AND (fulfillment_status:shipped OR fulfillment_status:partial)"
    c, out = None, []
    while True:
        d = gql(ORDERS_Q, {"q": q, "c": c})["orders"]
        for o in d["nodes"]:
            num = (o["number"] or {}).get("value", "").strip().replace(" ", "")
            if not num:
                continue
            ful = [f for f in o["fulfillments"] if f["status"] == "SUCCESS"]
            if not ful:
                continue
            posted = (o["posted"] or {}).get("value") or ""
            p_num, _, p_status = posted.partition(":")
            if p_num == num and p_status == "DELIVERED":
                continue
            out.append({"id": o["id"], "name": o["name"], "number": num,
                        "registered": (o["registered"] or {}).get("value") == num,
                        "posted": p_status if p_num == num else "",
                        "fulfillment": sorted(ful, key=lambda f: f["createdAt"])[-1]["id"]})
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def set_fields(order_id, fields):
    if DRY:
        return
    mf = [{"ownerId": order_id, "namespace": NS, "key": k, "type": "single_line_text_field", "value": v}
          for k, v in fields.items()]
    e = gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}",
            {"m": mf})["metafieldsSet"]["userErrors"]
    if e:
        raise RuntimeError(e)


def register(orders):
    todo = [o for o in orders if not o["registered"]]
    for i in range(0, len(todo), 40):
        batch = todo[i:i + 40]
        # 17TRACK detects the carrier from the number
        body = [{"number": o["number"]} for o in batch]
        if DRY:
            log("would register", [o["name"] for o in batch]); continue
        d = t17("register", body)
        ok = {a["number"] for a in d.get("accepted", [])}
        # -18019901 = already registered: fine
        ok |= {r["number"] for r in d.get("rejected", []) if r.get("error", {}).get("code") == -18019901}
        for r in d.get("rejected", []):
            if r["number"] not in ok:
                log("17TRACK rejected", r["number"][-4:], r.get("error"))
        for o in batch:
            if o["number"] in ok:
                set_fields(o["id"], {"registered": o["number"]}); o["registered"] = True
                log(o["name"], "registered")


def update(orders):
    reg = [o for o in orders if o["registered"]]
    for i in range(0, len(reg), 40):
        batch = reg[i:i + 40]
        d = t17("gettrackinfo", [{"number": o["number"]} for o in batch])
        info = {a["number"]: a.get("track_info") or {} for a in d.get("accepted", [])}
        for o in batch:
            ti = info.get(o["number"]) or {}
            main = (ti.get("latest_status") or {}).get("status")
            new = STATUS.get(main)
            if not new or new == o["posted"]:
                continue
            # don't step backwards (e.g. a late "in transit" scan after "out for delivery"), except to delivered
            if o["posted"] in ORDER and new != "DELIVERED" and ORDER.index(new) < ORDER.index(o["posted"]) \
                    and new not in ("DELAYED", "ATTEMPTED_DELIVERY"):
                continue
            ev = ti.get("latest_event") or {}
            when = ev.get("time_utc") or ev.get("time_iso") or datetime.now(timezone.utc).isoformat()
            log(o["name"], o["posted"] or "-", "->", new, "(dry run)" if DRY else "")
            if DRY:
                continue
            e = {"fulfillmentId": o["fulfillment"], "status": new, "happenedAt": when}
            # the carrier's expected delivery date, when it gives one (shown on the tracking page)
            eta = ((ti.get("time_metrics") or {}).get("estimated_delivery_date") or {}).get("to")
            if eta and new != "DELIVERED":
                e["estimatedDeliveryAt"] = eta
            r = gql("""mutation($e:FulfillmentEventInput!){fulfillmentEventCreate(fulfillmentEvent:$e){
                        fulfillmentEvent{id} userErrors{field message}}}""", {"e": e})
            err = r["fulfillmentEventCreate"]["userErrors"]
            if err:
                log(o["name"], "event error", err); continue
            set_fields(o["id"], {"last_status": f"{o['number']}:{new}"})


def main():
    try:  # also verifies the 17TRACK key on every run
        q = t17("getquota", {})
        log(f"17TRACK quota: {q.get('quota_remain')} of {q.get('quota_total')} left")
    except Exception as e:
        log("17TRACK key check failed:", repr(e))
    orders = orders_to_track()
    log(f"{len(orders)} orders with a private tracking number to follow" + (" (DRY RUN)" if DRY else ""))
    if orders:
        register(orders)
        update(orders)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # keep the error in Railway's logs, exit non-zero
        log("ERROR", repr(e)); sys.exit(1)
