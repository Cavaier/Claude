import json,sys
pl=json.load(open('backup/pl_translations_cavaier_poland.json'))['PRODUCT']
out=[]
for p in pl:
    t={x['key']:x['value'] for x in p['translations']}
    v={'id':p['resourceId']}
    if t.get('title'): v['title']=t['title']
    if t.get('body_html'): v['descriptionHtml']=t['body_html']
    if t.get('product_type'): v['productType']=t['product_type']
    seo={}
    if t.get('meta_title'): seo['title']=t['meta_title']
    if t.get('meta_description'): seo['description']=t['meta_description']
    if seo: v['seo']=seo
    out.append(v)
json.dump(out,open('backup/pl_product_payloads.json','w'),ensure_ascii=False)
a,b=int(sys.argv[1]),int(sys.argv[2])
for i in range(a,min(b,len(out))):
    print(i, json.dumps({'p':out[i]},ensure_ascii=False))
