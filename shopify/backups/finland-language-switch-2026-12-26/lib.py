import json, re, os, glob
ROOT="/root/.claude/projects/-home-user-Claude/6f8354d4-f753-5a09-b293-58e35ed223ee/"
MY_TRANSCRIPT=ROOT+"subagents/agent-a1a17a11d7fa29e00.jsonl"
START_MTIME_FILE=ROOT+"tool-results/toolu_014b3UXLE8eyFVFY9SZuo4n3.txt"
dec=json.JSONDecoder()
def salvage(s):
    """Return (list_of_(alias,node), truncated, pageinfos). Works on complete or truncated JSON text."""
    try:
        d=json.loads(s); out=[]; pis={}
        for k,v in (d.get('data') or {}).items():
            if isinstance(v,dict) and 'nodes' in v:
                for n in v['nodes']: out.append((k,n))
                pis[k]=v.get('pageInfo')
        return out, False, pis
    except Exception:
        pass
    out=[]
    for m in re.finditer(r'"(\w+)": \{\s*"nodes": \[', s):
        alias=m.group(1); i=m.end()
        while True:
            j=i
            while j<len(s) and s[j] in ' \n\r\t,': j+=1
            if j>=len(s) or s[j]!='{': break
            try:
                obj,end=dec.raw_decode(s,j)
            except Exception:
                part=partial_node(s,j)
                if part: out.append((alias,part))
                break
            out.append((alias,obj)); i=end
    return out, True, {}
def sources():
    t0=os.path.getmtime(START_MTIME_FILE)-5
    texts=[]
    for p in glob.glob(ROOT+"tool-results/*.txt"):
        if os.path.getmtime(p)>=t0: texts.append((p,open(p,encoding='utf-8').read()))
    for line in open(MY_TRANSCRIPT,encoding='utf-8',errors='replace'):
        try: rec=json.loads(line)
        except Exception: continue
        c=(rec.get('message') or {}).get('content')
        if isinstance(c,list):
            for x in c:
                if isinstance(x,dict) and x.get('type')=='tool_result':
                    cc=x.get('content')
                    parts=[cc] if isinstance(cc,str) else [y.get('text','') for y in cc or [] if isinstance(y,dict)]
                    for s in parts:
                        s=s.strip()
                        if s.startswith('{') and '"data"' in s: texts.append(('inline',s))
    return texts

def partial_node(s,j):
    m=re.compile(r'\s*"resourceId": "([^"]+)"').match(s,j+1)
    if not m: return None
    node={'resourceId':m.group(1),'_partial':True}
    i=m.end()
    while True:
        m2=re.compile(r',\s*"(\w+)": ').match(s,i)
        if not m2: break
        try: val,end=dec.raw_decode(s,m2.end())
        except Exception: break
        node[m2.group(1)]=val; i=end
    return node

FIELDS=('translatableContent','translations','sv')
def collect():
    """merged[rid] = {field: array}; also inventory of keys from key-only queries."""
    merged={}; keyinv={}
    for src,s in sources():
        nodes,tr,pis=salvage(s)
        for a,n in nodes:
            rid=n.get('resourceId')
            if not rid: continue
            m=merged.setdefault(rid,{})
            for f in FIELDS:
                if f in n and isinstance(n[f],list):
                    arr=n[f]
                    if arr and any('value' not in x for x in arr):
                        keyinv.setdefault(rid,{})[f]=[x['key'] for x in arr]; continue
                    if f not in m or len(arr)>len(m[f]): m[f]=arr
                    elif f in m and arr==[] : pass
    return merged,keyinv
