import json, glob, os, re, sys
B='/tmp/claude-0/s/110193621553/scratchpad/backup/'
files=glob.glob('/root/.claude/projects/-home-user-Claude/**/*.jsonl', recursive=True)
texts=[]
def walk(o):
    if isinstance(o,str):
        if '"optionValues"' in o: texts.append(o)
        m=re.findall(r'Full output saved to: (\S+)',o)
        for p in m:
            try: texts.append(open(p).read())
            except Exception: pass
    elif isinstance(o,dict):
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
for f in files:
    for line in open(f, errors='replace'):
        if 'optionValues' not in line and 'Full output saved' not in line: continue
        try: walk(json.loads(line))
        except Exception: pass
prods={}
dec=json.JSONDecoder()
for t in texts:
    i=t.find('{')
    while i!=-1:
        try:
            obj,end=dec.raw_decode(t,i)
        except Exception:
            i=t.find('{',i+1); continue
        try:
            nodes=obj['data']['products']['nodes']
            for n in nodes:
                if 'options' in n and all('optionValues' in o for o in n['options']):
                    prods[n['id']]=[{'id':o['id'],'name':o['name'],'position':o.get('position'),
                        'values':[{'id':v['id'],'name':v['name']} for v in o['optionValues']]} for o in n['options']]
        except Exception: pass
        i=t.find('{',end)
out=sys.argv[1]
json.dump(prods,open(out,'w'),ensure_ascii=False,indent=1)
pl=json.load(open(B+'pl_translations_cavaier_poland.json'))
oids={o['id'] for p in prods.values() for o in p}
vids={v['id'] for p in prods.values() for o in p for v in o['values']}
mo=[r['resourceId'] for r in pl['PRODUCT_OPTION'] if r['resourceId'] not in oids]
mv=[r['resourceId'] for r in pl['PRODUCT_OPTION_VALUE'] if r['resourceId'] not in vids]
print('products',len(prods),'options',len(oids),'values',len(vids),'missing opt',len(mo),'missing val',len(mv))
print(mo[:5],mv[:5])
