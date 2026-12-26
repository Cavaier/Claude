import sys; sys.path.insert(0,'/tmp/claude-0/s/110193621553/scratchpad/backup_fi')
from lib import salvage
s=open(sys.argv[1],encoding='utf-8').read()
nodes,tr,pis=salvage(s)
print(len(s),'chars truncated' if tr else 'chars complete', pis)
for a,n in nodes:
    print(a,n['resourceId'],{k:len(n[k]) for k in ('translatableContent','translations','sv') if k in n})
