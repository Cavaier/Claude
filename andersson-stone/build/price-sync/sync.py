"""Ring ads: price = the ring page's "From" price (setting + cheapest lab diamond for the shape), the same
numbers the ring pages' search-engine data uses. Writes to the supplemental source only what changed.
Ads still on the 18 Dec "setting only" titles also get the new title and description (titles.py).

Usage: python3 sync.py <diamond_mins.json> <settings.json> <workdir> [--dry-run] [--only=SEK,EUR] [--limit=N] [--tolerance=0.003]
Prices within the tolerance of the current one are left alone (exchange rates move a little every day)."""
import json, sys, os, time, threading, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gads import token

MC = "5710276899"
SUPP = f"accounts/{MC}/dataSources/10805778141"
MARKET_OF = {"SEK": "SE", "EUR": "DE", "DKK": "DK", "CHF": "CH", "NOK": "NO",
             "GBP": "GB", "USD": "US", "CAD": "CA", "AUD": "AU", "NZD": "NZ"}

class Tok:
    def __init__(s): s.t = token(); s.at = time.time(); s.l = threading.Lock()
    def get(s):
        with s.l:
            if time.time() - s.at > 2400: s.t = token(); s.at = time.time()
            return s.t

def http(tok, method, url, body=None):
    for att in range(6):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, method=method,
                                         headers={"Authorization": "Bearer " + tok.get(), "Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(req, timeout=120))
        except urllib.error.HTTPError as e:
            if e.code in (401, 429, 500, 502, 503): time.sleep(3 * (att + 1)); continue
            raise RuntimeError(f"{e.code} {e.read().decode()[:300]}")
        except Exception:
            time.sleep(3 * (att + 1))
    raise RuntimeError("retries exhausted " + url)

def mc_products(tok):
    """Every product, one at a time and only the fields used here (there are about 75,000, so keep memory low)."""
    page = None
    while True:
        q = {"pageSize": 1000}
        if page: q["pageToken"] = page
        r = http(tok, "GET", f"https://merchantapi.googleapis.com/products/v1/accounts/{MC}/products?" + urllib.parse.urlencode(q))
        for p in r.get("products", []):
            a = p["productAttributes"]
            yield {"name": p["name"], "offerId": p["offerId"], "feedLabel": p.get("feedLabel", ""), "contentLanguage": p.get("contentLanguage"),
                   "productAttributes": {k: a.get(k) for k in ("title", "description", "price")}}
        page = r.get("nextPageToken")
        if not page: return


def from_cents(setting_cents, dia_min, m):   # still used by the older QC scripts
    if not dia_min: return setting_cents
    return setting_cents + int(round(dia_min * m["rate"] * m["proxyFactor"] * 100 + 1e-9))

def cached(path):
    """Products from an earlier dump (one JSON per line: name, offerId, feedLabel, contentLanguage, title, description, price)."""
    for l in open(path):
        p = json.loads(l); p["productAttributes"] = {k: p.get(k) for k in ("title", "description", "price")}; yield p

def main():
    import titles
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    opt = dict((a[2:].split("=") + [True])[:2] for a in sys.argv[1:] if a.startswith("--"))
    D, ST, work = json.load(open(pos[0]))["value"], json.load(open(pos[1])), pos[2]
    only = opt["only"].split(",") if "only" in opt else list(MARKET_OF)
    tol, limit = float(opt.get("tolerance", 0)), int(opt.get("limit", 0))
    for c in MARKET_OF:
        assert len(D.get(c, {})) == 10, f"{c}: a diamond price is missing"
        assert len(ST.get(c, {})) >= 2500, f"{c}: only {len(ST.get(c, {}))} setting prices"
    tok = Tok(); prods = cached(opt["cache"]) if "cache" in opt else mc_products(tok); plan = []; n = {"rings": 0, "price": 0, "title": 0, "no_title_match": 0}
    for p in prods:
        cur = p.get("feedLabel", "").split("_")[0]
        if "_" not in p.get("feedLabel", "") or cur not in only: continue
        v = ST[cur].get(p["offerId"].rsplit("_", 1)[-1])
        if v is None: continue
        n["rings"] += 1; price, metal, shape, _ = v; a = p["productAttributes"]; lang = p["contentLanguage"]
        want = price + D[cur][shape.lower()]
        if not price < want <= price * 2: raise SystemExit(f"implausible price {p['name']} {price} {want}")
        have = int((a.get("price") or {}).get("amountMicros") or 0); up = {}
        if (a.get("price") or {}).get("currencyCode") != cur or abs(have - want * 10000) > max(tol * want * 10000, 0):
            up["price"] = {"amountMicros": str(want * 10000), "currencyCode": cur}; n["price"] += 1
        b = titles.base(lang, a.get("title") or "", metal, shape); d = titles.description(lang, a.get("description") or "")
        if b is not None and d is not None: up["title"], up["description"] = titles.title(lang, b, metal, shape), d; n["title"] += 1
        elif not (a.get("title") or "").startswith(titles.title(lang, "x", metal, shape).split(" – ")[0]): n["no_title_match"] += 1
        if up: plan.append((p["name"].split("/products/")[1], up))
    if len(only) == len(MARKET_OF) and n["rings"] < 50000: raise SystemExit(f"only {n['rings']} ring ads found - nothing sent")
    plan.sort(key=lambda x: ("~SEK_" not in x[0], "~EUR_" not in x[0] or "~de~" not in x[0]))
    if limit: plan = plan[:limit]
    print(json.dumps({"to_update": len(plan), **n}), flush=True)
    json.dump(plan, open(os.path.join(work, "sync_plan.json"), "w"), ensure_ascii=False)
    if "dry-run" in opt or not plan: return
    ok, errs, l, t0 = [0], [], threading.Lock(), time.time()
    def one(item):
        pid, up = item
        url = (f"https://merchantapi.googleapis.com/products/v1/accounts/{MC}/productInputs/{urllib.parse.quote(pid, safe='~')}?"
               + urllib.parse.urlencode({"updateMask": ",".join("productAttributes." + k for k in up), "dataSource": SUPP}))
        try:
            http(tok, "PATCH", url, {"productAttributes": up})
            with l:
                ok[0] += 1
                if ok[0] % 2000 == 0: print(ok[0], round(time.time() - t0), "s", flush=True)
        except Exception as e:
            with l: errs.append((pid, str(e)[:200]))
    with ThreadPoolExecutor(10) as ex: list(ex.map(one, plan))
    print(json.dumps({"updated": ok[0], "errors": len(errs), "first": errs[:3], "seconds": round(time.time() - t0)}), flush=True)
    if errs: sys.exit(2)

if __name__ == "__main__":
    main()
