# vac.py <in.png..>|--cube out.cube gamma : Vacier-like grade. exposure down, rosy-brown skin, lilac-grey whites, bright metal
import numpy as np,sys
def look(x,gam=1.5):
    x=np.clip(x,0,1);W=np.array([.2126,.7152,.0722])
    L=(x*W).sum(-1,keepdims=True)
    t=L**gam; t=np.where(t<.35,.35*(np.clip(t,1e-6,1)/.35)**1.06,t); t=.012+.90*t+.085*np.clip((L-.82)/.18,0,1)**2   # mids down, speculars stay bright
    y=x*(t/np.clip(L,1e-4,1)); L=(y*W).sum(-1,keepdims=True)
    mx=x.max(-1,keepdims=True);mn=x.min(-1,keepdims=True);S=(mx-mn)/(mx+1e-4)
    r,g,b=x[...,0:1],x[...,1:2],x[...,2:3]
    h=np.where(mx>mn,(g-b)/(mx-mn+1e-5),0)*(r>=g)*(g>=b)                    # 0 red .. 1 yellow
    skin=np.clip((S-.12)/.15,0,1)*np.clip((.68-h)/.14,0,1)*(r>=g)
    gold=np.clip((S-.38)/.12,0,1)*np.clip((h-.60)/.12,0,1)
    y=L+(y-L)*(1-.08*skin)
    y=y*(1+skin*np.array([.02,-.012,-.005]))                                    # rosy brown, less orange
    neu=np.clip((.22-S)/.12,0,1)
    y=y*(1+neu*np.array([-.008,-.010,.022]))                                 # lilac-grey whites and shadows
    y=y*(1+gold*.30)
    return np.clip(y,0,1)
if __name__=='__main__':
    n=49;g=np.linspace(0,1,n);B,G,R=np.meshgrid(g,g,g,indexing='ij');o=look(np.stack([R,G,B],-1),float(sys.argv[2])).reshape(-1,3)
    open(sys.argv[1],'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(v) for v in o)+'\n')
