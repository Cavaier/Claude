"""Weekly tidy-up of the one-off products the diamond app creates at add-to-bag (approved by the owner 20 Dec 2026).
- Hides every app product ("Completed Ring (...)" type ring, "... Lab/Natural Diamond (...)" type diamond) from
  search engines and site search (metafield seo.hidden = 1). They stay on the Online Store channel: the cart needs that.
- Deletes "Completed Ring" products older than 30 days that are in no order. Diamond products are never deleted
  (the app reuses them, and some are in orders).
Usage: python3 cleanup_app_products.py [--dry-run]"""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(__file__))
from sh import gql

DRY = "--dry-run" in sys.argv

def pages(query, field, q):
    out, cur = [], None
    while True:
        r = gql(query, {"a": cur, "q": q})
        d = r["data"][field]; out += d["nodes"]
        if not d["pageInfo"]["hasNextPage"]: return out
        cur = d["pageInfo"]["endCursor"]

prods = pages('''query($a:String,$q:String){products(first:250, query:$q, after:$a){nodes{id legacyResourceId title productType createdAt
  metafield(namespace:"seo",key:"hidden"){value}} pageInfo{hasNextPage endCursor}}}''', "products", "product_type:ring OR product_type:diamond")
app = [p for p in prods if (p["productType"] == "ring" and p["title"].startswith("Completed Ring ("))
       or (p["productType"] == "diamond" and ("Lab Grown Diamond (" in p["title"] or "Natural Diamond (" in p["title"]))]
other = [p["title"] for p in prods if p not in app]
if other: print("left alone (not app products):", other)

hide = [p for p in app if not p["metafield"]]
print(f"app products {len(app)}, hiding {len(hide)}")
for i in range(0, len(hide), 25):
    mf = [{"ownerId": p["id"], "namespace": "seo", "key": "hidden", "type": "number_integer", "value": "1"} for p in hide[i:i + 25]]
    if not DRY:
        e = gql('''mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{field message}}}''', {"m": mf})["data"]["metafieldsSet"]["userErrors"]
        if e: print("hide errors", e)

cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=30)).isoformat()
since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=400)).date().isoformat()
orders = pages('''query($a:String,$q:String){orders(first:100, after:$a, query:$q){nodes{lineItems(first:50){nodes{product{legacyResourceId}}}}
  pageInfo{hasNextPage endCursor}}}''', "orders", f"created_at:>={since}")
ordered = {li["product"]["legacyResourceId"] for o in orders for li in o["lineItems"]["nodes"] if li["product"]}
old = [p for p in app if p["productType"] == "ring" and p["createdAt"] < cut and p["legacyResourceId"] not in ordered]
print(f"orders checked {len(orders)}, deleting {len(old)} Completed Ring products older than 30 days{' (dry run)' if DRY else ''}")
for p in old:
    if DRY: print("would delete", p["legacyResourceId"], p["createdAt"][:10]); continue
    d = gql('''mutation($i:ProductDeleteInput!){productDelete(input:$i){deletedProductId userErrors{message}}}''', {"i": {"id": p["id"]}})["data"]["productDelete"]
    print(p["legacyResourceId"], p["createdAt"][:10], "deleted" if d["deletedProductId"] else d["userErrors"])
