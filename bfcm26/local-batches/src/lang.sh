# lang.sh <ad>: burns the text cards on the finished base in all five languages (one pass)
a=$1; mkdir -p out/{en,sv,nb,pl,nl}; I="-i base/$a.mp4"; F="[0:v]split=5[ben][bsv][bnb][bpl][bnl];"; M=""; n=1; A=()
for l in en sv nb pl nl; do p="b$l"; for i in 1 2 3; do c=card/${l}_${a}_$i.png; [ -f $c ] || continue
 I="$I -loop 1 -framerate 30 -t 9 -i $c"; s=$(( (i-1)*3 ))
 fi_="fade=in:st=$s.35:d=0.6:alpha=1,"; [ $i = 1 ] && fi_=""
 fo=",fade=out:st=$((s+2)).7:d=0.3:alpha=1"; [ $i = 3 ] && fo=""
 [ $a$i = M552C21 ] && fo=",fade=out:st=1.5:d=0.3:alpha=1"; [ $a$i = M552C23 ] && fi_="fade=in:st=6.7:d=0.6:alpha=1,"
 F="$F[$n:v]format=rgba,${fi_}null$fo[k$n];[$p][k$n]overlay=enable='between(t,$s,$((s+3)))'[o$n];"; p="o$n"; n=$((n+1)); done
 F="$F[$p]format=yuv420p[$l];"; s_=-$(echo $l | sed 's/en//;s/sv/SE/;s/nb/NO/;s/pl/PL/;s/nl/NL/'); [ $l = en ] && s_=""
 A+=(-map "[$l]" -map 0:a -c:a copy -t 9 -c:v libx264 -profile:v high -level 4.1 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -preset veryfast -crf 17 -maxrate 12M -bufsize 16M -r 30 -movflags +faststart out/$l/$a$s_.mp4); done
ffmpeg -nostdin -v error -y $I -filter_complex "${F%;}" "${A[@]}" && echo lang $a
