import numpy as np, moderngl, os, skia
from splat import *; from shots_a import STAR,sm,lerp,ease
import glyphs
# ---- Cantor: stereographic projection, every point of the sphere <-> every point of the infinite plane
CAN='''uniform vec3 ro;uniform mat3 cm;uniform mat3 SR;uniform float fl,amt,air,glow,plane;
float pat(vec3 s,float w){s=SR*s;float la=asin(clamp(s.y,-1.,1.))/PI*10.;float n=16.;float lo=atan(s.z,s.x)/(2.*PI)*n;float cw=max(.12,sqrt(max(0.,1.-s.y*s.y)));
 float a=abs(fract(la)-.5),b=abs(fract(lo)-.5);float wa=w*10./PI,wb=w*n/(2.*PI)/cw;float rib=.13;
 float A=ss(rib-.5*wa-.02,rib+.5*wa+.02,.5-a),B=ss(rib/cw*.55-.5*wb-.02,rib/cw*.55+.5*wb+.02,.5-b);float o_=A*B;float av=.60;return mix(o_,av,sat(max(wa,wb)*.9-.35));}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 rd=normalize(cm*vec3(p,fl));vec3 N=vec3(0,2,0);vec3 c=vec3(.0015,.004,.007);float cone=2./(res.y*fl);float tm=1e9;
 vec3 warm=vec3(1.35,.78,.36);
 float tp=rd.y<0.?-ro.y/rd.y:1e9;vec2 s=sph(ro-vec3(0,1,0),rd,1.);
 if(tp<1e8){vec3 P=ro+rd*tp;float d2=dot(P.xz,P.xz);float k_=4./(d2+4.);vec3 S=normalize(N+(P-N)*k_-vec3(0,1,0));float w=tp*cone*k_*mix(1.,1./max(-rd.y,.02),.45);
  float v=pat(S,w);float it=pow(k_,1.15);vec3 dir=normalize(N-P);float lam=.25+.75*dir.y;
  vec3 b=mix(vec3(.10,.34,.46),warm,sat(pow(k_,.62)*1.55));c=b*v*(it*1.15+.20*pow(k_,.34))*(.5+lam)*plane;
  float ao=1.-.8*exp(-d2*1.3);c*=mix(1.,ao,.65);
  // soft reflection of the lantern
  vec3 rr=reflect(rd,vec3(0,1,0));vec2 q=sph(P-vec3(0,1,0),rr,1.);if(q.x>0.&&q.x<1e8){vec3 n=P+rr*q.x-vec3(0,1,0);float g=pat(n,cone*(tp+q.x)*2.5);float fr=.05+.5*pow(1.-sat(-rd.y),4.);c+=warm*g*.55*fr*glow;}
  c=mix(c,vec3(.004,.012,.018),1.-exp(-tp*.010));tm=tp;}
 float occ=1.;
 if(s.x>0.&&s.x<tm){for(int h=0;h<2;h++){float tt=h==0?s.x:s.y;vec3 n=ro+rd*tt-vec3(0,1,0);float mu=abs(dot(n,rd));float g=pat(n,tt*cone/max(mu,.12));vec3 L=N-(n+vec3(0,1,0));float l2=dot(L,L);vec3 lit=warm*(.10+.55/(.35+l2));
   if(h==0){vec3 inner=vec3(0);vec3 n2=ro+rd*s.y-vec3(0,1,0);float g2=pat(n2,s.y*cone/max(mu,.12));vec3 L2=N-(n2+vec3(0,1,0));inner=mix(warm*(.9/(.10+dot(L2,L2))),c,g2);
     float rim=pow(1.-mu,3.);vec3 rib=vec3(.012,.018,.024)+rim*vec3(.18,.34,.42)*.8+lit*.10*(1.-mu);
     vec3 through=inner;c=mix(rib,through,g);float e=ss(1.,.985,length(cross(ro-vec3(0,1,0),rd)));tm=min(tm,s.x);}break;}}
 // volumetric shafts
 float V=0.;const int M=26;float mx=min(tm,22.);float dt=mx/float(M);float x=dt*dith();for(int i=0;i<M;i++){vec3 q=ro+rd*x;if(q.y>0.){vec3 D=q-N;float d2=dot(D,D);vec3 dn=D/sqrt(d2);float mm=-2.*dn.y; // ray from N hits sphere at t=-2*dn.y
    float iv=0.;if(mm>0.){vec3 S=N+dn*mm-vec3(0,1,0);bool out_=sqrt(d2)>mm;iv=out_?pat(S,.05):1.;}else iv=0.;V+=iv/(d2+.12)*dt;}x+=dt;}
 c+=warm*V*.085*air; float dl=length(cross(ro-N,rd));if(dot(N-ro,rd)>0.)c+=vec3(1.4,1.0,.65)*(.0009/(dl*dl+.0004))*glow*.8;
 o=vec4(c*amt,1.);}'''
