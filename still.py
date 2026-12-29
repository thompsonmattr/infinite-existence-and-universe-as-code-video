import sys,time,numpy as np
from timeline import *; from PIL import Image
# usage: still.py out cols w h t1 t2 ...
out=sys.argv[1]; cols=int(sys.argv[2]); w,h=int(sys.argv[3]),int(sys.argv[4]); F=Film(w,h); ims=[]
from PIL import ImageDraw
for x in sys.argv[5:]:
    if ':' in x: a,b,n=x.split(':'); ts=np.linspace(float(a),float(b),int(n))
    else: ts=[float(x)]
    for t in ts:
        a=time.time(); im=Image.fromarray(F.frame(t)); print(f"{t:.1f}:{time.time()-a:.2f}",end=' ',flush=True); ImageDraw.Draw(im).text((6,4),f"{t:.2f}",fill=(255,255,0)); ims.append(im)
r=-(-len(ims)//cols); S=Image.new('RGB',(cols*w,r*h))
for i,im in enumerate(ims): S.paste(im,(i%cols*w,i//cols*h))
S.save(out,quality=88); print()
