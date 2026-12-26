import json, glob, os, re, sys
# collect all shopify_query results that contain products nodes; later results override earlier (by timestamp order)
roots = glob.glob('/root/.claude/projects/-home-user-Claude/**/*.jsonl', recursive=True)
tool_ids = {}  # tool_use_id -> name
results = []   # (timestamp, text)
def texts_of(content):
    if isinstance(content, str): yield content
    elif isinstance(content, list):
        for c in content:
            if isinstance(c, dict) and c.get('type')=='text': yield c.get('text','')
for f in roots:
    for line in open(f, errors='replace'):
        try: e=json.loads(line)
        except: continue
        msg=e.get('message') or {}
        cont=msg.get('content')
        if not isinstance(cont, list): continue
        for c in cont:
            if not isinstance(c, dict): continue
            if c.get('type')=='tool_use': tool_ids[c.get('id')]=c.get('name')
            elif c.get('type')=='tool_result':
                for t in texts_of(c.get('content')):
                    results.append((e.get('timestamp',''), c.get('tool_use_id'), t))
out={}
since = sys.argv[1] if len(sys.argv)>1 else ''
for ts, tid, t in sorted(results, key=lambda x: x[0]):
    if tool_ids.get(tid)!='mcp__Claude_Hub__shopify_query': continue
    if ts < since: continue
    m=re.search(r'Full output saved to: (\S+)', t)
    if m and os.path.exists(m.group(1)): t=open(m.group(1)).read()
    try: d=json.loads(t)
    except Exception: continue
    data=d.get('data') or {}
    nodes=[]
    if 'products' in data: nodes=data['products']['nodes']
    else:
        for k,v in data.items():
            if isinstance(v, dict) and str(v.get('id','')).startswith('gid://shopify/Product/'): nodes.append(v)
    for n in nodes:
        if 'descriptionHtml' in n and 'seo' in n: out[n['id']]=n
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
