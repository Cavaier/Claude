#!/usr/bin/env python3
"""Web service: the store's "Track your order" page asks it for an order's status, and it runs the
17TRACK sync (tracker.py) every 30 minutes in the background.

POST /lookup  {"order": "1001", "email": "anna@example.com"}
  -> the order's progress, piece, delivery city and documents, only when the email matches the order.
  Never returns the carrier, tracking number, route, full address, phone or prices other than the total.
GET /health   -> "ok"

Extra environment (besides tracker.py's):
  PORT               set by Railway
  ALLOWED_ORIGINS    extra comma-separated origins allowed to call /lookup (the store's own domains
                     are allowed automatically)
  SYNC_MINUTES       minutes between 17TRACK syncs (default 30)
"""
import hmac
import json
import os
import re
import threading
import time
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import tracker
from tracker import gql, log

SYNC_MINUTES = int(os.environ.get("SYNC_MINUTES", "30"))
ORIGINS = {o.strip().rstrip("/") for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()}

# rate limits: per visitor IP, and for the whole service
PER_IP, PER_IP_WINDOW = 8, 600
GLOBAL, GLOBAL_WINDOW = 300, 3600
_hits = defaultdict(deque)
_lock = threading.Lock()


def limited(key, n, window):
    now = time.time()
    with _lock:
        q = _hits[key]
        while q and q[0] < now - window:
            q.popleft()
        if len(q) >= n:
            return True
        q.append(now)
        return False


def store_origins():
    try:
        d = gql("{shop{primaryDomain{url} myshopifyDomain}}")["shop"]
        out = {d["primaryDomain"]["url"].rstrip("/"), "https://" + d["myshopifyDomain"]}
        host = d["primaryDomain"]["url"].split("//", 1)[1]
        out.add("https://" + (host[4:] if host.startswith("www.") else "www." + host))
        return out
    except Exception as e:
        log("could not read the store's domains:", repr(e))
        return set()


FILE = "... on GenericFile{url alt} ... on MediaImage{image{url} alt}"
ORDER_Q = """query($q:String){orders(first:1,query:$q){nodes{
 name email createdAt cancelledAt displayFulfillmentStatus
 currentTotalPriceSet{presentmentMoney{amount currencyCode}}
 shippingAddress{firstName city countryCodeV2}
 customer{firstName}
 lineItems(first:20){nodes{title currentQuantity customAttributes{key value} image{url}
   product{handle productType} variant{selectedOptions{name value}}}}
 fulfillments(first:10){status createdAt deliveredAt estimatedDeliveryAt
   events(first:30){nodes{status happenedAt estimatedDeliveryAt}}}
 certificates:metafield(namespace:"order_documents",key:"certificates"){references(first:10){nodes{%s}}}
 receipt:metafield(namespace:"order_documents",key:"receipt"){reference{%s}}
 warranty:metafield(namespace:"order_documents",key:"warranty_card"){reference{%s}}
}}}""" % (FILE, FILE, FILE)

STAGES = ["confirmed", "crafting", "shipped", "in_transit", "out_for_delivery", "delivered"]
EVENT_STAGE = {"IN_TRANSIT": "in_transit", "DELAYED": "in_transit", "READY_FOR_PICKUP": "out_for_delivery",
               "OUT_FOR_DELIVERY": "out_for_delivery", "ATTEMPTED_DELIVERY": "out_for_delivery",
               "DELIVERED": "delivered"}


def file_url(node):
    if not node:
        return None
    return node.get("url") or (node.get("image") or {}).get("url")


