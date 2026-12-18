#!/usr/bin/env python3
"""Cavaier order tracking: 17TRACK -> Shopify fulfilment events (one Railway service per store, same code).

Every SYNC_MINUTES (server.py runs it) it goes through the store's shipped orders and, for every
fulfilment that has a tracking number (written by the fulfilment app: SIHI in EU, FFOrder in US):
  1. registers the number with 17TRACK once (17TRACK detects the carrier: Wanb, 4PX, YunExpress, ...),
  2. reads the latest status from 17TRACK (free after registration),
  3. posts a neutral status (in transit, out for delivery, delivered, ...) to the Shopify fulfilment as a
     fulfilment event, once per status change. Shopify then sends its own Cavaier-design
     "Out for delivery" and "Delivered" emails, in the customer's language,
  4. (REWRITE_LINKS=1) points the fulfilment's tracking link at our own tracking page, so the Shop app and
     the order status page never send customers to the carrier or 17TRACK.

Modes
  DRY_RUN=1   shadow mode: reads Shopify and 17TRACK, registers numbers with 17TRACK (unless REGISTER=0),
              but NEVER writes to Shopify. What it would have posted is kept in memory and shown on
              /status (server.py), so it can be compared with Track123 before switching over.

Environment
  SHOPIFY_STORE            cavaierwatch.myshopify.com / d3d79e.myshopify.com
  SHOPIFY_CLIENT_ID        Admin API app credentials (client credentials grant)
  SHOPIFY_CLIENT_SECRET
  TRACK17_KEY              17TRACK API key
  LOOKBACK_DAYS            orders created in the last N days are followed (default 60)
  DRY_RUN                  "1" = shadow mode (see above)
  REGISTER                 "0" = never register new numbers with 17TRACK (no quota used)
  MAX_REGISTER             at most N new registrations per run (default 0 = no limit)
  REWRITE_LINKS            "1" = set each fulfilment's tracking link to TRACK_PAGE_URL
  TRACK_PAGE_URL           e.g. https://cavaier.com/pages/track
  LINK_SECRET              secret for the signed links (?o=<order>&t=<token>), same value as in the theme
"""
import hashlib
import hmac
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from datetime import datetime, timedelta, timezone

STORE = os.environ.get("SHOPIFY_STORE", "")
API = f"https://{STORE}/admin/api/2026-10/graphql.json"
T17 = "https://api.17track.net/track/v2.2"
NS = "cavaier_tracking"
DRY = os.environ.get("DRY_RUN") == "1"
REGISTER = os.environ.get("REGISTER", "1") != "0"
MAX_REGISTER = int(os.environ.get("MAX_REGISTER", "0") or 0)
REWRITE = os.environ.get("REWRITE_LINKS") == "1"
LOOKBACK = int(os.environ.get("LOOKBACK_DAYS", "60"))
PAGE_URL = os.environ.get("TRACK_PAGE_URL", "").rstrip("/")
LINK_SECRET = os.environ.get("LINK_SECRET", "")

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

# shadow-mode memory (also used for /status in live mode)
SHADOW = {}            # fulfilment id -> {"registered": number, "posted": "NUMBER:STATUS"}
CHANGES = deque(maxlen=500)   # recent status changes (posted, or would-be posted in DRY_RUN)
LAST_RUN = {}


def log(*a):
    print(datetime.now(timezone.utc).strftime("%H:%M:%S"), *a, flush=True)


def link_token(order_name):
    """Token for the signed tracking link. Same as Liquid: {{ name | remove: '#' | hmac_sha256: SECRET | slice: 0, 24 }}"""
    digits = "".join(c for c in str(order_name) if c.isdigit())
    return hmac.new(LINK_SECRET.encode(), digits.encode(), hashlib.sha256).hexdigest()[:24]


def page_link(order_name):
    digits = "".join(c for c in str(order_name) if c.isdigit())
    return f"{PAGE_URL}?o={digits}&t={link_token(digits)}"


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
    for attempt in range(6):
        r = http(API, {"query": q, "variables": v or {}}, {"X-Shopify-Access-Token": TOKEN})
        if "errors" in r and "THROTTLED" in json.dumps(r["errors"]):
            time.sleep(3 + attempt * 2); continue
        if "errors" in r:
            raise RuntimeError(r["errors"])
        return r["data"]
    raise RuntimeError("Shopify kept throttling")


