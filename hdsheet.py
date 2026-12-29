# contact sheet from finished 1080p chunks: hdsheet.py out cols width chunk:frame ...
import sys,subprocess; from PIL import Image; import io
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for a in sys.argv[4:]:
    c,f=a.split(':'); b=subprocess.run(['ffmpeg','-v','error','-i',f'build/hd/{int(c):04d}.mp4','-vf',f"select=eq(n\\,{f}),scale={w}:-1:flags=area",'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout; I.append(Image.open(io.BytesIO(b)).convert('RGB'))
h=I[0].height; S=Image.new('RGB',(cols*w,-(-len(I)//cols)*h))
for i,m in enumerate(I): S.paste(m,(i%cols*w,i//cols*h))
S.save(out)
