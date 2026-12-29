#!/bin/bash
# hd.sh "a b" "c d" ... : render the listed time ranges in order; workers share chunks through lock files
cd "$(dirname "$0")"
for r in "$@"; do
  [ "$r" = "198 216" ] && until grep -q "^done" build/strip.log; do sleep 1; done
  nice -n 3 python3 render.py 1920 1080 build/hd $r || echo "FAILED $r"
done
