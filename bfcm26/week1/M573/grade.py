# grade.py <out.cube> <curve "x:y,x:y.."> <strength> <nonskin sat> <still.png ...>
# Colour match to M562C3: luma curve + per-luma skin ratio match (targets measured on M562C3), other colours calmed. 3D LUT out.
import sys,numpy as np
from PIL import Image
TG=np.array([[.0,.68,.57],[.22,.715,.605],[.37,.75,.62],[.62,.81,.69],[.85,.88,.79],[1,.95,.90]])  # out luma, g/r, b/r of M562C3 skin
NAIL=.5
W=np.array([.2126,.7152,.0722])
def skin(x):
    r,g,b=x[...,0],x[...,1],x[...,2];mx=x.max(-1);mn=x.min(-1);S=(mx-mn)/(mx+1e-4);h=(g-b)/(r-b+1e-4)
    return np.clip((S-.06)/.07,0,1)*np.clip((.74-h)/.12,0,1)*np.clip((h+.45)/.15,0,1)*(r>=g)*(r>b)
def build(curve,stills,st,ns):
    a=np.concatenate([np.asarray(Image.open(f).convert('RGB').resize((270,480),Image.BOX)).reshape(-1,3) for f in stills])/255.
    m=skin(a)>.8;a=a[m];l=a@W;gr=a[:,1]/a[:,0];br=a[:,2]/a[:,0]
    e=np.percentile(l,[3,12,30,50,70,88,97]);P=[]
    for c in e:
        k=np.abs(l-c)<.03;P.append([c,np.median(gr[k]),np.median(br[k])])
    P=np.array(P);cx,cy=np.array([list(map(float,p.split(':'))) for p in curve.split(',')]).T
    from scipy.interpolate import PchipInterpolator as PI
    C=PI(cx,cy)
    def f(x):
        L=x@W;t=np.clip(C(np.clip(L,0,1)),0,1);w=skin(x)
        cg,cb=np.interp(L,P[:,0],P[:,1]),np.interp(L,P[:,0],P[:,2]);tg,tb=np.interp(t,TG[:,0],TG[:,1]),np.interp(t,TG[:,0],TG[:,2])
        s=st*w;g=np.stack([np.ones_like(L),(tg/cg)**s,(tb/cb)**s],-1);y=x*g
        ly=(y@W)[...,None];sat=(ns+(1-ns)*w)[...,None];y=ly+(y-ly)*sat
        mx=x.max(-1);S=(mx-x.min(-1))/(mx+1e-4);h=(x[...,1]-x[...,2])/(x[...,0]-x[...,2]+1e-4);p=NAIL*(x[...,0]>=x[...,1])*np.clip((.42-h)/.2,0,1)*np.clip((S-.05)/.06,0,1)*np.clip((.40-S)/.08,0,1)*np.clip((L-.25)/.1,0,1)
        y=y*np.stack([1+0*p,1+.03*p,1-.10*p],-1);y=y*(t/np.maximum(y@W,1e-4))[...,None]
        over=np.maximum(y.max(-1),1)[...,None];y=np.where(over>1,np.minimum(y,1),y)
        return np.clip(y,0,1)
    return f
if __name__=='__main__':
    out,curve,st,ns=sys.argv[1:5];f=build(curve,sys.argv[5:],float(st),float(ns))
    n=49;g=np.linspace(0,1,n);B,G,R=np.meshgrid(g,g,g,indexing='ij')
    open(out,'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(v) for v in f(np.stack([R,G,B],-1)).reshape(-1,3))+'\n')
