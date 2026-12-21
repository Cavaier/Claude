"""Put products back from a backup made by export_products.py.

  python3 restore_products.py <backup_dir> <handle> [<handle> ...]   restore these products
  python3 restore_products.py <backup_dir> --missing                  restore every product that no longer exists
  options: --dry-run (show what would happen)  --as-draft  --handle-suffix=-x (restore under another handle, for tests)

Recreates: title, description, type, vendor, tags, SEO, category, template, options, variants (prices, compare-at,
SKU, barcode, tax, stock policy, weight, cost, origin, HS code), product and variant metafields, every photo and video
in order with alt text, variant photos, collections, sales channels, stock levels and all translations.
A product that still exists is never overwritten."""
import os, sys, json, time, mimetypes, urllib.request, urllib.parse, urllib.error, uuid
args=[a for a in sys.argv[1:] if not a.startswith("--")]; flags=[a for a in sys.argv[1:] if a.startswith("--")]
BK=args[0]; DRY="--dry-run" in flags; DRAFT="--as-draft" in flags
SUFFIX=next((f.split("=",1)[1] for f in flags if f.startswith("--handle-suffix=")),"")
SHOP="https://tdngxf-ev.myshopify.com"; API=SHOP+"/admin/api/2026-10/graphql.json"
T=json.load(urllib.request.urlopen(SHOP+"/admin/oauth/access_token",urllib.parse.urlencode({"grant_type":"client_credentials","client_id":os.environ["ANDERSSON_CLIENT_ID"],"client_secret":os.environ["ANDERSSON_CLIENT_SECRET"]}).encode()))["access_token"]
def gql(q,v=None):
    for i in range(8):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(API,json.dumps({"query":q,"variables":v or {}}).encode(),{"X-Shopify-Access-Token":T,"Content-Type":"application/json"}),timeout=180))
            if d.get("errors"):
                if "THROTTLED" in json.dumps(d["errors"]): time.sleep(4); continue
                raise RuntimeError(json.dumps(d["errors"])[:800])
            return d["data"]
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError): time.sleep(4)
    raise RuntimeError("retries exhausted")
def log(*a): print(*a, flush=True)
index=json.load(open(os.path.join(BK,"index.json")))
by_handle={p["handle"]:p for p in index}
def exists(handle):
    return gql('query($h:String!){productByIdentifier(identifier:{handle:$h}){id}}',{"h":handle})["productByIdentifier"]
if "--missing" in flags:
    todo=[p["handle"] for p in index if not exists(p["handle"])]
    log(len(todo),"products are missing:",", ".join(todo) or "none")
else:
    todo=args[1:]
GLOBAL_TR={}
for rt in ("product_option","product_option_value","metafield","media_image"):
    f=os.path.join(BK,"translations",rt+".json")
    GLOBAL_TR[rt]={r["resourceId"]:r for r in json.load(open(f))} if os.path.exists(f) else {}
LOCALES=json.load(open(os.path.join(BK,"export_info.json")))["languages"]

def upload(path, alt, ctype):
    """Staged upload of a local file; returns the resourceUrl to use as originalSource."""
    mime=mimetypes.guess_type(path)[0] or ("video/mp4" if ctype=="VIDEO" else "image/jpeg")
    size=os.path.getsize(path)
    inp={"filename":os.path.basename(path).split("__",1)[-1],"mimeType":mime,"resource":"VIDEO" if ctype=="VIDEO" else ("MODEL_3D" if ctype=="MODEL_3D" else "IMAGE"),"httpMethod":"POST"}
    if ctype in ("VIDEO","MODEL_3D"): inp["fileSize"]=str(size)
    t=gql('mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}',{"i":[inp]})["stagedUploadsCreate"]
    if t["userErrors"]: raise RuntimeError(t["userErrors"])
    tg=t["stagedTargets"][0]
    b=uuid.uuid4().hex; body=b""
    for p in tg["parameters"]:
        body+=f'--{b}\r\nContent-Disposition: form-data; name="{p["name"]}"\r\n\r\n{p["value"]}\r\n'.encode()
    body+=f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{inp["filename"]}"\r\nContent-Type: {mime}\r\n\r\n'.encode()+open(path,"rb").read()+f"\r\n--{b}--\r\n".encode()
    for i in range(4):
        try:
            urllib.request.urlopen(urllib.request.Request(tg["url"],body,{"Content-Type":f"multipart/form-data; boundary={b}"}),timeout=600); break
        except urllib.error.HTTPError as e:
            if e.code in (200,201,204): break
            if i==3: raise
            time.sleep(4)
    return tg["resourceUrl"]

