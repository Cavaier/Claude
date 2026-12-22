#!/usr/bin/env python3
"""Private order tracking for Shopify stores (one Railway service per store, same code).

Runs on a schedule (Railway cron). For every fulfilled order that has a private tracking number in the
order metafield private_shipping.tracking_number it:
  1. asks DHL's own tracking API first (when DHL_API_KEY is set): a number DHL knows is followed straight
     from DHL, which is hours ahead of 17TRACK; the answer is remembered in private_shipping.carrier,
  2. otherwise registers the number with 17TRACK once and reads the latest carrier status from 17TRACK
     (DHL numbers that 17TRACK can't detect are registered as DHL Express),
  3. posts a neutral status (in transit, out for delivery, delivered, ...) to the Shopify fulfilment as a
     fulfilment event, once per status change.

The customer only ever sees Shopify's own status steps on the order status page and in Shopify's
shipping update emails: never the carrier's tracking number, route or place names.

Environment:
  SHOPIFY_STORE            e.g. tdngxf-ev.myshopify.com
  SHOPIFY_CLIENT_ID        Admin API app credentials (client credentials grant)
  SHOPIFY_CLIENT_SECRET
  TRACK17_KEY              17TRACK API key
  DHL_API_KEY              DHL "Shipment Tracking - Unified" API key (optional)
  DHL_DAILY_LIMIT          DHL calls allowed per day (default 250, the API's starting limit)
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
from zoneinfo import ZoneInfo

STORE = os.environ["SHOPIFY_STORE"]
API = f"https://{STORE}/admin/api/2026-10/graphql.json"
T17 = "https://api.17track.net/track/v2.2"
NS = "private_shipping"
DRY = os.environ.get("DRY_RUN") == "1"
LOOKBACK = int(os.environ.get("LOOKBACK_DAYS", "90"))
DHL_URL = "https://api-eu.dhl.com/track/shipments"
DHL_KEY = os.environ.get("DHL_API_KEY", "").strip()
DHL_LIMIT = int(os.environ.get("DHL_DAILY_LIMIT", "250"))
DHL_GAP = 5.5        # seconds between DHL calls (the API allows one call per 5 seconds)
DHL_RECHECK = 6      # hours before a number DHL didn't know is asked again
DHL_WAIT = 12        # hours a new number DHL doesn't know yet waits before 17TRACK (which costs) is used;
                     # new DHL labels can take a while to appear in DHL's system
T17_DHL_EXPRESS = 100001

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
  carrier:metafield(namespace:"%s",key:"carrier"){value}
  fulfillments(first:10){id status createdAt}}}}""" % (NS, NS, NS, NS)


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
                        "carrier": carrier_of((o["carrier"] or {}).get("value") or "", num),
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


def carrier_of(value, num):
    """private_shipping.carrier: "<number>:dhl", "<number>:new:<when DHL first didn't know it>"
    or "<number>:other:<when DHL was last asked>"."""
    n, _, rest = value.partition(":")
    if n != num or not rest:
        return {"kind": "", "checked": None}
    kind, _, when = rest.partition(":")
    try:
        checked = datetime.fromisoformat(when) if when else None
    except ValueError:
        checked = None
    return {"kind": kind, "checked": checked}


# ---------- DHL ----------

_dhl = {"day": None, "used": 0, "last": 0.0}


