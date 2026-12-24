# look.py <out.cube> [gamma] : campaign look (deep bronze skin, espresso shadows, ivory highlights) as a 33-point 3D LUT
import numpy as np, sys
def look(rgb, gam=1.22, sat=0.97):
    x=np.clip(rgb,0,1)
    L0=(x*[0.2126,0.7152,0.0722]).sum(-1,keepdims=True)
    # tone on luminance (keeps hue): deepen mids, S-curve, soft highlight ceiling
    t=L0**gam; p=0.42; c=1.16
    t=np.where(t<p, p*(np.clip(t,1e-6,1)/p)**c, 1-(1-p)*((1-t)/(1-p))**1.06)*0.965+0.010
    y=x*(t/np.clip(L0,1e-4,1))
    y=y/np.maximum(1,y.max(-1,keepdims=True)/0.99)
    L=(y*[0.2126,0.7152,0.0722]).sum(-1,keepdims=True)
    y=L+(y-L)*sat*(1-0.25*np.clip((L-0.75)/0.25,0,1))
    r,g,b=y[...,0:1],y[...,1:2],y[...,2:3]; ch=y.max(-1,keepdims=True)-y.min(-1,keepdims=True)
    red=np.clip(((r-g)-(g-b))/(ch+1e-4),0,1)*np.clip(ch*4,0,1)*(r>=g)
    y=np.concatenate([r,g+0.12*red*ch,b],-1)
    sh=(1-np.clip(L/0.4,0,1))**1.5; hi=np.clip((L-0.6)/0.4,0,1)
    y=y+sh*np.array([0.014,0.004,0.000])+hi*np.array([0.006,0.0,-0.022])
    return np.clip(y,0,1)
if __name__=='__main__':
    n=33; e=float(sys.argv[2]) if len(sys.argv)>2 else 1.22
    g=np.linspace(0,1,n); B,G,R=np.meshgrid(g,g,g,indexing='ij'); o=look(np.stack([R,G,B],-1),e).reshape(-1,3)
    open(sys.argv[1],'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(v) for v in o)+'\n')
