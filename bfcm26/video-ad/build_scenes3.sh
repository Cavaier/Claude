#!/bin/bash
# 3-scene soft-light film, logo only. Work folder: cut/{gA,gB,gC}.mp4 (4K, 100 fps), lw3.png (logo card), music.mp3. usage: build_scenes3.sh <out.mp4>
CREAM="curves=r='0/0 0.25/0.215 0.5/0.46 0.8/0.765 1/0.965':g='0/0 0.25/0.21 0.5/0.455 0.8/0.755 1/0.95':b='0/0 0.25/0.20 0.5/0.435 0.8/0.725 1/0.915'"
GA="selectivecolor=reds='0.05 -0.10 0.06 0':magentas='0 -0.35 0 0':blues='0 0 0.25 0',$CREAM,eq=saturation=0.92"
GB="selectivecolor=reds='0.05 -0.04 -0.08 0':yellows='0 0 -0.06 0':magentas='0 -0.25 0 0':blues='0 0 0.25 0',$CREAM,eq=saturation=0.86"
sh1(){ ffmpeg -nostdin -v error -y -ss $2 -t 1.0 -i cut/$1.mp4 -vf "setpts=4*PTS,fps=25,$4,scale=1080:1920:flags=lanczos,setsar=1,$3,unsharp=5:5:0.35,scale=w='1080*(1+0.025*t/4)':h='1920*(1+0.025*t/4)':eval=frame,crop=1080:1920,format=yuv420p" -t $5 -threads 2 -c:v libx264 -preset veryfast -crf 11 -r 25 r_$1.mp4; }
sh1 gA 0.60 "$GA" "null" 3.6 & sh1 gB 0.55 "$GB" "null" 3.6 & wait
sh1 gC 0.72 "$GA" "crop=1440:2560:520:560" 3.8
D=11
ffmpeg -nostdin -v error -y -i r_gA.mp4 -i r_gB.mp4 -i r_gC.mp4 -loop 1 -t $D -i lw3.png -i music.mp3 -filter_complex "[0:v][1:v][2:v]concat=n=3:v=1:a=0[b];[3:v]format=rgba,fade=in:st=0.6:d=1.2:alpha=1[k];[b][k]overlay=0:0,format=yuv420p[v];[4:a]atrim=0:$D,afade=t=in:d=0.4,afade=t=out:st=9.2:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,volume=1.5dB,alimiter=limit=0.84:level=0[a]" -map "[v]" -map "[a]" -t $D -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset medium -crf 18 -maxrate 10M -bufsize 14M -r 25 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$1"
