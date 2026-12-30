# base.sh <ad> <music>: graded 3-scene film without text, 9 s, every real frame, 30 fps
a=$1; g="$(python3 -c "from grades import g;print(g('$a'))")"
F=""; I=""; for i in 1 2 3; do I="$I -i cut/${a}_$i.mp4"
 q=100; [[ $a == M553C2 ]] && q=119.88
 Z="1.0+0.03*t/3"; [[ $a == M552C2 ]] && Z="1.0+0.04*(t+3*($i-1))/9"
 X=""; [[ $a$i == W507C11 ]] && X=",curves=all='0/0 0.5/0.41 0.8/0.71 1/0.95',eq=saturation=1.12"
 F="$F[$((i-1)):v]setpts=(N/30)/TB,fps=30,trim=end_frame=90,setpts=PTS-STARTPTS,$g$X,scale=w='1080*($Z)':h='1920*($Z)':eval=frame:flags=bicubic,crop=1080:1920,setsar=1[v$i];"; done
ffmpeg -nostdin -v error -y $I -i /home/user/Claude/bfcm26/video-ad/music/$2.mp3 -filter_complex "$F[v1][v2][v3]concat=n=3:v=1,format=yuv420p[v];[3:a]atrim=0:9,afade=t=in:d=0.3,afade=t=out:st=7.8:d=1.2,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=0,aresample=48000[a]" -map "[v]" -map "[a]" -t 9 -threads 2 -c:v libx264 -profile:v high -level 4.1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset fast -crf 14 -r 30 -c:a aac -b:a 192k -movflags +faststart base/$a.mp4 && echo ok $a