def rotm(ax,a):
    ax=np.asarray(ax,float); ax/=np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
class Cantor:
    def __init__(s,E): s.E=E; s.p=E.prog(CAN)
    def cam(s,dist,az,el,ta): ta=np.asarray(ta,float); ro=ta+dist*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); return ro,look(ro,ta)
    def SR(s,t): return rotm((1,.12,.25),.16*t)
    def draw(s,t,dst,dist=6.,az=0.,el=.35,ta=(0,.8,0),f=2.,amt=1.,air=1.,glow=1.,plane=1.):
        ro,R=s.cam(dist,az,el,ta); s.E.draw(s.p,dst,ro=tuple(ro),cm=R.astype('f4').tobytes(),SR=s.SR(t).T.astype('f4').tobytes(),fl=f,amt=amt,air=air,glow=glow,plane=plane,t=t)
def project(P,ro,R,f,asp): q=R@(np.asarray(P,float)-ro); return np.array([q[0]*f/q[2]/asp*.5+.5,.5-q[1]*f/q[2]*.5]),q[2]
# ---- Mandelbrot
class Mandel:
    def __init__(s,E,tag='hi'):
        import msample; s.E=E; s.m=msample; s.L=msample.load(tag); s.buf=np.zeros((E.h,E.w,3),'f4'); s.t=E.ctx.texture((E.w,E.h),3,dtype='f4'); s.t.filter=(9729,9729)
        s.p=E.prog('uniform sampler2D a;uniform float amt;void main(){vec3 c=texture(a,uv).rgb;c=pow(max(c-.012,0.),vec3(2.2))*1.55;c=c/(1.-.42*min(c,vec3(1.6)));o=vec4(c*amt,1.);}')
    def draw(s,t,dst,scale=1.3,rot=0.,amt=1.,cx=0.,cy=0.):
        L=s.L; s.m.samp(L,L[0].shape[1],L[0].shape[0],3.2,s.E.w,s.E.h,scale,rot,s.buf,0.); s.t.write(s.buf[::-1].tobytes()); s.E.draw(s.p,dst,{'a':s.t},amt=amt)
