import sys; sys.path.insert(0,'/tmp/claude-0/s/110193621553/scratchpad/backup_fi')
from lib import *
merged,keyinv=collect()
ids=[r for r in keyinv if 'EmailTemplate' in r or 'PackingSlip' in r]
ids.sort(key=lambda r:(('Packing' in r), int(r.rsplit('/',1)[1])))
GQL={'translatableContent':'translatableContent{key value digest locale}','translations':'translations(locale:"fi"){key value outdated}','sv':'sv: translations(locale:"sv"){key value outdated}'}
import json,os
TL='too_large.json'; tl=json.load(open(TL)) if os.path.exists(TL) else []
LP='last_plan.json'
# check previous plan's first item
if os.path.exists(LP) and len(sys.argv)<3:
    r0,f0=json.load(open(LP))
    if not (f0 in merged.get(r0,{})) and [r0,f0] not in tl:
        tl.append([r0,f0]); json.dump(tl,open(TL,'w')); print('MARK too_large',r0,f0,file=sys.stderr)
missing=[]
for f in ('translations','sv','translatableContent'):
    for r in ids:
        if not (f in merged.get(r,{}) and len(merged[r][f])>=len(keyinv[r].get(f,[]))) and [r,f] not in tl:
            missing.append((r,[f]))
print('total',len(ids),'missing items',len(missing),'by field',{f:sum(1 for _,n in missing if n[0]==f) for f in FIELDS},file=sys.stderr)
if not missing: sys.exit()
N=int(sys.argv[1]) if len(sys.argv)>1 else 4
batch=missing[:N]
parts=[]
for i,(r,need) in enumerate(batch):
    parts.append('a%d: translatableResourcesByIds(resourceIds:["%s"], first:1){ nodes{ resourceId %s } }'%(i,r,' '.join(GQL[f] for f in need)))
print('{ '+' '.join(parts)+' }')
json.dump([batch[0][0],batch[0][1][0]],open(LP,'w'))
print('too_large so far',len(tl),file=sys.stderr)
