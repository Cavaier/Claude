import json,numpy as np
from concurrent.futures import ProcessPoolExecutor as X
from PIL import Image,ImageFilter
def L(a):
    a=a/255.;a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);return a@np.array([.2126,.7152,.0722])
def f(c):
    l,b,s=c['f'].split('_');m=np.array(Image.open(f"card/{c['f']}.png"))[...,3]>128;bg=Image.open(f'ck/g_{b}_{s}.png').convert('RGB')
    ys,xs=np.where(m);r=(xs.min()-6,ys.min()-6,xs.max()+7,ys.max()+7)
    mm=np.array(Image.fromarray(m.astype(np.uint8)*255).crop(r).filter(ImageFilter.MaxFilter(9)))>0
    v=L(np.array(bg.crop(r).filter(ImageFilter.GaussianBlur(2)),float))[mm];t=1. if c['z'][4]!='d' else .007
    k=(np.maximum(v,t)+.05)/(np.minimum(v,t)+.05);return c['f'],round(float(np.percentile(k,10)),1)
if __name__=='__main__':
    C=json.load(open('cards.json'))
    with X(4) as e:R=list(e.map(f,C,chunksize=8))
    print('below 3:',[x for x in R if x[1]<3]);print('3-4.5:',sorted({(x[0][3:],) for x in R if 3<=x[1]<4.5}));print(len(R),'checked')