# ---- Conway's Life as a block of spacetime
def life_block(N=176,T=620):
    g=np.zeros((N,N),np.uint8)
    gun=["........................O","......................O.O","............OO......OO............OO","...........O...O....OO............OO","OO........O.....O...OO","OO........O...O.OO....O.O","..........O.....O.......O","...........O...O","............OO"]
    def put(p,y,x,fx=False,fy=False):
        w=max(map(len,p)); A=np.array([[c=='O' for c in r.ljust(w,'.')] for r in p],np.uint8); A=A[:,::-1] if fx else A; A=A[::-1] if fy else A; g[y:y+A.shape[0],x:x+A.shape[1]]|=A
    put(gun,12,10); put(gun,N-24,N-48,True,True); put(gun,14,N-50,True,False); put(gun,N-26,12,False,True); put([".OO","OO.",".O."],86,120); put([".O.....","...O...","OO..OOO"],92,40)
    rng=np.random.default_rng(12); g[70:106,70:106]|=(rng.random((36,36))<.32).astype(np.uint8)
    B=np.zeros((T,N,N),np.uint8); age=np.zeros((N,N),np.float32); A=np.zeros((T,N,N),np.uint8)
    for t in range(T):
        B[t]=g; A[t]=g*(60+np.minimum(age*9,195)).astype(np.uint8); n=sum(np.roll(np.roll(g,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1) if i or j)
        q=((n==3)|((n==2)&(g==1))).astype(np.uint8); q[0]=q[-1]=0; q[:,0]=q[:,-1]=0; age=np.where(q&g,age+1,0); g=q
    return A
LIFE='''uniform sampler3D vol;uniform vec3 ro0;uniform mat3 cm;uniform float fl,now,depth,amt,N,T,gridl;
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 rd=normalize(cm*vec3(p,fl));vec3 ro=ro0;ro.y/=.34;rd.y/=.34;vec3 bg=vec3(.0015,.004,.0075)*(1.+.8*exp(-dot(p,p)));vec3 c=bg;float acc=0.;vec3 glow=vec3(0);
 // block: x,z in [0,N], y = generation, visible range [now-depth, now]
 vec3 b0=vec3(0,now-depth,0),b1=vec3(N,floor(now)+1.,N);vec3 iv=1./rd;vec3 t0=(b0-ro)*iv,t1=(b1-ro)*iv;vec3 mn=min(t0,t1),mxx=max(t0,t1);float a=max(max(mn.x,mn.y),max(mn.z,0.)),b=min(min(mxx.x,mxx.y),mxx.z);
 if(b>a){vec3 q=ro+rd*(a+1e-3);ivec3 ip=ivec3(floor(q));vec3 sg=sign(rd),sd=(vec3(ip)+max(sg,0.)-ro)*iv,de=abs(iv);vec3 n=a==mn.x?vec3(-sg.x,0,0):a==mn.y?vec3(0,-sg.y,0):vec3(0,0,-sg.z);float tt=a;bool hit=false;float v=0.;
  for(int i=0;i<330;i++){if(tt>b)break;if(ip.y>=0&&all(greaterThanEqual(ip,ivec3(0)))&&ip.x<int(N)&&ip.z<int(N)){v=texelFetch(vol,ivec3(ip.x,ip.z,ip.y),0).r;if(v>0.){hit=true;break;}}
   if(sd.x<sd.y&&sd.x<sd.z){tt=sd.x;sd.x+=de.x;ip.x+=int(sg.x);n=vec3(-sg.x,0,0);}else if(sd.y<sd.z){tt=sd.y;sd.y+=de.y;ip.y+=int(sg.y);n=vec3(0,-sg.y,0);}else{tt=sd.z;sd.z+=de.z;ip.z+=int(sg.z);n=vec3(0,0,-sg.z);}}
  if(hit){vec3 h=ro+rd*tt;vec3 f=abs(fract(h)-.5);f=mix(f,vec3(0),abs(n));float ed=max(f.x,max(f.y,f.z));float ag=floor(now)-float(ip.y);float u=ag/depth;
   vec3 k_=mix(vec3(1.0,.52,.17),vec3(.60,.13,.04),ss(.0,.30,u));k_=mix(k_,vec3(.05,.17,.24),ss(.22,.7,u));k_=mix(k_,vec3(.02,.06,.10),ss(.6,1.,u));
   vec3 L=normalize(vec3(.45,.8,.35));float dl=.18+.85*sat(dot(n,L))+.25*sat(dot(n,vec3(-.6,0,.4)));
   float occ=0.;for(int j=1;j<=3;j++){ivec3 s=ip+ivec3(n)*j+ivec3(0,j==1?0:1,0);occ+=texelFetch(vol,ivec3(clamp(s.x,0,int(N)-1),clamp(s.z,0,int(N)-1),clamp(s.y,0,int(now))),0).r>0.?.28:0.;}
   float px=tt*2./(res.y*fl);float bev=mix(1.,.45+.55*ss(.5,.40,ed),sat(1.4-px*2.5));c=k_*dl*(1.-occ)*bev*1.5*(1.-ss(.75,1.,u));
   if(ag<.5)c=vec3(2.6,2.2,1.65)*(.55+.45*bev)*(n.y>.5?1.:.55);else c+=k_*exp(-ag*.22)*1.3;c=mix(bg,c,exp(-max(0.,tt-depth*1.)*.0009));}
 }
 if(gridl>0.){float gt=(floor(now)-ro.y)/rd.y;if(gt>0.){vec2 g=(ro+rd*gt).xz;if(all(greaterThan(g,vec2(0)))&&all(lessThan(g,vec2(N)))){float w=gt*2./(res.y*fl)/max(abs(rd.y),.1);vec2 aa=abs(fract(g-.5)-.5);float l=max(1.-ss(0.,w*1.3,aa.x),1.-ss(0.,w*1.3,aa.y));c+=vec3(.25,.5,.62)*l*.10*gridl*(1.-ss(.25,.6,w));}}}
 o=vec4(c*amt,1.);}'''
class Life:
    N=176;T=620
    def __init__(s,E):
        s.E=E; f='build/life.npy'
        if not os.path.exists(f): np.save(f,life_block(s.N,s.T))
        A=np.load(f); s.v=E.ctx.texture3d((s.N,s.N,s.T),1,A.tobytes(),alignment=1); s.v.filter=(9728,9728); s.p=E.prog(LIFE)
    def draw(s,t,dst,now=100.,dist=200.,az=.6,el=.5,ta=None,f=2.,depth=220.,amt=1.,gridl=0.,roll=0.):
        N=s.N; ta=np.array([N/2,now*.34-8,N/2]) if ta is None else np.asarray(ta,float); ro=ta+dist*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,ta,roll)
        s.E.draw(s.p,dst,{'vol':s.v},ro0=tuple(ro),cm=R.astype('f4').tobytes(),fl=f,now=now,depth=depth,amt=amt,N=float(N),T=float(s.T),gridl=gridl,t=t)
