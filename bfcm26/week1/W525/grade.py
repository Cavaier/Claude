# grade.py out.cube gamma [k=v ...] : week 1 round 2 women's film grade (colour only, 3D LUT, works in Lab)
#  gamma: skin/mid exposure down. hue: target skin hue (Lab deg). even: 0-1 pull of skin hue and chroma to one tone (nails included).
#  sk: skin chroma. cloth: luminance under which neutrals fall to clean black. gold: lift of the gold. ghue: gold hue target. wb: neutral b shift. knee: highlight roll-off. spec: glint lift.
import numpy as np,sys
P=dict(hue=57,even=.6,sk=1.0,cloth=.0,gold=.0,ghue=88,gc=1.0,neu=.25,knee=1.0,spec=.10,wc=0,a0=72,a1=80,c0=24,c1=34,blue=.5,mg=.8,hl=-5,cg=5,dk=0,lin=0,wh=66,wb=10,wn=.25,r=1,b=1)
W=np.array([.2126,.7152,.0722]);M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]);wp=np.array([.9505,1,1.089])
def lab(x):
    l=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)@M.T/wp;f=np.where(l>.008856,np.cbrt(l),7.787*l+16/116)
    return 116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])
def rgb(L,a,b):
    fy=(L+16)/116;f=np.stack([fy+a/500,fy,fy-b/200],-1);l=np.where(f>.206893,f**3,(f-16/116)/7.787)*wp
    l=np.clip(l@np.linalg.inv(M).T,0,None);return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)
def ss(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def look(x,gam,p):
    x=np.clip(x*np.array([p['r'],1,p['b']]),0,1);L,a,b=lab(x);C=np.hypot(a,b);h=np.degrees(np.arctan2(b,a))
    warm=ss(C,p['cg'],p['cg']+6)*ss(h,p['hl'],p['hl']+23)*(1-ss(h,105,125))                          # skin, nails, lips, gold
    au=warm*ss(h,p['a0'],p['a1'])*ss(C,p['c0'],p['c1']); lips=warm*(1-ss(h,24,38))*ss(C,17,25); sk=warm*(1-au)
    warm=warm*(1-(1-ss(L,p['dk'],p['dk']+14))*(p['dk']>0))
    lw=warm*ss(L,66,77)*(1-ss(C,p['lin'],p['lin']+8))*(p['lin']>0)
    wall=ss(h,p['wh'],p['wh']+p['wb'])*ss(L,58,74)*(1-ss(C,26+p['wc'],36+p['wc'])); wall=np.maximum(wall*warm,lw); warm=warm*(1-wall); au=au*(1-wall); sk=warm-au; sk=np.clip(sk,0,1)
    y=L/100; t=y**gam; t=np.where(t>.72,.72+(t-.72)*p['knee'],t)
    tn=t.copy()
    if p['cloth']>0: tn=t*ss(y,0,p['cloth'])**.8
    tn=tn+p['spec']*ss(y,.45,.85)*(1-tn)*(y<.999)
    tg=np.clip(t*(1+p['gold'])+.10*ss(y,.6,.9),0,1)
    nl=1-warm; T=sk*t+au*tg+nl*tn
    # skin: one tone
    e=p['even']*(1-.75*lips); h2=p['hue']+(h-p['hue'])*(1-e); Ct=8+26*np.clip(T/.6,0,1)*(1-.35*ss(T,.6,.95))
    C2=(C*(1-e*.7)+Ct*e*.7)*p['sk']
    hg=p['ghue']+(h-p['ghue'])*.45; Cg=C*p['gc']
    bl=ss(h%360,200,225)*(1-ss(h%360,300,330))*ss(C,6,16); Cn=C*(p['neu']*(1-bl)+p['blue']*bl); Cn=Cn*(1-wall)+C*p['wn']*wall
    def ab(c,d):return c*np.cos(np.radians(d)),c*np.sin(np.radians(d))
    s,g,n=ab(C2,h2),ab(Cg,hg),ab(Cn,h)
    return np.clip(rgb(T*100,sk*s[0]+au*g[0]+nl*n[0],sk*s[1]+au*g[1]+nl*n[1]),0,1)
def metal(x,gam,p,kind):
    # the jewellery only (used inside the tracked matte of film.py)
    x=np.clip(x,0,1);L,a,b=lab(x);C=np.hypot(a,b);h=np.degrees(np.arctan2(b,a));y=L/100
    if kind=='gold':
        t=y**(gam*p['mg']);t=np.clip(t+.16*ss(y,.45,.9)*(1-t),0,1);h2=86+np.clip(h-86,-40,40)*.15
        Ct=np.interp(t,[0,.25,.55,.8,.95,1],[4,22,34,32,14,4]);C2=.25*np.minimum(C,40)+.75*Ct
    else:
        t=y**(gam*1.25);t=t*ss(y,0,.25)+.35*ss(y,.38*p['mg']/.8,.75*p['mg']/.8)*(1-t);h2=h;C2=C*.25
    return np.clip(rgb(t*100,C2*np.cos(np.radians(h2)),C2*np.sin(np.radians(h2))),0,1)
if __name__=='__main__':
    kind=None
    if sys.argv[1] in('gold','black'): kind=sys.argv.pop(1)
    p={**P,**{k:float(v) for k,v in(a.split('=') for a in sys.argv[3:])}}
    n=49;v=np.linspace(0,1,n);B,G,R=np.meshgrid(v,v,v,indexing='ij');X=np.stack([R,G,B],-1);o=(metal(X,float(sys.argv[2]),p,kind) if kind else look(X,float(sys.argv[2]),p)).reshape(-1,3)
    open(sys.argv[1],'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(q) for q in o)+'\n')
