#!/bin/bash
# build.sh <cards dir> <outdir> <winner src dir with w500_nt.mp4, m531_nt.mp4>
# M388: k1-k4
ov(){ echo "[$1:v]format=rgba,fade=in:st=$2:d=0.5:alpha=1,fade=out:st=$3:d=0.4:alpha=1[k$1];"; }
E1="-c:v libx264 -profile:v high -level 4.0 -pix_fmt yuv420p -preset fast -crf 17 -maxrate 12M -bufsize 16M -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart"
ffmpeg -nostdin -v error -y -i $3/w500_nt.mp4 $(for i in 1 2 3 4; do echo "-loop 1 -t 11.4 -i $1/w$i.png"; done) -filter_complex "$(sed 's/fade=in:st=0:d=0.5:alpha=1,//' <<<"$(ov 1 0 2.8)")$(ov 2 3.1 20)$(ov 3 3.6 7.4)$(ov 4 7.9 20)[0:v][k1]overlay[a];[a][k2]overlay[b];[b][k3]overlay[c];[c][k4]overlay,format=yuv420p[v]" -map "[v]" -map 0:a? -t 11.4 -threads 3 $E1 "$2/W500-C1.mp4" &
ffmpeg -nostdin -v error -y -i $3/m531_nt.mp4 $(for i in 1 2 3 4; do echo "-loop 1 -t 10 -i $1/m$i.png"; done) -filter_complex "$(sed 's/fade=in:st=0:d=0.5:alpha=1,//' <<<"$(ov 1 0 2.6)")$(ov 2 2.9 5.3)$(ov 3 5.6 8.0)$(ov 4 8.3 20)[0:v][k1]overlay[a];[a][k2]overlay[b];[b][k3]overlay[c];[c][k4]overlay,format=yuv420p[v]" -map "[v]" -map 0:a? -t 10 -threads 3 $E1 "$2/M531-C2.mp4" &
ffmpeg -nostdin -v error -y -i $3/m388_nt.mp4 $(for i in 1 2 3 4; do echo "-loop 1 -t 15 -i $1/k$i.png"; done) -filter_complex "[0:v]crop=1080:1920[b0];$(ov 1 0 5.0)$(ov 2 1.2 5.0)$(ov 3 6.6 10.9)$(ov 4 7.8 10.9)[b0][k1]overlay[a];[a][k2]overlay[b];[b][k3]overlay[c];[c][k4]overlay,format=yuv420p[v]" -map "[v]" -map 0:a? -t 15 -threads 3 $E1 "$2/M388-C2.mp4" & wait