# ---- Landauer: a single bit made of grains, erased into heat
class Bit:
    def __init__(s,E,n=420):
        s.E=E; s.sp=Splatter(E); rng=np.random.default_rng(8)
        def pts(ch):
            su=skia.Surface(n,n); c=su.getCanvas(); c.clear(skia.ColorBLACK); f=skia.Font(glyphs.tf('redaction-70',weight=700),n*1.05); r=skia.Rect(); f.measureText(ch,bounds=r); c.drawString(ch,n/2-r.centerX(),n/2-r.centerY(),f,skia.Paint(Color=skia.ColorWHITE,AntiAlias=True)); a=su.toarray()[:,:,0]
            y,x=np.nonzero(a>127); return np.stack([(x-n/2)/n*2,-(y-n/2)/n*2],1)
        def cloud(P,k): Q=np.repeat(P,k,0)+rng.uniform(-1/n,1/n,(len(P)*k,2)); return np.concatenate([Q,rng.normal(0,.035,(len(Q),1))],1).astype('f4')
        s.A=cloud(pts('1'),9); s.B=cloud(pts('0'),4); s.r=rng.random((len(s.A),4)).astype('f4'); s.rb=rng.random(len(s.B)).astype('f4')
    def draw(s,t,dst,er=-1.,zero=0.,dist=3.3,az=0.,el=0.,gain=1.,appear=1.):
        """er: seconds since erase started (negative: intact)"""
        A=s.A; r=s.r; ro=dist*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,(0,0,0)); s.sp.clear()
        rel=er-(A[:,1]*-.5+.55)*1.15-r[:,3]*.25; a=np.clip(rel,0,None); X=A.copy()
        sw=np.sin(X[:,0]*7+a*2.3+r[:,0]*2)*np.cos(X[:,1]*6-a*1.9); 
        X[:,0]+=a*(.22*sw+(r[:,0]-.5)*.55)+.10*np.sin(a*3+r[:,2]*9)*a; X[:,1]+=a*(.30+.75*r[:,1])+.16*a*a; X[:,2]+=a*(r[:,2]-.5)*1.0
        hot=np.clip(a*5,0,1)[:,None]; cool=np.clip(a*.62,0,1)[:,None]
        c0=np.array([.92,.88,.80]); c1=np.array([2.6,1.05,.22]); c2=np.array([.75,.10,.03]); C=(c0*(1-hot)+hot*(c1*(1-cool)+c2*cool)).astype('f4')
        w=((.55+.9*r[:,2])*np.where(a>0,np.exp(-a*1.25)*1.35,1.)*np.clip(appear*1.6-r[:,1]*.6,0,1)).astype('f4')
        s.sp.add(X,C,w,R,ro,f=2.2,near=.2,focus=dist,coc=.010*dist,maxr=8)
        if zero>0: s.sp.add(s.B,np.tile(np.array([[.10,.30,.40]],'f4'),(len(s.B),1)),(np.clip(zero*2-s.rb,0,1)*1.3).astype('f4'),R,ro,f=2.2,near=.2,focus=dist,coc=.004*dist,maxr=6)
        s.sp.out(dst,gain=.30*gain*(s.E.h/1080)**2,lg=.4)
