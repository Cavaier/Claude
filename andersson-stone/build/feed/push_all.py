import json, sys, time, threading, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"/home/user/Claude/andersson-stone/build"); from gads import token
DS="accounts/5710276899/dataSources/10805778141"
URL="https://merchantapi.googleapis.com/products/v1/accounts/5710276899/productInputs:insert?"+urllib.parse.urlencode({"dataSource":DS})
lock=threading.Lock(); tok={"t":token(),"at":time.time()}; stats={"ok":0,"err":0}; errs=[]
def gettok():
  with lock:
    if time.time()-tok["at"]>2400: tok["t"]=token(); tok["at"]=time.time()
    return tok["t"]
def one(job):
  fl,lang,o=job
  b={"offerId":o["offerId"],"contentLanguage":lang,"feedLabel":fl,"productAttributes":{k:v for k,v in o.items() if k!="offerId"}}
  for att in range(6):
    try:
      urllib.request.urlopen(urllib.request.Request(URL,data=json.dumps(b).encode(),method="POST",headers={"Authorization":"Bearer "+gettok(),"Content-Type":"application/json"}),timeout=60)
      with lock: stats["ok"]+=1
      return
    except urllib.error.HTTPError as e:
      if e.code in (429,500,502,503,401): time.sleep(3*(att+1)); continue
      with lock: stats["err"]+=1; errs.append((fl,lang,o["offerId"],e.code,e.read().decode()[:300]))
      return
    except Exception: time.sleep(3*(att+1))
  with lock: stats["err"]+=1; errs.append((fl,lang,o["offerId"],"retries"))
jobs=[(f["fl"],f["lang"],o) for f in json.load(open(sys.argv[1])) for o in f["items"]]
print("jobs",len(jobs),flush=True); t0=time.time()
def mon():
  while True:
    time.sleep(60); print(time.strftime("%H:%M"),stats,flush=True)
threading.Thread(target=mon,daemon=True).start()
with ThreadPoolExecutor(10) as ex: list(ex.map(one,jobs))
print("DONE",stats,"min",round((time.time()-t0)/60,1),flush=True)
json.dump(errs,open(sys.argv[1]+".errors.json","w"))
for e in errs[:5]: print(e)
