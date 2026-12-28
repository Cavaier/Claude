# lint.py <in.mp4> <out.mp4> : remove one bright lint speck in ROI, per frame (1080x1920 output, same fps)
import cv2,subprocess,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','100','-i','-','-vf','scale=out_color_matrix=bt709','-pix_fmt','yuv420p','-colorspace','bt709','-c:v','libx264','-preset','veryfast','-crf','10',sys.argv[2]],stdin=subprocess.PIPE)
X,Y,W,H=80,340,150,170;n=hit=0;pos=[]
while 1:
    ok,f=c.read()
    if not ok:break
    f=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_AREA);r=f[Y:Y+H,X:X+W];g=cv2.cvtColor(r,6)
    t=cv2.morphologyEx(cv2.GaussianBlur(g,(3,3),0),cv2.MORPH_TOPHAT,np.ones((21,21),np.uint8));m=(t>32).astype(np.uint8)
    if m.any():
        hit+=1;ys,xs=np.where(m);pos.append((xs.mean()+X,ys.mean()+Y,len(xs)))
        m=cv2.dilate(m,np.ones((9,9),np.uint8));q=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA)
        noise=np.random.default_rng(n).normal(0,2.2,q.shape[:2])[...,None]
        f[Y:Y+H,X:X+W]=np.where(m[...,None]>0,np.clip(q+noise,0,255),r).astype(np.uint8)
    p.stdin.write(f.tobytes());n+=1
p.stdin.close();p.wait();print(n,hit,pos[0],pos[len(pos)//2],pos[-1],max(x[2] for x in pos))
