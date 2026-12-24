#!/bin/bash
# "Campaign look" brand film, logo only. Work folder holds cut/{shoulder,dress,hair}.mp4 (4K, 100 fps), {soft,mid,deep}.cube (look.py), lw.png (logo card), music.mp3
# usage: build_campaign.sh <out.mp4>
FIN="split[a][b];[b]gblur=sigma=22,curves=all='0/0 0.55/0 1/1'[h];[a][h]blend=all_mode=screen:all_opacity=0.22"   # soft highlight glow
sh1(){ D=$(python3 -c "print($3*4)"); ffmpeg -nostdin -v error -y -ss $2 -t $3 -i cut/$1.mp4 -vf "setpts=4*PTS,fps=25,$5,scale=1080:1920:flags=lanczos,setsar=1,format=gbrp,lut3d=$4.cube:interp=tetrahedral,$FIN,unsharp=5:5:0.35,scale=w='1080*(1+0.03*t/$D)':h='1920*(1+0.03*t/$D)':eval=frame,crop=1080:1920,format=yuv420p" -threads 2 -c:v libx264 -preset veryfast -crf 11 -r 25 r_$1.mp4; }
sh1 shoulder 0.55 0.75 soft "crop=2025:3600:60:60" & sh1 dress 0.75 0.85 mid "crop=1980:3520:60:0" & wait
sh1 hair 0.35 1.2 deep "crop=1800:3200:330:500"
D=11.2
ffmpeg -nostdin -v error -y -i r_shoulder.mp4 -i r_dress.mp4 -i r_hair.mp4 -loop 1 -t $D -i lw.png -i music.mp3 -filter_complex "[0:v][1:v][2:v]concat=n=3:v=1:a=0,noise=c0s=5:c0f=t[b];[3:v]format=rgba,fade=in:st=3.7:d=1.0:alpha=1[w];[b][w]overlay=0:0,format=yuv420p[v];[4:a]atrim=0:$D,afade=t=in:d=0.4,afade=t=out:st=9.4:d=1.8,loudnorm=I=-16:TP=-1.5:LRA=11,volume=1.8dB,alimiter=limit=0.84:level=0[a]" -map "[v]" -map "[a]" -t $D -c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset medium -crf 20 -maxrate 10M -bufsize 14M -r 25 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$1"