# ---- black hole: Schwarzschild null geodesics + accretion disk
BH=STAR+'''uniform vec3 ro;uniform mat3 cm;uniform float fl,amt,tiles,disk,starsA;uniform sampler2D gl;
vec3 dsk(vec3 q,vec3 rd,out float al){float r=length(q.xz);float a=atan(q.z,q.x);float om=pow(r,-1.5)*3.2;float e=ss(2.55,3.3,r)*exp(-(r-3.)*.21)*ss(15.,9.,r);
 float ph=a-t*om;float ph2=a-(t+40.)*om*.0-t*.16;vec3 s=vec3(cos(ph2+log(r)*3.4),sin(ph2+log(r)*3.4),0.)*1.7;float n=fbm(vec3(s.xy,r*2.6)+vec3(0,0,t*.05),4);float n2=fbm(vec3(s.xy*3.2,r*9.)+3.,3);float d=e*(pow(n*1.55,3.)*1.25+pow(n2*1.4,4.)*.5+.05);
 vec3 v=normalize(vec3(-q.z,0.,q.x))*sqrt(.5/max(r-1.,.6));float g=1./(1.+dot(v,rd)*1.);g*=sqrt(max(0.,1.-1.5/r));float bm=pow(g,3.2);float T=5.6*pow(3./r,.72)*g;al=sat(d*1.6);return bb(clamp(T,1.05,14.))*vec3(1.,.90,.82)*d*bm*5.2;}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 rd=normalize(cm*vec3(p,fl));vec3 q=ro,v=rd;vec3 c=vec3(0);float T=1.;vec3 h=cross(q,v);float h2=dot(h,h);bool in_=false;float rmin=1e9;
 for(int i=0;i<190;i++){float r=length(q);rmin=min(rmin,r);if(r<1.){in_=true;break;}if(r>32.&&dot(q,v)>0.)break;float dt=clamp(.09*(r-.6)+.012,.018,1.2);if(abs(q.y)<.5&&r<16.)dt=min(dt,.05+abs(q.y)*.5+.02*r);
  vec3 a=-1.5*h2*q/pow(r,5.);vec3 vm=v+a*dt*.5;vec3 q1=q+vm*dt;float r1=length(q1);v=vm-1.5*h2*q1/pow(max(r1,.8),5.)*dt*.5;
  if(q.y*q1.y<0.&&disk>0.){float f=q.y/(q.y-q1.y);vec3 m=mix(q,q1,f);float al;vec3 d=dsk(m,normalize(v),al);c+=T*d*disk;T*=1.-al*.85*disk;}
  q=q1;}
 if(!in_)c+=T*starf(normalize(v),64.,starsA)*(1.);
 else if(tiles>0.){vec3 n=normalize(q);vec2 g=vec2(atan(n.z,n.x)/(2.*PI)*46.+t*.10,asin(clamp(n.y,-1.,1.))/PI*23.);vec2 id=floor(g),f=fract(g);float hh=h31(ivec3(id,2));float sw=h31(ivec3(id,int(floor(t*2.6+hh*9.))));float on=step(.5,sw);
  float wd=fwidth(g.y);vec2 bx=abs(f-.5);float ln=ss(.5-.02-wd*1.2,.5,max(bx.x,bx.y));vec2 gu=(f-.5)*1.45+.5;float G=(gu.x>0.&&gu.x<1.&&gu.y>0.&&gu.y<1.)?textureLod(gl,vec2((gu.x+on)*.5,1.-gu.y),clamp(log2(wd*64.*1.4),0.,5.)).r:0.;
  float re=ss(0.,1.,tiles*2.2-hh*1.2);float b=length(cross(ro,rd));vec3 k_=mix(vec3(.30,.55,.68),vec3(1.2,.78,.40),on);c+=T*(k_*G*(.16+.8*on)*(.35+.65*sw)+vec3(.35,.6,.72)*ln*.22)*re*(1.-ss(.5,1.,wd))*1.1*ss(2.62,2.2,b);}
 o=vec4(c*amt,1.);}'''
class Hole:
    def __init__(s,E): s.E=E; s.p=E.prog(BH)
    def draw(s,t,dst,dist=15.,az=0.,el=.12,f=1.9,amt=1.,tiles=0.,disk=1.,stars=1.,roll=0.,ta=(0,0,0),scale=1.):
        ta=np.asarray(ta,float); ro=ta+dist*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,ta,roll); b=s.E.fbo('bh',scale)
        s.E.draw(s.p,b,{'gl':s.E.glyph},ro=tuple(ro),cm=R.astype('f4').tobytes(),fl=f,amt=amt,tiles=tiles,disk=disk,starsA=stars,t=t); s.E.draw(s.E.copy,dst,{'a':b.color_attachments[0]},g=1.)
