# one band of the log-polar strip: coarse interior mask first, then the full-quality rows
import subprocess,sys,numpy as np,time,os
from scipy.ndimage import binary_dilation
W,ss,r0,r1,M,out=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]
a=time.time(); lo,hi=max(0,r0//8-4),r1//8+5
subprocess.check_call(['build/mandel2','build/orbit.bin','30002',str(W//8),'1',str(lo),str(hi),'3.2',M,out+'.c'])
im=np.fromfile(out+'.c',np.uint8).reshape(-1,W//8,3); k=(im==np.array([21,25,31])).all(2)
ext=~k; ext=np.concatenate([ext[:,-4:],ext,ext[:,:4]],1); ext=binary_dilation(ext,np.ones((3,3)),2)[:,4:-4]
m=(~ext)[r0//8-lo:r1//8-lo+1]; m.astype(np.uint8).tofile(out+'.m'); os.remove(out+'.c')
subprocess.check_call(['build/mandel2','build/orbit.bin','30002',str(W),ss,str(r0),str(r1),'3.2',M,out+'.part',out+'.m']); os.remove(out+'.m'); os.rename(out+'.part',out); print(out,'skipped %.0f%%'%(100*m.mean()),round(time.time()-a),'s',flush=True)
