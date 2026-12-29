# Particle-mesh N-body: dark matter clustering from CDM-like initial conditions
import numpy as np, scipy.fft as F, numba as nb, time, sys
N=int(sys.argv[1]); steps=int(sys.argv[2]); L=120.0
rng=np.random.default_rng(11)
k1=2*np.pi*np.fft.fftfreq(N,L/N); kz=2*np.pi*np.fft.rfftfreq(N,L/N)
kx,ky,kzz=np.meshgrid(k1,k1,kz,indexing='ij',sparse=True); k2=(kx**2+ky**2+kzz**2).astype(np.float32); k2[0,0,0]=1; k=np.sqrt(k2)
q=k/0.2; T=np.log(1+2.34*q)/(2.34*q)*(1+3.89*q+(16.1*q)**2+(5.46*q)**3+(6.71*q)**4)**-.25
P=k**0.96*T*T; P[0,0,0]=0
W=F.rfftn(rng.standard_normal((N,N,N),dtype=np.float32),workers=2); d=W*np.sqrt(P)
def disp(d):
    return [F.irfftn(1j*kk/k2*d,s=(N,N,N),workers=2).astype(np.float32) for kk in (kx,ky,kzz)]
rho=F.irfftn(d,s=(N,N,N),workers=2); s=rho.std(); 
psi=[p/s for p in disp(d)]
g=(np.arange(N,dtype=np.float32)+.5)*L/N
X=np.stack([(a+0*psi[0]).ravel() for a in np.meshgrid(g,g,g,indexing='ij',sparse=True)],1).astype(np.float32)
Psi=np.stack([p.ravel() for p in psi],1)
a0=0.12; a1=2.9    # rms linear density contrast at start/end
X+=a0*Psi; V=Psi.copy()  # dx/dD
M=N
@nb.njit(parallel=False,fastmath=True)
def cic(X,M,L):
    r=np.zeros((M,M,M),np.float32); s=M/L
    for i in range(X.shape[0]):
        x=X[i,0]*s-.5;y=X[i,1]*s-.5;z=X[i,2]*s-.5
        a=int(np.floor(x));b=int(np.floor(y));c=int(np.floor(z)); fx=x-a;fy=y-b;fz=z-c
        for u in range(2):
            wx=fx if u else 1-fx
            for v in range(2):
                wy=(fy if v else 1-fy)*wx
                for w in range(2): r[(a+u)%M,(b+v)%M,(c+w)%M]+=wy*(fz if w else 1-fz)
    return r
@nb.njit(parallel=True,fastmath=True)
def interp(G,X,L):
    M=G.shape[0]; s=M/L; o=np.empty(X.shape[0],np.float32)
    for i in nb.prange(X.shape[0]):
        x=X[i,0]*s-.5;y=X[i,1]*s-.5;z=X[i,2]*s-.5
        a=int(np.floor(x));b=int(np.floor(y));c=int(np.floor(z)); fx=x-a;fy=y-b;fz=z-c; t=0.
        for u in range(2):
            wx=fx if u else 1-fx
            for v in range(2):
                wy=(fy if v else 1-fy)*wx
                for w in range(2): t+=G[(a+u)%M,(b+v)%M,(c+w)%M]*wy*(fz if w else 1-fz)
        o[i]=t
    return o
# EdS in growth-time D=a: d2x/da2 + 3/(2a) dx/da = -3/(2a) grad(phi)/..., with lap phi = delta/a  (Zeldovich-exact form)
nb.set_num_threads(3)
As=np.geomspace(a0,a1,steps+1); t0=time.time(); snaps=[]
for n in range(steps):
    a=As[n]; b=As[n+1]; h=b-a; am=(a+b)/2
    X=(X+V*h/2)%L
    de=cic(X,M,L); de=de/de.mean()-1
    dk=F.rfftn(de,workers=3)
    fr=(3/(2*am))*h
    for c,kk in enumerate((kx,ky,kzz)):
        acc=interp(F.irfftn(1j*kk/k2*dk,s=(M,M,M),workers=3).astype(np.float32),X,L)/am
        V[:,c]=(V[:,c]*(1-fr/2)+fr*acc)/(1+fr/2)
    X=(X+V*h/2)%L
    if n%8==0: print(n,round(time.time()-t0,1),float(de.max()),flush=True)
de=cic(X,M,L)
dens=interp(de/de.mean(),X,L)
sp=np.sqrt((V**2).sum(1))
np.save('build/web_x.npy',X.astype(np.float32)); np.save('build/web_d.npy',dens.astype(np.float32)); np.save('build/web_v.npy',sp.astype(np.float32))
np.save('build/web_grid.npy',(de/de.mean()).astype(np.float32)); print('done',time.time()-t0,X.shape,dens.max())
