import numpy as np, soundfile as sf, sherpa_onnx, os
os.dup2(os.open('/dev/null',os.O_WRONLY),2)
from kokoro_onnx import Kokoro
S='assets/'
k=Kokoro(S+'kokoro/kokoro.onnx',S+'kokoro/voices.bin'); D=S+'asr/sherpa-onnx-whisper-base.en/'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'base.en-encoder.int8.onnx',decoder=D+'base.en-decoder.int8.onnx',tokens=D+'base.en-tokens.txt',num_threads=2)
def asr(a,sr):
    a=np.concatenate([a,np.zeros(sr)]).astype(np.float32); s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s); return s.result.text
for t in ["Georg Cantor","Planck length","It, from bit.","This is a human egg cell."]: print(t,k.tokenizer.phonemize(t,'en-us'))
T=["This is a human egg cell.","This, is a human egg, cell.","This is a human egg-cell.","It from bit.","It. From bit.","\"It\", from \"bit\".","Every particle: a value.","Every law: an instruction."]
for t in T:
    for sp in (.9,.82):
        a,sr=k.create(t,voice='af_heart',speed=sp,lang='en-us'); print(repr(t),sp,'->',asr(a,sr))
for ph in ["ɪn ðə ˌeɪtiːn sˈɛvəntiz, ɡˈeɪɔːɹɡ kˈæntɔːɹ ʃˈoʊd","ðə plˈæŋk lˈɛŋθ."]:
    a,sr=k.create(ph,voice='af_heart',speed=.9,is_phonemes=True); print(ph,'->',asr(a,sr))
for id in ("a8","g3","e6","o2"):
    a,sr=sf.read(f'build/vo/{id}.wav'); w=int(.02*sr); e=[float(np.sqrt((a[i:i+w]**2).mean())) for i in range(max(0,len(a)-14*w),len(a)-w+1,w)]; print(id,' '.join(f'{x:.3f}' for x in e), asr(a.astype(np.float32),sr))
