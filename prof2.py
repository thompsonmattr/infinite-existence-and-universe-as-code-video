import os; os.environ['LP_NUM_THREADS']='1'
import time,sys; from timeline import *
F=Film(1920,1080); E=F.E; d=E.fbo('lay1.0',1.0); c=F.g('cell')
for k,kw in (('noco',dict(corona=0.)),('co',dict(corona=1.)),('div',dict(corona=0.,g=1.5))):
    c.draw(8.,d,dist=4.2,yaw=.3,**kw); d.read(components=1); a=time.process_time(); [ (c.draw(8.+i,d,dist=4.2,yaw=.3,**kw),d.read(components=1)) for i in range(2)]; print(k,(time.process_time()-a)/2,flush=True)