# ---- hologram: flat bits rise into depth
FLAT='''uniform vec3 ro;uniform mat3 cm;uniform float fl,amt,cells,size;uniform sampler2D gl,dn;
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 rd=normalize(cm*vec3(p,fl));vec3 c=vec3(.0012,.003,.006);float tt=-ro.y/rd.y;if(tt>0.){vec2 q=(ro+rd*tt).xz;vec2 g=q*cells;vec2 id=floor(g),f=fract(g);float wd=tt*2./(res.y*fl)*cells/sqrt(max(abs(rd.y),.05));
  float d=texture(dn,(id+.5)/cells/size+.5).r;float ed=ss(.5*size,.46*size,max(abs(q.x),abs(q.y)));float tw=h31(ivec3(id,int(floor(t*3.+h31(ivec3(id,1))*7.))));float on=step(tw*.8+.10,d);vec2 gu=(f-.5)*1.25+.5;float G=(gu.x>0.&&gu.x<1.&&gu.y>0.&&gu.y<1.)?textureLod(gl,vec2((gu.x+on)*.5,1.-gu.y),clamp(log2(wd*64.*1.25),0.,5.5)).r:0.;
  c+=mix(vec3(.14,.36,.46)*(.45+d),vec3(1.7,1.05,.52)*(.6+1.2*d),on)*G*ed*exp(-tt*.10)*amt;}
 o=vec4(c,1.);}'''
class Holo:
    def __init__(s,E,web):
        s.E=E; s.p=E.prog(FLAT); X=web.X; k=(np.abs(X[:,1])<13)&(np.abs(X[:,0])<30)&(np.abs(X[:,2])<30); s.X=X[k]/20.; s.X[:,1]+=.78; s.C=web.C[k]; s.w=web.w[k]; s.sp=Splatter(E); s.size=3.; s.cells=32.
        H,_,_=np.histogram2d(s.X[:,2],s.X[:,0],bins=96,range=[[-1.5,1.5]]*2); H=np.log1p(H/H.mean()); s.dn=E.tex((H/np.quantile(H,.995)).clip(0,1).astype('f4'),mip=False); s.r=np.random.default_rng(1).random(len(s.X)).astype('f4')
        s.F=s.X.copy(); s.F[:,0]=(np.floor(s.X[:,0]*s.cells)+.5+(s.r-.5)*.7)/s.cells; s.F[:,2]=(np.floor(s.X[:,2]*s.cells)+.5+(np.roll(s.r,7)-.5)*.8)/s.cells; s.F[:,1]=0
    def draw(s,t,dst,lift=1.,dist=5.,az=.5,el=.45,f=2.2,amt=1.,vol=1.,flat=1.):
        ta=np.array([0,.45*min(1,lift*1.2),0]); ro=ta+dist*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,ta); b=s.E.fbo('flat',1.)
        s.E.draw(s.p,b,{'gl':s.E.glyph,'dn':s.dn},ro=tuple(ro),cm=R.astype('f4').tobytes(),fl=f,amt=flat,cells=s.cells,size=s.size,t=t)
        u=np.clip(lift*1.9-s.r*.9,0,1); u=(u*u*(3-2*u))[:,None].astype('f4'); s.sp.clear()
        if vol>0: s.sp.add(s.F*(1-u)+s.X*u,s.C,(s.w*np.minimum(1,u[:,0]*3)*vol).astype('f4'),R,ro,f=f,near=.1,focus=dist,coc=.004*dist,maxr=5)
        s.sp.out(dst,gain=.075*amt*(5e6/5.59e6)*(s.E.h/1080)**2,lg=1.8,bg=b.color_attachments[0])
