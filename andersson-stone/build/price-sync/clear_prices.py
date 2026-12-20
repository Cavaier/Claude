"""Remove the synced ring prices from the supplemental source so Google falls back to the
Shopify app's own (setting) price. Usage: python3 clear_prices.py <collect.json> <workdir>"""
import json, sys, os, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(__file__))
from sync import Tok, http, mc_products, MC, SUPP, MARKET_OF
C = json.load(open(sys.argv[1])); tok = Tok()
ring_vids = set(C["markets"]["DE"]["variants"])
items = [p["name"].split("/products/")[1] for p in mc_products(tok)
         if "_" in p.get("feedLabel", "") and p["feedLabel"].split("_")[0] in MARKET_OF and p["offerId"].rsplit("_", 1)[-1] in ring_vids]
print("ring items", len(items), flush=True)
ok, errs, l = [0], [], threading.Lock()
def one(pid):
    url = (f"https://merchantapi.googleapis.com/products/v1/accounts/{MC}/productInputs/{urllib.parse.quote(pid, safe='~')}?"
           + urllib.parse.urlencode({"updateMask": "productAttributes.price", "dataSource": SUPP}))
    try:
        http(tok, "PATCH", url, {"productAttributes": {}})   # price in the mask but absent = cleared
        with l: ok[0] += 1
    except Exception as e:
        with l: errs.append((pid, str(e)[:200]))
with ThreadPoolExecutor(10) as ex: list(ex.map(one, items))
print(json.dumps({"cleared": ok[0], "errors": len(errs), "first": errs[:3]}))
