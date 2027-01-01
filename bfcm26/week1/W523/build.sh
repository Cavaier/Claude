# build.sh out logo fadein "take,lut,startframe,frames,zoom,cx,cy" ... : every real frame at 25 fps, hard cuts, logo only
o=$1;lg=$2;fi=$3;shift 3;M=/home/user/Claude/bfcm26/video-ad/music/w-s13-tof.mp3
in="";fc="";cc="";n=0;T=0
for a in "$@";do IFS=, read k l s f z cx cy <<<"$a"
in="$in -i long/$k.mp4";e=$((s+f-1));cy=${cy:-.5};cx=${cx:-.5};z=${z:-1}
fc="$fc[$n:v]select='between(n,$s,$e)',setpts=N/25/TB,fps=25,format=gbrp,lut3d=lut/$l.cube:interp=tetrahedral,unsharp=5:5:0.35,scale=w='1080*$z*(1+0.03*n/$f)':h='1920*$z*(1+0.03*n/$f)':eval=frame:flags=bicubic,crop=1080:1920:(iw-ow)*$cx:(ih-oh)*$cy,setsar=1[c$n];"
cc="$cc[c$n]";n=$((n+1));T=$((T+f));done
D=$(python3 -c "print($T/25)");F=$(python3 -c "print($T/25-1.8)")
ffmpeg -nostdin -v error -y $in -loop 1 -framerate 25 -t $D -i lut/$lg.png -i $M -filter_complex "$fc${cc}concat=n=$n:v=1:a=0[b];[$n:v]format=rgba,fade=in:st=$fi:d=1.2:alpha=1[k];[b][k]overlay,format=yuv420p[v];[$((n+1)):a]atrim=0:$D,asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st=$F:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.84:level=0[a]" -map "[v]" -map "[a]" -t $D -threads 2 -filter_complex_threads 2 -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset fast -crf 18 -maxrate 10M -bufsize 14M -r 25 -c:a aac -b:a 192k -ar 48000 -movflags +faststart out/$o.mp4 && echo $o $(ffprobe -v error -select_streams v -show_entries stream=profile,pix_fmt,nb_frames -of csv=p=0 out/$o.mp4)
# C1: build.sh W523C1 x1 0.6 w1long,h1.5,110,220 (C0403 from 15.6 s)  C3: build.sh W523C3 x3 0.6 w3long,D,90,136 (C8786 from 12.3 s)
