"""Andersson Stone: complete product backup.
Per product: product.json (all fields, options, variants with prices/SKU/stock/weights, metafields, SEO, category,
collections, sales channels, translations in every language) + every photo and video file.
Also: product option/value, metafield and media alt-text translations (all languages).
Usage: python3 export_products.py <out_dir>     (credentials from ANDERSSON_CLIENT_ID/SECRET, never printed)"""
import os, sys, json, re, time, urllib.request, urllib.parse, urllib.error, concurrent.futures as cf
OUT=sys.argv[1]
SHOP="https://tdngxf-ev.myshopify.com"; API=SHOP+"/admin/api/2026-10/graphql.json"
T=json.load(urllib.request.urlopen(SHOP+"/admin/oauth/access_token",urllib.parse.urlencode({"grant_type":"client_credentials","client_id":os.environ["ANDERSSON_CLIENT_ID"],"client_secret":os.environ["ANDERSSON_CLIENT_SECRET"]}).encode()))["access_token"]
def gql(q,v=None):
    for i in range(8):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(API,json.dumps({"query":q,"variables":v or {}}).encode(),{"X-Shopify-Access-Token":T,"Content-Type":"application/json"}),timeout=120))
            if d.get("errors"):
                if "THROTTLED" in json.dumps(d["errors"]): time.sleep(4); continue
                raise SystemExit(json.dumps(d["errors"])[:800])
            return d["data"]
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError): time.sleep(4)
    raise SystemExit("retries exhausted")
locales=[l["locale"] for l in gql("{shopLocales{locale primary}}")["shopLocales"] if not l["primary"]]
TR=" ".join(f'{l.replace("-","_")}:translations(locale:"{l}"){{key value outdated}}' for l in locales)
Q='''query($id:ID!,$mc:String,$vc:String){product(id:$id){id legacyResourceId handle title status productType vendor tags descriptionHtml templateSuffix
 createdAt updatedAt publishedAt giftCardTemplateSuffix isGiftCard requiresSellingPlan
 seo{title description} category{id fullName}
 options{id name position values optionValues{id name}}
 collections(first:100){nodes{id handle title}}
 resourcePublicationsV2(first:30){nodes{isPublished publishDate publication{id name}}}
 metafields(first:250){nodes{id namespace key type value}}
 media(first:250,after:$mc){pageInfo{hasNextPage endCursor} nodes{id alt mediaContentType status
   ... on MediaImage{image{url width height}} ... on Video{sources{url mimeType width height}} ... on ExternalVideo{originUrl} ... on Model3d{sources{url mimeType}}}}
 variants(first:250,after:$vc){pageInfo{hasNextPage endCursor} nodes{id legacyResourceId title sku barcode price compareAtPrice taxable taxCode inventoryPolicy position
   inventoryQuantity selectedOptions{name value}
   inventoryItem{id tracked requiresShipping countryCodeOfOrigin harmonizedSystemCode unitCost{amount currencyCode}
     measurement{weight{value unit}} inventoryLevels(first:10){nodes{location{id name} quantities(names:["available","on_hand","committed"]){name quantity}}}}
   media(first:1){nodes{id}} metafields(first:100){nodes{id namespace key type value}}}}}}'''
ids=[]; cur=None
while True:
    d=gql('query($c:String){products(first:100,after:$c){pageInfo{hasNextPage endCursor} nodes{id productType handle}}}',{"c":cur})["products"]
    ids+=d["nodes"]
    if not d["pageInfo"]["hasNextPage"]: break
    cur=d["pageInfo"]["endCursor"]
print(len(ids),"products; languages:",locales,flush=True)
def safe(s): return re.sub(r"[^A-Za-z0-9._-]","_",s)[:120]
def translations(rid):
    r=gql('query($id:ID!){translatableResource(resourceId:$id){translatableContent{key value locale} %s}}'%TR,{"id":rid})["translatableResource"]
    return {"source":r["translatableContent"], **{l:r[l.replace("-","_")] for l in locales}} if r else None
