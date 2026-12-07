#!/bin/bash
# Men / Session 3 build (100 fps source, vertical 1080x1920 cuts). Real slow motion: every source frame, 100 -> 30 fps.
# usage: FM=<work dir with raw/s3/*.MP4> build_s3.sh <shots.txt> <grade.txt> <lockup dir> <music.mp3> <out.mp4>
# shots line: <clip> <in> <source dur> <lockup name>
set -euo pipefail
S=${FM:?}; SHOTS=$1; G=$(cat "$2"); CARDS=$3; MUSIC=$4; OUT=$5
W=$S/work; mkdir -p "$W"; : > "$W/list.txt"; TOTAL=0; n=0
while read -r clip in sdur card <&3; do
  [ -z "$clip" ] && continue; n=$((n+1))
  dur=$(python3 -c "print(round($sdur*100/30,3))")
  base=$W/b$n.mp4; shot=$W/s$n.mp4
  ffmpeg -nostdin -v error -y -ss "$in" -t "$sdur" -i "$S/raw/s3/$clip.MP4" -vf "setpts=(100/30)*PTS,fps=30,scale=1080:1920,setsar=1,$G,scale=w='1080*(1+0.02*t/$dur)':h='1920*(1+0.02*t/$dur)':eval=frame,crop=1080:1920,format=yuv420p" -an -c:v libx264 -preset medium -crf 12 -r 30 "$base"
  ffmpeg -nostdin -v error -y -i "$base" -loop 1 -t "$dur" -i "$CARDS/$card.png" -filter_complex "[1:v]format=rgba,fade=in:st=0.35:d=0.9:alpha=1[t];[0:v][t]overlay=x=0:y='16*pow(1-min(max((t-0.35)/1.1,0),1),3)':eval=frame:format=auto,format=yuv420p[o]" -map "[o]" -an -c:v libx264 -preset medium -crf 15 -r 30 -t "$dur" "$shot"
  echo "file '$shot'" >> "$W/list.txt"
  TOTAL=$(python3 -c "print(round($TOTAL+$dur,3))")
done 3< "$SHOTS"
FO=$(python3 -c "print($TOTAL-1.6)")
ffmpeg -nostdin -v error -y -f concat -safe 0 -i "$W/list.txt" -i "$MUSIC" -filter_complex "[0:v]fade=in:st=0:d=0.5[v];[1:a]atrim=0:$TOTAL,afade=t=in:d=0.4,afade=t=out:st=$FO:d=1.6,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
echo "$OUT $TOTAL s"
