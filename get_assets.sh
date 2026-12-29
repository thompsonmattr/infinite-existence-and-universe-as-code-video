#!/bin/bash
# download the third-party files the film uses (about 980 MB unpacked) into assets/
set -e; cd "$(dirname "$0")"; A=${1:-assets}; mkdir -p $A/kokoro $A/fonts $A/asr $A/tex; get(){ [ -s "$2" ] || curl -fsSL -o "$2" "$1"; }
# Earth textures (NASA imagery), as shipped with three.js and three-globe
B=https://raw.githubusercontent.com/mrdoob/three.js/r160/examples/textures/planets
for f in earth_atmos_2048.jpg earth_specular_2048.jpg earth_clouds_2048.png earth_normal_2048.jpg earth_lights_2048.png; do get $B/$f $A/tex/$f; done
for f in earth-blue-marble.jpg earth-night.jpg earth-topology.png; do get https://raw.githubusercontent.com/vasturiano/three-globe/master/example/img/$f $A/tex/g_$f; done
# Redaction typefaces
for p in redaction redaction-10 redaction-20 redaction-35 redaction-50 redaction-70 redaction-100; do
  get https://registry.npmjs.org/@fontsource/$p/-/$p-6.0.0.tgz $A/fonts/$p.tgz; mkdir -p $A/fonts/$p; tar xzf $A/fonts/$p.tgz -C $A/fonts/$p; done
# the renderer needs .ttf, the packages ship .woff2
python3 - $A <<'P'
import sys,glob; from fontTools.ttLib import TTFont
for p in glob.glob(sys.argv[1]+'/fonts/redaction*/package/files/*-latin-*.woff2'):
    f=TTFont(p); f.flavor=None; f.save(p[:-5]+'ttf')
P
[ "$2" = small ] && exit 0
# Kokoro text-to-speech (the narrator)
get https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx $A/kokoro/kokoro.onnx
get https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin $A/kokoro/voices.bin
# Whisper, only for asr.py / asrmix.py / vtest.py, which check that the narration is understandable
get https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 $A/asr/w.tar.bz2; tar xjf $A/asr/w.tar.bz2 -C $A/asr
