# Setting (variant) price of every ring variant in each market, as Shopify prices it there.
import json, sys
from sh import gql
CTRY=["SE","DE","DK","CH","NO","GB","US","CA","AU","NZ"]
def fetch():
    al=" ".join(f'{c}:contextualPricing(context:{{country:{c}}}){{price{{amount currencyCode}}}}' for c in CTRY)
    out={}; after=None
    while True:
        r=gql('query($a:String){products(first:2,after:$a,query:"product_type:setting status:active"){pageInfo{hasNextPage endCursor} nodes{handle variants(first:100){nodes{id selectedOptions{name value} %s}}}}}'%al,{"a":after})
        if "errors" in r: raise SystemExit(r["errors"])
        P=r["data"]["products"]
        for p in P["nodes"]:
            for v in p["variants"]["nodes"]:
                vid=v["id"].split("/")[-1]; o={x["name"]:x["value"] for x in v["selectedOptions"]}
                out[vid]={"handle":p["handle"],"shape":o.get("Shape"),"prices":{c:v[c]["price"] for c in CTRY}}
        if not P["pageInfo"]["hasNextPage"]: break
        after=P["pageInfo"]["endCursor"]
    return out
if __name__=="__main__":
    d=fetch(); json.dump(d,open(sys.argv[1],"w")); print("variants",len(d), file=sys.stderr)
