"""Ring price sync: make every ring's Google price equal the ring page's "From" price
(setting price in that market + cheapest in-stock lab diamond for the shape, converted
exactly like assets/as-ring.js does). Only changed prices are written, into the
supplemental data source, so titles and other fixes stay untouched.

Usage: python3 sync.py <collect.json> <workdir> [--dry-run]
"""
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
    out, page = [], None
    while True:
        q = {"pageSize": 1000}
        if page: q["pageToken"] = page
        r = http(tok, "GET", f"https://merchantapi.googleapis.com/products/v1/accounts/{MC}/products?" + urllib.parse.urlencode(q))
        out += r.get("products", []); page = r.get("nextPageToken")
        if not page: return out

def from_cents(setting_cents, dia_min, m):
    """Same arithmetic as Ring.prototype.renderPrice: sp + Math.round(mLab * factor * 100)."""
    if not dia_min: return setting_cents                      # no diamond found -> page shows the setting price
    factor = m["rate"] * m["proxyFactor"]
    return setting_cents + int(round(dia_min * factor * 100 + 1e-9))

def main():
    cj, work = sys.argv[1], sys.argv[2]; dry = "--dry-run" in sys.argv
    C = json.load(open(cj))
    # --- safety checks on the collected data
    assert set(C["markets"]) == set(MARKET_OF.values()), "markets missing"
    assert sum(1 for v in C["mins"].values() if v) >= 8, "too few diamond minimums - diamond app may be down"
    for c, m in C["markets"].items():
        assert len(m["variants"]) >= 2500, f"{c}: only {len(m['variants'])} variants read"
    tok = Tok()
    prods = mc_products(tok)
    plan, skipped = [], {"not_ring": 0, "no_market_price": 0}
    for p in prods:
        fl = p.get("feedLabel", ""); cur = fl.split("_")[0]
        if cur not in MARKET_OF or "_" not in fl: continue
        vid = p["offerId"].rsplit("_", 1)[-1]
        m = C["markets"][MARKET_OF[cur]]
        v = m["variants"].get(vid)
        if v is None:
            skipped["not_ring"] += 1; continue
        shape = v["options"][1] if len(v["options"]) > 1 else None
        want = from_cents(v["price"], (C["mins"].get(shape) or {}).get("price"), m)
        if not (v["price"] <= want <= v["price"] * 2): raise SystemExit(f"implausible price {p['name']} {want}")
        have = p["productAttributes"].get("price", {})
        want_micros = str(want * 10000)
        if have.get("amountMicros") != want_micros or have.get("currencyCode") != m["currency"]:
            plan.append((p["name"].split("/products/")[1], {"amountMicros": want_micros, "currencyCode": m["currency"]},
                         have.get("amountMicros")))
    rings = sum(1 for p in prods if p["offerId"].rsplit("_", 1)[-1] in C["markets"]["DE"]["variants"] and "_" in p.get("feedLabel", ""))
    summary = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "ring_items": rings, "to_update": len(plan), "skipped": skipped, "dry_run": dry}
    json.dump({"summary": summary, "plan": plan}, open(os.path.join(work, "sync_plan.json"), "w"))
    print(json.dumps(summary), flush=True)
    if dry or not plan: return
    ok, errs, l = [0], [], threading.Lock()
    def one(item):
        pid, price, _ = item
        url = (f"https://merchantapi.googleapis.com/products/v1/accounts/{MC}/productInputs/{urllib.parse.quote(pid, safe='~')}?"
               + urllib.parse.urlencode({"updateMask": "productAttributes.price", "dataSource": SUPP}))
        try:
            http(tok, "PATCH", url, {"productAttributes": {"price": price}})
            with l: ok[0] += 1
        except Exception as e:
            with l: errs.append((pid, str(e)[:200]))
    with ThreadPoolExecutor(10) as ex: list(ex.map(one, plan))
    summary.update(updated=ok[0], errors=len(errs))
    json.dump({"summary": summary, "errors": errs[:50]}, open(os.path.join(work, "sync_result.json"), "w"))
    print(json.dumps(summary), flush=True)
    if errs: print("first errors:", errs[:3]); sys.exit(2)

if __name__ == "__main__":
    main()
