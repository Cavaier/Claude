import json, glob
NEW='/tmp/claude-0/s/110193621553/scratchpad/backup/theme_pl/new/'
p=glob.glob('/root/.claude/projects/-home-user-Claude/**/agent-a96ff8858f61d59d0.jsonl',recursive=True)[0]
def walk(o):
    if isinstance(o,dict):
        if o.get('type')=='tool_use' and 'shopify_theme_files_write' in o.get('name',''):
            yield o['input']
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
seen={}
for line in open(p):
    try: j=json.loads(line)
    except: continue
    for inp in walk(j):
        files=inp['files']
        if isinstance(files,str): files=json.loads(files)
        for f in files: seen[f['filename']]=f['content']
for fn,c in seen.items():
    n=open(NEW+fn,encoding='utf-8').read()
    print(fn, 'EXACT' if c==n else ('DIFF (strip-equal)' if c.strip()==n.strip() else 'DIFF!!'))
