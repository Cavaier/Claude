# film.py name take lut kind start frames z,cx,cy poly logo fade music_start [frames to preview as png...]
# one take, every real frame at 25 fps, 3% push-in, graded; the metal gets its own grade inside a tracked matte
import sys,subprocess,numpy as np,cv2
cv2.setNumThreads(2)
name,take,lut,kind,s,N,zs,poly,logo,fade,ms=sys.argv[1:12];prev=[int(v) for v in sys.argv[12:]];s,N=int(s),int(N);z,cx,cy=map(float,zs.split(','))
W,H=1080,1920
f=f"select='between(n,{s},{s+N-1})',setpts=N/25/TB,scale=w='2*trunc(1080*{z}*(1+0.03*n/{N})/2)':h='2*trunc(1920*{z}*(1+0.03*n/{N})/2)':eval=frame:flags=lanczos,crop=1080:1920:(iw-ow)*{cx}:(ih-oh)*{cy},setsar=1,format=gbrp,split=3[r][a][b];[a]lut3d=lut/{lut}.cube:interp=tetrahedral[A];[b]lut3d=lut/{lut}_m.cube:interp=tetrahedral[B];[r][A][B]hstack=3,format=rgb24"
d=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-i',f'long/{take}.mp4','-filter_complex_threads','2','-filter_complex',f,'-fps_mode','passthrough','-f','rawvideo','-'],stdout=subprocess.PIPE)
if not prev:
    D=N/25;e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','25','-i','-','-loop','1','-framerate','25','-t',str(D),'-i',f'lut/{logo}.png','-ss',ms,'-i','/home/user/Claude/bfcm26/video-ad/music/w-s13-tof.mp3','-filter_complex',
    f"[0:v]unsharp=5:5:0.3[b];[1:v]format=rgba,fade=in:st={fade}:d=1.2:alpha=1[k];[b][k]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[2:a]atrim=0:{D},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st={D-1.8}:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=0,apad,atrim=0:{D}[a]",
    '-map','[v]','-map','[a]','-t',str(D),'-threads','2','-c:v','libx264','-profile:v','high','-level','4.1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-preset','medium','-crf','17','-maxrate','14M','-bufsize','20M','-r','25','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'out/{name}.mp4'],stdin=subprocess.PIPE)
Q=np.float32([float(v) for v in poly.split(',')]).reshape(-1,1,2);A=np.eye(3)[:2];g0=None;rng=np.random.default_rng(3)
def mask(p):
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(p)],255);return cv2.GaussianBlur(m,(0,0),7).astype(np.float32)/255
for n in range(N):
    b=d.stdout.read(W*3*H*3)
    if len(b)<W*3*H*3: print('short',n);break
    F=np.frombuffer(b,np.uint8).reshape(H,W*3,3);r,a,m=F[:,:W],F[:,W:2*W],F[:,2*W:]
    g=cv2.cvtColor(r,cv2.COLOR_RGB2GRAY)
    if g0 is None: cur=Q.copy()
    else:
        mk=np.zeros_like(g0);cv2.fillPoly(mk,[np.int32(cur)],255);q=cv2.goodFeaturesToTrack(g0,250,.01,8,mask=mk)
        if q is not None and len(q)>12:
            t,st,_=cv2.calcOpticalFlowPyrLK(g0,g,q,None,winSize=(31,31),maxLevel=3);ok=st.ravel()==1
            M,_=cv2.estimateAffinePartial2D(q[ok],t[ok],ransacReprojThreshold=1.5)
            if M is not None: cur=cv2.transform(cur,M)
    g0=g
    if prev and n not in prev: continue
    lab=cv2.cvtColor(r.astype(np.float32)/255,cv2.COLOR_RGB2Lab);sm=cv2.resize(r,(W//4,H//4),interpolation=cv2.INTER_AREA)
    md=cv2.resize(cv2.cvtColor(cv2.medianBlur(sm,35).astype(np.float32)/255,cv2.COLOR_RGB2Lab),(W,H))
    L,ca,cb=lab[...,0],lab[...,1],lab[...,2];df=np.sqrt(((lab-md)*np.float32([.8,1,1]))**2).sum(-1)
    hue=np.degrees(np.arctan2(cb,ca));C=np.hypot(ca,cb)
    if kind=='gold': w=np.clip((df-10)/14,0,1)*np.clip(np.maximum(np.clip((hue-58)/10,0,1),np.clip((16-C)/6,0,1)),0,1)
    if kind=='gold': w=w*np.clip((np.hypot(md[...,1],md[...,2])-12)/6,0,1)
    else: w=np.clip((md[...,0]-L-12)/16,0,1);w=np.maximum(w,cv2.morphologyEx(w,cv2.MORPH_CLOSE,np.ones((9,9))))
    w=cv2.GaussianBlur(cv2.morphologyEx(w,cv2.MORPH_CLOSE,np.ones((3,3))),(0,0),1.1)*mask(cur)
    o=a.astype(np.float32)*(1-w[...,None])+m.astype(np.float32)*w[...,None]
    o+=rng.normal(0,1.1,(H,W,1)).astype(np.float32)
    o=np.clip(o+.5,0,255).astype(np.uint8)
    if prev:
        cv2.imwrite(f'gs/{name}_{n:03d}.png',cv2.cvtColor(o,cv2.COLOR_RGB2BGR));cv2.imwrite(f'gs/{name}_{n:03d}w.png',(w*255).astype(np.uint8))
        if n>=max(prev): d.kill();break
    else: e.stdin.write(o.tobytes())
if not prev: e.stdin.close();e.wait()
