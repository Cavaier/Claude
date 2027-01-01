"""pull.py live-canvas.json: take the live canvas as the truth. Boards Eli deleted move to canvas-local/deleted-2027-01/ and are listed in deleted.json."""
import json,os,shutil,sys
H=os.path.dirname(os.path.abspath(__file__));C=H+'/../canvas-local';D=C+'/deleted-2027-01';os.makedirs(D,exist_ok=True)
l=json.load(open(sys.argv[1]));o=json.load(open(C+'/canvas.json'));f=H+'/deleted.json';r=json.load(open(f)) if os.path.exists(f) else []
for b in sorted(set(o['boards'])-set(l['boards'])):
    if os.path.exists(C+'/'+b): shutil.move(C+'/'+b,D+'/'+b)
    r.append(b.replace('.dc.html',''));print('deleted',b)
json.dump(sorted(set(r)),open(f,'w'));json.dump(l,open(C+'/canvas.json','w'),ensure_ascii=False)
