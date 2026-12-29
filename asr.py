import sherpa_onnx, soundfile as sf, json, re, sys
from concurrent.futures import ThreadPoolExecutor
D='assets/asr/sherpa-onnx-whisper-base.en/'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'base.en-encoder.int8.onnx',decoder=D+'base.en-decoder.int8.onnx',tokens=D+'base.en-tokens.txt',num_threads=2)
for o in json.load(open('build/timing.json')):
    a,sr=sf.read(f"build/vo/{o['id']}.wav",dtype='float32'); s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s)
    n=lambda x:re.sub('[^a-z0-9 ]','',x.lower()).split()
    if n(o['text'])!=n(s.result.text): print(o['id'],'|',o['text'],'|',s.result.text)
