# Original score, synthesized from scratch. The melody in the "code" half is the Danish infinity series
# (Per Norgard's self-similar integer rule), ticks come from Rule 110, and rising/falling Shepard tones carry the zooms.
import numpy as np, json, soundfile as sf, sys
from scipy.ndimage import maximum_filter1d
from scipy.signal import fftconvolve, butter, sosfilt, sosfiltfilt, resample_poly
SR=48000; TM={o['id']:o for o in json.load(open('build/timing.json'))}; A=lambda i:TM[i]['t0']; B=lambda i:TM[i]['t1']; END=B('h3')+16.6; N=int(END*SR)
rng=np.random.default_rng(3); T=np.arange(N)/SR
import glob
dry=sum(np.load(f) for f in sorted(glob.glob('build/dry_*.npy'))); wet=sum(np.load(f) for f in sorted(glob.glob('build/wet_*.npy')))
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
# ---------------- reverb and mix
L=int(6.5*SR); tt=np.arange(L)/SR; ir_=np.zeros((L,2))
for lo,hi,rt in ((80,300,5.2),(300,1200,4.6),(1200,4000,3.0),(4000,12000,1.6)):
    z=rng.normal(size=(L,2)); z=sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),z,axis=0); ir_+=z*np.exp(-6.9*tt/rt)[:,None]
ir_*=np.minimum(1,tt/.03)[:,None]; ir_/=np.sqrt((ir_**2).sum(0)); w=hp(wet.astype(float),90); rv_=np.stack([fftconvolve(w[:,c],ir_[:,c])[:N] for c in (0,1)],1)
mus=dry+rv_*.62; mus=hp(mus,24)
# narration bus
vo=np.zeros(N)
for id,o_ in TM.items():
    a_,sr=sf.read(f'build/vo/{id}.wav'); a_=resample_poly(a_,2,1); a_*=np.minimum(1,np.minimum(np.arange(len(a_))/240,(len(a_)-np.arange(len(a_)))/1400)); i=int(o_['t0']*SR); vo[i:i+len(a_)]+=a_
vo=hp(vo,75); vo=vo+.35*sosfilt(butter(2,[110,260],'band',fs=SR,output='sos'),vo)+.22*hp(vo,4200)
e=np.sqrt(np.maximum(1e-12,sosfiltfilt(butter(1,9,'low',fs=SR,output='sos'),vo**2))); th=.10; gn=np.where(e>th,(th/np.maximum(e,1e-9))**.45,1.); vo*=gn; act=e>.01; vo*=.125/np.sqrt((vo[act]**2).mean())
room=fftconvolve(vo,np.exp(-tt[:SR]*7)*rng.normal(size=SR)*np.minimum(1,tt[:SR]/.012))[:N]; room*=np.sqrt((vo**2).mean())/np.sqrt((room**2).mean())
duck=sosfiltfilt(butter(1,1.3,'low',fs=SR,output='sos'),maximum_filter1d((e>.012).astype(np.float32),int(.8*SR)).astype(float)); duck=1-.70*np.clip(duck*1.25,0,1)
mr=np.sqrt((mus**2).mean()); mus*=.076/mr; mid=sosfiltfilt(butter(2,[400,3600],'band',fs=SR,output='sos'),mus,axis=0); mus=mus-mid*(1-duck)[:,None]*.45; mus*=duck[:,None]
mix=mus+vo[:,None]+room[:,None]*.055
fd=np.ones(N); k=int(.3*SR); fd[:k]=np.linspace(0,1,k); k=int(2.2*SR); fd[-k:]=np.cos(np.linspace(0,np.pi/2,k))**2; mix*=fd[:,None]
pk=np.maximum(np.abs(mix).max(1),1e-9); from_=pk*1.05; from scipy.ndimage import maximum_filter1d,uniform_filter1d
lim=np.minimum(1,.92/maximum_filter1d(from_,int(.012*SR))); lim=uniform_filter1d(lim,int(.012*SR)); mix=mix*1.05*lim[:,None]
sf.write('build/mix.wav',mix.astype(np.float32),SR); sf.write('build/music.wav',(mus*1.05).astype(np.float32),SR); print('len',N/SR,'peak',np.abs(mix).max(),'min limiter',lim.min())
