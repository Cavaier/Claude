import json, re, collections
from sh import gql
from langs import L
eng={n["handle"] for n in gql('{collectionByHandle(handle:"engagement-rings"){products(first:100){nodes{handle}}}}')["data"]["collectionByHandle"]["products"]["nodes"]}
P=[json.loads(l) for l in open("mc_products.jsonl")]
def build(fl, lang):
  T=L[lang]; out=[]; bad=[]
  def eng_metal(m):
    if m=="950 Platinum": return T["plat"][0],T["plat"][1],T["plat"][1]
    k,c,_=m.split(" "); return f"{k} {T['col'][c][0]}",T["col"][c][1],f"{k} {T['gold']}"
  def loc_metal(m):
    k=m.split(" ")[0]; rest=m[len(k)+1:]
    return m, rest[0].upper()+rest[1:], f"{k} {T['gold']}"
  for p in P:
    if p.get("feedLabel")!=fl or p.get("contentLanguage")!=lang: continue
    pa=p["productAttributes"]; typ=(pa.get("productTypes") or [""])[0]; t=pa["title"]
    d={x["attributeName"]:x["attributeValue"] for x in pa.get("productDetails",[])}
    handle=pa["link"].split("/products/")[1].split("?")[0]
    o={"offerId":p["offerId"],"gender":"FEMALE","ageGroup":"ADULT","condition":"NEW","customLabel1":handle}
    if typ=="setting":
      m,s=d["metal"],d["shape"]; suf=f" {m} / {s}"
      if not t.endswith(suf): bad.append(t); continue
      b=t[:-len(suf)]; ie=handle in eng
      if ie and T["engw"] not in b.lower(): b+=T["engsuf"]
      ml,col,mat=eng_metal(m)
      o.update(title=T["ring"](b,ml,T["sh"][s]),description=(T["rdesc"]+pa["description"])[:5000],googleProductCategory="200",
               productTypes=[T["pt"][1 if ie else 0]],customLabel0="forlovningsring" if ie else "ring",color=col,material=mat)
    elif typ in ("earrings","tennis_bracelet"):
      m=d[T["mk"]]; dt=d[T["tk"]]; ln=d.get(T["lk"])
      suf=f" {m} / {ln} / {dt}" if ln else f" {m} / {dt}"
      if not t.endswith(suf): bad.append(t); continue
      b=t[:-len(suf)]; ml,col,mat=loc_metal(m); dpl=T["labpl"] if dt==T["lab"] else T["natpl"]
      if typ=="earrings": o.update(title=T["ear"](b,ml,dpl),googleProductCategory="194",productTypes=[T["pt"][2]],customLabel0="orhangen")
      else: o.update(title=T["ten"](b,ml,ln,dpl),googleProductCategory="191",productTypes=[T["pt"][3]],customLabel0="tennisarmband")
      o.update(color=col,material=mat,customLabel2="lab" if dt==T["lab"] else "natural")
    elif typ=="diamond":
      mm=re.match(r"([\d.]+)ct (\w+) Lab Grown Diamond \(Colour (\w+), Clarity (\w+), IGI Certified\)",t)
      if not mm: bad.append(t); continue
      ct,shape,colr,cl=mm.groups()
      if lang!="en": ct=ct.replace(".",",")
      o.update(title=T["dia"](ct,T["sh"][shape],colr,cl),customLabel0="diamant")
    else: bad.append(t); continue
    out.append(o)
  return out,bad
if __name__=="__main__":
  done={("EUR_106462478667","de"),("SEK_115939410251","sv")}
  feeds=sorted({(p["feedLabel"],p["contentLanguage"]) for p in P if "_" in p["feedLabel"]}-done)
  allj=[]; import random; random.seed(5)
  for fl,lang in feeds:
    o,b=build(fl,lang); print(fl,lang,len(o),"bad",len(b),b[:2])
    allj.append({"fl":fl,"lang":lang,"items":o})
  json.dump(allj,open("supp_rest.json","w"),ensure_ascii=False)
  seen=set()
  for f in allj:
    if f["lang"] in seen: continue
    seen.add(f["lang"])
    for x in random.sample(f["items"],3): print(f["lang"],"|",x["title"])
  print("max title",max(len(x["title"]) for f in allj for x in f["items"]))