def t17(path, body):
    time.sleep(0.35)  # 17TRACK allows about 3 requests a second
    r = http(f"{T17}/{path}", body, {"17token": os.environ["TRACK17_KEY"]})
    if r.get("code") != 0:
        raise RuntimeError(f"17TRACK {path}: {r}")
    return r["data"]


ORDERS_Q = """query($q:String,$c:String){orders(first:50,after:$c,query:$q,sortKey:CREATED_AT,reverse:true){
 pageInfo{hasNextPage endCursor}
 nodes{id name
  state:metafield(namespace:"%s",key:"state"){value}
  fulfillments(first:10){id status createdAt displayStatus trackingInfo(first:1){number url company}}}}}""" % NS


def clean(num):
    return "".join((num or "").split()).upper()


def load_state(order):
    """{fulfilment id: {"registered": number, "posted": "NUMBER:STATUS"}} from the order metafield (live)
    or from memory (DRY_RUN)."""
    if DRY:
        return SHADOW
    try:
        return json.loads(((order.get("state") or {}).get("value")) or "{}")
    except ValueError:
        return {}


def orders_to_track():
    since = (datetime.now(timezone.utc) - timedelta(days=LOOKBACK)).strftime("%Y-%m-%d")
    q = f"created_at:>={since} AND (fulfillment_status:shipped OR fulfillment_status:partial)"
    c, out = None, []
    while True:
        d = gql(ORDERS_Q, {"q": q, "c": c})["orders"]
        for o in d["nodes"]:
            state = load_state(o)
            for f in o["fulfillments"]:
                if f["status"] != "SUCCESS" or not f["trackingInfo"]:
                    continue
                num = clean(f["trackingInfo"][0].get("number"))
                if not num:
                    continue
                st = state.get(f["id"]) or {}
                p_num, _, p_status = (st.get("posted") or "").partition(":")
                if p_num == num and p_status == "DELIVERED":
                    continue
                if f.get("displayStatus") == "DELIVERED":
                    continue  # Shopify already shows delivered (e.g. Track123 before the switch)
                out.append({"order_id": o["id"], "name": o["name"], "fulfillment": f["id"], "number": num,
                            "url": f["trackingInfo"][0].get("url") or "",
                            "company": f["trackingInfo"][0].get("company"),
                            "registered": st.get("registered") == num,
                            "posted": p_status if p_num == num else "",
                            "shopify_status": f.get("displayStatus")})
        if not d["pageInfo"]["hasNextPage"]:
            return out
        c = d["pageInfo"]["endCursor"]


def save_state(item, **fields):
    """Remember per fulfilment what was registered/posted. Live: order metafield cavaier_tracking.state (json)."""
    if DRY:
        SHADOW.setdefault(item["fulfillment"], {}).update(fields)
        return
    cur = gql("""query($id:ID!){order(id:$id){m:metafield(namespace:"%s",key:"state"){value}}}""" % NS,
              {"id": item["order_id"]})["order"]["m"]
    try:
        state = json.loads((cur or {}).get("value") or "{}")
    except ValueError:
        state = {}
    state.setdefault(item["fulfillment"], {}).update(fields)
    e = gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}",
            {"m": [{"ownerId": item["order_id"], "namespace": NS, "key": "state", "type": "json",
                    "value": json.dumps(state)}]})["metafieldsSet"]["userErrors"]
    if e:
        raise RuntimeError(e)


def register(items):
    if not REGISTER:
        return
    todo = [o for o in items if not o["registered"]]
    if MAX_REGISTER:
        todo = todo[:MAX_REGISTER]
    for i in range(0, len(todo), 40):
        batch = todo[i:i + 40]
        d = t17("register", [{"number": o["number"]} for o in batch])  # 17TRACK detects the carrier
        ok = {a["number"] for a in d.get("accepted", [])}
        # -18019901 = already registered (e.g. by an earlier run): fine, costs nothing
        ok |= {r["number"] for r in d.get("rejected", []) if (r.get("error") or {}).get("code") == -18019901}
        for r in d.get("rejected", []):
            if r["number"] not in ok:
                log("17TRACK rejected", r["number"][-4:], r.get("error"))
        for o in batch:
            if o["number"] in ok:
                save_state(o, registered=o["number"]); o["registered"] = True
        log(f"registered {len([o for o in batch if o['registered']])} of {len(batch)}")


