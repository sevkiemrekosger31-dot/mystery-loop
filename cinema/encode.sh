#!/usr/bin/env bash
set -euo pipefail
cd render
cat ../cinema/{art,props,scene}.js >movie.js
g++ -O3 -std=c++17 ../cinema/paint.cc -o paint -l:librsvg-2.so.2 -l:libcairo.so.2 -l:libgobject-2.0.so.0
node movie.js 0 "$1" | ./paint 1080 | ffmpeg -nostdin -v error -y -f rawvideo -pix_fmt bgra -s 1080x1920 -r 30 -i pipe:0 -i master.wav -map 0:v -map 1:a -vf 'scale=out_color_matrix=bt709,format=yuv420p' -c:v libx264 -threads 4 -preset veryfast -crf 18 -maxrate 9M -bufsize 12M -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a aac -b:a 160k -ar 48000 -af 'loudnorm=I=-15:TP=-1.4:LRA=7' -movflags +faststart -metadata artist='Mystery Loop' -metadata comment='Original animation and music. Narrated with Kokoro.' short.mp4
