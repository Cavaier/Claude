"""Offline tests: Shopify and 17TRACK are replaced by fakes. Run: python3 -I test_tracker.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.update(SHOPIFY_STORE="test.myshopify.com", TRACK17_KEY="k", LINK_SECRET="s3cret",
                  TRACK_PAGE_URL="https://cavaier.com/pages/track")


def fresh(dry):
    for m in ("tracker", "server"):
        sys.modules.pop(m, None)
    os.environ["DRY_RUN"] = "1" if dry else "0"
    os.environ["REWRITE_LINKS"] = "1"
    import tracker, server
    return tracker, server


ORDERS = [{"id": "gid://shopify/Order/1", "name": "66505", "state": None, "fulfillments": [
    {"id": "gid://shopify/Fulfillment/10", "status": "SUCCESS", "createdAt": "2026-12-18T07:00:00Z", "displayStatus": "FULFILLED",
     "trackingInfo": [{"number": "WNBAA 0555229539YQ", "url": "https://cavaier.com/apps/track?nums=x", "company": None}]},
    {"id": "gid://shopify/Fulfillment/11", "status": "SUCCESS", "createdAt": "2026-12-18T07:00:00Z", "displayStatus": "DELIVERED",
     "trackingInfo": [{"number": "4PX300", "url": "", "company": None}]},
    {"id": "gid://shopify/Fulfillment/12", "status": "CANCELLED", "createdAt": "2026-12-18T07:00:00Z", "displayStatus": None,
     "trackingInfo": [{"number": "YT1", "url": "", "company": None}]}]}]


def D(x):
    return x if isinstance(x, dict) else {}


def run(dry):
    tracker, server = fresh(dry)
    calls = []

    def gql(q, v=None):
        calls.append((q.strip().split("(")[0][:40], v))
        if "orders(first:50" in q:
            return {"orders": {"pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": ORDERS}}
        if "metafieldsSet" in q:
            return {"metafieldsSet": {"userErrors": []}}
        if "order(id:" in q:
            return {"order": {"m": None}}
        if "fulfillmentEventCreate" in q:
            return {"fulfillmentEventCreate": {"fulfillmentEvent": {"id": "e"}, "userErrors": []}}
        if "fulfillmentTrackingInfoUpdate" in q:
            return {"fulfillmentTrackingInfoUpdate": {"userErrors": []}}
        raise AssertionError(q)

    def t17(path, body):
        calls.append(("17:" + path, body))
        if path == "getquota":
            return {"quota_remain": 100, "quota_total": 100}
        if path == "register":
            return {"accepted": [{"number": b["number"]} for b in body], "rejected": []}
        if path == "gettrackinfo":
            return {"accepted": [{"number": b["number"], "track_info": {"latest_status": {"status": "OutForDelivery"},
                    "latest_event": {"time_utc": "2026-12-20T08:00:00Z"}}} for b in body]}
        raise AssertionError(path)

    tracker.gql, tracker.t17 = gql, t17
    tracker.main()
    return tracker, calls


# live mode
tr, calls = run(dry=False)
names = [c[0] for c in calls]
reg = [c for c in calls if c[0] == "17:register"]
assert reg and reg[0][1] == [{"number": "WNBAA0555229539YQ"}], reg  # cleaned; delivered + cancelled skipped
ev = [c for c in calls if "fulfillmentEventCreate" in c[0] or D(c[1]).get("e")]
assert any(D(c[1]).get("e", {}).get("status") == "OUT_FOR_DELIVERY" for c in calls), calls
link = [c for c in calls if D(c[1]).get("t")]
assert link and link[0][1]["t"]["url"].startswith("https://cavaier.com/pages/track?o=66505&t="), link
assert link[0][1]["t"]["url"].endswith(tr.link_token("66505"))
print("live mode ok:", len(calls), "calls")

# already out for delivery in Shopify (Track123): no second event
ORDERS[0]["fulfillments"][0]["displayStatus"] = "OUT_FOR_DELIVERY"
tr, calls = run(dry=False)
assert not any(D(c[1]).get("e") for c in calls), calls
ORDERS[0]["fulfillments"][0]["displayStatus"] = "FULFILLED"
print("no duplicate event ok")

# dry run: no Shopify writes at all
tr, calls = run(dry=True)
writes = [c for c in calls if D(c[1]).get("m") or D(c[1]).get("e") or D(c[1]).get("t")]
assert not writes, writes
assert tr.CHANGES and tr.CHANGES[0]["to"] == "OUT_FOR_DELIVERY" and tr.CHANGES[0]["dry_run"]
# 2nd dry run: nothing new
n = len(tr.CHANGES); tr.main(); assert len(tr.CHANGES) == n
print("dry run ok: no Shopify writes, would post", tr.CHANGES[0]["to"])

# token: matches Liquid's hmac_sha256 then slice 0,24
import hmac, hashlib
assert tr.link_token("#66505") == hmac.new(b"s3cret", b"66505", hashlib.sha256).hexdigest()[:24]

# lookup
tracker, server = fresh(False)
O = {"name": "66505", "email": "Anna@Example.com", "createdAt": "2026-12-17T10:00:00Z", "cancelledAt": None,
     "displayFulfillmentStatus": "FULFILLED", "shippingAddress": {"firstName": "Anna", "city": "Berlin", "countryCodeV2": "DE"},
     "customer": None,
     "lineItems": {"nodes": [{"id": "L1", "title": "Minimal Stack", "currentQuantity": 1, "image": {"url": "i"}, "variantTitle": "Black / M"},
                             {"id": "L2", "title": "Case", "currentQuantity": 1, "image": None, "variantTitle": None}]},
     "fulfillments": [{"status": "SUCCESS", "createdAt": "2026-12-18T07:00:00Z", "deliveredAt": None, "estimatedDeliveryAt": None,
                       "displayStatus": "OUT_FOR_DELIVERY", "fulfillmentLineItems": {"nodes": [{"quantity": 1, "lineItem": {"id": "L1"}}]},
                       "events": {"nodes": [{"status": "IN_TRANSIT", "happenedAt": "2026-12-19T00:00:00Z", "estimatedDeliveryAt": "2026-12-22T00:00:00Z"},
                                            {"status": "OUT_FOR_DELIVERY", "happenedAt": "2026-12-20T08:00:00Z", "estimatedDeliveryAt": None}]}}]}
server.gql = lambda q, v=None: {"orders": {"nodes": [O]}}
r = server.lookup("#66505", "anna@example.com")
assert r and r["shipments"][0]["current"] == "out_for_delivery" and r["shipments"][0]["eta"] == "2026-12-22T00:00:00Z"
assert r["waiting"][0]["title"] == "Case" and "number" not in json.dumps(r).lower()
assert server.lookup("66505", "other@example.com") is None
assert server.lookup("66505", token=tracker.link_token("66505"))
assert server.lookup("66505", token="0" * 24) is None
assert server.lookup("66505", token=tracker.link_token("66504")) is None
print("lookup ok:", r["shipments"][0]["current"], "| waiting:", [w["title"] for w in r["waiting"]])
print("ALL OK")