def dhl_budget(n_wanted):
    """How many DHL calls this run may make, spreading the daily limit over the rest of the day."""
    now = datetime.now(timezone.utc)
    if _dhl["day"] != now.date():
        _dhl.update(day=now.date(), used=0)
    left = DHL_LIMIT - _dhl["used"]
    if left <= 0:
        return 0
    sync = max(1, int(os.environ.get("SYNC_MINUTES", "30")))
    minutes_left = (24 * 60) - (now.hour * 60 + now.minute)
    runs_left = max(1, -(-minutes_left // sync))
    return min(n_wanted, max(1, left // runs_left))


def dhl_get(num):
    """The shipment from DHL's tracking API, or None when DHL doesn't know the number."""
    wait = _dhl["last"] + DHL_GAP - time.time()
    if wait > 0:
        time.sleep(wait)
    _dhl["last"] = time.time()
    _dhl["used"] += 1
    url = DHL_URL + "?" + urllib.parse.urlencode({"trackingNumber": num, "language": "en"})
    req = urllib.request.Request(url, headers={"DHL-API-Key": DHL_KEY, "Accept": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    return (d.get("shipments") or [None])[0]


def _text(*parts):
    return " ".join(str(p or "") for p in parts).lower()


def dhl_status(st):
    """DHL status block -> Shopify fulfilment event status (None = don't post)."""
    code = (st.get("statusCode") or "").lower()
    txt = _text(st.get("status"), st.get("description"), st.get("statusDetailed"))
    if code == "delivered":
        return "DELIVERED"
    if code == "failure":
        if any(w in txt for w in ("attempt", "not delivered", "not at home", "recipient not", "unable to deliver")):
            return "ATTEMPTED_DELIVERY"
        return "DELAYED"
    if code == "transit":
        if any(w in txt for w in ("out for delivery", "out with courier", "with courier for delivery",
                                  "with delivery courier", "out-for-delivery")):
            return "OUT_FOR_DELIVERY"
        if any(w in txt for w in ("ready for pick", "available for pick", "awaiting collection",
                                  "ready for collection", "ready-for-pickup")):
            return "READY_FOR_PICKUP"
        return "IN_TRANSIT"
    return None


def dhl_time(v):
    """DHL timestamps sometimes come without an offset; those are local time (Sweden for our parcels)."""
    if not v:
        return None
    try:
        t = datetime.fromisoformat(v.replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=ZoneInfo("Europe/Stockholm"))
    return t.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def follow_dhl(orders):
    """Updates the orders DHL knows; returns the ones left for 17TRACK.

    17TRACK costs money and DHL is free, so a number DHL knows never goes to 17TRACK (on a DHL outage or an
    empty daily budget it simply waits for the next run), and a new number only goes there once DHL still
    hasn't known it for DHL_WAIT hours."""
    if not DHL_KEY:
        return orders
    now = datetime.now(timezone.utc)
    kind = lambda o: o["carrier"]["kind"]
    due = lambda o: kind(o) in ("dhl", "", "new") or (kind(o) == "other" and (
        o["carrier"]["checked"] is None or now - o["carrier"]["checked"] > timedelta(hours=DHL_RECHECK)))
    ask = sorted([o for o in orders if due(o)], key=lambda o: {"dhl": 0, "": 1, "new": 2}.get(kind(o), 3))
    ask = ask[:dhl_budget(len(ask))]
    rest = []
    for o in orders:
        if o not in ask:
            if kind(o) == "other":
                rest.append(o)   # 17TRACK only for numbers DHL doesn't know
            continue
        try:
            sh = dhl_get(o["number"])
        except Exception as e:
            log(o["name"], "DHL error, trying again next run", repr(e)[:200])
            if kind(o) == "other":
                rest.append(o)
            continue
        if sh is None:
            first = o["carrier"]["checked"] if kind(o) == "new" else now
            if kind(o) == "other" or (first and now - first > timedelta(hours=DHL_WAIT)):
                if kind(o) != "other":
                    log(o["name"], f"DHL hasn't known it for {DHL_WAIT} hours: following it with 17TRACK")
                set_fields(o["id"], {"carrier": f"{o['number']}:other:{now.isoformat()}"})
                o["carrier"] = {"kind": "other", "checked": now}
                rest.append(o)
            elif kind(o) != "new":
                log(o["name"], "DHL doesn't know it yet, asking again next run")
                set_fields(o["id"], {"carrier": f"{o['number']}:new:{now.isoformat()}"})
                o["carrier"] = {"kind": "new", "checked": now}
            continue
        if kind(o) != "dhl":
            set_fields(o["id"], {"carrier": f"{o['number']}:dhl"})
            o["carrier"] = {"kind": "dhl", "checked": now}
            log(o["name"], "DHL number, following it with DHL")
        st = sh.get("status") or {}
        tf = sh.get("estimatedDeliveryTimeFrame") or {}
        eta = sh.get("estimatedTimeOfDelivery") or tf.get("estimatedThrough") or tf.get("estimatedFrom")
        post(o, dhl_status(st), dhl_time(st.get("timestamp")), dhl_time(eta), "DHL")
        if o["posted"] == "DELIVERED":
            save_pod(o["id"], o["name"], o["number"], sh)
    return rest


# ---------- DHL proof of delivery ----------
# Saved once per delivered DHL parcel in private_shipping.proof_of_delivery (JSON, admin only).

def save_pod(order_id, name, num, sh):
    det = sh.get("details") or {}
    pod = det.get("proofOfDelivery") or {}
    val = {"number": num, "checked": datetime.now(timezone.utc).isoformat(),
           "timestamp": pod.get("timestamp"), "document_url": pod.get("documentUrl"),
           "signature_url": pod.get("signatureUrl"), "signed_by": (pod.get("signed") or {}).get("name"),
           "available": det.get("proofOfDeliverySignedAvailable"), "raw_keys": sorted(pod.keys())}
    log(name, "proof of delivery:", "document" if val["document_url"] else "no document",
        "/ signature" if val["signature_url"] else "", "keys:", ",".join(val["raw_keys"]) or "-",
        "/ detail keys:", ",".join(sorted(det.keys())) or "-")
    if DRY:
        return
    gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}",
        {"m": [{"ownerId": order_id, "namespace": NS, "key": "proof_of_delivery", "type": "json",
                "value": json.dumps(val)}]})


def pod_backfill():
    """Delivered DHL parcels that have no proof of delivery saved yet (one DHL call each, once)."""
    since = (datetime.now(timezone.utc) - timedelta(days=LOOKBACK)).strftime("%Y-%m-%d")
    q = """query($q:String){orders(first:50,query:$q,sortKey:CREATED_AT,reverse:true){nodes{id name
      posted:metafield(namespace:"%s",key:"last_status"){value}
      carrier:metafield(namespace:"%s",key:"carrier"){value}
      pod:metafield(namespace:"%s",key:"proof_of_delivery"){value}}}}""" % (NS, NS, NS)
    calls = 0
    for o in gql(q, {"q": f"created_at:>={since}"})["orders"]["nodes"]:
        num, _, st = ((o["posted"] or {}).get("value") or "").partition(":")
        if st != "DELIVERED" or o["pod"] or not ((o["carrier"] or {}).get("value") or "").endswith(":dhl"):
            continue
        if calls >= 5 or dhl_budget(1) < 1:   # a few per run, within the daily DHL limit
            return
        calls += 1
        sh = dhl_get(num)
        if sh:
            save_pod(o["id"], o["name"], num, sh)


# ---------- 17TRACK ----------

def register(orders):
    todo = [o for o in orders if not o["registered"]]
    for i in range(0, len(todo), 40):
        batch = todo[i:i + 40]
        # 17TRACK detects the carrier from the number; numbers DHL confirmed are registered as DHL Express
        body = [{"number": o["number"], **({"carrier": T17_DHL_EXPRESS} if o["carrier"]["kind"] == "dhl" else {})}
                for o in batch]
        if DRY:
            log("would register", [o["name"] for o in batch]); continue
        d = t17("register", body)
        ok = {a["number"] for a in d.get("accepted", [])}
        # -18019901 = already registered: fine
        ok |= {r["number"] for r in d.get("rejected", []) if r.get("error", {}).get("code") == -18019901}
        # carrier not detected: a 10-digit number is DHL Express's format, so try that
        retry = [r["number"] for r in d.get("rejected", [])
                 if r.get("error", {}).get("code") == -18019903 and r["number"].isdigit() and len(r["number"]) == 10]
        if retry:
            d2 = t17("register", [{"number": n, "carrier": T17_DHL_EXPRESS} for n in retry])
            ok |= {a["number"] for a in d2.get("accepted", [])}
            ok |= {r["number"] for r in d2.get("rejected", []) if r.get("error", {}).get("code") == -18019901}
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
            ev = ti.get("latest_event") or {}
            eta = ((ti.get("time_metrics") or {}).get("estimated_delivery_date") or {}).get("to")
            post(o, STATUS.get(main), ev.get("time_utc") or ev.get("time_iso"), eta, "17TRACK")


# ---------- Shopify ----------

def post(o, new, when, eta, source):
    """Posts a status change to the Shopify fulfilment. Only carrier data moves the status, never a guess."""
    if not new or new == o["posted"]:
        return
    # don't step backwards (e.g. a late "in transit" scan after "out for delivery"), except to delivered
    if o["posted"] in ORDER and new != "DELIVERED" and ORDER.index(new) < ORDER.index(o["posted"]) \
            and new not in ("DELAYED", "ATTEMPTED_DELIVERY"):
        return
    when = when or datetime.now(timezone.utc).isoformat()
    log(o["name"], o["posted"] or "-", "->", new, f"({source})", "(dry run)" if DRY else "")
    if DRY:
        return
    e = {"fulfillmentId": o["fulfillment"], "status": new, "happenedAt": when}
    # the carrier's expected delivery date, when it gives one (shown on the tracking page)
    if eta and new != "DELIVERED":
        e["estimatedDeliveryAt"] = eta
    r = gql("""mutation($e:FulfillmentEventInput!){fulfillmentEventCreate(fulfillmentEvent:$e){
                fulfillmentEvent{id} userErrors{field message}}}""", {"e": e})
    err = r["fulfillmentEventCreate"]["userErrors"]
    if err:
        log(o["name"], "event error", err); return
    set_fields(o["id"], {"last_status": f"{o['number']}:{new}"})
    o["posted"] = new


# ---------- documents for the customer account ----------
# The customer account add-on can't read file references, so every run copies each order's certificate and
# jewellery report card into one JSON field it can read: order_documents.account_docs.

DOCS_FILE = ("... on GenericFile{url mimeType preview{image{url(transform:{maxWidth:600})}}} "
             "... on MediaImage{image{url preview:url(transform:{maxWidth:600})}}")
DOCS_Q = """query($q:String,$c:String){orders(first:50,after:$c,query:$q,sortKey:CREATED_AT,reverse:true){
 pageInfo{hasNextPage endCursor}
 nodes{id name
  lineItems(first:30){nodes{title customAttributes{key value} product{productType}}}
  certificates:metafield(namespace:"order_documents",key:"certificates"){references(first:10){nodes{%s}}}
  reports:metafield(namespace:"order_documents",key:"jewellery_report"){references(first:10){nodes{%s}}}
  cert_no:metafield(namespace:"order_documents",key:"certificate_number"){value}
  report_no:metafield(namespace:"order_documents",key:"jewellery_report_number"){value}
  account:metafield(namespace:"order_documents",key:"account_docs"){value}}}}""" % (DOCS_FILE, DOCS_FILE)


def _diamond(s):
    """Same reading of a diamond description as the tracking page."""
    import re
    s = s or ""
    g = lambda rx: (re.search(rx, s, re.I) or [None, None])[1]
    lab = re.search(r"\b(IGI|GIA|HRD)\b", s)
    return {"carat": g(r"([\d.]+)\s*ct"), "shape": (g(r"ct\s+([a-z]+)") or "").lower() or None,
            "lab_grown": bool(re.search(r"lab[\s-]*grown", s, re.I)), "colour": g(r"colou?r\s+([A-Z][A-Z+\-]*)"),
            "clarity": g(r"clarity\s+([A-Z0-9]+)"), "lab": lab.group(1) if lab else None}


def account_docs(o):
    import re
    stones = []
    for li in o["lineItems"]["nodes"]:
        if ((li.get("product") or {}).get("productType") or "").lower() == "diamond":
            stones.append(li["title"])
        for a in li["customAttributes"]:
            if not a["key"].startswith("_") and re.search(r"diamond", a["key"], re.I) and re.search(r"ct", a["value"] or "", re.I):
                stones.append(a["value"])
    lab_grown = any(_diamond(x)["lab_grown"] for x in stones) or any(
        re.search(r"lab[\s-]*grown", li["title"], re.I) for li in o["lineItems"]["nodes"])
    nums = lambda mf: [n.strip() for n in ((mf or {}).get("value") or "").split(",") if n.strip()]
    out = []
    for kind, key, nkey in (("certificate", "certificates", "cert_no"), ("jewellery_report", "reports", "report_no")):
        ns = nums(o.get(nkey))
        for i, n in enumerate(((o.get(key) or {}).get("references") or {}).get("nodes", [])):
            url = n.get("url") or (n.get("image") or {}).get("url")
            if not url:
                continue
            prev = (n["image"].get("preview") or n["image"].get("url")) if n.get("image") else \
                ((n.get("preview") or {}).get("image") or {}).get("url")
            if prev and "/preview_images/document-" in prev:
                prev = None  # Shopify's generic file icon, not a real preview
            d = {"kind": kind, "url": url, "preview": prev, "number": ns[i] if i < len(ns) else None,
                 "pdf": (n.get("mimeType") or "").endswith("pdf") or url.split("?")[0].lower().endswith(".pdf")}
            if kind == "certificate":
                dm = _diamond(stones[min(i, len(stones) - 1)]) if stones else {}
                d.update({k: dm.get(k) for k in ("carat", "shape", "colour", "clarity")})
                d["lab_grown"] = dm.get("lab_grown", lab_grown)
                d["lab"] = dm.get("lab") or ("IGI" if d["lab_grown"] else None)
            else:
                d["lab_grown"] = lab_grown
                d["lab"] = "IGI" if lab_grown else "HRD"
            out.append(d)
    return out


def sync_account_docs():
    since = (datetime.now(timezone.utc) - timedelta(days=int(os.environ.get("DOCS_LOOKBACK_DAYS", "400")))).strftime("%Y-%m-%d")
    c, n = None, 0
    while True:
        d = gql(DOCS_Q, {"q": f"created_at:>={since}", "c": c})["orders"]
        for o in d["nodes"]:
            docs = account_docs(o)
            new = json.dumps(docs, separators=(",", ":"), ensure_ascii=False) if docs else ""
            old = (o.get("account") or {}).get("value") or ""
            if new == old or (not new and not old):
                continue
            if DRY:
                log(o["name"], "would update account documents:", len(docs)); continue
            if new:
                e = gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{message}}}",
                        {"m": [{"ownerId": o["id"], "namespace": "order_documents", "key": "account_docs",
                                "type": "json", "value": new}]})["metafieldsSet"]["userErrors"]
            else:
                e = gql("mutation($m:[MetafieldIdentifierInput!]!){metafieldsDelete(metafields:$m){userErrors{message}}}",
                        {"m": [{"ownerId": o["id"], "namespace": "order_documents", "key": "account_docs"}]})["metafieldsDelete"]["userErrors"]
            if e:
                log(o["name"], "account documents error", e); continue
            n += 1
            log(o["name"], f"account documents: {len(docs)}")
        if not d["pageInfo"]["hasNextPage"]:
            break
        c = d["pageInfo"]["endCursor"]
    return n


def main():
    try:
        sync_account_docs()
    except Exception as e:  # never let this stop the tracking below
        log("account documents ERROR", repr(e)[:300])
    orders = orders_to_track()
    log(f"{len(orders)} orders with a private tracking number to follow" + (" (DRY RUN)" if DRY else "")
        + ("" if DHL_KEY else " (no DHL key: 17TRACK only)"))
    rest = follow_dhl(orders) if orders else []
    if DHL_KEY:
        try:
            pod_backfill()
        except Exception as e:
            log("proof of delivery ERROR", repr(e)[:300])
    if rest:  # 17TRACK costs: only reached for numbers DHL doesn't know
        try:
            q = t17("getquota", {})
            log(f"17TRACK quota: {q.get('quota_remain')} of {q.get('quota_total')} left")
        except Exception as e:
            log("17TRACK key check failed:", repr(e))
        register(rest)
        update(rest)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # keep the error in Railway's logs, exit non-zero
        log("ERROR", repr(e)); sys.exit(1)
