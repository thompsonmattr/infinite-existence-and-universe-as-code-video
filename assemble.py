import numpy as np,os
W=6144;tag='hi';nb=48;rows=int(np.ceil(np.log(3.2/3.7e-14)*W/(2*np.pi)));ed=np.linspace(0,rows,nb+1).astype(int)
for j in range(nb): assert os.path.getsize(f'build/m_{tag}_{j}.rgb')==(ed[j+1]-ed[j])*W*3,j
A=np.lib.format.open_memmap(f'build/strip_{tag}.npy',mode='w+',dtype=np.uint8,shape=(rows,W,3))
for j in range(nb): A[ed[j]:ed[j+1]]=np.fromfile(f'build/m_{tag}_{j}.rgb',np.uint8).reshape(-1,W,3)
A.flush(); prev=A; l=0
while prev.shape[1]>48:
    h=prev.shape[0]//2; q=np.zeros((h,prev.shape[1]//2,3),np.uint8)
    for s in range(0,h,4096):
        b=np.asarray(prev[2*s:2*min(h,s+4096)]).astype(np.uint16); q[s:s+4096]=((b[0::2,0::2]+b[1::2,0::2]+b[0::2,1::2]+b[1::2,1::2]+2)//4)
    l+=1; np.save(f'build/strip_{tag}_{l}.npy',q); prev=q
print('done',A.shape,'mips',l)
