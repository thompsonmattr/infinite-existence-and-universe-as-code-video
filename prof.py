import cProfile,pstats,time,sys
from timeline import *
F=Film(1920,1080)
for t in (8.,60.,188.):
    F.frame(t); a=time.time(); 
    p=cProfile.Profile(); p.enable(); [F.frame(t+.033*i) for i in range(1,4)]; p.disable(); print(t,'per frame',(time.time()-a)/3); 
    pstats.Stats(p).sort_stats('tottime').print_stats(7)
