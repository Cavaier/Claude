import json,subprocess,time,re
from concurrent.futures import ThreadPoolExecutor as X
from fr import api,ids,B
from dl_ import dele
L='/home/user/Claude/bfcm26/local-batches/tof/'
M={b+'C'+c:L+b+'C'+c+'.mp4' for b in('W507','W508','M552','M553') for c in '123'}
R={'W506C2':L+'W_black.mp4','W506C3':L+'W_gold2.mp4','M551C3':L+'M_sea.mp4'}
D=[('EN',''),('SE','-SE'),('NO','-NO'),('PL','-PL'),('NL + BE','-NL')]
kids=lambda i:api('GET',f'/folders/{i}/children?page_size=100')['data']
for b in('W506','M551'):
    for d,s in D:
        for f in kids(ids[B+b+'/'+d]):
            if f['name'] in [k+s+'.mp4' for k in R if k[:4]==b]: dele('/files/'+f['id'])
F=[[B+k[:4]+'/'+d,p,k+s+'.mp4'] for k,p in {**M,**R}.items() for d,s in D]
F+=[[B+'W507/No Text',f'/tmp/claude-0/s/484374071794/scratchpad/n/cv/{k}.jpg',k+'.jpg'] for k in M]  # temporary, removed after Meta has them
def go(i):
    json.dump({'root':'42d63153-d182-4b2a-88d3-8fc557f9a1e3','files':F[i::4]},open(f'p4_{i}.json','w'))
    r=subprocess.run(['python3','/home/user/Claude/bfcm26/tools/frameio-broker/upload.py',f'p4_{i}.json'],capture_output=True,text=True);return r.stdout.count('\n'),r.stderr[-300:]
with X(4) as e: print(list(e.map(go,range(4))))