def rewrite_link(o):
    """Point the fulfilment's tracking link at our page (no customer email)."""
    if not (REWRITE and PAGE_URL and LINK_SECRET) or o["url"].startswith(PAGE_URL) or DRY:
        return
    ti = {"number": o["number"], "url": page_link(o["name"])}
    if o.get("company"):
        ti["company"] = o["company"]
    r = gql("""mutation($id:ID!,$t:FulfillmentTrackingInput!){fulfillmentTrackingInfoUpdate(
               fulfillmentId:$id,trackingInfoInput:$t,notifyCustomer:false){userErrors{field message}}}""",
            {"id": o["fulfillment"], "t": ti})["fulfillmentTrackingInfoUpdate"]["userErrors"]
    if r:
        log(o["name"], "link error", r)


def update(items):
    # DRY_RUN keeps its memory in RAM only, so after a restart it asks 17TRACK about every number (free):
    # the ones 17TRACK already follows come back as accepted, the rest are simply skipped
    reg = items if DRY else [o for o in items if o["registered"]]
    for i in range(0, len(reg), 40):
        batch = reg[i:i + 40]
        d = t17("gettrackinfo", [{"number": o["number"]} for o in batch])
        info = {a["number"]: a.get("track_info") or {} for a in d.get("accepted", [])}
        for o in batch:
            if o["number"] not in info:
                continue  # not registered with 17TRACK
            rewrite_link(o)
            ti = info.get(o["number"]) or {}
            main = (ti.get("latest_status") or {}).get("status")
            new = STATUS.get(main)
            if not new or new == o["posted"]:
                continue
            # don't step backwards (a late "in transit" scan after "out for delivery"), except to delivered
            if o["posted"] in ORDER and new != "DELIVERED" and ORDER.index(new) < ORDER.index(o["posted"]) \
                    and new not in ("DELAYED", "ATTEMPTED_DELIVERY"):
                continue
            ev = ti.get("latest_event") or {}
            when = ev.get("time_utc") or ev.get("time_iso") or datetime.now(timezone.utc).isoformat()
            eta = ((ti.get("time_metrics") or {}).get("estimated_delivery_date") or {}).get("to")
            CHANGES.appendleft({"order": o["name"], "from": o["posted"] or "-", "to": new, "at": when,
                                "carrier": (ti.get("tracking") or {}).get("providers", [{}])[0].get("provider", {}).get("name")
                                if (ti.get("tracking") or {}).get("providers") else None,
                                "shopify_now": o.get("shopify_status"), "dry_run": DRY})
            log(o["name"], o["posted"] or "-", "->", new, "(dry run)" if DRY else "")
            if DRY:
                save_state(o, posted=f"{o['number']}:{new}")
                continue
            if o.get("shopify_status") == new:
                # Shopify already shows this status (posted by Track123 before the switch): don't post it
                # again, or the customer would get the same email twice
                save_state(o, posted=f"{o['number']}:{new}")
                continue
            e = {"fulfillmentId": o["fulfillment"], "status": new, "happenedAt": when}
            if eta and new != "DELIVERED":
                e["estimatedDeliveryAt"] = eta
            r = gql("""mutation($e:FulfillmentEventInput!){fulfillmentEventCreate(fulfillmentEvent:$e){
                        fulfillmentEvent{id} userErrors{field message}}}""", {"e": e})
            err = r["fulfillmentEventCreate"]["userErrors"]
            if err:
                log(o["name"], "event error", err); continue
            save_state(o, posted=f"{o['number']}:{new}")


def main():
    started = time.time()
    quota = None
    try:  # also verifies the 17TRACK key on every run
        q = t17("getquota", {})
        quota = {"remain": q.get("quota_remain"), "total": q.get("quota_total")}
        log(f"17TRACK quota: {quota['remain']} of {quota['total']} left")
    except Exception as e:
        log("17TRACK key check failed:", repr(e))
    items = orders_to_track()
    log(f"{len(items)} shipments to follow" + (" (DRY RUN: nothing is written to Shopify)" if DRY else ""))
    if items:
        if quota and quota.get("remain") == 0:
            log("17TRACK quota is used up: no new numbers registered this run")
        else:
            register(items)
        update(items)
    LAST_RUN.update({"finished": datetime.now(timezone.utc).isoformat(), "seconds": round(time.time() - started),
                     "shipments": len(items), "registered": sum(1 for o in items if o["registered"]),
                     "quota": quota, "dry_run": DRY})


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # keep the error in Railway's logs, exit non-zero
        log("ERROR", repr(e)); sys.exit(1)
