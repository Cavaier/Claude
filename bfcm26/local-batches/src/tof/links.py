from fr import api,ids,B
from concurrent.futures import ThreadPoolExecutor as X
kids=lambda i:api('GET',f'/folders/{i}/children?page_size=100')['data']
P=[(b,d) for b in('W506','W507','W508','M551','M552','M553') for d in('EN','SE','NO','PL','NL + BE','No Text')]
with X(4) as e: K=dict(zip(P,e.map(lambda p:kids(ids[B+p[0]+'/'+p[1]]),P)))
for b in('W506','W507','W508','M551','M552','M553'): print(b,{d:len(K[b,d]) for x,d in P if x==b},'not ready:',[f['name'] for x,d in P if x==b for f in K[x,d] if f.get('status') not in('transcoded','uploaded')])
W={'W506C2.mp4','W506C3.mp4','M551C3.mp4'}
S=[f for (b,d),k in K.items() for f in k if (d=='EN' and (b not in('W506','M551') or f['name'] in W)) or d=='No Text']
with X(4) as e:
    for f,u in zip(S,e.map(lambda f:api('GET',f"/files/{f['id']}?include=media_links.original")['data']['media_links']['original']['download_url'],S)): print(f['name'],u)
