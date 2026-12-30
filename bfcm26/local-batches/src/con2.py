import json,numpy as np
from concurrent.futures import ProcessPoolExecutor as X
from PIL import Image,ImageFilter
from con import L
def f(c):
    l,b,s=c['f'].split('_');s=int(s);m=np.array(Image.open(f"card/{c['f']}.png"))[...,3]>128
    ys,xs=np.where(m);r=(int(xs.min())-6,int(ys.min())-6,int(xs.max())+7,int(ys.max())+7)
    mm=np.array(Image.fromarray(m.astype(np.uint8)*255).crop(r).filter(ImageFilter.MaxFilter(9)))>0;o=[]
    for k in range(0 if s==1 else 2,9):   # frames every 1/3 s while the text is up
        v=L(np.array(Image.open(f'tf/{b}_{(s-1)*9+k:02d}.jpg').convert('RGB').crop(r).filter(ImageFilter.GaussianBlur(2)),float))[mm]
        t=1. if c['z'][4]!='d' else .007
        q=(np.maximum(v,t)+.05)/(np.minimum(v,t)+.05);o.append(round(float(np.percentile(q,10)),1))
    return c['f'],o
if __name__=='__main__':
    C=json.load(open('cards.json'))
    with X(4) as e:R=list(e.map(f,C,chunksize=8))
    for n,o in sorted(R,key=lambda x:x[0][3:]):
        if min(o)<3:print(n,o)
    print(len(R),'checked')
