# rg.py in out ev warm : neutral clean whites, even natural skin (less red and peach), deeper mids, light 14k gold, soft matte finish
import numpy as np,sys
from PIL import Image,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB');x=np.asarray(im).astype(np.float32)/255;gm=float(sys.argv[3]);wm=float(sys.argv[4])
W=np.array([.2126,.7152,.0722],np.float32);lum=lambda a:(a*W).sum(-1,keepdims=True)
def hs(x):
    mx=x.max(-1,keepdims=True);mn=x.min(-1,keepdims=True);c=mx-mn+1e-5;r,g,b=x[...,0:1],x[...,1:2],x[...,2:3]
    h=np.where(mx==r,((g-b)/c)%6,np.where(mx==g,(b-r)/c+2,(r-g)/c+4))*60
    return h,c/(mx+1e-5)
bl=lambda a,r:np.asarray(Image.fromarray((np.clip(a[...,0],0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[...,None]/255
h,S=hs(x);L=lum(x)
d=np.minimum(abs(h),360-abs(h))
gold=np.clip((h-30)/8,0,1)*np.clip((75-h)/10,0,1)*np.clip((S-.30)/.12,0,1);gold=bl(gold,1.5)
skin=np.clip((40-np.where(h>180,h-360,h))/8,0,1)*np.clip((np.where(h>180,h-360,h)+25)/10,0,1)*np.clip((S-.13)/.10,0,1);skin=bl(skin,4)*(1-gold)
from PIL import ImageDraw
k=x.shape[1]/720;pm=Image.new('L',im.size,0);ImageDraw.Draw(pm).polygon([(a*k,c*k) for a,c in [(132,436),(156,418),(192,410),(243,440),(295,472),(340,528),(370,590),(392,650),(396,702),(366,724),(364,680),(346,620),(325,568),(287,514),(238,470),(185,440),(152,438),(134,452)]],fill=255)
pm=np.asarray(pm.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[...,None]/255
hi=pm*np.clip(np.clip((.34-S)/.10,0,1)+np.clip((h-50)/8,0,1)*(h<260),0,1);hi=bl(hi,1.2);skin=skin*(1-hi)
neu=bl(np.clip((.17-S)/.08,0,1),5)*(1-gold)*(1-skin)*(1-hi)
t=L**gm; t=np.where(t>.80,.80+(t-.80)*.85,t);t=t*(1+neu*.07)                     # mids down, highlights held
y=x*(t/np.maximum(L,1e-3))
l=lum(y);y=l+(y-l)*(1-neu*.85)                                    # blouse to clean white
y=y*(1+neu*np.array([-.002,0,.008]))
tgt=np.array([1.0,.745,.575])*(1+wm*np.array([0,-.02,-.05]));tgt=tgt/(tgt*W).sum()   # one even natural skin tone
l=lum(y);y=y+(l*tgt-y)*skin*.5
l=lum(y);y=y*(1+gold*(np.array([1.05,1.0,.86])-1));y=y+gold*.10*np.clip((l-.5)/.3,0,1)*(1-y)
g14=np.array([1.17,.965,.67]);l=lum(y);y=y+(l*g14-y)*hi*.72
b=np.stack([np.asarray(Image.fromarray((np.clip(y[...,i],0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))) for i in range(3)],-1).astype(np.float32)/255
y=y+(y-b)*.14
y=.018+y*.965
Image.fromarray((np.clip(y,0,1)*255+.5).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.1,45,2)).save(sys.argv[2],quality=95)
