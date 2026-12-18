import os, json, urllib.request, urllib.parse, time
SHOP="tdngxf-ev.myshopify.com"; V="2025-07"; _t=None
def tok():
    global _t
    if not _t:
        d=urllib.parse.urlencode({"grant_type":"client_credentials","client_id":os.environ["ANDERSSON_CLIENT_ID"],"client_secret":os.environ["ANDERSSON_CLIENT_SECRET"]}).encode()
        _t=json.load(urllib.request.urlopen(f"https://{SHOP}/admin/oauth/access_token",d))["access_token"]
    return _t
def gql(q, v=None):
    for i in range(4):
        req=urllib.request.Request(f"https://{SHOP}/admin/api/{V}/graphql.json",data=json.dumps({"query":q,"variables":v or {}}).encode(),headers={"X-Shopify-Access-Token":tok(),"Content-Type":"application/json"})
        r=json.load(urllib.request.urlopen(req,timeout=120))
        if any(e.get("extensions",{}).get("code")=="THROTTLED" for e in r.get("errors",[]) or []): time.sleep(3); continue
        return r
    return r