def lookup(number, email):
    digits = re.sub(r"\D", "", number or "")
    email = (email or "").strip().lower()
    if not digits or len(digits) > 12 or "@" not in email or len(email) > 200:
        return None
    nodes = gql(ORDER_Q, {"q": f'name:"#{digits}"'})["orders"]["nodes"]
    o = next((n for n in nodes if re.sub(r"\D", "", n["name"]) == digits), None)
    if not o or not hmac.compare_digest((o.get("email") or "").strip().lower().encode(), email.encode()):
        return None

    dates = {"confirmed": o["createdAt"]}
    eta, flag = None, None
    ful = sorted([f for f in o["fulfillments"] if f["status"] == "SUCCESS"], key=lambda f: f["createdAt"])
    if ful:
        f = ful[-1]
        dates["shipped"] = f["createdAt"]
        events = sorted(f["events"]["nodes"], key=lambda e: e["happenedAt"])
        for e in events:
            st = EVENT_STAGE.get(e["status"])
            if st and st not in dates:
                dates[st] = e["happenedAt"]
            eta = e.get("estimatedDeliveryAt") or eta
        if f.get("deliveredAt"):
            dates["delivered"] = f["deliveredAt"]
        eta = f.get("estimatedDeliveryAt") or eta
        if events and events[-1]["status"] in ("DELAYED", "ATTEMPTED_DELIVERY", "READY_FOR_PICKUP") \
                and "delivered" not in dates:
            flag = events[-1]["status"].lower()
    # stages without their own date (e.g. "out for delivery" skipped by the carrier) count as passed
    reached = max(i for i, s in enumerate(STAGES) if s in dates) if ful else 1
    current = STAGES[reached]

    items = []
    for li in o["lineItems"]["nodes"]:
        if not li["currentQuantity"]:
            continue
        p = li.get("product") or {}
        items.append({
            "title": li["title"], "handle": p.get("handle"), "type": p.get("productType"),
            "image": (li.get("image") or {}).get("url"), "qty": li["currentQuantity"],
            "options": [o_ for o_ in ((li.get("variant") or {}).get("selectedOptions") or []) if o_["name"] != "Title"],
            "properties": [a for a in li["customAttributes"] if not a["key"].startswith("_")],
        })

    docs = []
    for n in ((o.get("certificates") or {}).get("references") or {}).get("nodes", []):
        if file_url(n):
            docs.append({"kind": "certificate", "url": file_url(n)})
    for kind, key in (("receipt", "receipt"), ("warranty", "warranty")):
        u = file_url((o.get(key) or {}).get("reference"))
        if u:
            docs.append({"kind": kind, "url": u})

    addr = o.get("shippingAddress") or {}
    money = (o.get("currentTotalPriceSet") or {}).get("presentmentMoney") or {}
    return {
        "order": o["name"], "placed": o["createdAt"], "cancelled": bool(o["cancelledAt"]),
        "first_name": addr.get("firstName") or (o.get("customer") or {}).get("firstName") or "",
        "city": addr.get("city") or "", "country": addr.get("countryCodeV2") or "",
        "current": current, "flag": flag, "dates": dates, "eta": eta,
        "total": {"amount": money.get("amount"), "currency": money.get("currencyCode")},
        "items": items, "documents": docs,
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "order-tracking"
    sys_version = ""

    def log_message(self, fmt, *a):  # no request logs: they would hold visitors' IPs
        pass

    def cors(self):
        origin = (self.headers.get("Origin") or "").rstrip("/")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Max-Age", "86400")

    def reply(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.cors()
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(204); self.cors(); self.end_headers()

    def do_GET(self):
        if self.path in ("/", "/health"):
            return self.reply(200, {"ok": True})
        self.reply(404, {"error": "not_found"})

    def do_POST(self):
        if self.path != "/lookup":
            return self.reply(404, {"error": "not_found"})
        ip = (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip()
        if limited(ip, PER_IP, PER_IP_WINDOW) or limited("*", GLOBAL, GLOBAL_WINDOW):
            return self.reply(429, {"error": "too_many"})
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(min(n, 2000)) or b"{}")
            res = lookup(str(body.get("order", "")), str(body.get("email", "")))
        except Exception as e:
            log("lookup error:", type(e).__name__)
            return self.reply(500, {"error": "server"})
        if not res:
            time.sleep(0.6)  # slow down guessing
            return self.reply(404, {"error": "not_found"})
        self.reply(200, res)


def sync_loop():
    while True:
        try:
            tracker.main()
        except Exception as e:
            log("sync ERROR", repr(e))
        time.sleep(SYNC_MINUTES * 60)


if __name__ == "__main__":
    ORIGINS |= store_origins()
    log("allowed origins:", ", ".join(sorted(ORIGINS)))
    threading.Thread(target=sync_loop, daemon=True).start()
    port = int(os.environ.get("PORT", "8080"))
    log(f"listening on :{port}")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
