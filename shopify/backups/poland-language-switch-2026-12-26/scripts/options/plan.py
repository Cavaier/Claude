import json
B='/tmp/claude-0/s/110193621553/scratchpad/backup/'
en=json.load(open(B+'en_base_options.json')); pl=json.load(open(B+'pl_translations_cavaier_poland.json'))
def tmap(k):
    m={}
    for r in pl[k]:
        for t in r['translations']:
            if t['key']=='name' and t.get('value') and t['value'].strip(): m[r['resourceId']]=t['value']
    return m
om=tmap('PRODUCT_OPTION'); vm=tmap('PRODUCT_OPTION_VALUE')
outdated=sum(1 for k in ('PRODUCT_OPTION','PRODUCT_OPTION_VALUE') for r in pl[k] for t in r['translations'] if t.get('outdated'))
calls=[];skipped=[]
for pid,opts in en.items():
    onames=[om.get(o['id'],o['name']) for o in opts]
    bad=len(set(onames))!=len(onames)
    pc=[]
    for o in opts:
        vn=[vm.get(v['id'],v['name']) for v in o['values']]
        if len(set(vn))!=len(vn): bad=True
        newname=om.get(o['id'],o['name'])
        vals=[{'id':v['id'],'name':vm[v['id']]} for v in o['values'] if v['id'] in vm and vm[v['id']]!=v['name']]
        if newname!=o['name'] or vals:
            pc.append({'pid':pid,'o':{'id':o['id'],'name':newname},'v':vals})
    if bad: skipped.append(pid)
    else: calls+=pc
json.dump(calls,open('/tmp/claude-0/s/110193621553/scratchpad/opt/calls.json','w'),ensure_ascii=False)
print('calls',len(calls),'opt renames',sum(1 for c in calls if c['o']['name']!=[o for o in en[c['pid']] if o['id']==c['o']['id']][0]['name']),'value renames',sum(len(c['v']) for c in calls),'skipped',skipped,'outdated',outdated)
