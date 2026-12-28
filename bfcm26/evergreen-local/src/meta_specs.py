import json,re
src=open('/home/user/Claude/bfcm26/evergreen-local/src/adcopy.py').read()
ns={}; exec(src.split("dom={")[0],ns); H,D=ns['H'],ns['D']
P={'W505C3':'bb86db743e24fc04bb25982e81510654','W505C4':'db584740ff1132d18311385b414ff32d','W505C5':'fabe80bebabcdd0d426ff671d0efc514','W505C6':'692fd881407f9171a9c88a03bac8dd2b','M550C2':'ce532e91c0daf1dd2eee0ca295fffe90','M550C3':'0a7be63810f8dc03b99eaa938d0c6697','M550C4':'05a572f85f57444b2246d4882671d935','M550C5':'b1eb5335138a321510a76b74a74ca621','M550C6':'9f3d8b3867c4d93e3e0d53d5431b2e8f'}
F={'W505C4':'1103338632728671','W505C5':'2331863894038341','W505C6':'1160147476722925','M550C4':'1173953235338810','M550C5':'1482267300181316','M550C6':'1861859821594135'}
nl=dict(W505C1='8075503fdacd78329a1b5a714196b852',W505C2='1bb47bd860bff6fdc07202538c278c36',M550C1='6b2b9959617f1c62529e26be9e94654d',W505C3='1609398554282872',M550C2='1647005613847638',M550C3='1512394914188928')
nv=dict(her=dict(black='60185577324892',gold='60185577423196'),him=dict(black='60185572442460',silver='60185572540764'))
C={
'SE':dict(l='sv',d='cavaier.se',w='120257561120920242',m='120257561182310242',a=dict(W505C1='0abec423dffd76a05d3aed6b30df5159',W505C2='c3da563bfb7fac088366e149f3f67791',M550C1='37019a02ac384992e14af27dab3f4449',W505C3='1920078249345792',M550C2='1879625960014061',M550C3='1061750496392688'),v=dict(her=dict(black='56226746597705',gold='56226746696009'),him=dict(black='56226746892617',silver='56226746990921'))),
'NO':dict(l='nb',d='cavaier.no',w='120252552407400593',m='120252552407630593',a=dict(W505C1='0f459282d3743c2bdb09ed62d11218fb',W505C2='6ba8870961fb07ca40d376e761040933',M550C1='1fef2724d9358f73e30a7d98503adfd0',W505C3='1493836022960885',M550C2='1750254383341016',M550C3='1598231875397274'),v=dict(her=dict(black='55445435777371',gold='55445435875675'),him=dict(black='55445435220315',silver='55445435318619'))),
'FI':dict(l='fi',d='cavaier.fi',w='52625963360027',m='52625963372427',a=dict(W505C1='eb10b6b9e90d4f896ac724500e5e8400',W505C2='e3f154127d57bb34b7af6f9f40318d7c',M550C1='b843631103aed3c83468aff2970512f4',W505C3='1205606009068647',M550C2='2701102253669257',M550C3='939838755818753'),v=dict(her=dict(black='60583786447173',gold='60583786545477'),him=dict(black='60583792705861',silver='60583792804165'))),
'PL':dict(l='pl',d='cavaier.pl',w='120255514121320184',m='120255514121690184',a=dict(W505C1='c58675258b251411a28a6175f5531e9d',W505C2='3331b68e5630f0a5e9d3395a68e24855',M550C1='c9a1870e15b9c2d564b6d742d1317cbb',W505C3='1157608957146645',M550C2='1189806170207025',M550C3='2260333684513521'),v=dict(her=dict(black='60412999729484',gold='60412999827788'),him=dict(black='60413005234508',silver='60413005332812'))),
'NL':dict(l='nl',d='cavaier.nl',w='120252673709190103',m='120252673710080103',a=nl,v=nv),
'BE':dict(l='nl',d='cavaier.be',w='120252673710400103',m='120252673711060103',a=nl,v=nv)}
UT='utm_source=facebook&utm_medium=paid&utm_campaign={{campaign.name}}&utm_term={{adset.name}}&utm_content={{ad.name}}&fbadid={{ad.id}}'
out={}
for cc,c in C.items():
    L=[]
    for (n,g,col),(p,h,d) in zip(H,D[c['l']]):
        k=n[:6]; u=f"https://{c['d']}/products/3x-minimal-stack-set-for-{g}"+(f"?variant={c['v'][g][col]}" if col else '')
        cta={'type':'SHOP_NOW','value':{'link':u}}
        s={'page_id':'300450233817857','instagram_user_id':'17841406852781532'}
        if k in('W505C1','W505C2','M550C1'): s['link_data']=dict(link=u,message=p,name=h,description=d,image_hash=c['a'][k],call_to_action=cta)
        else: s['video_data']=dict(video_id=F.get(k) or c['a'][k],image_hash=P[k],message=p,title=h,link_description=d,call_to_action=cta)
        nm=f'{k}-{cc}'
        L.append({'name':nm,'adset_id':c['w'] if k[0]=='W' else c['m'],'status':'PAUSED','creative':{'name':nm,'object_story_spec':s,'destination_spec': {'destination_type': 'WEBSITE_AND_SHOP_OPT_OUT'}, 'contextual_multi_ads':{'enroll_status':'OPT_OUT'},'url_tags':UT}})
    out[cc]=L
json.dump(out,open('specs.json','w'),ensure_ascii=False)
if __name__=='__main__':
    import sys
    for cc in sys.argv[1:]: print(cc,json.dumps(out[cc],ensure_ascii=False,separators=(',',':')))
