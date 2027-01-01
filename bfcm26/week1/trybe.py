"""trybe.py: put the Trybe creator videos on the local canvas, in their own column right of WOMEN. Run after pull.py."""
import json,os
H=os.path.dirname(os.path.abspath(__file__));C=H+'/../canvas-local'
src=open(H+'/board.py').read();T=src.split("T='''",1)[1].split("'''",1)[0]
B=json.load(open(H+'/blobs.json'));cv=json.load(open(C+'/canvas.json'));gone=json.load(open(H+'/deleted.json'))
X=10900
R=[('trybe1',-300,'TRYBE · ALANNAH BEST · US ONLY · PENDING IN TRYBE',
 [('8a5f3133','Alannah · simplest answer'),('9a2c2850','Alannah · classy stack'),('003101f1','Alannah · not one, not two')],
 'TRYBE · ALANNAH BEST\n\n3x Minimal Stack, black. English, talking to camera, English captions burned in.\nStatus in Trybe: pending review. Each video must be approved in Trybe before it can launch.\n\nCodes (link and end of ad name):\nC1: trybe=8a5f3133\nC2: trybe=9a2c2850\nC3: trybe=003101f1\n\nC1 says "this upcoming Christmas season": out of date until next Christmas.'),
 ('trybe2',2300,'TRYBE · APPROVED, NEVER RUN · US ONLY',
 [('7359e0c8','Mary · effortless and cool'),('e72e3cc6','Rylie · never take off'),('f96b2958','Rylie · 5 s, no voice')],
 'TRYBE · MARY MCAVOY + RYLIE WATSON\n\n3x Minimal Stack, black. Approved in Trybe, never used as an ad.\n\nCodes (link and end of ad name):\nC1: trybe=7359e0c8\nC2: trybe=e72e3cc6\nC3: trybe=f96b2958\n\nC2 says "hypoallergenic", which is not on our list of true claims.')]
out=[]
for k,y,h,ads,txt in R:
    cv['notes'][k]=dict(kind='title1',maxW=3400,w=240,x=X,y=y,text=h)
    cv['notes'][k+'copy']=dict(x=X+3480,y=y+300,w=600,text=txt)
    for i,(c,t) in enumerate(ads):
        n='TRYBE-'+c
        if n in gone: continue
        u=lambda s:'/_blob/'+B[n+s];t=f'trybe={c} · {t}'
        v=f'<video src="{u(".mp4")}" poster="{u("-poster.jpg")}" loop="" playsinline="" controls="" preload="none" aria-label="{t}" style="position: absolute; top: 0; left: 0; width: 1080px; height: 1920px; object-fit: cover; display: block"></video>'
        f=n+'.dc.html';open(C+'/'+f,'w').write(T%(t,1080,1920,v,1080,1920))
        cv['boards'][f]=dict(x=X+1160*i,y=y+300,w=1080,h=1920,title=t,is_interactive=True)
        if f not in cv['order']: cv['order'].append(f)
        out.append(f)
    for z in (k,k+'copy'):
        if 'noteOrder' in cv and z not in cv['noteOrder']: cv['noteOrder'].append(z)
json.dump(cv,open(C+'/canvas.json','w'),ensure_ascii=False);print(out,len(cv['boards']))
