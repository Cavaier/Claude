"""Save the cheapest lab diamond per shape and currency to the shop metafield andersson.ring_diamond_from,
which the ring pages' search-engine data reads (snippets/as-ring-structured-data.liquid).
Usage: python3 set_diamond_from.py <diamond_mins.json>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh import gql
D = json.load(open(sys.argv[1])); V = D["value"]
CUR = ["SEK", "EUR", "DKK", "CHF", "NOK", "GBP", "USD", "CAD", "AUD", "NZD"]
assert all(len(V.get(c, {})) == 10 for c in CUR), "a shape or currency is missing - nothing saved"
r = gql('{shop{id metafield(namespace:"andersson",key:"ring_diamond_from"){value}}}')["data"]["shop"]
old = json.loads(r["metafield"]["value"]) if r["metafield"] else None
if old and "--force" not in sys.argv:
    for s, p in V["EUR"].items():
        q = old["EUR"].get(s)
        assert not q or 0.5 <= p / q <= 2, f"{s}: jump from {q} to {p} - nothing saved, check by hand (--force to accept)"
e = gql('mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){metafields{id updatedAt} userErrors{field message}}}',
        {"m": [{"ownerId": r["id"], "namespace": "andersson", "key": "ring_diamond_from", "type": "json", "value": json.dumps(V)}]})
print(json.dumps(e.get("data") or e)); sys.exit(bool(e.get("errors") or e["data"]["metafieldsSet"]["userErrors"]))
