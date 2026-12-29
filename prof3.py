import os; os.environ['LP_NUM_THREADS']='1'; os.environ['NUMBA_NUM_THREADS']='1'
import time; from timeline import *
F=Film(1920,1080); E=F.E; src=E.fbo('comp',1.); src.use(); src.clear(.1,.1,.1,1); H=F.hud(40.)
def tm(n,f,k=3):
    f(); a=time.process_time(); [f() for _ in range(k)]; print(n,round((time.process_time()-a)/k,3),flush=True)
mips=[E.fbo(f'b{i}',.5**(i+1)) for i in range(7)]
def bl():
    a=src.color_attachments[0]
    for m in mips: E.draw(E.down,m,{'a':a},px=(1/a.width,1/a.height),first=float(a is src.color_attachments[0])); a=m.color_attachments[0]
    for i in range(5,-1,-1): E.draw(E.up,mips[i],{'a':mips[i+1].color_attachments[0]},blend=True,px=(1/mips[i+1].width,1/mips[i+1].height),g=1.)
    mips[0].read(components=1)
tm('bloom',bl); tm('finish all',lambda:E.finish(src.color_attachments[0],H,t=40.)); 
d=E.fbo('lay1.0',1.); tm('copy blend',lambda:(E.draw(E.copy,src,{'a':d.color_attachments[0]},blend=True,g=.5),src.read(components=1))); tm('hud',lambda:F.hud(40.))
o=E.fbo('out',1.,3,dt='f1'); tm('read',lambda:o.read(components=3))
