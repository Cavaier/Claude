import json, re, os, glob
B='/tmp/claude-0/s/110193621553/scratchpad/backup/'
ORIG=B+'theme_pl/original/'; NEW=B+'theme_pl/new/'
d=json.load(open(B+'pl_translations_cavaier_poland.json'))
tr={}
for k in ['ONLINE_STORE_THEME_JSON_TEMPLATE','ONLINE_STORE_THEME_SECTION_GROUP']:
    for r in d[k]:
        for t in r['translations']: tr[t['key']]=t['value']
byfile={}
for key,val in tr.items():
    m=re.match(r'section\.(.+?)\.json\.(.+):([0-9a-z]+)$',key)
    name=m.group(1)
    fn=(name+'.json') if name.startswith('sections/') else 'templates/'+name+'.json'
    byfile.setdefault(fn,[]).append((key,m.group(2).split('.'),val))
unmapped=[]; summary={}
for fn,items in sorted(byfile.items()):
    raw=open(ORIG+fn,encoding='utf-8').read()
    mm=re.match(r'(\s*/\*.*?\*/\s*)',raw,re.S)
    head=mm.group(1); body=raw[len(head):]
    indent=2 if '\n  "sections"' in body or body.startswith('{\n  ') else 1
    data=json.loads(body)
    rt=json.dumps(data,ensure_ascii=False,indent=indent)
    roundtrip = rt==body.rstrip('\n')
    changed=0; same=0
    for key,parts,val in items:
        try:
            sec=data['sections'][parts[0]]
            if len(parts)==2: st=sec['settings']; s=parts[1]
            elif len(parts)==3: st=sec['blocks'][parts[1]]['settings']; s=parts[2]
            else: raise KeyError
            if s not in st or not isinstance(st[s],str): raise KeyError
        except KeyError:
            unmapped.append((fn,key)); continue
        if st[s]==val: same+=1
        else: st[s]=val; changed+=1
    out=head+json.dumps(data,ensure_ascii=False,indent=indent)+('\n' if body.endswith('\n') else '')
    os.makedirs(os.path.dirname(NEW+fn),exist_ok=True)
    open(NEW+fn,'w',encoding='utf-8').write(out)
    summary[fn]=(len(items),changed,same,roundtrip)
    print(f'{fn}: keys={len(items)} changed={changed} already_same={same} roundtrip_exact={roundtrip}')
print('UNMAPPED',unmapped)
