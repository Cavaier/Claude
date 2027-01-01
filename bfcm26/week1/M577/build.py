# M577: build.py <work dir> [ad ...] : cuts the RAW take from Frame.io, grades it (grade.py), renders <work dir>/out/<ad>.mp4
# Needs ffmpeg, numpy, scipy, pillow, node + playwright. The Frame.io token comes from the broker, never printed.
import sys,subprocess,json,os,urllib.request
H=os.path.dirname(os.path.abspath(__file__));R='/home/user/Claude/bfcm26';sys.path.insert(0,R+'/tools/frameio-broker')
from client import token
A='d44f51af-c2ae-4022-8d38-9b6a55180eb3';os.makedirs(sys.argv[1],exist_ok=True);os.chdir(sys.argv[1])
# ad: take, first frame, frames, zoom, anchor x, anchor y, logo centre x, y, logo fade start, music start
F={
 "M577C1": [
  "d1",
  5,
  220,
  1.15,
  0.6,
  0.15,
  880,
  320,
  0.6,
  5.7
 ],
 "M577C2": [
  "b2",
  5,
  220,
  1.2,
  1.0,
  0.0,
  210,
  1490,
  0.6,
  7
 ],
 "M577C3": [
  "d3",
  5,
  220,
  1.12,
  0.45,
  0.3,
  915,
  300,
  0.6,
  8.2
 ]
}
# take: Frame.io folder, clip, in s, length s, still times for the colour match
CUT={
 "d1": [
  "1873d070-a43a-4e03-9ea4-19a96fa702c6",
  "C1108",
  6.95,
  2.05,
  [
   0.05,
   0.95,
   1.8
  ]
 ],
 "b2": [
  "cd5ebe95-6726-4eb8-8757-4b16df41795f",
  "C0076",
  13.8,
  2.4,
  [
   0.1,
   1.1,
   2.15
  ]
 ],
 "d3": [
  "1873d070-a43a-4e03-9ea4-19a96fa702c6",
  "C1115",
  1.0,
  2.05,
  [
   0.05,
   0.95,
   1.8
  ]
 ]
}
# take: luma curve, skin match strength, saturation of everything else, stills
GR={
 "d1": [
  "0:0,.08:.03,.20:.155,.35:.375,.50:.61,.65:.82,.80:.94,1:1",
  0.45,
  0.5,
  [
   0,
   1,
   2
  ]
 ],
 "b2": [
  "0:0,.07:.025,.15:.085,.30:.26,.45:.46,.60:.66,.80:.88,1:.98",
  0.45,
  0.5,
  [
   0,
   1,
   2
  ]
 ],
 "d3": [
  "0:0,.08:.03,.20:.175,.35:.42,.50:.66,.65:.82,.80:.92,1:1",
  0.4,
  0.6,
  [
   0,
   1,
   2
  ]
 ]
}
def cut(t):
    fo,c,i,d,st=CUT[t];hd={'Authorization':'Bearer '+token(),'User-Agent':'cavaier-uploader/1.0'};os.makedirs('take',exist_ok=True);os.makedirs('st',exist_ok=True)
    get=lambda p:json.load(urllib.request.urlopen(urllib.request.Request(p if p.startswith('http') else 'https://api.frame.io'+p,headers=hd)))
    p=f'/v4/accounts/{A}/folders/{fo}/children?page_size=100';x=None
    while p and not x:
        q=get(p);x=next((k['id'] for k in q['data'] if k['name'][:5]==c),None);p=(q.get('links') or {}).get('next')
    u=get(f'/v4/accounts/{A}/files/{x}?include=media_links.original')['data']['media_links']['original']['download_url']
    if subprocess.run(['ffmpeg','-nostdin','-v','quiet','-y','-user_agent','cavaier-uploader/1.0','-ss',str(i),'-i',u,'-t',str(d),'-an','-vf','scale=1620:-2:flags=lanczos,format=yuv420p','-threads','2','-c:v','libx264','-preset','veryfast','-crf','8',f'take/{t}.mp4']).returncode: sys.exit('cut failed')
    for n,s in enumerate(st): subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(s),'-i',f'take/{t}.mp4','-frames:v','1','-vf','scale=1080:-2',f'st/{t}_{n}.png'],check=True)
BLACK={'M577C1':'black','M577C3':'black'}
js='''const {chromium}=require("playwright"),fs=require("fs");(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});const dir=process.argv[1];
for(const a of process.argv.slice(2)){const [n,x,y,c]=a.split(","),s=fs.readFileSync(`${dir}/cavaier-logo-${c}.svg`).toString("base64");await p.setContent(`<body style="margin:0;background:transparent"><img style="position:absolute;width:200px;left:${x-100}px;top:${y}px;transform:translateY(-50%)" src="data:image/svg+xml;base64,${s}">`);await p.waitForTimeout(200);await p.screenshot({path:n+".png",omitBackground:true})}await b.close()})()'''
ads=sys.argv[2:] or list(F);os.makedirs('out',exist_ok=True)
subprocess.run(['node','-e',js,R+'/brand']+[f'{a},{F[a][6]},{F[a][7]},{BLACK.get(a,"white")}' for a in ads],env={**os.environ,'NODE_PATH':subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()},check=True)
for a in ads:
    cut(F[a][0])
    t,s,n,z,ax,ay,_,_,fd,mu=F[a];c,st,ns,ix=GR[t];D=n/25
    subprocess.run(['python3',H+'/grade.py',t+'.cube',c,str(st),str(ns)]+[f'st/{t}_{i}.png' for i in ix],check=True)
    w,h=int(1620/z)//2*2,int(2880/z)//2*2
    v=f"[0:v]trim=start_frame={s}:end_frame={s+n},setpts=N/25/TB,fps=25,crop={w}:{h}:(iw-ow)*{ax}:(ih-oh)*{ay},scale=1188:2112:flags=lanczos,setsar=1,format=gbrp,lut3d={t}.cube:interp=tetrahedral,unsharp=5:5:0.35,scale=w='1080*(1+0.03*t/{D})':h='1920*(1+0.03*t/{D})':eval=frame:flags=bicubic,crop=1080:1920,setsar=1[b];[1:v]format=rgba,fade=in:st={fd}:d=1.2:alpha=1[k];[b][k]overlay,format=yuv420p[v];[2:a]atrim=0:{D},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st={D-1.8}:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=0[a]"
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'take/{t}.mp4','-loop','1','-framerate','25','-t',str(D),'-i',a+'.png','-ss',str(mu),'-i',R+'/video-ad/music/m-s3-silver.mp3','-filter_complex_threads','2','-filter_complex',v,'-map','[v]','-map','[a]','-t',str(D),'-threads','2','-c:v','libx264','-profile:v','high','-level','4.1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-preset','fast','-crf','18','-maxrate','10M','-bufsize','14M','-r','25','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'out/{a}.mp4'],capture_output=True,text=True)
    print(a,r.stderr[:300],flush=True)