def register(new_id, tr, label):
    """Register saved translations onto a new resource, matching keys; source must be unchanged."""
    if not tr: return 0
    src=gql('query($id:ID!){translatableResource(resourceId:$id){translatableContent{key value digest}}}',{"id":new_id})["translatableResource"]
    if not src: return 0
    cur={c["key"]:c for c in src["translatableContent"]}
    old_src={c["key"]:c["value"] for c in tr.get("source") or tr.get("translatableContent") or []}
    out=[]
    for l in LOCALES:
        for t in tr.get(l.replace("-","_")) or tr.get(l) or []:
            k=t["key"]
            if k in cur and t["value"] and (k not in old_src or old_src[k]==cur[k]["value"]):
                out.append({"locale":l,"key":k,"value":t["value"],"translatableContentDigest":cur[k]["digest"]})
    for i in range(0,len(out),50):
        r=gql('mutation($id:ID!,$t:[TranslationInput!]!){translationsRegister(resourceId:$id,translations:$t){userErrors{field message}}}',{"id":new_id,"t":out[i:i+50]})
        e=r["translationsRegister"]["userErrors"]
        if e: log("   translation errors",label,e[:3])
    return len(out)

def restore(handle):
    p=by_handle.get(handle)
    if not p: log(handle,": not in this backup"); return
    prod=json.load(open(os.path.join(BK,p["folder"],"product.json")))
    new_handle=handle+SUFFIX
    if exists(new_handle): log(new_handle,": already exists, not touched"); return
    log(f"{new_handle}: {len(prod['variants'])} variants, {len(prod['media'])} photos/videos"+(" (dry run)" if DRY else ""))
    if DRY: return
    # 1. media files
    files=[]; media_map={}
    for m in prod["media"]:
        if not m.get("file"): continue
        path=os.path.join(BK,p["folder"],m["file"])
        if not os.path.exists(path): log("   missing file",m["file"]); continue
        url=upload(path, m.get("alt") or "", m["mediaContentType"])
        files.append({"originalSource":url,"alt":m.get("alt") or "","contentType":{"IMAGE":"IMAGE","VIDEO":"VIDEO","MODEL_3D":"MODEL_3D"}[m["mediaContentType"]]})
        media_map[m["id"]]=len(files)-1
    # 2. product with options, variants, metafields, collections
    loc=None
    variants=[]
    for v in prod["variants"]:
        ii=v["inventoryItem"]
        vi={"optionValues":[{"optionName":o["name"],"name":o["value"]} for o in v["selectedOptions"]],
            "price":v["price"],"compareAtPrice":v.get("compareAtPrice"),"sku":v.get("sku"),"barcode":v.get("barcode"),
            "taxable":v.get("taxable"),"inventoryPolicy":v.get("inventoryPolicy"),
            "inventoryItem":{"tracked":ii.get("tracked"),"requiresShipping":ii.get("requiresShipping"),
                             "countryCodeOfOrigin":ii.get("countryCodeOfOrigin"),"harmonizedSystemCode":ii.get("harmonizedSystemCode"),
                             **({"cost":ii["unitCost"]["amount"]} if ii.get("unitCost") else {}),
                             **({"measurement":{"weight":ii["measurement"]["weight"]}} if (ii.get("measurement") or {}).get("weight") else {})},
            "metafields":[{"namespace":m["namespace"],"key":m["key"],"type":m["type"],"value":m["value"]} for m in v["metafields"]]}
        if v.get("featuredMediaId") in media_map:
            vi["file"]=files[media_map[v["featuredMediaId"]]]
        variants.append({k:x for k,x in vi.items() if x is not None})
    has_options=not (len(prod["options"])==1 and prod["options"][0]["name"]=="Title" and prod["options"][0]["values"]==["Default Title"])
    inp={"handle":new_handle,"title":prod["title"],"descriptionHtml":prod["descriptionHtml"],"productType":prod["productType"],
         "vendor":prod["vendor"],"tags":prod["tags"],"status":"DRAFT" if DRAFT else prod["status"],
         "templateSuffix":prod.get("templateSuffix"),"seo":prod.get("seo"),
         "category":(prod.get("category") or {}).get("id"),
         "productOptions":[{"name":o["name"],"position":o["position"],"values":[{"name":x} for x in o["values"]]} for o in prod["options"]],
         "variants":variants,"files":files,
         "metafields":[{"namespace":m["namespace"],"key":m["key"],"type":m["type"],"value":m["value"]} for m in prod["metafields"]],
         "collections":[c["id"] for c in prod["collections"]]}
    inp={k:x for k,x in inp.items() if x not in (None,[],"")} | {"variants":variants}
    r=gql('mutation($i:ProductSetInput!){productSet(synchronous:true,input:$i){product{id handle options{id name optionValues{id name}} variants(first:250){nodes{id selectedOptions{name value} inventoryItem{id}}} media(first:250){nodes{id}}} userErrors{field message code}}}',{"i":inp})["productSet"]
    if r["userErrors"]:
        e=r["userErrors"]
        # collections that no longer exist (e.g. deleted) shouldn't block the product
        if any("collection" in json.dumps(x).lower() for x in e) and "collections" in inp:
            log("   collection problem, retrying without collections:",e[:2]); inp.pop("collections")
            r=gql('mutation($i:ProductSetInput!){productSet(synchronous:true,input:$i){product{id handle options{id name optionValues{id name}} variants(first:250){nodes{id selectedOptions{name value} inventoryItem{id}}} media(first:250){nodes{id}}} userErrors{field message code}}}',{"i":inp})["productSet"]
        if r["userErrors"]: log("   FAILED:",r["userErrors"][:5]); return
    np=r["product"]; log("   created",np["id"])
    # 3. sales channels
    pubs=[s["publication"]["id"] for s in prod.get("salesChannels",[]) if s["isPublished"]]
    if pubs and not DRAFT:
        e=gql('mutation($id:ID!,$i:[PublicationInput!]!){publishablePublish(id:$id,input:$i){userErrors{message}}}',{"id":np["id"],"i":[{"publicationId":x} for x in pubs]})["publishablePublish"]["userErrors"]
        if e: log("   channel errors",e[:3])
    # 4. stock levels
    newv={tuple((o["name"],o["value"]) for o in v["selectedOptions"]):v for v in np["variants"]["nodes"]}
    qs=[]
    for v in prod["variants"]:
        nv=newv.get(tuple((o["name"],o["value"]) for o in v["selectedOptions"]))
        if not nv or not v["inventoryItem"].get("tracked"): continue
        for lv in v["inventoryItem"]["inventoryLevels"]:
            av=next((q["quantity"] for q in lv["quantities"] if q["name"]=="available"),None)
            if av is not None: qs.append({"inventoryItemId":nv["inventoryItem"]["id"],"locationId":lv["location"]["id"],"quantity":av})
    if qs:
        e=gql('mutation($i:InventorySetQuantitiesInput!){inventorySetQuantities(input:$i){userErrors{message}}}',{"i":{"name":"available","reason":"correction","ignoreCompareQuantity":True,"quantities":qs}})["inventorySetQuantities"]["userErrors"]
        if e: log("   stock errors",e[:3])
    # 5. translations: product, options, option values, metafields, photo alt texts
    n=register(np["id"],prod.get("translations"),"product")
    oldopt={o["name"]:o for o in prod["options"]}
    for o in np["options"]:
        old=oldopt.get(o["name"])
        if not old: continue
        n+=register(o["id"],GLOBAL_TR["product_option"].get(old["id"]),"option")
        oldvals={x["name"]:x["id"] for x in old.get("optionValues",[])}
        for ov in o["optionValues"]:
            if ov["name"] in oldvals: n+=register(ov["id"],GLOBAL_TR["product_option_value"].get(oldvals[ov["name"]]),"option value")
    newmf=gql('query($id:ID!){product(id:$id){metafields(first:250){nodes{id namespace key}} variants(first:250){nodes{selectedOptions{name value} metafields(first:100){nodes{id namespace key}}}}}}',{"id":np["id"]})["product"]
    for m in prod["metafields"]:
        nm=next((x for x in newmf["metafields"]["nodes"] if (x["namespace"],x["key"])==(m["namespace"],m["key"])),None)
        if nm: n+=register(nm["id"],GLOBAL_TR["metafield"].get(m["id"]),"metafield")
    nvm={tuple((o["name"],o["value"]) for o in v["selectedOptions"]):v["metafields"]["nodes"] for v in newmf["variants"]["nodes"]}
    for v in prod["variants"]:
        for m in v["metafields"]:
            nm=next((x for x in nvm.get(tuple((o["name"],o["value"]) for o in v["selectedOptions"]),[]) if (x["namespace"],x["key"])==(m["namespace"],m["key"])),None)
            if nm: n+=register(nm["id"],GLOBAL_TR["metafield"].get(m["id"]),"variant metafield")
    oldmedia=[m["id"] for m in prod["media"] if m["id"] in media_map]
    for old,new in zip(oldmedia,np["media"]["nodes"]):
        n+=register(new["id"],GLOBAL_TR["media_image"].get(old),"alt text")
    log(f"   restored: channels {len(pubs)}, stock rows {len(qs)}, translations {n}")
for h in todo:
    try: restore(h)
    except Exception as e: log(h,": ERROR",repr(e)[:300])