# ---- hyperbolic pentagon code {5,4}
PC='''uniform vec2 mv;uniform float ra,amt,er,era,scale,spin,seedt,bitsr;uniform sampler2D gl;
vec2 cm_(vec2 a,vec2 b){return vec2(a.x*b.x-a.y*b.y,a.x*b.y+a.y*b.x);} vec2 cd(vec2 a,vec2 b){return vec2(a.x*b.x+a.y*b.y,a.y*b.x-a.x*b.y)/dot(b,b);}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.)/scale;float r=length(p);vec3 c=vec3(.0015,.004,.0075);float px=2./(res.y*scale);float ang=atan(p.y,p.x);float dE=abs(mod(ang-era+PI,2.*PI)-PI);float gone=ss(er+.03,er-.03,dE)*step(.001,er);
 if(r<1.){vec2 z=p;z=vec2(cos(spin)*z.x-sin(spin)*z.y,sin(spin)*z.x+cos(spin)*z.y);vec2 z0=z;z=cd(z+mv,vec2(1,0)+cm_(vec2(mv.x,-mv.y),z));float ds=(1.-dot(mv,mv))/dot(vec2(1,0)+cm_(vec2(mv.x,-mv.y),z0),vec2(1,0)+cm_(vec2(mv.x,-mv.y),z0));
  const float D=1.79891,R=1.49535;float an=2.*PI/5.;int gen=0;vec2 idh=vec2(0);
  for(int i=0;i<40;i++){float a=atan(z.y,z.x);float s=floor(a/an+.5);a-=s*an;idh+=vec2(s+3.)*float(i+1)*.137;float l=length(z);z=l*vec2(cos(a),abs(sin(a))*(1.));z.y=l*sin(a);vec2 q=z-vec2(D,0);float d2=dot(q,q);if(d2<R*R){z=vec2(D,0)+q*R*R/d2;ds*=R*R/d2;gen++;idh+=vec2(1.7,2.3)*float(i+3);}else break;}
  float h=2./(1.-dot(z,z));float pw=px*ds; // pixel in local units
  float e=abs(length(z-vec2(D,0))-R),lnk=abs(z.y)+step(z.x,0.)*9.,cn=length(z);float hy=.5*(1.-dot(z,z));
  float id=h31(ivec3(floor(idh*37.+.5),gen));float fade=ss(1.,.72,pw*7.);
  float E=exp(-pow(e/(hy*.030+pw*.7),2.)),G=exp(-e/(hy*.22));float K=exp(-pow(lnk/(hy*.018+pw*.6),2.)),N=ss(.115+pw,.085-pw*.2,cn),NG=exp(-cn*cn*26.);
  float gs=sat(float(gen)/7.);vec3 k1=mix(vec3(1.25,.72,.32),vec3(.22,.58,.72),ss(0.,.55,gs)),k2=mix(vec3(.9,.86,.78),vec3(.16,.40,.52),gs);
  float pul=.55+.45*sin(seedt*2.2-float(gen)*1.1+id*1.5);float til=.5+.5*h31(ivec3(floor(idh*91.),gen+5));
  vec3 g=k2*E*1.1+k1*(G*.10+K*.85*pul+N*1.9*(.4+.6*pul)+NG*.30)+k1*.035*til*(1.-gs);
  float wedge=gone*ss(1.-.62*sin(min(er,1.5))*1.0,1.-.62*sin(min(er,1.5))+.10,r*cos(dE*.85)+.0);g*=1.-.93*wedge;c+=g*mix(.5,1.,fade)*ss(1.,.985,r);}
 // boundary ring of bits
 float n=150.;float rr=(r-1.018)/.052;if(rr>0.&&rr<1.){float u=(ang/(2.*PI)+.5)*n;float id=floor(u);float sw=h31(ivec3(int(id),int(floor(seedt*2.+h11(id)*7.)),3));float on=step(.5,sw);vec2 f=vec2(fract(u),rr);vec2 gu=vec2(1.-f.x,f.y);gu=(gu-.5)*1.1+.5;float G=(gu.x>0.&&gu.x<1.)?textureLod(gl,vec2((gu.x+on)*.5,1.-gu.y),clamp(log2(px/.052*64.),0.,5.)).r:0.;c+=G*mix(vec3(.25,.55,.68)*.7,vec3(1.3,.85,.45),on)*(1.-.96*gone)*bitsr;}
 c+=vec3(.9,.8,.62)*exp(-pow((r-1.006)/(px*1.1),2.))*.8*(1.-.9*gone);c+=vec3(.2,.5,.6)*exp(-abs(r-1.)*14.)*.05;
 o=vec4(c*amt,1.);}'''
class Code:
    def __init__(s,E): s.E=E; s.p=E.prog(PC)
    def draw(s,t,dst,mv=(0,0),er=0.,era=.6,scale=.86,spin=0.,amt=1.,bitsr=1.): s.E.draw(s.p,dst,{'gl':s.E.glyph},mv=mv,er=er,era=era,scale=scale,spin=spin,amt=amt,seedt=t,bitsr=bitsr,t=t)
