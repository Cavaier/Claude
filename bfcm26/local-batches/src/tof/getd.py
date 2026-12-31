import subprocess,sys,os;sys.path.insert(0,'../w')
from fio import *
from concurrent.futures import ThreadPoolExecutor as X
ID={(p,x[0][:-4],x[1][:4]):x[1] for p,n in(('w','../w/w13.json'),('m','../w/m3.json')) for x in json.load(open(n))}
import glob
def go(a):
    o,c,t=a.split(',');p,n,h=os.path.basename(glob.glob(f'pv/{c}*.mp4')[0])[:-4].split('_')
    r=subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-user_agent','cavaier-uploader/1.0','-ss',t,'-i',orig(ID[(p,n,h)]),'-t','2.24','-an','-vf','crop=iw*0.87:ih*0.87:0:ih*0.127,scale=1296:2304:flags=lanczos,format=yuv420p','-threads','2','-c:v','libx264','-preset','veryfast','-crf','8',f'long/{o}.mp4'],capture_output=True,text=True)
    return o,subprocess.run(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=r_frame_rate,nb_frames','-of','csv=p=0',f'long/{o}.mp4'],capture_output=True,text=True).stdout.strip(),r.stderr[:100]
import json
os.makedirs('long',exist_ok=True)
with X(4) as e:
    for r in e.map(go,sys.argv[1:]):print(*r,flush=True)
