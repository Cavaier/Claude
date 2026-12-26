import json, glob
B='/tmp/claude-0/s/110193621553/scratchpad/backup/'
en=json.load(open(B+'en_base_options.json')); pl=json.load(open(B+'pl_translations_cavaier_poland.json'))
tm={}
for k in ('PRODUCT_OPTION','PRODUCT_OPTION_VALUE'):
    for r in pl[k]:
        for t in r['translations']:
            if t['key']=='name' and t.get('value','').strip(): tm[r['resourceId']]=t['value']
cur=None; dec=json.JSONDecoder()
def walk(o):
    global cur
    if isinstance(o,str):
        if '"vc"' in o and '"optionValues"' in o:
            i=o.find('{')
            try:
                obj,_=dec.raw_decode(o,i); cur=obj['data']['products']['nodes']
            except Exception: pass
    elif isinstance(o,dict): [walk(v) for v in o.values()]
    elif isinstance(o,list): [walk(v) for v in o]
for f in glob.glob('/root/.claude/projects/-home-user-Claude/**/*.jsonl', recursive=True):
    for line in open(f,errors='replace'):
        if '\\"vc\\"' in line or '"vc"' in line:
            try: walk(json.loads(line))
            except Exception: pass
now={n['id']:n for n in cur}
bad=[]; ok_o=ok_v=unchanged=0
for pid,opts in en.items():
    n=now.get(pid)
    if not n: bad.append(('missing product',pid)); continue
    if [o['id'] for o in n['options']]!=[o['id'] for o in opts]: bad.append(('option set/order',pid))
    nm={o['id']:o for o in n['options']}
    for o in opts:
        c=nm.get(o['id'])
        if not c: continue
        if c['position']!=o['position']: bad.append(('pos',o['id']))
        exp=tm.get(o['id'],o['name'])
        if c['name']!=exp: bad.append(('optname',o['id']))
        elif exp!=o['name']: ok_o+=1
        if [v['id'] for v in c['optionValues']]!=[v['id'] for v in o['values']]: bad.append(('values set/order',o['id']))
        cv={v['id']:v['name'] for v in c['optionValues']}
        for v in o['values']:
            e=tm.get(v['id'],v['name'])
            if cv.get(v['id'])!=e: bad.append(('valname',v['id']))
            elif e!=v['name']: ok_v+=1
            else: unchanged+=1
print('products now',len(now),'options renamed',ok_o,'values renamed',ok_v,'values unchanged(same/no translation)',unchanged,'mismatches',bad)