# ---- iris
IRIS='''uniform float R,pup,amt,refl;uniform sampler2D web;
float H(vec2 q,float pr){float a=atan(q.y,q.x),r=length(q);float u=sat((r-pr)/(1.-pr));vec2 d=vec2(cos(a),sin(a));float w=fbm(vec3(d*2.6,u*1.6),4)-.47;float a2=a+w*.34*u+.05*sin(u*9.+a*5.);vec2 e=vec2(cos(a2),sin(a2));
 float f1=1.-abs(2.*fbm(vec3(e*15.,u*1.4+2.),4)-1.),f2=1.-abs(2.*fbm(vec3(e*38.,u*2.2),3)-1.);float zc=ss(.30,.20,abs(u-.30)*1.4);float cr=ss(.62,.74,ns(vec3(e*7.,u*3.8+5.)))*ss(.28,.4,u)*ss(.95,.75,u);
 float col=exp(-pow((u-.27-.05*sin(a*9.+w*8.))/.045,2.));return f1*f1*.62+f2*f2*.40+col*.42-cr*.75+.10*sin(u*42.+w*6.)*ss(.5,.95,u)*.35;}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.)/R;float r=length(p);vec3 c=vec3(0);float u=sat((r-pup)/(1.-pup));
 if(r<pup-.0105){}else if(r<1.25){vec2 e=vec2(.0032,0.);float h=H(p,pup);vec3 n=normalize(vec3(-(H(p+e.xy,pup)-h),-(H(p+e.yx,pup)-h),.0085));vec3 L=normalize(vec3(.6,.62,.55));float dl=sat(dot(n,L)*.85+.2);
  float a=atan(p.y,p.x);float nn=fbm(vec3(cos(a)*3.,sin(a)*3.,u*2.),4);
  vec3 in_=vec3(1.05,.48,.10),mid=vec3(.42,.46,.22),ou=vec3(.055,.26,.34);vec3 k_=mix(in_,mid,ss(.12,.36,u+(nn-.5)*.35));k_=mix(k_,ou,ss(.30,.62,u+(nn-.5)*.3));
  c=k_*(.10+.95*h)*(.22+1.3*dl);c+=vec3(1.,.86,.6)*pow(sat(h),3.)*.20*(1.-u*.6);
  c*=ss(0.,.05,u)*mix(1.,.05,ss(.80,1.,u))*(1.-.0*u);c*=.55+.75*sat(dot(p,vec2(-.5,-.55))+.75); // caustic opposite the light
  c*=ss(1.04,.97,r);vec3 scl=vec3(.36,.33,.31)*ss(.96,1.10,r)*(.6+.25*fbm(vec3(p*5.,3.),4))*ss(1.9,1.0,r);c+=scl*.5;
 }else c=vec3(.18,.165,.155)*(.6+.25*fbm(vec3(p*5.,3.),4))*ss(1.9,1.0,r);
 c*=mix(1.,ss(pup-.01,pup+.012,r),1.);
 // cornea reflections: a soft window and the cosmic web in the pupil
 vec2 q=(p-vec2(.33,.36))/vec2(.13,.17);vec2 qq=abs(vec2(q.x+q.y*.12,q.y));float win=ss(1.05,.55,pow(pow(qq.x,5.)+pow(qq.y,5.),.2));win*=1.-.75*ss(.10,.03,abs(q.x+.05));c+=vec3(.70,.84,1.)*win*.42*(.6+.4*q.y)*amt*step(.001,1.-refl)*(1.-refl);
 vec2 g=p/pup;c+=texture(web,uv).rgb*refl*ss(1.,.55,length(g));
 o=vec4(c*amt,1.);}'''
class Iris:
    def __init__(s,E,web): s.E=E; s.p=E.prog(IRIS); s.web=web
    def draw(s,t,dst,R=1.6,pup=.36,amt=1.,refl=0.,wd=60.):
        b=s.E.fbo('iw',1.)
        if refl>0: s.web.draw(t,b,dist=wd,el=.4,az=.1+.02*(t%50),f=1.8*min(R*pup,.95+.12*max(0.,R*pup-.95)),gain=1.1)
        s.E.draw(s.p,dst,{'web':b.color_attachments[0]},R=R,pup=pup,amt=amt,refl=refl,t=t)
