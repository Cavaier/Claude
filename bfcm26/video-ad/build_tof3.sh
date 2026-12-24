#!/bin/bash
# Three-shot TOF brand film, logo only. Run in a folder holding cut/{wide,back,hair}.mp4 (4K, 100 fps), g_*.txt, crops.sh, lk.png/lw.png, music.mp3
# usage: build_tof3.sh <out.mp4>
. ./crops.sh
sh1(){ D=$(python3 -c "print($3*4)"); ffmpeg -nostdin -v error -y -ss $2 -t $3 -i cut/$1.mp4 -vf "setpts=4*PTS,fps=25,$4,scale=1080:1920:flags=lanczos,setsar=1,$(cat g_$1.txt),scale=w='1080*(1+0.03*t/$D)':h='1920*(1+0.03*t/$D)':eval=frame,crop=1080:1920,format=yuv420p" -threads 2 -c:v libx264 -preset fast -crf 11 -r 25 r_$1.mp4; }
sh1 wide 0.3 0.8 "$C_wide" & sh1 back 0.7 0.9 "$C_back" & wait
sh1 hair 0.35 1.3 "$C_hair"
D=12.0
ffmpeg -nostdin -v error -y -i r_wide.mp4 -i r_back.mp4 -i r_hair.mp4 -loop 1 -t 6.8 -i lk.png -loop 1 -t $D -i lw.png -i music.mp3 -filter_complex "[0:v][1:v][2:v]concat=n=3:v=1:a=0,format=yuv444p[b];[3:v]format=rgba,fade=in:st=0.6:d=1.0:alpha=1[k];[4:v]format=rgba[w];[b][k]overlay=0:0:enable='lt(t,6.79)':eof_action=pass[c];[c][w]overlay=0:0:enable='gte(t,6.79)',format=yuv420p,fade=in:st=0:d=0.4:color=white,format=yuv420p[v];[5:a]atrim=0:$D,afade=t=in:d=0.4,afade=t=out:st=10.2:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,volume=1.8dB,alimiter=limit=0.84:level=0[a]" -map "[v]" -map "[a]" -t $D -c:v libx264 -profile:v high -level 4.1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset slow -crf 18 -maxrate 16M -bufsize 32M -r 25 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$1"
