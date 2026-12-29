import numpy as np, moderngl
from splat import *; from shots_a import STAR,sm,lerp,ease
GMAP='''
void main(){vec2 p=(uv*2.-1.)*1.25;float r=length(p),a=atan(p.y,p.x);float lr=log(r+.035);
 vec2 wv=vec2(fbm(vec3(p*3.,1.),4),fbm(vec3(p*3.,9.),4))-.47;float ph=2.*(a+lr/tan(.235))+wv.x*2.0;
 float ph4=4.*(a+lr/tan(.255))+wv.y*3.2+1.;
 // sheared coordinates for filaments
 vec2 sc=vec2((a+lr/tan(.25))*1.0,lr*3.2);vec3 q=vec3(cos(sc.x)*2.4,sin(sc.x)*2.4,sc.y*2.6);
 float f1=fbm(q*2.4+wv.xyx*1.5,6),f2=fbm(q*6.+3.+wv.yxy*2.,6),f3=fbm(vec3(p*22.,3.)+wv.xyx*2.,5);
 float rd=1.-abs(2.*f2-1.);rd=pow(rd,5.);float f4=1.-abs(2.*fbm(q*15.+wv.yxx*3.,5)-1.);rd+=.8*pow(f4,6.);
 float env=exp(-pow(r/.80,3.2))*ss(.10,.26,r);
 float arm=pow(.5+.5*cos(ph),2.2),arm4=pow(.5+.5*cos(ph4),3.)*ss(.2,.5,r);float A=max(arm,arm4*.62);
 float bar;{vec2 b=rot(.6)*p;bar=exp(-pow(length(b*vec2(1.,2.7))/.17,2.));}
 float old=exp(-r/.235)*(.55+.55*pow(.5+.5*cos(ph),1.2))*exp(-pow(r/1.02,8.))+bar*1.5;
 float cl=pow(sat(f1*1.35),3.)*pow(sat(f3*1.45),2.4);float yng=env*A*(.05+4.6*cl)*1.5+env*.03*f1;
 float inn=pow(.5+.5*cos(ph+1.05),4.),inn4=pow(.5+.5*cos(ph4+1.2),5.)*ss(.25,.5,r)*.6;
 float dust=env*(max(inn,inn4)*(.25+2.3*rd)+.75*rd*f1+.06*f3)+.5*bar*rd*ss(.02,.1,r)+ss(.06,.14,r)*exp(-r*5.)*rd*.9;
 vec2 g=p*46.;float h=0.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 c=floor(g)+vec2(i,j);vec3 e=h33(ivec3(c,2));vec2 d=g-c-e.xy;float s=mix(.10,.42,e.z*e.z);h+=exp(-dot(d,d)/(s*s))*step(.80,fract(e.z*57.3));}
 float hii=env*pow(.5+.5*cos(ph+.45),3.)*h*(.4+f3)*1.5+env*pow(.5+.5*cos(ph4+.5),3.)*h*f3*.6;
 o=vec4(old,yng,dust,hii);}'''
GAL='''
uniform sampler2D mp;uniform vec3 ro;uniform mat3 cm;uniform float fl,amt,lodb,rotg;
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 rd=normalize(cm*vec3(p,fl));
 vec3 T=vec3(1.),c=vec3(0);const int N=30;const float Z=.16;
 float s=rd.y>0.?1.:-1.;float dj=dith();
 for(int i=0;i<N;i++){float x=(float(i)+dj)/float(N)*2.-1.;float x1=x+1./float(N),x0=x-1./float(N);
  #define ZF(x) (sign(x)*(.012*abs(x)+.148*pow(abs(x),4.))*s)
  float y=ZF(x);float dy=abs(ZF(x1)-ZF(x0));float tt=(y-ro.y)/rd.y;if(tt<=0.)continue;float ds=min(dy/abs(rd.y),.12);vec3 q=ro+rd*tt;
  vec2 m=rot(rotg)*q.xz;float r=length(m);if(r>1.24)continue;float ay=abs(q.y);
  float ld=max(0.,log2(tt*1.6/res.y*2048./2.5/max(.35,abs(rd.y)))+lodb);vec4 g=textureLod(mp,m/2.5+.5,ld);
  float bl=exp(-length(vec3(m.x,q.y*1.35,m.y))*17.)*13.+exp(-length(vec3(m.x,q.y*1.3,m.y))*52.)*60.;
  float fd=ss(.0,.012,tt);
  vec3 e=g.r*exp(-ay/.026)*vec3(1.,.60,.30)*3.4+bl*vec3(1.,.70,.40)*1.1+g.g*exp(-ay/.0055)*vec3(.34,.58,1.2)*50.+g.a*exp(-ay/.0045)*vec3(1.6,.22,.30)*70.;
  float k_=g.b*exp(-ay/.0042)*150.*fd;vec3 ex=k_*vec3(.75,1.2,1.9);
  c+=T*e*ds*fd*mix(.25,1.,ss(.05,.5,ro.y/.4+tt));T*=exp(-ex*ds);}
 o=vec4(c*amt,1.);}'''
