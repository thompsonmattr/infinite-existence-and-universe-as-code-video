#!/bin/bash
# after the main pass: re-render the digit-rendered stretch (chunks 138-150) with the new ink
cd "$(dirname "$0")"
while pgrep -f "^/bin/bash ./hd.sh" >/dev/null; do sleep 2; done
for c in $(seq 138 150); do rm -f build/hd/0$c.*; done
for i in 1 2 3 4; do nice -n 3 python3 render.py 1920 1080 build/hd 276.5 301.5 & done; wait
echo "missing: $(for c in $(seq 0 170); do f=$(printf %04d $c); [ -e build/hd/$f.mp4 ] || echo -n "$f "; done)"; date
