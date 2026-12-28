# upload.py <plan.json>: plan = {"root": folder id, "files": [[ "A/B/C", "/local/file", "remote name" ], ...]}
# Creates missing folders under root, skips files that already exist there, uploads the rest (2 at a time).
import sys,json,os,time,urllib.request,urllib.error,mimetypes
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from client import token
A='d44f51af-c2ae-4022-8d38-9b6a55180eb3';T=token()
def api(m,p,b=None):
    for i in range(8):
        r=urllib.request.Request('https://api.frame.io'+p,method=m,data=json.dumps(b).encode() if b else None,headers={'Authorization':'Bearer '+T,'User-Agent':'cavaier-uploader/1.0','Content-Type':'application/json'})
        try: return json.load(urllib.request.urlopen(r,timeout=60))
        except urllib.error.HTTPError as e:
            if e.code!=429 or i==7: raise SystemExit(f'{m} {p} {e.code} {e.read()[:300]}')
            time.sleep(1.5*(i+1))
def kids(f):
    o=[];p=f'/v4/accounts/{A}/folders/{f}/children?page_size=100'
    while p: d=api('GET',p);o+=d['data'];p=(d.get('links') or {}).get('next')
    return o
plan=json.load(open(sys.argv[1]));ids={'':plan['root']};have={}
def folder(path):
    if path in ids: return ids[path]
    par,_,n=path.rpartition('/');pid=folder(par)
    m=[k for k in kids(pid) if k['type']=='folder' and k['name']==n]
    ids[path]=m[0]['id'] if m else api('POST',f'/v4/accounts/{A}/folders/{pid}/folders',{'data':{'name':n}})['data']['id']
    return ids[path]
def up(x):
    path,loc,name=x
    if name in have[path]: return 'skip '+path+'/'+name
    d=api('POST',f'/v4/accounts/{A}/folders/{ids[path]}/files/local_upload',{'data':{'name':name,'file_size':os.path.getsize(loc)}})['data']
    with open(loc,'rb') as f:
        for u in d['upload_urls']:
            b=f.read(u['size'])
            for i in range(4):
                try:
                    urllib.request.urlopen(urllib.request.Request(u['url'],data=b,method='PUT',headers={'Content-Type':d['media_type'],'x-amz-acl':'private'}),timeout=100);break
                except urllib.error.URLError as e:
                    if i==3: raise
                    time.sleep(2)
    return 'ok '+path+'/'+name
for p in dict.fromkeys(x[0] for x in plan['files']): have[p]={k['name'] for k in kids(folder(p))}
with ThreadPoolExecutor(2) as e:
    for r in e.map(up,plan['files']): print(r,flush=True)
json.dump(ids,open(sys.argv[1]+'.ids','w'))
