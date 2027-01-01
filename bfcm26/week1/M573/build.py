# M573: build.py <work dir> [ad ...] : cuts the RAW take from Frame.io, grades it (grade.py), renders <work dir>/out/<ad>.mp4
# Needs ffmpeg, numpy, scipy, pillow, node + playwright. The Frame.io token comes from the broker, never printed.
import sys,subprocess,json,os,urllib.request
H=os.path.dirname(os.path.abspath(__file__));R='/home/user/Claude/bfcm26';sys.path.insert(0,R+'/tools/frameio-broker')
from client import token
A='d44f51af-c2ae-4022-8d38-9b6a55180eb3';os.makedirs(sys.argv[1],exist_ok=True);os.chdir(sys.argv[1])
# ad: take, first frame, frames, zoom, anchor x, anchor y, logo centre x, y, logo fade start, music start
F={
 "M573C1": [
  "c1",
  0,
  220,
  1.0,
  0.5,
  0.5,
  760,
  284,
  0.6,
  0
 ],
 "M573C2": [
  "a3",
  20,
  220,
  1.15,
  0.6,
  0.1,
  790,
  1470,
  0.6,
  1.5
 ],
 "M573C3": [
  "c2",
  10,
  220,
  1.2,
  0.0,
  1.0,
  210,
  1505,
  0.6,
  4.5
 ]
}
# take: Frame.io folder, clip, in s, length s, still times for the colour match
CUT={
 "c1": [
  "36889258-f4fb-4964-800a-fb59d895e4a6",
  "C0154",
  5.0,
  2.3,
  [
   0.05,
   0.95,
   1.8
  ]
 ],
 "a3": [
  "36889258-f4fb-4964-800a-fb59d895e4a6",
  "C0232",
  3.3,
  2.5,
  [
   0.08341675008341676,
   0.9175842509175843,
   1.7934601267934602
  ]
 ],
 "c2": [
  "36889258-f4fb-4964-800a-fb59d895e4a6",
  "C0243",
  2.0,
  2.3,
  [
   0.05,
   0.95,
   1.8
  ]
 ]
}
# take: luma curve, skin match strength, saturation of everything else, stills
GR={
 "c1": [
  "0:0,.07:.008,.17:.04,.30:.16,.45:.34,.60:.53,.80:.80,1:.99",
  0.9,
  0.5,
  [
   0,
   1,
   2
  ]
 ],
 "a3": [
  "0:0,.06:.006,.15:.04,.30:.18,.45:.39,.58:.60,.75:.86,1:1",
  0.75,
  0.5,
  [
   0,
   1,
   2
  ]
 ],
 "c2": [
  "0:0,.06:.006,.15:.05,.30:.215,.45:.43,.58:.64,.75:.86,1:1",
  0.5,
  0.4,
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
js='''const {chromium}=require("playwright"),fs=require("fs");(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});const s=fs.readFileSync(process.argv[1]).toString("base64");
for(const a of process.argv.slice(2)){const [n,x,y]=a.split(",");await p.setContent(`<body style="margin:0;background:transparent"><img style="position:absolute;width:200px;left:${x-100}px;top:${y}px;transform:translateY(-50%)" src="data:image/svg+xml;base64,${s}">`);await p.waitForTimeout(200);await p.screenshot({path:n+".png",omitBackground:true})}await b.close()})()'''
ads=sys.argv[2:] or list(F);os.makedirs('out',exist_ok=True)
subprocess.run(['node','-e',js,R+'/brand/cavaier-logo-white.svg']+[f'{a},{F[a][6]},{F[a][7]}' for a in ads],env={**os.environ,'NODE_PATH':subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()},check=True)
for a in ads:
    cut(F[a][0])
    t,s,n,z,ax,ay,_,_,fd,mu=F[a];c,st,ns,ix=GR[t];D=n/25
    subprocess.run(['python3',H+'/grade.py',t+'.cube',c,str(st),str(ns)]+[f'st/{t}_{i}.png' for i in ix],check=True)
    w,h=int(1620/z)//2*2,int(2880/z)//2*2
    v=f"[0:v]trim=start_frame={s}:end_frame={s+n},setpts=N/25/TB,fps=25,crop={w}:{h}:(iw-ow)*{ax}:(ih-oh)*{ay},scale=1188:2112:flags=lanczos,setsar=1,format=gbrp,lut3d={t}.cube:interp=tetrahedral,unsharp=5:5:0.35,scale=w='1080*(1+0.03*t/{D})':h='1920*(1+0.03*t/{D})':eval=frame:flags=bicubic,crop=1080:1920,setsar=1[b];[1:v]format=rgba,fade=in:st={fd}:d=1.2:alpha=1[k];[b][k]overlay,format=yuv420p[v];[2:a]atrim=0:{D},asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st={D-1.8}:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=0[a]"
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f'take/{t}.mp4','-loop','1','-framerate','25','-t',str(D),'-i',a+'.png','-ss',str(mu),'-i',R+'/video-ad/music/m-s3-silver.mp3','-filter_complex_threads','2','-filter_complex',v,'-map','[v]','-map','[a]','-t',str(D),'-threads','2','-c:v','libx264','-profile:v','high','-level','4.1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-preset','fast','-crf','18','-maxrate','10M','-bufsize','14M','-r','25','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'out/{a}.mp4'],capture_output=True,text=True)
    print(a,r.stderr[:300],flush=True)
