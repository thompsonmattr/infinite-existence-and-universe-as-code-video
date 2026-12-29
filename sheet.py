import sys,time,numpy as np
from PIL import Image
def sheet(E,items,out,cols=2,**post):
    ims=[]
    for f in items:
        kw=dict(post); 
        if isinstance(f,tuple): f,k2=f; kw.update(k2)
        d=E.fbo('s',1.); t0=time.time(); f(d); a=E.finish(d.color_attachments[0],**kw); ims.append(a); print(round(time.time()-t0,2),end=' ',flush=True)
    r=-(-len(ims)//cols); h,w=ims[0].shape[:2]; S=np.zeros((r*h,cols*w,3),np.uint8)
    for i,a in enumerate(ims): S[i//cols*h:(i//cols+1)*h,i%cols*w:(i%cols+1)*w]=a
    Image.fromarray(S).save(out,quality=92); print(out)