dl=[]; index=[]
for n,p in enumerate(ids):
    mc=vc=None; media=[]; variants=[]; prod=None
    while True:
        r=gql(Q,{"id":p["id"],"mc":mc,"vc":vc})["product"]; prod=prod or r
        media+=r["media"]["nodes"]; variants+=r["variants"]["nodes"]
        mh=r["media"]["pageInfo"]["hasNextPage"]; vh=r["variants"]["pageInfo"]["hasNextPage"]
        if not (mh or vh): break
        mc=r["media"]["pageInfo"]["endCursor"] if mh else mc; vc=r["variants"]["pageInfo"]["endCursor"] if vh else vc
    d=os.path.join(OUT,"products",safe(p["productType"] or "other"),safe(p["handle"])); os.makedirs(d+"/media",exist_ok=True)
    for i,m in enumerate(media):
        m["position"]=i; u=None
        if m["mediaContentType"]=="IMAGE" and m.get("image"):
            u=m["image"]["url"]; f=f"{i:03d}__"+safe(urllib.parse.urlparse(u).path.rsplit('/',1)[1])
        elif m["mediaContentType"]=="VIDEO" and m.get("sources"):
            s=max(m["sources"],key=lambda x:(x["width"] or 0)); u=s["url"]; f=f"{i:03d}__video_"+safe(urllib.parse.urlparse(u).path.rsplit('/',1)[1])
        elif m["mediaContentType"]=="MODEL_3D" and m.get("sources"):
            u=m["sources"][0]["url"]; f=f"{i:03d}__model_"+safe(urllib.parse.urlparse(u).path.rsplit('/',1)[1])
        if u: m["file"]="media/"+f; dl.append((u,os.path.join(d,"media",f)))
        else: m["file"]=None
    prod=dict(prod); prod.pop("media",None); prod.pop("variants",None)
    for k in ("metafields","collections"): prod[k]=prod[k]["nodes"]
    prod["salesChannels"]=prod.pop("resourcePublicationsV2")["nodes"]
    prod["media"]=media
    for v in variants:
        v["metafields"]=v["metafields"]["nodes"]; v["featuredMediaId"]=v["media"]["nodes"][0]["id"] if v["media"]["nodes"] else None; v.pop("media")
        v["inventoryItem"]["inventoryLevels"]=v["inventoryItem"]["inventoryLevels"]["nodes"]
    prod["variants"]=variants
    prod["translations"]=translations(p["id"])
    json.dump(prod,open(d+"/product.json","w"),indent=1,ensure_ascii=False)
    index.append({"handle":p["handle"],"title":prod["title"],"type":p["productType"],"status":prod["status"],"folder":os.path.relpath(d,OUT),"photos_videos":len(media),"variants":len(variants)})
    if n%20==0: print(" ",n,"products read",flush=True)
json.dump(index,open(OUT+"/index.json","w"),indent=1,ensure_ascii=False)
# translations that belong to options, option values, product metafields and photo alt texts
os.makedirs(OUT+"/translations",exist_ok=True)
for rt in ("PRODUCT_OPTION","PRODUCT_OPTION_VALUE","METAFIELD","MEDIA_IMAGE"):
    allr=[]; cur=None
    while True:
        d=gql('query($c:String){translatableResources(first:100,after:$c,resourceType:%s){pageInfo{hasNextPage endCursor} nodes{resourceId translatableContent{key value} %s}}}'%(rt,TR),{"c":cur})["translatableResources"]
        allr+=[x for x in d["nodes"] if any(x.get(l.replace("-","_")) for l in locales)]
        if not d["pageInfo"]["hasNextPage"]: break
        cur=d["pageInfo"]["endCursor"]
    json.dump(allr,open(f"{OUT}/translations/{rt.lower()}.json","w"),indent=1,ensure_ascii=False)
    print(rt,len(allr),"with translations",flush=True)
print(len(dl),"files to download",flush=True)
def get(x):
    u,f=x
    if os.path.exists(f) and os.path.getsize(f)>0: return 1
    for i in range(5):
        try:
            urllib.request.urlretrieve(u,f+".part"); os.replace(f+".part",f); return 1
        except Exception: time.sleep(3)
    print("FAILED",f,flush=True); return 0
with cf.ThreadPoolExecutor(12) as ex: ok=sum(ex.map(get,dl))
print("downloaded",ok,"of",len(dl),flush=True)
json.dump({"exported_at":time.strftime("%Y-%m-%d %H:%M UTC",time.gmtime()),"products":len(ids),"files":len(dl),"downloaded":ok,"languages":locales},open(OUT+"/export_info.json","w"),indent=1)
