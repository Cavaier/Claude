l=$1; ls out/$l/*.mp4 | xargs -P2 -I{} sh -c 'ffmpeg -nostdin -v error -y -i {} -vf "select=eq(n\,36)+eq(n\,135)+eq(n\,255),scale=180:-2,tile=3x1" -frames:v 1 mt/fin_$(basename {} .mp4).jpg'
python3 - $l <<'P'
import sys,glob,os
from PIL import Image
I=[Image.open('mt/fin_'+os.path.basename(f)[:-4]+'.jpg') for f in sorted(glob.glob(f'out/{sys.argv[1]}/*.mp4'))]
w,h=I[0].size;s=Image.new('RGB',((w+8)*4,(h+6)*5))
for i,x in enumerate(I): s.paste(x,(i%4*(w+8),i//4*(h+6)))
s.save(f'FIN_{sys.argv[1]}.jpg',quality=85)
P
