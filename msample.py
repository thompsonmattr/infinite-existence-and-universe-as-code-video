import numba as nb, numpy as np
@nb.njit(fastmath=True)
def samp(L,W0,rows0,R0,w,h,scale,rotn,out,lmin):
    """L: list of mips (uint8); scale = complex half-height of the frame"""
    lr=2*np.pi/W0
    for y in range(h):
        for x in range(w):
            u=(x+.5-w*.5)/(h*.5); v=(h*.5-y-.5)/(h*.5); r=np.sqrt(u*u+v*v)+1e-9; th=np.arctan2(v,u)+rotn
            row=np.log(R0/(r*scale))/lr; col=(th/(2*np.pi))%1.0*W0
            lod=np.log2(max(1.,W0/(2*np.pi*r*h*.5)))+lmin; l0=min(int(lod),len(L)-2); f=min(1.,lod-l0)
            for q in range(3): out[y,x,q]=0
            for a,l in ((1-f,l0),(f,l0+1)):
                M=L[l]; s=.5**l; ry=row*s-.5; cx=col*s-.5; H=M.shape[0]; W=M.shape[1]
                iy=int(np.floor(ry)); ix=int(np.floor(cx)); fy=ry-iy; fx=cx-ix; i0=min(max(iy,0),H-1); i1=min(max(iy+1,0),H-1); j0=ix%W; j1=(ix+1)%W
                for q in range(3):
                    out[y,x,q]+=a*((M[i0,j0,q]*(1-fx)+M[i0,j1,q]*fx)*(1-fy)+(M[i1,j0,q]*(1-fx)+M[i1,j1,q]*fx)*fy)/255.
def load(tag):
    import glob
    n=len(glob.glob(f'build/strip_{tag}_*.npy')); return nb.typed.List([np.asarray(np.load(f'build/strip_{tag}.npy',mmap_mode='c'))]+[np.asarray(np.load(f'build/strip_{tag}_{i}.npy',mmap_mode='c')) for i in range(1,n+1)])
