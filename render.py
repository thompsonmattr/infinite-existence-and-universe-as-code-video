import sys,os,subprocess,numpy as np,time
os.environ.setdefault('LP_NUM_THREADS','1'); os.environ.setdefault('NUMBA_NUM_THREADS','1')
from timeline import *
w,h,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; t0,t1=(float(sys.argv[4]),float(sys.argv[5])) if len(sys.argv)>5 else (0,END)
CH=60; NF=int(round(END*FPS)); os.makedirs(out,exist_ok=True); F=Film(w,h)
for c in range(int(t0*FPS)//CH,min(-(-int(t1*FPS)//CH),-(-NF//CH))):
    f=f'{out}/{c:04d}'
    try: os.close(os.open(f+'.lock',os.O_CREAT|os.O_EXCL))
    except FileExistsError: continue
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','11','-threads','1','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f+'.tmp.mp4'],stdin=subprocess.PIPE)
    a=time.time(); S=[]
    for i in range(c*CH,min((c+1)*CH,NF)):
        im=F.frame(i/FPS); p.stdin.write(np.ascontiguousarray(im).tobytes()); S.append(im[::h//54,::w//96].astype(np.float32).mean(2))
    p.stdin.close(); assert p.wait()==0; np.save(f+'.npy',np.array(S,'f4')); os.rename(f+'.tmp.mp4',f+'.mp4'); print(c,round((time.time()-a)/len(S),3),flush=True)
