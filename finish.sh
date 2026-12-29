#!/bin/bash
# join the rendered chunks and encode: a 1080p master, and a 720p copy kept at about 92 MB (GitHub refuses files over 100 MB)
set -e; cd "$(dirname "$0")"; D=${1:-build/hd}; N=the_middle_of_everything
ls $D/[0-9][0-9][0-9][0-9].mp4 | sort | sed "s#.*/#file '#; s#\$#'#" > $D/list.txt
C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:s mov_text -metadata:s:s:0 language=eng -metadata:s:a:0 language=eng -disposition:s:0 0 -movflags +faststart"
ffmpeg -v error -stats -y -f concat -i $D/list.txt -i build/mix.wav -i $N.srt -map 0:v -map 1:a -map 2:s -c:v libx264 -preset medium -crf 20.5 -maxrate 24M -bufsize 48M $C -c:a aac -b:a 320k -metadata title="The Middle of Everything" $N.mp4
# two passes, so the 720p size is predictable
P="-vf scale=1280:-2:flags=lanczos -c:v libx264 -preset slow -b:v 2000k -maxrate 6M -bufsize 12M"
ffmpeg -v error -y -f concat -i $D/list.txt $P -pix_fmt yuv420p -pass 1 -passlogfile build/p720 -an -f null -
ffmpeg -v error -y -f concat -i $D/list.txt -i build/mix.wav -i $N.srt -map 0:v -map 1:a -map 2:s $P -pass 2 -passlogfile build/p720 $C -c:a aac -b:a 160k -metadata title="The Middle of Everything" ${N}_720p.mp4
