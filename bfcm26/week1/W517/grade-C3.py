# g.py --cube out gamma warm sat cloth : deep warm skin, clean deep black cloth, brighter glints on the black metal
import numpy as np,sys
def look(x,gam,warm,sat,cloth):
    x=np.clip(x,0,1);W=np.array([.2126,.7152,.0722]);L=(x*W).sum(-1,keepdims=True)
    mx=x.max(-1,keepdims=True);mn=x.min(-1,keepdims=True);S=(mx-mn)/(mx+1e-4)
    r,g,b=x[...,0:1],x[...,1:2],x[...,2:3]
    a=.16-.13*np.clip((L-.25)/.2,0,1); sk=np.clip((S-a)/(.16-.10*np.clip((L-.25)/.2,0,1)),0,1)*(r>=g)*np.clip((L-.05)/.08,0,1)   # pale nails count as skin
    ts=L**gam*1.0; ts=ts+.045*np.clip((L-.55)/.35,0,1)**1.5           # skin: mids down, highlights keep their glow
    tn=L*np.clip((L-.0)/cloth,0,1)**.9; tn=np.where(L>cloth,L+.22*np.clip((L-cloth)/.3,0,1)*(1-L),tn)   # cloth down to black, glints up
    t=sk*ts+(1-sk)*tn
    y=x*(t/np.clip(L,1e-3,1)); l=(y*W).sum(-1,keepdims=True)
    y=l+(y-l)*(sk*sat+(1-sk)*.35)
    y=y*(1+sk*warm*np.array([.06,-.005,-.10]))
    return np.clip(y,0,1)
n=49;v=np.linspace(0,1,n);B,G,R=np.meshgrid(v,v,v,indexing='ij')
o=look(np.stack([R,G,B],-1),*map(float,sys.argv[2:6])).reshape(-1,3)
open(sys.argv[1],'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(q) for q in o)+'\n')