class Galaxy:
    def __init__(s,E):
        s.E=E; n=3000; s.map=E.ctx.texture((n,n),4,dtype='f2'); fb=E.ctx.framebuffer([s.map]); E.draw(E.prog(GMAP),fb); s.map.build_mipmaps(); s.map.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); s.map.repeat_x=s.map.repeat_y=False
        m=np.frombuffer(fb.read(components=4,dtype='f2'),'f2').reshape(n,n,4).astype('f4'); s.p=E.prog(GAL); s.sp=Splatter(E)
        rng=np.random.default_rng(1); d=m[::4,::4]; k=d.shape[0]
        def smp(w,N,h):
            c=np.cumsum(w.ravel()); i=np.searchsorted(c,rng.random(N)*c[-1]); i=np.minimum(i,k*k-1); y=(i//k+rng.random(N))/k; x=(i%k+rng.random(N))/k
            return np.stack([(x*2-1)*1.25,rng.laplace(0,h,N),(y*2-1)*1.25],1)
        A=smp(d[:,:,0]+.02*d[:,:,1],420000,.022); B=smp(d[:,:,1],520000,.009)
        X=np.concatenate([A,B]); w=np.concatenate([rng.pareto(1.6,len(A))+.2,rng.pareto(1.35,len(B))+.2]).clip(0,60)
        def col(n,lo,hi): u=rng.random(n)[:,None]; return np.array(lo)*(1-u)+np.array(hi)*u
        C=np.concatenate([col(len(A),(1.,.55,.28),(1.,.82,.6)),col(len(B),(.45,.66,1.2),(.95,.95,1.05))])
        # scale-free cloud of stars around the Sun so the pull-back is continuous
        s.sun=np.array([.50,.0,.18]); n=260000; u=rng.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; r=np.exp(rng.uniform(np.log(4e-4),np.log(.35),n)); P=u*r[:,None]; P[:,1]=np.clip(P[:,1],-.02,.02)*np.minimum(1,.012/np.maximum(r,1e-4))**.15; P=P+s.sun; keep=np.hypot(P[:,0],P[:,2])<1.05
        P=P[keep]; r=r[keep]; wl=(rng.pareto(1.3,len(P))+.15).clip(0,50)*np.minimum(1,(r/.05))**1.15*.8
        s.X=np.concatenate([X,P]).astype('f4'); s.w=np.concatenate([w,wl]).astype('f4'); s.nl=len(P); s.C=np.concatenate([C,col(len(P),(1.,.62,.36),(.55,.74,1.2))]).astype('f4')
    def draw(s,t,dst,dist=2.4,inc=.9,az=0.,ta=None,f=2.2,amt=1.,star=1.,roll=0.,rotg=0.):
        ta=np.zeros(3) if ta is None else np.asarray(ta,float); ro=ta+dist*np.array([np.cos(inc)*np.sin(az),np.sin(inc),np.cos(inc)*np.cos(az)]); R=look(ro,ta,roll)
        E=s.E; b=E.fbo('gal',.75); E.draw(s.p,b,{'mp':s.map},ro=tuple(ro),cm=R.astype('f4').tobytes(),fl=f,amt=amt,lodb=0.,rotg=rotg,t=t)
        s.sp.clear(); X=s.X
        if rotg: c,q=np.cos(rotg),np.sin(rotg); X=X.copy(); x=s.X[:,0]*c+s.X[:,2]*q; X[:,2]=-s.X[:,0]*q+s.X[:,2]*c; X[:,0]=x
        s.sp.add(X[:-s.nl],s.C[:-s.nl],s.w[:-s.nl],R,ro,f=f,near=dist*.02,focus=dist,fz=8/dist)
        lf=1/(1+(dist/.16)**2.5)
        if lf>.02: s.sp.add(X[-s.nl:],s.C[-s.nl:],s.w[-s.nl:]*np.float32(lf),R,ro,f=f,near=dist*.02,focus=dist,coc=.0015*dist if dist<.3 else 0,maxr=12,fz=8/dist)
        s.sp.out(dst,gain=.075*star*min(1.6,max(.35,dist)**-.8)*(E.h/1080)**1.2,lg=1.2,bg=b.color_attachments[0])
WEBBG='''uniform sampler2D cmb;uniform mat3 cm;uniform float fl,amt;
vec3 cp(float x){x=sat(x*.2+.5);vec3 a=vec3(.02,.05,.13),b=vec3(.16,.30,.46),c=vec3(.93,.80,.60),d=vec3(1.05,.40,.09),e=vec3(.55,.06,.02);
 return x<.30?mix(a,b,x/.30):x<.52?mix(b,c,(x-.30)/.22):x<.74?mix(c,d,(x-.52)/.22):mix(d,e,sat((x-.74)/.26));}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 d=normalize(cm*vec3(p,fl));float v=texture(cmb,vec2(atan(d.z,d.x)/(2.*PI)+.5,acos(clamp(d.y,-1.,1.))/PI)).r;o=vec4(cp(v)*amt,1.);}'''
class Web:
    def __init__(s,E,n=5_000_000):
        s.E=E; X=np.load('build/web_x.npy',mmap_mode='r'); D=np.load('build/web_d.npy',mmap_mode='r'); L=120.
        g=np.load('build/web_grid.npy',mmap_mode='r'); i=np.unravel_index(np.argmax(g),g.shape); s.c=(np.array(i)+.5)*L/g.shape[0]
        st=max(1,len(X)//n); X=np.array(X[::st]); D=np.array(D[::st]); X=(X-s.c+L/2)%L-L/2; s.X=X.astype('f4'); s.L=L
        l=np.log10(np.maximum(D,.05)); u=np.clip((l+.9)/3.7,0,1)
        K=np.array([[.03,.08,.17],[.05,.15,.30],[.16,.20,.36],[.85,.36,.13],[1.15,.68,.30],[1.3,1.08,.84]]); q=u*(len(K)-1); a=np.floor(q).astype(int).clip(0,len(K)-2); fr=(q-a)[:,None]; s.C=(K[a]*(1-fr)+K[a+1]*fr).astype('f4')
        s.w=(1.5+1.1*u**1.5).astype('f4'); s.sp=Splatter(E); m=np.load('build/cmb.npy'); s.cmb=E.tex(m,rep=True); s.bg=E.prog(WEBBG)
    def draw(s,t,dst,dist=60.,az=0.,el=.3,ta=(0,0,0),f=1.8,gain=1.,cmb=0.,roll=0.,zf=None,coc=0.,sphere=None):
        ta=np.asarray(ta,float); ro=ta+dist*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,ta,roll); E=s.E; bg=None
        if cmb>0: bg=E.fbo('webbg',1.); E.draw(s.bg,bg,{'cmb':s.cmb},cm=R.astype('f4').tobytes(),fl=f,amt=cmb)
        X,C,w=s.X,s.C,s.w
        if sphere:
            if not hasattr(s,'k'+str(sphere)): r=np.linalg.norm(X,axis=1); k=r<sphere; setattr(s,'k'+str(sphere),(X[k],C[k],w[k]*np.minimum(1,(sphere-r[k])/sphere*8).astype('f4')))
            X,C,w=getattr(s,'k'+str(sphere))
        s.sp.clear(); s.sp.add(X,C,w,R,ro,f=f,near=max(.03*dist,.02),zf=(1/(dist*2.2) if zf is None else zf),focus=dist,coc=coc*dist,maxr=9,fz=6/dist)
        g=gain*.30*min(4.,max(1.,(45/max(dist,1e-3))**.8))*(5e6/len(s.X))*(E.h/1080)**2
        s.sp.out(dst,gain=g,lg=1.6,bg=bg.color_attachments[0] if bg else None)
BUB=WEBBG.split('void main')[0]+STAR+'''
uniform vec3 ro;uniform float others,shell,grid,twin,hero,heroin;uniform sampler2D web;
vec4 bubble(vec3 o_,vec3 rd,float R,vec3 ce,int id,float bright,out float t0,float cone){vec3 oc=o_-ce;float b=dot(oc,rd),h=dot(oc,oc)-b*b;t0=1e9;float rr=sqrt(max(h,0.));float aa=cone*(-b)*1.2;if(rr>R+aa||-b+R<0.)return vec4(0);
 float cov=ss(R+aa,R-aa,rr);float dd=sqrt(max(R*R-h,0.));vec3 sum=vec3(0);float al=0.;t0=max(0.,-b-dd);
 float mu=dd/R;float rim=pow(1.-mu,2.4);mat2 A=rot(float(id)*1.7+t*.02),B=rot(float(id)*.9);
 for(int s=0;s<2;s++){float tt=s==0?-b-dd:-b+dd;if(tt<0.)continue;vec3 n=(oc+rd*tt)/R;n.xz=A*n.xz;n.xy=B*n.xy;float ld=max(0.,log2(3072./(2.*PI)*cone*tt/R)-.3);
  float v=textureLod(cmb,vec2(atan(n.z,n.x)/(2.*PI)+.5,acos(clamp(n.y,-1.,1.))/PI),ld).r*(1.+.35*sat(ld-1.));vec3 c=cp(v*1.05);float a=(s==0?.42:.30)*(.16+.95*rim+.25*sat(abs(v)*.3))*shell;sum+=(1.-al)*c*a*2.1;al+=(1.-al)*a*.75;}if(id!=0){al=mix(.82,.97,rim);sum*=.86;sum=mix(sum,sum*vec3(.40,.72,1.35),sat(t0*.09));}
 sum+=vec3(1.,.62,.32)*pow(1.-mu,9.)*.55*shell;
 return vec4(sum*bright,al)*cov;}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 rd=normalize(cm*vec3(p,fl));float cone=1.4/(res.y*fl);vec3 c=vec3(0);float T=1.;
 // hero + lattice: walk unit cells
 vec3 pos=ro+.5;ivec3 ip=ivec3(floor(pos));vec3 iv=1./rd,sg=sign(rd);vec3 sd=(vec3(ip)+max(sg,0.)-pos)*iv,de=abs(iv);float tt=0.;int M=others>0.?46:14;float gt=1e9;vec3 gc=vec3(0);
 if(grid>0.&&abs(rd.y)>1e-5){gt=-ro.y/rd.y;if(gt>0.){vec2 g=(ro+rd*gt).xz*8.;vec2 w=vec2(gt*cone*8.)/max(abs(rd.y),.02)*vec2(1.);float ww=min(gt*cone*8./max(abs(rd.y),.03),1.);vec2 a=abs(fract(g-.5)-.5);float l=min(1.,(1.-ss(0.,ww*1.6+.012,a.x))+(1.-ss(0.,ww*1.6+.012,a.y)));l*=1.-ss(.35,.9,ww);l+=.12*ss(.3,.9,ww);gc=vec3(.55,.75,.95)*l*.34*grid*exp(-gt*.05);}else gt=1e9;}
 bool gd=false;
 for(int i=0;i<M;i++){int id=int(hu(uvec3(ip+77))&255U);bool he=ip==ivec3(0);vec3 jit=he?vec3(0):(h33(ip+7)-.5)*.16;float R=.27;float t0;
  float br=he?1.:others*exp(-tt*.13);if(!he&&twin>0.){br*=mix(1.,.30,twin);if(ip==ivec3(2,2,4))br=others*mix(exp(-tt*.13),1.3,twin);}
  if(he||others>0.){vec4 b=bubble(ro,rd,R,vec3(ip)+jit,(he||(twin>0.&&ip==ivec3(2,2,4)))?0:id,br,t0,cone);if(!he)b.a*=min(others,1.);if(b.a>0.){if(!gd&&gt<t0){c+=T*gc;gd=true;}
    if(he&&hero>0.)c+=T*texture(web,uv).rgb*hero*ss(1.,.93,length(cross(ro,rd))/R);c+=T*b.rgb;T*=1.-b.a;}}
  if(T<.02)break; if(sd.x<sd.y&&sd.x<sd.z){tt=sd.x;sd.x+=de.x;ip.x+=int(sg.x);}else if(sd.y<sd.z){tt=sd.y;sd.y+=de.y;ip.y+=int(sg.y);}else{tt=sd.z;sd.z+=de.z;ip.z+=int(sg.z);}
  if(!gd&&gt<tt){c+=T*gc;gd=true;}
 }
 if(!gd)c+=T*gc; c+=T*vec3(.004,.006,.012);
 o=vec4(c*amt,1.);}'''
class Bubbles:
    def __init__(s,E,web): s.E=E; s.web=web; s.p=E.prog(BUB)
    def draw(s,t,dst,dist=1.2,az=0.,el=.25,ta=(0,0,0),f=1.8,others=0.,shell=1.,grid=0.,twin=0.,hero=1.,amt=1.,roll=0.):
        E=s.E; ta=np.asarray(ta,float); d=np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); ro=ta+dist*d; R=look(ro,ta,roll); wb=E.fbo('bweb',1.)
        dd=np.linalg.norm(ro); px=.27/dd*f*E.h/2
        if hero>0 and px>6 and dd>.28:
            k=.27/54.; W=s.web; 
            if not hasattr(W,'k54'): W.draw(t,wb,sphere=54)
            X,C,w=W.k54; W.sp.clear(); W.sp.add(X,C,w,R,ro/k,f=f,near=.5,zf=0.,focus=1.,coc=0.,maxr=9); W.sp.out(wb,gain=.012*(5e6/len(W.X))*(E.h/1080)**2*(1.2/dd)**2*1.6,lg=1.6)
        else: hero=0.
        E.draw(s.p,dst,{'cmb':s.web.cmb,'web':wb.color_attachments[0]},cm=R.astype('f4').tobytes(),fl=f,ro=tuple(ro),others=others,shell=shell,grid=grid,twin=twin,hero=hero,amt=amt,t=t)
