import numpy as np, soundfile as sf, json, sys
from kokoro_onnx import Kokoro
from narration import L,SPEED,PH
import hashlib,os
S='assets/kokoro/'
k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
voice=sys.argv[1] if len(sys.argv)>1 else 'af_heart'; speed=float(sys.argv[2]) if len(sys.argv)>2 else 0.9
meta=[]
for id,gap,txt in L:
    h=hashlib.md5((txt+str(SPEED.get(id,speed))+str(PH.get(id))).encode()).hexdigest(); hf=f'build/vo/{id}.md5'
    if os.path.exists(hf) and open(hf).read()==h:
        a,sr=sf.read(f'build/vo/{id}.wav'); meta.append((id,gap,len(a)/sr,txt)); continue
    sp=SPEED.get(id,speed)
    if id in PH:
        ph=k.tokenizer.phonemize(txt,'en-us'); assert PH[id][0] in ph; a,sr=k.create(ph.replace(*PH[id]),voice=voice,speed=sp,is_phonemes=True)
    else: a,sr=k.create(txt,voice=voice,speed=sp,lang='en-us')
    open(hf,'w').write(h)
    a=np.asarray(a,dtype=np.float32)
    e=np.abs(a); idx=np.where(e>0.008)[0]; a=a[max(0,idx[0]-int(.03*sr)):min(len(a),idx[-1]+int(.09*sr))]
    sf.write(f'build/vo/{id}.wav',a,sr); meta.append((id,gap,len(a)/sr,txt))
t=4.0; out=[]
for id,gap,d,txt in meta:
    out.append(dict(id=id,t0=round(t,3),t1=round(t+d,3),text=txt)); t+=d+gap
json.dump(out,open('build/timing.json','w'),indent=0)
for o in out: print(f"{o['id']:4s}{o['t0']:8.2f}{o['t1']:8.2f}  {o['text'][:70]}")
print('total',t)
