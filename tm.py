import numpy as np; from msample import *; from PIL import Image
L=load('lo'); ims=[]
for s in (1.3,2e-2,1e-3,3e-5,1e-6,1e-8,3e-10,2e-11):
    o=np.zeros((432,768,3),'f4'); samp(L,L[0].shape[1],L[0].shape[0],3.2,768,432,s,0.,o,0.); ims.append((np.clip(o,0,1)*255).astype('u1'))
Image.fromarray(np.vstack([np.hstack(ims[i:i+2]) for i in range(0,8,2)])).save('build/m.jpg',quality=90)
