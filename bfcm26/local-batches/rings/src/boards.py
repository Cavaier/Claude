# boards.py id1 id2 id3 : adds M554 to the canvas backup and updates the status labels
import json,sys
R='/home/user/Claude/bfcm26/canvas-local/';d=json.load(open(R+'canvas.json'))
T=['Silver signet, black minimal','Gold signet, gold minimal','Black signet, silver minimal']
s=open(R+'W507C1.dc.html').read();a=s.index('<video');b=s.index('</video>')+8
for i,(t,u) in enumerate(zip(T,sys.argv[1:4])):
    n=f'M554C{i+1}';h=s[:a]+f'<img src="/_blob/{u}" alt="{n}: {t} ring, 3D render on white plaster with the Cavaier logo" style="position: absolute; top: 0; left: 0; width: 1080px; height: 1920px; object-fit: cover; display: block">'+s[b:]
    h=h.replace('W507C1 · Gold stack, white linen',f'{n} · {t}').replace('#141414','#dcdcdb');open(R+n+'.dc.html','w').write(h)
    d['boards'][n+'.dc.html']={'x':11640+1160*i,'y':2480,'w':1080,'h':1920,'title':f'{n} · {t}','is_interactive':True}
    if n+'.dc.html' not in d['order']:d['order'].append(n+'.dc.html')
N=d['notes']
for k in('w507','w508','m552','m553'):N[k]['text']=N[k]['text'].replace('FOR APPROVAL','LIVE')
N['m554']={'x':11640,'y':2180,'text':'MEN · M554 · RINGS, 3D · FOR APPROVAL','kind':'title1','maxW':3400}
N['info']['text']='LOCAL STORES · 31 Dec\n\nLIVE in SE, NO, PL, NL and BE: W506, W507, W508, M551, M552 and M553.\n\nFOR APPROVAL: M554. Signet Ring and Minimal Ring, stills.\n\n• 3D models built from the store photos\n• Logo only\n\nComment on an ad to change it.'
json.dump(d,open(R+'canvas.json','w'),ensure_ascii=False)
