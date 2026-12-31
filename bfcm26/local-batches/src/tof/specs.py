# specs.py <batch pair json>: writes async ad specs per country for logo-only TOF films
import json,sys
src=open('/home/user/Claude/bfcm26/evergreen-local/src/meta_specs.py').read()
ns={};exec(src.split("out={}")[0],ns);C,D,UT=ns['C'],ns['D'],ns['UT']
J=json.load(open(sys.argv[1]))   # {"adsets":{"SE":{"W":id,"M":id}},"ads":{"W506C1":[video,hash,gender,colour,copy row]}}
for cc,a in J['adsets'].items():
    c=C[cc];L=[]
    for k,(vid,h,g,col,row) in J['ads'].items():
        p,t,d=D[c['l']][row];u=f"https://{c['d']}/products/3x-minimal-stack-set-for-{g}?variant={c['v'][g][col]}";n=f'{k}-{cc}'
        assert len(t)<=27 and len(d)<=27
        L.append({'name':n,'adset_id':a.get(k[:4]) or a[k[0]],'status':'PAUSED','creative':{'name':n,'object_story_spec':{'page_id':'300450233817857','instagram_user_id':'17841406852781532','video_data':dict(video_id=vid,image_hash=h,message=p,title=t,link_description=d,call_to_action={'type':'SHOP_NOW','value':{'link':u}})},'destination_spec':{'destination_type':'WEBSITE_AND_SHOP_OPT_OUT'},'contextual_multi_ads':{'enroll_status':'OPT_OUT'},'url_tags':UT}})
    print(cc,json.dumps(L,ensure_ascii=False,separators=(',',':')))
