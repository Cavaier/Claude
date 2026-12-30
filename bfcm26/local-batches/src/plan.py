import json,os
N=os.getcwd();o=[]
for a in [l.split()[0] for l in open('music.txt')]:
    r='Week 1/Eli/Image & Video/'+a[:4]+'/'
    for l,f,s in(('en','EN',''),('sv','SE','-SE'),('nb','NO','-NO'),('pl','PL','-PL'),('nl','NL + BE','-NL')): o.append([r+f,f'{N}/out/{l}/{a}{s}.mp4',f'{a}{s}.mp4'])
    o.append([r+'No Text',f'{N}/base/{a}.mp4',f'{a}.mp4'])
json.dump({'root':'42d63153-d182-4b2a-88d3-8fc557f9a1e3','files':o},open('plan.json','w'));print(len(o),'missing',sum(not os.path.exists(x[1]) for x in o))
