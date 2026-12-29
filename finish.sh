#!/bin/bash
# join the rendered chunks and encode once: 1080p master and a small 720p copy, both with narration/score and captions
set -e; cd "$(dirname "$0")"; D=${1:-build/hd}; N=the_middle_of_everything
ls $D/[0-9][0-9][0-9][0-9].mp4 | sort | sed "s#.*/#file '#; s#\$#'#" > $D/list.txt
C="-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:s mov_text -metadata:s:s:0 language=eng -metadata:s:a:0 language=eng -disposition:s:0 0 -movflags +faststart"
ffmpeg -v error -stats -y -f concat -i $D/list.txt -i build/mix.wav -i $N.srt -filter_complex "[0:v]split=2[a][b0];[b0]scale=1280:-2:flags=lanczos[b]" \
 -map "[a]" -map 1:a -map 2:s -c:v libx264 -preset medium -crf 20.5 -maxrate 24M -bufsize 48M $C -c:a aac -b:a 320k -metadata title="The Middle of Everything" $N.mp4 \
 -map "[b]" -map 1:a -map 2:s -c:v libx264 -preset fast -crf 24 -maxrate 6M -bufsize 12M $C -c:a aac -b:a 160k -metadata title="The Middle of Everything" ${N}_720p.mp4
