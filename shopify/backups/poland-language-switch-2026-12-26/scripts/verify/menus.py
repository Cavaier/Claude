import json
d=json.load(open('backup/pl_translations_cavaier_poland.json'))
e=json.load(open('backup/en_base_content.json'))
L={r['resourceId'].split('/')[-1]:{t['key']:t['value'] for t in r['translations']}.get('title') for r in d['LINK']}
M={r['resourceId']:{t['key']:t['value'] for t in r['translations']}.get('title') for r in d['MENU']}
used=set()
def conv(it):
    n=it['id'].split('/')[-1]
    assert L.get(n), n
    used.add(n)
    o={'id':it['id'],'title':L[n],'type':it['type'],'url':it['url'],'resourceId':it['resourceId'],'tags':it['tags'],'items':[conv(c) for c in it.get('items',[])]}
    return o
v={}
for i,m in enumerate(e['menus']):
    v['m%d'%i]={'id':m['id'],'title':M.get(m['id']) or m['title'],'handle':m['handle'],'items':[conv(x) for x in m['items']]}
print(len(used), set(L)-used, [k for k in M if k not in [m['id'] for m in e['menus']]])
print(json.dumps(v,ensure_ascii=True))
