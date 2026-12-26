import sys,re,html
def t(p):
    s=open(p,encoding='utf-8',errors='ignore').read()
    s=re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>',' ',s)
    s=re.sub(r'<[^>]+>','\n',s); s=html.unescape(s)
    return [l.strip() for l in s.split('\n') if l.strip()]
a,b=t(sys.argv[1]),t(sys.argv[2])
import difflib
d=[l for l in difflib.unified_diff(a,b,lineterm='',n=0) if l[:1] in '+-' and not l.startswith(('+++','---'))]
print(len(a),len(b),'difflines',len(d))
for l in d[:20]: print(l[:120])
