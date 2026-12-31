import json,re
src=open('mk.py').read();T=re.search(r"else '''(.*?)'''",src,re.S).group(1)
V='''W507C1|Gold stack, white linen|4e29a6e760fc7ad39f2b55ad9b4c7344|7813f3876ca00668eab54ec8f64ad133
W507C2|Black stack, chin on hand|07fd09f77e9e0957a461328d194d53e3|5b3c74047ce652d8aebd04f62bde29f6
W507C3|Gold stack, sunlight|e8f2cc802d3df9491787886f293677fe|0bc96507dec9900224a2782572338eb0
W508C1|Gold stack, soft light|37034dc47d2f29dccf23ff292f7cb8f2|4b1aa562b80c92cb30795c8d09efd18a
W508C2|Black stack, linen|5f5d49f3e86f906209b5b89701d3bf38|8b4e3ce30fc85be928f49a2cf58b4790
W508C3|Black stack, hand on linen|871e6df8eb3622dea2e29f89996124de|c16aa935dc8abcf17e75a8bb4e1bac0c
M552C1|Black stack, macro|c4c9bbd42359086eb40928be5978cebe|8451537904fb1417622971ce5d7bfcca
M552C2|Silver stack, macro|918b1551652849ab60a8321e50b97d6b|8b7e1f5435b7b21dd11c2b8ecf5a0d26
M552C3|Black stack, black tee|d2a7cc59e818ea4dd3628dc7c0f55610|1316c8611c9cd143b038c90052b8230d
M553C1|Black stack, close-up|2b5d0231edaa5353abe1b2d201cd297d|9e9963ebab223aae57aba0555d9243cf
M553C2|Silver stack, crossed arms|b485ee7255cd9f98b04480f8848bba33|976c0196c1aaf4ada7e66bead902fe5a
M553C3|Black stack, crossed arms|f3379cd7d005f462e0d27879f6f7c172|47f443356317656e891912b8e37ca6b0'''
c=json.load(open('project/canvas.json'));N=c['notes']
N['w']['text']='WOMEN · W506 · LIVE';N['m']['text']='MEN · M551 · LIVE'
X={'W507':(3880,0),'W508':(7760,0),'M552':(3880,2480),'M553':(7760,2480)}
for l in V.split('\n'):
    n,t,v,p=l.split('|');x,y=X[n[:4]];f=n+'.dc.html'
    open('project/'+f,'w').write(T%(f'{n} · {t}',v,p,f'{n}: {t}, slow motion, then the Cavaier logo'))
    c['boards'][f]={'x':x+1160*(int(n[-1])-1),'y':y,'w':1080,'h':1920,'title':f'{n} · {t}','is_interactive':True};f in c['order'] or c['order'].append(f)
for b,(x,y) in X.items(): N[b.lower()]={'x':x,'y':y-300,'text':('WOMEN' if b[0]=='W' else 'MEN')+f' · {b} · FOR APPROVAL','kind':'title1','maxW':3400}
N['info']['text']="LOCAL STORES · 31 Dec\n\nLIVE in SE, NO, PL, NL and BE: W506 and M551.\n\nFOR APPROVAL: W507, W508, M552 and M553. Same look as the approved ones.\n\n• One calm take in slow motion, 8.8 s\n• Logo only\n• Every scene is new\n• The same two music tracks\n\nTap the speaker on a video for sound. Comment on an ad to change it."
json.dump(c,open('project/canvas.json','w'),ensure_ascii=False,indent=1)
