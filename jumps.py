import numpy as np,glob,sys,json
d=sys.argv[1]; fs=sorted(glob.glob(d+'/*.npy')); X=np.concatenate([np.load(f) for f in fs]); st=int(fs[0].split('/')[-1][:4])*60
D=np.abs(np.diff(X,axis=0)).mean((1,2)); L=X.mean((1,2)); med=np.array([np.median(D[max(0,i-8):i+9]) for i in range(len(D))]); r=(D-med)/(med+1.2)
print('frames',len(X),'chunks',len(fs)); idx=[i for i in np.argsort(-r)[:60] if r[i]>1.6]; idx.sort(); print('jumps:',[(round((i+st+1)/30,2),round(float(D[i]),1),round(float(med[i]),1)) for i in idx])
dk=L<9; runs=[];s=None
for i,v in enumerate(dk):
    if v and s is None: s=i
    if (not v or i==len(dk)-1) and s is not None:
        if i-s>24: runs.append((round((s+st)/30,1),round((i+st)/30,1)))
        s=None
print('near-black >0.8s:',runs)
