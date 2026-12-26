cd /tmp/claude-0/s/110193621553/scratchpad/backup_fi
python3 - "$@" <<'PY'
import sys,json; sys.path.insert(0,'.')
from lib import *
f=sys.argv[1] if len(sys.argv)>1 else 'translations'
m,k=collect(); tl=json.load(open('too_large.json'))
ids=sorted([r for r in k if 'EmailTemplate' in r or 'PackingSlip' in r], key=lambda r:('Packing' in r,int(r.rsplit('/',1)[1])))
import os
rem=[r for r in ids if f not in m.get(r,{}) and [r,f] not in tl]
if os.path.exists('st_last.json'):
    lf,lr=json.load(open('st_last.json'))
    if lf==f and lr in rem:
        tl.append([lr,f]); json.dump(tl,open('too_large.json','w')); rem.remove(lr); print('MARKED too_large',lr)
if rem: json.dump([f,rem[0]],open('st_last.json','w'))
print(f,'done',sum(1 for r in ids if f in m.get(r,{})),'too_large',sum(1 for r in ids if [r,f] in tl),'remaining',len(rem))
print(json.dumps(rem[:6]))
PY
