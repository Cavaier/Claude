import sys,json,os,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
OUT=os.path.dirname(os.path.abspath(__file__))+'/'
fi={r['resourceId']:r for r in json.load(open(OUT+'fi_translations_cavaier_finland.json'))}
q=json.load(open(ROOT+'tool-results/toolu_0134GhdnEMhvjj4CpVQyaG1z.txt'))['data']
def tc(rid):
    return {x['key']:x.get('value') for x in (fi.get(rid,{}).get('translatableContent') or [])}
prods={}; opts={}; miss=[]
for p in q['p']['nodes']:
    c=tc(p['id'])
    if not c: miss.append(p['id'])
    prods[p['id']]={'title':c.get('title'),'handle':c.get('handle',p['handle']),'descriptionHtml':c.get('body_html'),'productType':c.get('product_type',p['productType']),
      'seo':{'title':c.get('meta_title'),'description':c.get('meta_description')},'options':p['options']}
    opts[p['id']]=p['options']
json.dump(prods,open(OUT+'en_base_products.json','w'),ensure_ascii=False,indent=1)
json.dump(opts,open(OUT+'en_base_options.json','w'),ensure_ascii=False,indent=1)
content={'collections':{},'pages':{},'menus':{},'shop_policies':{}}
for c in q['c']['nodes']:
    content['collections'][c['id']]=dict(c,translatableContent=tc(c['id']))
for rid,r in fi.items():
    if r['type']=='PAGE': content['pages'][rid]=tc(rid)
    if r['type']=='SHOP_POLICY': content['shop_policies'][rid]=tc(rid)
for m in q['m']['nodes']:
    content['menus'][m['id']]=dict(m,translatableContent=tc(m['id']))
json.dump(content,open(OUT+'en_base_content.json','w'),ensure_ascii=False,indent=1)
print('products',len(prods),'no content',miss,'with body',sum(1 for v in prods.values() if v['descriptionHtml']))
print({k:len(v) for k,v in content.items()}, 'empty pages',[k for k,v in content['pages'].items() if not v],'empty policies',[k for k,v in content['shop_policies'].items() if not v.get('body')])
print('translatable menus not in menus query',[r for r,x in fi.items() if x['type']=='MENU' and r not in content['menus']])
# theme locale files from transcript
for line in open(MY_TRANSCRIPT,encoding='utf-8',errors='replace'):
    try: rec=json.loads(line)
    except Exception: continue
    for x in (rec.get('message') or {}).get('content') or []:
        if isinstance(x,dict) and x.get('type')=='tool_result':
            cc=x.get('content'); parts=[cc] if isinstance(cc,str) else [y.get('text','') for y in cc or [] if isinstance(y,dict)]
            for s in parts:
                if '"filename": "locales/' in s:
                    try: d=json.loads(s)
                    except Exception: continue
                    for f in d.get('files',[]):
                        fn=OUT+'theme_locales/'+f['filename'].split('/')[-1]
                        open(fn,'w',encoding='utf-8').write(f['content'])
                        body=re.sub(r'^/\*.*?\*/','',f['content'],flags=re.S)
                        json.loads(body)
                        print(fn,len(f['content'].encode()),'declared',f['size'],'valid json')
