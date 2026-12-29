import os,json,re,sys,numpy as np,soundfile as sf
os.dup2(os.open('/dev/null',os.O_WRONLY),2)
import sherpa_onnx
D='assets/asr/sherpa-onnx-whisper-base.en/'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'base.en-encoder.int8.onnx',decoder=D+'base.en-decoder.int8.onnx',tokens=D+'base.en-tokens.txt',num_threads=2)
x,sr=sf.read('build/mix.wav'); m,_=sf.read('build/music.wav'); x=x.mean(1).astype('f4'); m=m.mean(1); TM=json.load(open('build/timing.json')); p,k=int(sys.argv[1]),int(sys.argv[2]); bad=0
n=lambda s:re.sub('[^a-z0-9 ]','',s.lower().replace('-',' ')).split()
for i,o in enumerate(TM):
    if i%k!=p: continue
    a,b=int((o['t0']-.25)*sr),int((o['t1']+.4)*sr); s=r.create_stream(); s.accept_waveform(sr,np.concatenate([x[a:b],np.zeros(sr//2,'f4')])); r.decode_stream(s); t=s.result.text
    v=np.sqrt((x[a:b]**2).mean()); mu=np.sqrt((m[a:b]**2).mean()); snr=20*np.log10(np.sqrt(max(v*v-mu*mu,1e-9))/mu)
    if n(o['text'])!=n(t) or snr<6: print(f"{o['id']:4s} {snr:5.1f}dB | {t}")
