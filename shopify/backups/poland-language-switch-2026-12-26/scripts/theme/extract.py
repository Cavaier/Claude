import json, glob, os, re, sys
BASE='/root/.claude/projects/-home-user-Claude/'
OUT='/tmp/claude-0/s/110193621553/scratchpad/backup/theme_pl/original/'
mine=[p for p in glob.glob(BASE+'**/*.jsonl',recursive=True) if 'theme_pl/original' in open(p,errors='ignore').read() and 'tp_scripts/extract.py' in open(p,errors='ignore').read()]
print('my transcripts', [os.path.basename(p) for p in mine])
found={}  # fname -> list of (content, updated, source)
def consider(txt, src):
    try: d=json.loads(txt)
    except Exception: return
    if not isinstance(d,dict) or d.get('theme')!='Cavaier · Poland · Live' or 'files' not in d: return
    for f in d['files']:
        if 'content' in f:
            found.setdefault(f['filename'],[]).append((f['content'],f.get('updated'),src))
def walk(o, src):
    if isinstance(o,dict):
        if o.get('type')=='tool_result':
            c=o.get('content')
            if isinstance(c,str): consider(c,src)
            elif isinstance(c,list):
                for x in c:
                    if isinstance(x,dict) and x.get('type')=='text': consider(x['text'],src)
        for v in o.values(): walk(v,src)
    elif isinstance(o,list):
        for v in o: walk(v,src)
for p in mine:
    for line in open(p):
        try: walk(json.loads(line),p)
        except Exception: pass
for p in sys.argv[1:]:
    consider(open(p).read(), p)
want=sys.stdin.read().split()
ok=True
for fn in want:
    lst=found.get(fn)
    if not lst: print('MISSING',fn); ok=False; continue
    contents=set(c for c,_,_ in lst)
    if len(contents)>1: print('MULTIPLE VERSIONS',fn,len(contents)); ok=False; continue
    c=lst[0][0]
    body=re.sub(r'^\s*/\*.*?\*/','',c,count=1,flags=re.S)
    json.loads(body)
    path=OUT+fn; os.makedirs(os.path.dirname(path),exist_ok=True)
    open(path,'w',encoding='utf-8').write(c)
    print('saved',fn,len(c.encode()),'bytes, updated',lst[0][1])
