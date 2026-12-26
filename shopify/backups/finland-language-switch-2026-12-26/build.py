import sys,json,re,csv,collections,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
OUT=os.path.dirname(os.path.abspath(__file__))+'/'
def tname(rid): return rid.split('/')[3].split('?')[0]
TYPE={'Product':'PRODUCT','Collection':'COLLECTION','Page':'PAGE','Menu':'MENU','Link':'LINK','Shop':'SHOP','ShopPolicy':'SHOP_POLICY',
 'ProductOption':'PRODUCT_OPTION','ProductOptionValue':'PRODUCT_OPTION_VALUE','OnlineStoreFilterSetting':'FILTER','PackingSlipTemplate':'PACKING_SLIP_TEMPLATE',
 'EmailTemplate':'EMAIL_TEMPLATE','Metafield':'METAFIELD','Metaobject':'METAOBJECT','MediaImage':'MEDIA_IMAGE','DeliveryMethodDefinition':'DELIVERY_METHOD_DEFINITION',
 'Blog':'BLOG','Article':'ARTICLE','OnlineStoreTheme':'ONLINE_STORE_THEME','OnlineStoreThemeJsonTemplate':'ONLINE_STORE_THEME_JSON_TEMPLATE',
 'OnlineStoreThemeSectionGroup':'ONLINE_STORE_THEME_SECTION_GROUP','OnlineStoreThemeLocaleContent':'ONLINE_STORE_THEME_LOCALE_CONTENT',
 'OnlineStoreThemeSettingsDataSections':'ONLINE_STORE_THEME_SETTINGS_DATA_SECTIONS','OnlineStoreThemeSettingsCategory':'ONLINE_STORE_THEME_SETTINGS_CATEGORY'}
src=sources()
merged,keyinv=collect()
# partial array salvage for truncated nodes: complete entries inside the truncated array
partial=collections.defaultdict(dict)
for p,s in src:
    if p=='inline': continue
    try: json.loads(s); continue
    except Exception: pass
    for m in re.finditer(r'"resourceId": "([^"]+)",\s*"(translations|sv|translatableContent)": \[',s):
        rid,f=m.group(1),m.group(2); i=m.end(); arr=[]
        while True:
            j=i
            while j<len(s) and s[j] in ' \n\r\t,': j+=1
            if j>=len(s) or s[j]!='{': break
            try: o,e=dec.raw_decode(s,j)
            except Exception: break
            arr.append(o); i=e
        if j<len(s) and s[j]==']': continue  # complete array, handled by collect
        if len(arr)>len(partial[rid].get(f,[])): partial[rid][f]=arr
# theme resources: only trust entries with explicit locale; merge across captures
theme=collections.defaultdict(lambda: collections.defaultdict(dict))
for p,s in src:
    nodes,tr,_=salvage(s)
    for a,n in nodes:
        rid=n.get('resourceId','')
        if 'OnlineStoreTheme' not in rid: continue
        for f in ('translations','sv'):
            for x in n.get(f) or []:
                if 'locale' in x and 'value' in x: theme[rid][x['locale']][(x['key'],x['outdated'])]=x
TL=json.load(open(OUT+'too_large.json'))
incomplete=[]
allrids=set(merged)|set(keyinv)|set(partial)
def build(loc):
    res={}
    for rid in sorted(allrids):
        t=tname(rid); m=merged.get(rid,{})
        rec={'resourceId':rid,'type':TYPE.get(t,t)}
        tc=m.get('translatableContent')
        rec['translatableContent']=tc if tc is not None else ([{'key':k,'_value_not_captured':True} for k in keyinv.get(rid,{}).get('translatableContent',[])] or None)
        if 'OnlineStoreTheme' in rid and (theme[rid] or rid.endswith('214459679045') and 'Template' not in rid):
            arr=list(theme[rid].get(loc,{}).values())
            if not arr and rid in partial:
                arr=[dict(x,_from_truncated_response=True,_locale_unverified=True) for x in partial[rid].get('translations',[])] if loc=='fi' else None
            rec['translations']=arr
        elif 'OnlineStoreTheme' in rid:
            rec['translations']=[]  # captured with locale field: no entries for this locale
        else:
            f='translations' if loc=='fi' else 'sv'
            arr=m.get(f)
            if arr is None and rid in partial and f in partial[rid]:
                arr=[dict(x,_from_truncated_response=True) for x in partial[rid][f]]
            rec['translations']=arr
        res[rid]=rec
    return res
fi=build('fi'); sv=build('sv')
json.dump(list(fi.values()),open(OUT+'fi_translations_cavaier_finland.json','w'),ensure_ascii=False,indent=1)
json.dump(list(sv.values()),open(OUT+'sv_translations_cavaier_finland.json','w'),ensure_ascii=False,indent=1)
# summary
rows=collections.OrderedDict()
for loc,d in (('fi',fi),('sv',sv)):
    for rid,r in d.items():
        k=r['type']; row=rows.setdefault(k,{'type':k,'resources':0,'fi_resources':0,'fi_strings':0,'sv_resources':0,'sv_strings':0,'fi_missing_values':0,'sv_missing_values':0})
        if loc=='fi': row['resources']+=1
        tr=r['translations']
        if tr is None: row[loc+'_missing_values']+=1
        elif tr: row[loc+'_resources']+=1; row[loc+'_strings']+=len(tr)
for z in ('ARTICLE','METAFIELD','SELLING_PLAN','SELLING_PLAN_GROUP','PAYMENT_GATEWAY','COLLECTION_IMAGE','ONLINE_STORE_THEME_APP_EMBED'):
    rows.setdefault(z,{'type':z,'resources':0,'fi_resources':0,'fi_strings':0,'sv_resources':0,'sv_strings':0,'fi_missing_values':0,'sv_missing_values':0})
with open(OUT+'summary.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(next(iter(rows.values())).keys())); w.writeheader()
    for r in sorted(rows.values(),key=lambda r:r['type']): w.writerow(r)
for r in sorted(rows.values(),key=lambda r:r['type']): print(r)
json.dump({'fi':{k:v for k,v in fi.items() if v['translations'] is None},'sv':[k for k,v in sv.items() if v['translations'] is None]},open(OUT+'_missing_debug.json','w'),indent=1)
