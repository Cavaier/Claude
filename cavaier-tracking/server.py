#!/usr/bin/env python3
"""Cavaier tracking web service (one Railway service per store).

Runs the 17TRACK sync (tracker.py) every SYNC_MINUTES in the background and answers the store's
tracking page (theme section cavaier-track-order).

POST /lookup  {"order": "66505", "email": "anna@example.com"}   or   {"order": "66505", "token": "<link token>"}
  -> the order's progress per shipment, items, delivery city and expected delivery date. Only when the email
     matches the order or the token is the signed link token. Never returns the carrier, tracking number,
     route, full address, phone or prices.
GET /health   -> ok
GET /static/track.js, /static/track.css -> the tracking page's script (with all translations) and styles
GET /status   (header X-Admin-Token: ADMIN_TOKEN) -> last sync, 17TRACK quota, status counts and the latest
              status changes (in DRY_RUN: what WOULD have been posted), for comparing with Track123.

Extra environment (besides tracker.py's):
  PORT               set by Railway
  ALLOWED_ORIGINS    extra comma-separated origins allowed to call /lookup (the store's own domains are
                     allowed automatically)
  SYNC_MINUTES       minutes between syncs (default 30)
  ADMIN_TOKEN        token for /status (32+ characters; /status is off without it)
"""
import hmac
import json
import os
import re
import threading
import time
from collections import Counter, defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import tracker
from tracker import gql, log

SYNC_MINUTES = int(os.environ.get("SYNC_MINUTES", "30"))
ORIGINS = {o.strip().rstrip("/") for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()}
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")

# rate limits: per visitor IP, and for the whole service
PER_IP, PER_IP_WINDOW = 10, 600
GLOBAL, GLOBAL_WINDOW = 2000, 3600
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


ORDER_Q = """query($q:String){orders(first:3,query:$q){nodes{
 name email createdAt cancelledAt displayFulfillmentStatus
 shippingAddress{firstName city countryCodeV2}
 customer{firstName}
 lineItems(first:30){nodes{id title currentQuantity image{url(transform:{maxWidth:400})} variantTitle}}
 fulfillments(first:10){status createdAt deliveredAt estimatedDeliveryAt displayStatus
   fulfillmentLineItems(first:30){nodes{quantity lineItem{id}}}
   events(first:40){nodes{status happenedAt estimatedDeliveryAt}}}
}}}"""

STAGES = ["confirmed", "shipped", "in_transit", "out_for_delivery", "delivered"]
EVENT_STAGE = {"IN_TRANSIT": "in_transit", "DELAYED": "in_transit", "READY_FOR_PICKUP": "out_for_delivery",
               "OUT_FOR_DELIVERY": "out_for_delivery", "ATTEMPTED_DELIVERY": "out_for_delivery",
               "DELIVERED": "delivered"}


def digits_of(s):
    return re.sub(r"\D", "", s or "")


def shipment(order_created, f, items_by_id):
    dates = {"confirmed": order_created, "shipped": f["createdAt"]}
    eta, flag = f.get("estimatedDeliveryAt"), None
    events = sorted(f["events"]["nodes"], key=lambda e: e["happenedAt"])
    for e in events:
        st = EVENT_STAGE.get(e["status"])
        if st and st not in dates:
            dates[st] = e["happenedAt"]
        eta = e.get("estimatedDeliveryAt") or eta
    if f.get("deliveredAt"):
        dates["delivered"] = f["deliveredAt"]
    if events and events[-1]["status"] in ("DELAYED", "ATTEMPTED_DELIVERY", "READY_FOR_PICKUP") \
            and "delivered" not in dates:
        flag = events[-1]["status"].lower()
    reached = max(i for i, s in enumerate(STAGES) if s in dates)
    items = []
    for n in f["fulfillmentLineItems"]["nodes"]:
        li = items_by_id.get(n["lineItem"]["id"])
        if li:
            items.append({**li, "qty": n["quantity"]})
    return {"current": STAGES[reached], "dates": dates, "eta": None if "delivered" in dates else eta,
            "flag": flag, "items": items}


def lookup(number, email="", token=""):
    digits = digits_of(number)
    email = (email or "").strip().lower()
    token = (token or "").strip().lower()
    if not digits or len(digits) > 12:
        return None
    if not token and ("@" not in email or len(email) > 200):
        return None
    if token and not (tracker.LINK_SECRET and hmac.compare_digest(token.encode(), tracker.link_token(digits).encode())):
        return None
    nodes = gql(ORDER_Q, {"q": f"name:{digits}"})["orders"]["nodes"]
    o = next((n for n in nodes if digits_of(n["name"]) == digits), None)
    if not o:
        return None
    if not token and not hmac.compare_digest((o.get("email") or "").strip().lower().encode(), email.encode()):
        return None

    items_by_id = {}
    for li in o["lineItems"]["nodes"]:
        items_by_id[li["id"]] = {"title": li["title"], "variant": li.get("variantTitle") or "",
                                 "image": (li.get("image") or {}).get("url")}
    ful = sorted([f for f in o["fulfillments"] if f["status"] == "SUCCESS"], key=lambda f: f["createdAt"])
    shipments = [shipment(o["createdAt"], f, items_by_id) for f in ful]
    shipped_ids = set()
    for f in ful:
        shipped_ids |= {n["lineItem"]["id"] for n in f["fulfillmentLineItems"]["nodes"]}
    waiting = [{**items_by_id[li["id"]], "qty": li["currentQuantity"]} for li in o["lineItems"]["nodes"]
               if li["currentQuantity"] and li["id"] not in shipped_ids]

    addr = o.get("shippingAddress") or {}
    return {
        "order": digits, "placed": o["createdAt"], "cancelled": bool(o["cancelledAt"]),
        "first_name": addr.get("firstName") or (o.get("customer") or {}).get("firstName") or "",
        "city": addr.get("city") or "", "country": addr.get("countryCodeV2") or "",
        "shipments": shipments, "waiting": waiting,
    }


def status_report():
    counts = Counter((v.get("posted") or ":-").split(":", 1)[1] for v in tracker.SHADOW.values()) \
        if tracker.DRY else None
    return {"store": tracker.STORE, "dry_run": tracker.DRY, "last_run": tracker.LAST_RUN,
            "shadow_counts": counts, "recent_changes": list(tracker.CHANGES)[:200]}


class Handler(BaseHTTPRequestHandler):
    server_version = "cavaier-tracking"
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
        m = re.fullmatch(r"/static/(track\.(js|css))(\?.*)?", self.path)
        if m:
            data = open(os.path.join(STATIC_DIR, m.group(1)), "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/javascript; charset=utf-8" if m.group(2) == "js" else "text/css; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "public, max-age=600")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        if self.path == "/status":
            given = self.headers.get("X-Admin-Token") or ""
            if len(ADMIN_TOKEN) < 32 or not hmac.compare_digest(given.encode(), ADMIN_TOKEN.encode()):
                return self.reply(404, {"error": "not_found"})
            return self.reply(200, status_report())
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
            res = lookup(str(body.get("order", "")), str(body.get("email", "")), str(body.get("token", "")))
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
