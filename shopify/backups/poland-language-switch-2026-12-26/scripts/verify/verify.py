import json,glob,os,runpy,sys,io,contextlib
# reuse extractor to get latest results into temp file
sys.argv=['x','/tmp/claude-0/s/110193621553/scratchpad/backup/_after.json']
with contextlib.redirect_stdout(io.StringIO()): runpy.run_path('/tmp/claude-0/s/110193621553/scratchpad/scripts/extract_en.py')
a=json.load(open('backup/_after.json'))
e=json.load(open('backup/en_base_content.json'))
d=json.load(open('backup/pl_translations_cavaier_poland.json'))
tr=lambda r:{t['key']:t['value'] for t in r['translations']}
bad=[]
C={c['id']:c for c in a['collections']}; CE={c['id']:c for c in e['collections']}
nc=0
for r in d['COLLECTION']:
    t=tr(r); c=C[r['resourceId']]; ce=CE[r['resourceId']]
    if not t: 
        if c!=ce: bad.append(('coll-untouched-changed',r['resourceId']))
        continue
    exp={'title':t.get('title',ce['title']),'descriptionHtml':t.get('body_html',ce['descriptionHtml']),'handle':ce['handle'],
         'seo':{'title':t.get('meta_title',ce['seo']['title']),'description':t.get('meta_description',ce['seo']['description'])}}
    for k,v in exp.items():
        if c[k]!=v: bad.append(('coll',r['resourceId'],k))
    nc+=1
P={p['id']:p for p in a['pages']}; PE={p['id']:p for p in e['pages']}
np_=0
for r in d['PAGE']:
    t=tr(r); p=P[r['resourceId']]
    if p['title']!=t['title'] or p['body']!=t['body_html'] or p['handle']!=PE[r['resourceId']]['handle']: bad.append(('page',r['resourceId']))
    else: np_+=1
L={r['resourceId'].split('/')[-1]:tr(r)['title'] for r in d['LINK']}
M={r['resourceId']:tr(r)['title'] for r in d['MENU']}
def strip(items): return [(i['id'],i['type'],i['url'],i['resourceId'],tuple(i['tags']),strip(i.get('items',[]))) for i in items]
def titles(items,out):
    for i in items: out.append((i['id'],i['title'])); titles(i.get('items',[]),out)
    return out
AM={m['id']:m for m in a['menus']}; nm=0; nl=0
for m in e['menus']:
    x=AM[m['id']]
    if strip(x['items'])!=strip(m['items']) or x['handle']!=m['handle']: bad.append(('menu-structure',m['id']))
    if x['title']!=M[m['id']]: bad.append(('menu-title',m['id']))
    for iid,tt in titles(x['items'],[]):
        if tt!=L[iid.split('/')[-1]]: bad.append(('link',iid))
        else: nl+=1
    nm+=1
SP={p['id']:p for p in a['shopPolicies']}; SE={p['id']:p for p in e['shopPolicies']}; ns=0
for r in d['SHOP_POLICY']:
    b=tr(r)['body']; cur=SP[r['resourceId']]['body']
    if cur==b: ns+=1
    elif cur==SE[r['resourceId']]['body']: print('policy unchanged (EN):',SE[r['resourceId']]['type'])
    else: bad.append(('policy',r['resourceId']))
print(dict(collections=nc,pages=np_,menus=nm,links=nl,policies=ns),'BAD:',bad)
