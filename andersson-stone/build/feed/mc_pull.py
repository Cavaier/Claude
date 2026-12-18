import sys, json, urllib.request, urllib.parse
sys.path.insert(0, "/home/user/Claude/andersson-stone/build")
from gads import token
tok = token(); MC = "5710276899"
out = open("mc_products.jsonl", "w"); page = None; n = 0
while True:
    q = {"pageSize": 1000}
    if page: q["pageToken"] = page
    url = f"https://merchantapi.googleapis.com/products/v1/accounts/{MC}/products?" + urllib.parse.urlencode(q)
    for attempt in range(4):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": "Bearer " + tok}), timeout=120)); break
        except Exception as e:
            print("retry", e, file=sys.stderr)
    else: raise SystemExit("failed")
    for p in r.get("products", []):
        out.write(json.dumps(p) + "\n"); n += 1
    page = r.get("nextPageToken")
    if not page: break
print("total", n)
