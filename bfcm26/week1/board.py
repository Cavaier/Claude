"""board.py M555 W509 ...: put finished batches on the local canvas backup (canvas-local). Needs every asset in blobs.json."""
import json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__));C=H+'/../canvas-local'
B=json.load(open(H+'/blobs.json'));cv=json.load(open(C+'/canvas.json'));P={p['batch']:p for p in json.load(open(H+'/plan.json'))}
u=lambda n:'/_blob/'+B[n]
T='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
body{margin:0}
</style>
</helmet>
<div style="width: %dpx; height: %dpx; position: relative; overflow: hidden; background: #dcdcdb">
%s
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":%d,"height":%d}}'>
class Component extends DCLogic {
  renderVals() { return {}; }
}
</script>
</body>
</html>
'''
out=[]
def put(name,title,x,y,w,h,html):
    if name in (json.load(open(H+'/deleted.json')) if os.path.exists(H+'/deleted.json') else []): return   # Eli deleted it
    f=('Main' if name=='M555C1' else name)+'.dc.html';open(C+'/'+f,'w').write(html);cv['boards'][f]=dict(x=x,y=y,w=w,h=h,title=title,is_interactive=True)
    if f not in cv['order']:cv['order'].append(f)
    out.append(f)
SPOT={'M556C4':2,'M564C4':0,'M568C4':0,'M568C5':2,'W511C4':0,'W511C5':2}   # singles sit where the deleted ad was
for b in sys.argv[1:]:
    if b.lower() not in cv['notes']:   # replacement batch: take over the deleted batch's row
        o=P[b]['slot'].lower();n=dict(cv['notes'].pop(o));cv['notes'].pop(o+'copy',None)
        if 'noteOrder' in cv: cv['noteOrder']=[k for k in cv['noteOrder'] if k not in (o,o+'copy')]
        n['text']=f"{'WOMEN' if b[0]=='W' else 'MEN'} · {b} · {P[b]['type'].upper()} · IN PROGRESS";cv['notes'][b.lower()]=n
        for f in [f for f in cv['boards'] if f.startswith(o.upper()+'-Ref')]: cv['boards'].pop(f);cv['order'].remove(f)
    n=cv['notes'][b.lower()];x0,y0=n['x'],n['y']+300;d=f'{H}/{b}/';p=P[b]
    for i in range(5):
        k=f'{b}C{i+1}'
        if not any(os.path.exists(d+k+e) for e in ('.dc.html','.mp4','.jpg')): continue
        pos=SPOT.get(k,i);st=f'position: absolute; top: 0; left: 0; width: 1080px; height: 1920px; object-fit: cover; display: block';t=k
        if os.path.exists(d+k+'.dc.html'):
            h=re.sub(r'@@([\w.\-]+)',lambda m:u(m[1]),open(d+k+'.dc.html').read());assert './support.js' in h
        elif os.path.exists(d+k+'.mp4'):
            t=k+' · film';h=T%(t,1080,1920,f'<video src="{u(k+".mp4")}" poster="{u(k+"-poster.jpg")}" autoplay="" muted="" loop="" playsinline="" controls="" aria-label="{k} film" style="{st}"></video>',1080,1920)
        else: h=T%(t,1080,1920,f'<img src="{u(k+".jpg")}" alt="{k}" style="{st}">',1080,1920)
        put(k,t,x0+1160*pos,y0,1080,1920,h)
        r=f'{b}-ref-C{i+1}.jpg'
        if r in B: put(f'{b}-Ref{i+1}',f'{b} · IM8 ref C{i+1}',x0-500,y0+800*i,420,747,T%(r,420,747,f'<img src="{u(r)}" alt="IM8 reference {i+1}" style="width: 420px; height: 747px; object-fit: contain; display: block">',420,747))
    raw=open(d+'copy.md').read();cut=lambda m:re.split(r'\n\**(?:Photos?\b|Reference photo)|\n## (?:Photos|IM8)',m)[0]
    extra=re.findall(r'(?:^|\n)(## %sC[45]\b.*?)(?=\n## %sC[45]\b|\Z)'%(b,b),raw,flags=re.S)
    main=raw
    for e in extra: main=main.replace(e,'')
    md='\n\n'.join([cut(main)]+[cut(e) for e in extra])
    md=re.sub(r'^#+ ','',md,flags=re.M).replace('**','').strip()
    md=re.sub(r'^(Card \d) headline: (.*)\n\1 landing page: .*?/products/([\w-]+).*\n+',r'\1: \2  →  /\3\n',md,flags=re.M)
    md=re.sub(r'^(\|.*|One take each.*)$','',md,flags=re.M).strip();md=re.sub(r'\n{3,}','\n\n',md)
    cv['notes'][b.lower()+'copy']=dict(x=x0+3480,y=y0,w=600,text=f"{b} · {p['funnel']} · COPY\n\n"+md)
    n['text']=re.sub(r'IN PROGRESS$','FOR APPROVAL',re.sub(r'( · (TOF|MOF|BOF))? · (IN PROGRESS|FOR APPROVAL)$',f" · {p['funnel']} · IN PROGRESS",n['text']))
I=cv['notes']['info'];done=[k[:-4].upper() for k in cv['notes'] if k.endswith('copy')]
allb=sorted(P)
gone=json.load(open(H+'/deleted.json')) if os.path.exists(H+'/deleted.json') else []
gone=['M555C1' if g=='Main' else g for g in gone]
dead=[b for b in allb if all(f'{b}C{i}' in gone for i in (1,2,3))]
for b in dead:
  if b.lower() in cv['notes']: cv['notes'][b.lower()]['text']=re.sub(r'(FOR APPROVAL|IN PROGRESS)$','DELETED',cv['notes'][b.lower()]['text'])
done=[b for b in done if b not in dead]
if 'noteOrder' in cv: cv['noteOrder']+=[k for k in cv['notes'] if k not in cv['noteOrder']]
I['text']=re.sub(r'(FOR APPROVAL: .*\n)?IN PROGRESS: .*',lambda m:'FOR APPROVAL: '+', '.join(sorted(done))+'\nIN PROGRESS: '+(', '.join(x for x in allb if x not in done and x not in dead) or 'none'),I['text'])
if 'Funnel:' not in I['text']: I['text']=I['text'].replace('no offer.','no offer.\nFunnel: 20 TOF, 7 MOF, 3 BOF.',1)
I['text']=re.sub(r'(\nDELETED: .*)?\n\nMEN\n','\nDELETED: '+(', '.join(dead) or 'none')+'\n\nMEN\n',I['text'],count=1)
json.dump(cv,open(C+'/canvas.json','w'),ensure_ascii=False)
print(json.dumps([{'as':'project/'+f,'path':os.path.realpath(C+'/'+f)} for f in ['canvas.json']+out]));print(I['text'][:330]);print([n['text'] for k,n in cv['notes'].items() if len(k)==4 and n['x']>0])
