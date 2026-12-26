import json,glob,os,sys
base='/root/.claude/projects/-home-user-Claude/'
files=glob.glob(base+'**/*.jsonl',recursive=True)
files.sort(key=os.path.getmtime)
found={}
def texts(o):
    if isinstance(o,str): yield o
    elif isinstance(o,list):
        for x in o: yield from texts(x)
    elif isinstance(o,dict):
        if o.get('type')=='text' and isinstance(o.get('text'),str): yield o['text']
        for k in ('content','toolUseResult'):
            if k in o: yield from texts(o[k])
def consider(t):
    try: j=json.loads(t)
    except Exception: return
    d=j.get('data') if isinstance(j,dict) else None
    if not isinstance(d,dict): return
    if 'collections' in d and d['collections']['nodes'] and 'descriptionHtml' in d['collections']['nodes'][0]: found['collections']=d['collections']['nodes']
    if 'menus' in d and d['menus']['nodes'] and 'items' in d['menus']['nodes'][0]: found['menus']=d['menus']['nodes']
    if 'pages' in d and d['pages']['nodes']:
        n=d['pages']['nodes'][0]
        if 'body' in n: found['pages_body']=d['pages']['nodes']
        if 'seoT' in n: found['pages_seo']=d['pages']['nodes']
    if 'shop' in d and isinstance(d['shop'],dict) and 'shopPolicies' in d['shop']: found['policies']=d['shop']['shopPolicies']
for f in files:
    for line in open(f,errors='replace'):
        if 'cavaier' not in line and 'gid://shopify' not in line: continue
        try: o=json.loads(line)
        except Exception: continue
        for t in texts(o.get('message',{})):
            consider(t)
            if 'Full output saved to:' in t:
                p=t.split('Full output saved to:')[1].strip().split()[0]
                if os.path.exists(p): consider(open(p).read())
need={'collections':10,'menus':6,'pages_body':11,'pages_seo':11,'policies':6}
ok=all(k in found and len(found[k])==n for k,n in need.items())
print({k:len(v) for k,v in found.items()}, 'OK' if ok else 'INCOMPLETE')
if not ok: sys.exit(1)
seo={p['id']:p for p in found['pages_seo']}
pages=[dict(p, seo_title=seo[p['id']]['seoT'], seo_description=seo[p['id']]['seoD']) for p in found['pages_body']]
out={'store':'cavaier_poland','collections':found['collections'],'pages':pages,'menus':found['menus'],'shopPolicies':found['policies']}
json.dump(out,open(sys.argv[1],'w'),ensure_ascii=False,indent=1)
print('written')
