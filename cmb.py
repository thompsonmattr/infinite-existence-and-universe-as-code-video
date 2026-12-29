import numpy as np, scipy.fft as F
from scipy.ndimage import map_coordinates
N=384; R=170.; rng=np.random.default_rng(5)
k1=np.fft.fftfreq(N)*2*np.pi; kz=np.fft.rfftfreq(N)*2*np.pi
k=np.sqrt(k1[:,None,None]**2+k1[None,:,None]**2+kz[None,None,:]**2).astype('f4'); k[0,0,0]=1; l=k*R
D=(900+5000*np.exp(-.5*((l-220)/70)**2)+2000*np.exp(-.5*((l-537)/70)**2)+2100*np.exp(-.5*((l-810)/90)**2))*np.exp(-(l/1150)**1.6)*np.clip(l/6,0,1)
P=D/(l*(l+1))/k; f=F.irfftn(F.rfftn(rng.standard_normal((N,N,N),dtype='f4'),workers=4)*np.sqrt(P),s=(N,N,N),workers=4).astype('f4')
W,H=3072,1536; th=(np.arange(H)+.5)/H*np.pi; ph=((np.arange(W)+.5)/W-.5)*2*np.pi
x=R*np.sin(th)[:,None]*np.cos(ph); z=R*np.sin(th)[:,None]*np.sin(ph); y=R*np.cos(th)[:,None]*np.ones(W)
m=map_coordinates(f,[x+N/2,y+N/2,z+N/2],order=1); m=(m-m.mean())/m.std(); np.save('build/cmb.npy',m.astype('f4')); print(m.min(),m.max())
