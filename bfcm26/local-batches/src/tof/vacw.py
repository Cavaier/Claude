# vacw.py out.cube gamma : men's grade + warmer skin, for the cool-lit silver takes (metal and cloth stay neutral)
import numpy as np,sys
from vacm import look
n=49;g=np.linspace(0,1,n);B,G,R=np.meshgrid(g,g,g,indexing='ij');x=np.stack([R,G,B],-1)
S=(x.max(-1)-x.min(-1))/(x.max(-1)+1e-4);w=(np.clip((S-.14)/.14,0,1)*(R>=G)*(G>=B*.92))[...,None]
o=np.clip(look(x,float(sys.argv[2]))*(1+w*np.array([.045,-.005,-.13])),0,1).reshape(-1,3)
open(sys.argv[1],'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(v) for v in o)+'\n')
