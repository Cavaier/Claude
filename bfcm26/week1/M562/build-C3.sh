#!/bin/bash
# M562C3: one unbroken take, Men Session 3 C0120, source 8.60-10.80 s, 220 real 100 fps frames at 25 fps (4x slow).
# Usage: build-C3.sh <empty work dir> <out.mp4>. The Frame.io link comes from the broker (key read from env, never printed).
# Needs: ffmpeg, python3 + numpy, node + playwright.
set -e
R=/home/user/Claude/bfcm26; W=$1; OUT=$2; cd "$W"
# 1. Cut: full 4K frame, no crop
python3 - <<'P'
import sys,json,subprocess,urllib.request
sys.path.insert(0,'/home/user/Claude/bfcm26/tools/frameio-broker')
from client import token
A='d44f51af-c2ae-4022-8d38-9b6a55180eb3';H={'Authorization':'Bearer '+token(),'User-Agent':'cavaier-uploader/1.0'}
def get(p): return json.load(urllib.request.urlopen(urllib.request.Request(p if p.startswith('http') else 'https://api.frame.io'+p,headers=H)))
p=f'/v4/accounts/{A}/folders/cd5ebe95-6726-4eb8-8757-4b16df41795f/children?page_size=100';fid=None
while p and not fid:
    d=get(p);fid=next((x['id'] for x in d['data'] if x['name']=='C0120.MP4'),None);p=(d.get('links') or {}).get('next')
u=get(f'/v4/accounts/{A}/files/{fid}?include=media_links.original')['data']['media_links']['original']['download_url']
r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-user_agent','cavaier-uploader/1.0','-ss','8.60','-i',u,'-t','2.3','-an','-vf','scale=1296:2304:flags=lanczos,format=yuv420p','-threads','2','-c:v','libx264','-preset','veryfast','-crf','8','take.mp4'],capture_output=True,text=True)
if r.returncode: sys.exit('cut failed')
P
# 2. Grade: vacm look, gamma 1.5, saturation .88, warmth .5, highlight knee .82, tint -.25
python3 - <<'P'
import sys,numpy as np;sys.path.insert(0,'/home/user/Claude/bfcm26/local-batches/src/tof')
from vacm import look
gam,sat,warm,knee,tint=1.5,.88,.5,.82,-.25
n=49;g=np.linspace(0,1,n);B,G,R=np.meshgrid(g,g,g,indexing='ij');x=np.stack([R,G,B],-1)
S=(x.max(-1)-x.min(-1))/(x.max(-1)+1e-4);w=(np.clip((S-.14)/.14,0,1)*(R>=G)*(G>=B*.92))[...,None]
y=look(x,gam)*(1+w*np.array([.03,-.005,-.08])*warm);y=y*(1+w*np.array([.03,-.02,.05])*tint)
L=(y*[.2126,.7152,.0722]).sum(-1,keepdims=True);y=L+(y-L)*sat;t=np.where(L>.7,.7+(L-.7)*knee,L);y=y*t/np.maximum(L,1e-4)
open('look.cube','w').write(f'LUT_3D_SIZE {n}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(v) for v in np.clip(y,0,1).reshape(-1,3))+'\n')
P
# 3. Logo: official white SVG, 200 px wide, centred on x 720, y 1480
NODE_PATH=$(npm root -g) node -e '
const {chromium}=require("playwright"),fs=require("fs");(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});
await p.setContent(`<body style="margin:0;background:transparent"><img style="position:absolute;width:200px;left:620px;top:1480px" src="data:image/svg+xml;base64,${fs.readFileSync("'$R'/brand/cavaier-logo-white.svg").toString("base64")}">`);
await p.waitForTimeout(200);await p.screenshot({path:"logo.png",omitBackground:true});await b.close()})()'
# 4. Film: 4x slow, 3% push-in, logo fades in from 0.6 s and stays, music from 3 s
D=8.8
ffmpeg -nostdin -v error -y -i take.mp4 -loop 1 -framerate 25 -t $D -i logo.png -ss 3 -i $R/video-ad/music/m-s3-silver.mp3 -filter_complex_threads 2 -filter_complex "[0:v]trim=end_frame=220,setpts=N/25/TB,fps=25,scale=1188:2112:flags=lanczos,setsar=1,format=gbrp,lut3d=look.cube:interp=tetrahedral,unsharp=5:5:0.35,scale=w='1080*(1+0.03*t/$D)':h='1920*(1+0.03*t/$D)':eval=frame:flags=bicubic,crop=1080:1920,setsar=1[b];[1:v]format=rgba,fade=in:st=0.6:d=1.2:alpha=1[k];[b][k]overlay,format=yuv420p[v];[2:a]atrim=0:$D,asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st=7:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=0[a]" -map "[v]" -map "[a]" -t $D -threads 2 -c:v libx264 -profile:v high -level 4.1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset fast -crf 18 -maxrate 10M -bufsize 14M -r 25 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
