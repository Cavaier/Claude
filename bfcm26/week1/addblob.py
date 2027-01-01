"""addblob.py name id [name id ...]: remember uploaded asset ids for board.py"""
import json,os,sys
f=os.path.dirname(os.path.abspath(__file__))+'/blobs.json';b=json.load(open(f));a=sys.argv[1:];b.update(zip(a[::2],a[1::2]));json.dump(b,open(f,'w'),indent=0);print(len(b))
