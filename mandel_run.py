import subprocess,sys,numpy as np,time
from mpmath import mp,mpf
W=int(sys.argv[1]);ss=int(sys.argv[2]);end=float(sys.argv[3]);tag=sys.argv[4]; M=30000
mp.prec=160; cx=mpf('-0.743643887037158704752191506114774'); cy=mpf('0.131825904205311970493132056385139')
x=y=mpf(0); O=np.zeros((M+2,2)); n=0
for i in range(M+2):
    O[i]=(float(x),float(y)); n=i+1
    if x*x+y*y>1e3: break
    x,y=x*x-y*y+cx,2*x*y+cy
O[:n].tofile('build/orbit.bin'); print('ref length',n)
R0=3.2; rows=int(np.ceil(np.log(R0/end)*W/(2*np.pi))); 
subprocess.check_call('gcc -O3 -march=native -ffast-math -fno-finite-math-only mandel.c -o build/mandel -lm',shell=True)
t=time.time(); K=int(sys.argv[5]) if len(sys.argv)>5 else 4; nb=48; ed=np.linspace(0,rows,nb+1).astype(int); jobs=list(range(nb)); run={}
while jobs or run:
    while jobs and len(run)<K:
        j=jobs.pop(); run[j]=subprocess.Popen(['build/mandel','build/orbit.bin',str(n),str(W),str(ss),str(ed[j]),str(ed[j+1]),str(R0),str(M),f'build/m_{tag}_{j}.rgb'])
    for j in list(run):
        if run[j].poll() is not None: assert run[j].returncode==0; del run[j]
    time.sleep(.05)
A=np.lib.format.open_memmap(f'build/strip_{tag}.npy',mode='w+',dtype=np.uint8,shape=(rows,W,3)); import os
for j in range(nb): p=f'build/m_{tag}_{j}.rgb'; A[ed[j]:ed[j+1]]=np.fromfile(p,np.uint8).reshape(-1,W,3); os.remove(p)
print(A.shape,'time',time.time()-t)
# mips
prev=A; l=0
while prev.shape[1]>48:
    h=prev.shape[0]//2; q=np.zeros((h,prev.shape[1]//2,3),np.uint8)
    for s in range(0,h,4096):
        b=np.asarray(prev[2*s:2*min(h,s+4096)]).astype(np.uint16); q[s:s+4096]=((b[0::2,0::2]+b[1::2,0::2]+b[0::2,1::2]+b[1::2,1::2]+2)//4)
    l+=1; np.save(f'build/strip_{tag}_{l}.npy',q); prev=q
print('mips',l,time.time()-t)
