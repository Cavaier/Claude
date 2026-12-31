# vacn.py out.cube gamma : men's grade with calmer, more even skin, for takes lit very orange (M553C3)
import numpy as np,sys
from vacm import look
n=49;g=np.linspace(0,1,n);B,G,R=np.meshgrid(g,g,g,indexing='ij');x=np.stack([R,G,B],-1)
y=look(np.clip(x*np.array([.98,1.,1.01]),0,1),float(sys.argv[2]));L=(y*np.array([.2126,.7152,.0722])).sum(-1,keepdims=True)
o=np.clip(L+(y-L)*.86,0,1).reshape(-1,3)
open(sys.argv[1],'w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(v) for v in o)+'\n')
