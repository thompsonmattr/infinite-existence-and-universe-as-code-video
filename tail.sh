#!/bin/bash
# last chunks, once the strip has finished: iris/title/credits, then the Mandelbrot section, then help with the rest
cd "$(dirname "$0")"
until grep -q "^done" build/strip.log && [ -e build/hd/0161.mp4 ]; do sleep 2; done
for i in $(seq 162 170); do [ -e build/hd/0$i.mp4 ] || rm -f build/hd/0$i.lock; done
nice -n 3 python3 render.py 1920 1080 build/hd 324 341 &
nice -n 3 python3 render.py 1920 1080 build/hd 198 216
wait
./hd.sh
