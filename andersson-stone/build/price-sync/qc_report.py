"""Compare QC page/cart readings with the price the sync computes. Exit 1 on a page mismatch.
Usage: python3 qc_report.py <collect.json> <qc.json>"""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from sync import from_cents
C = json.load(open(sys.argv[1])); R = json.load(open(sys.argv[2])); bad = 0
print(f"{'mkt':4}{'variant':>16}{'page From':>12}{'feed price':>12}{'cart total':>12}  result")
for r in R:
    m = C["markets"][r["market"]]; v = m["variants"][r["variant"]]
    want = from_cents(v["price"], (C["mins"].get(v["options"][1]) or {}).get("price"), m)
    page = r.get("pageFrom")
    # exchange rates float during the day: allow 0.3% between the page reading and the computed price
    okp = r["ok"] and page is not None and abs(page - want) <= max(1, want * 0.003)
    bad += not okp
    cart = r.get("cartTotal")
    print(f"{r['market']:4}{r['variant']:>16}{(page or 0)/100:>12.2f}{want/100:>12.2f}{(cart/100 if cart else float('nan')):>12.2f}  "
          f"{'OK' if okp else 'MISMATCH'} {r.get('error','')}")
print("RESULT", "PASS" if not bad else f"FAIL ({bad})")
sys.exit(1 if bad else 0)
