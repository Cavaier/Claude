# mot.sh <out> <ads...>: 9 frames per ad (start/middle/end of each scene), one row each
o=$1; shift; mkdir -p mt; for a in "$@"; do echo $a; done | xargs -P3 -I{} ffmpeg -nostdin -v error -y -i base/{}.mp4 -vf "select='eq(mod(n,90),3)+eq(mod(n,90),45)+eq(mod(n,90),86)',scale=200:-2,tile=9x1" -frames:v 1 mt/{}.jpg
python3 - $o "$@" <<'P'
import sys
from PIL import Image
I=[Image.open(f'mt/{a}.jpg') for a in sys.argv[2:]]
w,h=I[0].size;s=Image.new('RGB',(w,(h+4)*len(I)))
for i,x in enumerate(I): s.paste(x,(0,i*(h+4)))
s.save(sys.argv[1],quality=85)
P
