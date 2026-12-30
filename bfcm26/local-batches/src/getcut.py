import sys,json,subprocess,time;sys.path.insert(0,'../w')
from fio import *
from concurrent.futures import ThreadPoolExecutor as X
ID={(p,x[0][:-4],x[1][:4]):x[1] for p,n in(('w','../w/w13.json'),('m','../w/m3.json')) for x in json.load(open(n))}
def go(l):
    b,s,c,t,z,cx,cy=l.split();o=f'cut/{b}_{s}.mp4';tag=f'{c} {t} {z} {cx} {cy}'
    if os.path.exists(o) and os.path.exists(o+'.tag') and open(o+'.tag').read()==tag:return
    p,n,h=c.split('_');z=float(z)
    W,H=int(2160/z)//2*2,int(3840/z)//2*2;x,y=int((2160-W)*float(cx)),int((3840-H)*float(cy))
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-user_agent','cavaier-uploader/1.0','-ss',t,'-i',orig(ID[(p,n,h)]),'-t','1.02','-an','-vf',f'crop={W}:{H}:{x}:{y},scale=1188:2112:flags=lanczos,format=yuv420p','-threads','2','-c:v','libx264','-preset','veryfast','-crf','9',o],capture_output=True,text=True)
    q=subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','csv=p=0',o],capture_output=True,text=True).stdout.strip()
    if r.returncode==0 and q: open(o+'.tag','w').write(tag)
    return f'{b}_{s} {c} {q} {r.stderr[:150].split("http")[0]}'
import os
with X(5) as e:
    for r in e.map(go,open('shots.txt').read().splitlines()):
        if r: print(r,flush=True)
