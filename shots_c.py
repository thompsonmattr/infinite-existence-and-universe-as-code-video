import numpy as np, moderngl
from splat import *; from shots_a import sm,lerp,ease
from math import factorial
# --- DNA from the standard base reference frames (Olson et al. 2001), B-form rise/twist
BASE=dict(
A=[("C",-2.479,5.346),("N",-1.291,4.498),("C",.024,4.897),("N",.877,3.902),("C",.071,2.771),("C",.369,1.398),("N",1.611,.909),("N",-.668,.532),("C",-1.912,1.023),("N",-2.320,2.290),("C",-1.267,3.124)],
T=[("C",-2.481,5.354),("N",-1.284,4.500),("C",-1.462,3.135),("O",-2.562,2.608),("N",-.298,2.407),("C",.994,2.897),("O",1.944,2.119),("C",1.106,4.338),("C",2.466,4.961),("C",-.024,5.057)],
G=[("C",-2.477,5.399),("N",-1.289,4.551),("C",.023,4.962),("N",.870,3.969),("C",.071,2.833),("C",.424,1.460),("O",1.554,.955),("N",-.700,.641),("C",-1.999,1.087),("N",-2.949,.139),("N",-2.342,2.364),("C",-1.265,3.177)],
C=[("C",-2.477,5.402),("N",-1.285,4.542),("C",-1.472,3.158),("O",-2.628,2.709),("N",-.391,2.344),("C",.837,2.868),("N",1.875,2.027),("C",1.056,4.275),("C",-.023,5.068)])
BACK=[("C",7.0,108,1.0),("C",8.2,112,.6),("O",8.9,122,1.6),("C",8.1,118,-.7),("O",7.0,122,-.7),("C",8.95,111,-1.8),("O",9.1,104,-2.5),("P",9.1,95,-2.2),("O",10.4,93,-2.0),("O",9.3,97,-3.6)]
SEQ="ATGGTGCATCTGACTCCTGAGGAGAAGTCTGCCGTTACTGCCCTGTGGGGCAAGGTGAACGTGGATGAAGTTGGTGGTGAGGCCCTGGGCAGG"
COMP=dict(A='T',T='A',G='C',C='G'); RAD=dict(C=1.75,N=1.6,O=1.55,P=1.95)
COL=dict(A=(1.0,.52,.12),T=(.92,.16,.07),G=(.05,.46,.44),C=(.20,.42,.85))
def helix(n):
    P=[];Q=[];C=[]
    for i in range(n):
        b=SEQ[i%len(SEQ)]; tw=np.deg2rad(36*i*.952); c,s=np.cos(tw),np.sin(tw); z0=3.38*i
        for st,bb in ((0,b),(1,COMP[b])):
            L=[(e,x,y,0.,COL[bb]) for e,x,y in BASE[bb]]+[(e,r*np.cos(np.deg2rad(a)),r*np.sin(np.deg2rad(a)),z,(.78,.72,.64) if e!='P' else (1.,.80,.50)) for e,r,a,z in BACK]
            for e,x,y,z,col in L:
                if st: y,z=-y,-z
                P.append((x*c-y*s,x*s+y*c,z+z0)); Q.append(RAD[e]); C.append(col)
    return np.array(P,'f4'),np.array(Q,'f4'),np.array(C,'f4')
AV='''#version 450
in vec3 pos;in float rad;in vec3 col;uniform mat3 R;uniform vec3 ro;uniform float fl,asp,H;out vec3 cv;out float rr;out vec3 vc;
void main(){vec3 v=R*(pos-ro);cv=v;rr=rad;vc=col;gl_Position=vec4(v.x*fl/asp,v.y*fl,(v.z-1.)*.5,v.z);if(v.z<1.)gl_Position=vec4(9,9,9,1);gl_PointSize=min(rad*fl*H/max(v.z,.5)*1.12,1500.);}'''
AF='''#version 450
in vec3 cv;in float rr;in vec3 vc;layout(location=0) out vec4 o;layout(location=1) out vec4 n;uniform float fl,asp;
void main(){vec2 p=(gl_PointCoord*2.-1.)*vec2(1,-1)*1.12;float d=dot(p,p);if(d>1.)discard;float z=sqrt(1.-d);vec3 nn=vec3(p,-z);float dz=cv.z-rr*z;gl_FragDepth=clamp((dz-1.)/(600.),0.,1.);o=vec4(vc,1.);n=vec4(nn,dz);}'''
AS='''uniform sampler2D alb,nor;uniform float fl,fog,focus,ao_r,expo;uniform vec3 bgc;
vec3 vp(vec2 u,float z){return vec3((u*2.-1.)*vec2(res.x/res.y,1.)/fl*z,z);}
void main(){vec4 a=texture(alb,uv),n=texture(nor,uv);vec2 q=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 bg=bgc*(.35+1.2*exp(-dot(q-vec2(.5,.4),q-vec2(.5,.4))*.8));
 if(a.a<.5){o=vec4(bg,2000.);return;}
 vec3 P=vp(uv,n.w),N=normalize(n.xyz);float oc=0.;float ph=dith()*6.283;int K=int(mix(56.,16.,ss(9.,40.,n.w)));
 for(int i=0;i<K;i++){float r=(float(i)+.6)/float(K);float an=ph+float(i)*2.4;vec2 u=uv+vec2(cos(an),sin(an))*r*ao_r*fl/n.w*.5*vec2(res.y/res.x,1.);vec4 m=texture(nor,u);if(texture(alb,u).a<.5)continue;vec3 D=vp(u,m.w)-P;float l=length(D);oc+=max(0.,dot(N,D/l)-.08)/(1.+l*l/(ao_r*ao_r)*1.5);}
 float ao=pow(sat(1.-oc/float(K)*2.7),1.5);
 vec3 L=normalize(vec3(.55,.7,-.45)),V=normalize(-P),B=normalize(vec3(-.7,-.1,.6));float nl=sat(dot(N,L)*.75+.25);float sp=pow(sat(dot(reflect(-L,N),V)),38.);float fr=pow(1.-sat(dot(N,V)),3.);
 vec3 c=a.rgb*(vec3(1.25,1.04,.84)*nl*(.12+.88*ao*ao)+vec3(.05,.10,.16)*ao+vec3(.20,.42,.55)*sat(dot(N,B))*.9*ao)+sp*vec3(1.,.93,.84)*.22*ao+fr*vec3(.25,.55,.7)*.35*ao;c+=a.rgb*a.rgb*(1.-ao)*.10;
 float f=1.-exp(-max(0.,n.w-focus)*fog);c=mix(c,bg,f);o=vec4(c*expo,n.w);}'''
DOF='''uniform sampler2D a;uniform float focus,ap,mx;
float coc(float z){return clamp(abs(1./z-1./focus)*ap,0.,mx);}
void main(){vec4 c0=texture(a,uv);float r0=coc(c0.a);vec3 s=c0.rgb;float w=1.;float an=dith()*6.283;const int K=34;for(int i=0;i<K;i++){float r=sqrt((float(i)+.5)/float(K));float th=an+float(i)*2.39996;vec2 u=uv+vec2(cos(th),sin(th))*r*mx*vec2(res.y/res.x,1.);vec4 c=texture(a,u);float rc=coc(c.a);if(c.a>c0.a)rc=min(rc,r0*1.5);float k_=ss(r*mx-.0012,r*mx+.0012,rc);s+=c.rgb*k_;w+=k_;}o=vec4(s/w,1.);}'''
class DNA:
    def __init__(s,E,n=150):
        s.E=E; P,Q,C=helix(n); s.n0=n; s.len=3.38*n; rng=np.random.default_rng(3); A=[np.concatenate([P-[0,0,s.len/2],Q[:,None],C],1)]
        k=0
        while k<26:
            o=rng.uniform(-260,260,3)*[1,1,.5]; d=np.hypot(o[0],o[1])
            if d<62 or o[1]>-1e9 and d<62: continue
            k+=1; ax=rng.normal(size=3)*[.6,.6,1]; ax/=np.linalg.norm(ax); u=np.cross(ax,[0,1,.2]); u/=np.linalg.norm(u); v=np.cross(ax,u); M=np.stack([u,v,ax],1); m=len(P)//2
            A.append(np.concatenate([(P[:m]-[0,0,s.len/4])@M.T+o,Q[:m,None]*1.0,C[:m]],1))
        A=np.concatenate(A).astype('f4'); s.N=len(A); s.p=E.ctx.program(vertex_shader=AV,fragment_shader=AF); s.va=E.ctx.vertex_array(s.p,[(E.ctx.buffer(A.tobytes()),'3f 1f 3f','pos','rad','col')])
        s.hero=len(P)
        sz=(E.w,E.h); s.t=[E.ctx.texture(sz,4,dtype='f2'),E.ctx.texture(sz,4,dtype='f4')]; [setattr(x,'filter',(9728,9728)) for x in s.t]; s.f=E.ctx.framebuffer(s.t,E.ctx.depth_renderbuffer(sz))
    def draw(s,t,dst,ro=(60,20,0),ta=(0,0,0),f=2.,roll=0.,ap=.0,fog=.006,focus=None,expo=1.,bg=(.004,.016,.026)):
        E=s.E; ro=np.asarray(ro,float); R=look(ro,ta,roll); s.f.use(); s.f.clear(0,0,0,0,1.); E.ctx.enable(moderngl.DEPTH_TEST|moderngl.PROGRAM_POINT_SIZE); E.ctx.disable(moderngl.BLEND)
        p=s.p; p['R'].write(R.T.astype('f4').tobytes()); p['ro']=tuple(ro); p['fl']=f; p['asp']=E.w/E.h; p['H']=E.h; s.va.render(moderngl.POINTS)
        fo=np.linalg.norm(np.asarray(ta)-ro) if focus is None else focus
        b=E.fbo('dna',1.,4,dt='f4'); E.draw(E.prog(AS),b,{'alb':s.t[0],'nor':s.t[1]},fl=f,fog=fog,focus=fo,ao_r=4.2,bgc=bg,expo=expo,t=t)
        E.draw(E.prog(DOF),dst,{'a':b.color_attachments[0]},focus=fo,ap=ap,mx=.028 if ap>0 else 1e-5,t=t)
# --- hydrogen orbitals sampled from |psi|^2
def orbital(n,l,m,N,rng):
    r=np.linspace(1e-3,n*n*4.5+12,6000); rho=2*r/n
    from scipy.special import genlaguerre,lpmv
    Rr=np.exp(-rho/2)*rho**l*genlaguerre(n-l-1,2*l+1)(rho); pr=(Rr*r)**2; c=np.cumsum(pr); c/=c[-1]
    cu=np.linspace(-1,1,1200); Pl=lpmv(abs(m),l,cu); g=np.max(Pl**2); out=[]; sg=[]
    R=np.interp(rng.random(N),c,r); k=0; TH=np.empty(N); PH=np.empty(N); SY=np.empty(N)
    while k<N:
        M=(N-k)*4+100; x=rng.uniform(-1,1,M); ph=rng.uniform(0,2*np.pi,M); A=np.cos(m*ph) if m>=0 else np.sin(-m*ph); y=lpmv(abs(m),l,x)*A; ok=rng.random(M)*g<y*y; q=min(ok.sum(),N-k); TH[k:k+q]=x[ok][:q]; PH[k:k+q]=ph[ok][:q]; SY[k:k+q]=np.sign(y[ok][:q]); k+=q
    s_=np.sqrt(1-TH**2); X=np.stack([R*s_*np.cos(PH),R*TH,R*s_*np.sin(PH)],1)/(n*n*1.55); rad=np.interp(R,r,Rr); return X.astype('f4'),(SY*np.sign(rad)).astype('f4')
class Atom:
    ORB=[(4,3,0),(4,2,1),(4,3,2),(3,2,0),(2,1,0),(1,0,0)]
    def __init__(s,E,N=900000):
        s.E=E; rng=np.random.default_rng(2); s.S=[orbital(*o,N,rng) for o in s.ORB]; s.N=N; s.sp=Splatter(E)
        s.cp=np.array([.42,.80,1.10],'f4'); s.cm=np.array([1.15,.62,.34],'f4'); s.C=[np.where(g[:,None]>0,s.cp,s.cm).astype('f4') for _,g in s.S]; s.rnd=rng.random(N).astype('f4')
    def draw(s,t,dst,w=(1,0,0,0,0,0),dist=3.2,az=0.,el=.25,f=2.2,gain=1.,nuc=1.):
        ro=dist*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,(0,0,0)); s.sp.clear()
        fl=np.floor(t*15); wt=(np.sin(6.283*(s.rnd*37.+t*(1.2+2*s.rnd)))*.5+.5)**6*2.6
        for i,a in enumerate(w):
            if a>.004: s.sp.add(s.S[i][0],s.C[i],(wt*a).astype('f4'),R,ro,f=f,near=.04*dist,focus=dist,coc=.006*dist,maxr=6)
        n=np.array([[0,0,0]],'f4'); s.sp.add(n,np.array([[1.3,1.1,.85]],'f4'),np.array([900.*nuc],'f4'),R,ro,f=f,near=.001,focus=dist*.5,coc=.0045*dist,maxr=40)
        s.sp.out(dst,gain=.27*gain*(E_h(s.E))*(9e5/s.N),lg=.9)
def E_h(E): return (E.h/1080)**2
PROT='''uniform float dist,zoom,amt;uniform mat3 cm;uniform vec3 Q[3];
float sg(vec3 p,vec3 a,vec3 b){vec3 q=p-a,d=b-a;return length(q-d*sat(dot(q,d)/dot(d,d)));}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 ro=cm*vec3(0,0,-dist),rd=normalize(cm*vec3(p,2.));vec2 s=sph(ro,rd,1.35);vec3 c=vec3(0);float T=1.;
 if(s.y>s.x){s.x=max(s.x,0.02);const int N=46;float dt=(s.y-s.x)/float(N),x=s.x+dt*dith();vec3 g0=(Q[0]+Q[1]+Q[2])/3.;
  vec3 K[3];K[0]=vec3(1.5,.16,.05);K[1]=vec3(.12,1.0,.50);K[2]=vec3(.10,.34,1.6);
  for(int i=0;i<N;i++){vec3 q=ro+rd*x;float r=length(q);float ev=ss(1.3,.35,r);if(ev>.001){
    vec3 w=vec3(fbm(q*1.9+t*.33,2),fbm(q*1.9+7.-t*.29,2),fbm(q*1.9+13.+t*.21,2))-.4;vec3 u=q+w*1.05;
    float a=ns(u*4.6+t*.7)*.62+ns(u*10.5-t*1.1)*.38;float rg=1.-abs(2.*a-1.);rg=pow(rg,9.);float lob=ss(.56,.80,a);
    vec3 tint=vec3(0);float tw=0.;float qd=1e3;for(int j=0;j<3;j++){float d=length(q-Q[j]);float k_=1./(d*d*d+.02);tint+=K[j]*k_;tw+=k_;float co=exp(-d*d*420.)*46.+exp(-d*d*42.)*3.4+exp(-d*7.)*.55;c+=T*K[j]*co*dt*1.5;c+=T*vec3(1.,.95,.9)*exp(-d*d*1500.)*160.*dt;qd=min(qd,sg(q,Q[j],g0));}
    tint/=tw;float ft=exp(-pow(qd*(8.5+5.*a),2.))*(1.+2.*rg);
    float den=ev*(rg*2.5+lob*2.4)+ft*2.6*ss(1.2,.4,r);
    vec3 e=tint*mix(.75,1.5,rg)*(ev*(rg*1.9+lob*.65*(.4+a))+ft*2.0);
    c+=T*e*dt*1.35;T*=exp(-den*dt*.95);}
   x+=dt;if(T<.02)break;}
  float b=length(cross(ro,rd));c+=vec3(.25,.45,.6)*exp(-pow((b-1.02)*9.,2.))*.05;}
 o=vec4(c*amt,1.);}'''
class Proton:
    def __init__(s,E): s.E=E; s.p=E.prog(PROT)
    def Q(s,t): return np.array([[.44*np.cos(a+t*.55)+.08*np.sin(t*1.7+i),.40*np.sin(a*1.+t*.71+i*.4)+.06*np.sin(t*2.3+i*2),.36*np.sin(a*2+t*.62)] for i,a in enumerate((0,2.094,4.189))],'f4')
    def draw(s,t,dst,dist=3.4,az=0.,el=.2,amt=1.):
        ro=np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,(0,0,0)); b=s.E.fbo('prot',.6); s.E.draw(s.p,b,dist=dist,cm=R.astype('f4').tobytes(),Q=s.Q(t),amt=amt,t=t); s.E.draw(s.E.copy,dst,{'a':b.color_attachments[0]},g=1.)
DES='''uniform float z,amt,sp;
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);float r=length(p),a=atan(p.y,p.x);vec3 c=vec3(0);float px=2./res.y;
 for(int i=0;i<9;i++){float e=float(i)-3.+fract(z);float R=.42*pow(2.15,e-1.);float id=floor(z)-float(i);float d=abs(r-R);float w=px*(.7+R*.35);float fa=ss(.20,.42,R)*exp(-R*.35);
  float l=exp(-d*d/(w*w))*1.1+exp(-d*26./(.4+R))*.035;float tk=0.;float n=120.;float tt=abs(fract(a/(2.*PI)*n+.5)-.5)/n*2.*PI*r;float maj=step(abs(fract(a/(2.*PI)*12.+.5)-.5)*2.,.09);tk=exp(-tt*tt/(px*px*.5))*step(r,R)*step(R*(1.-.018-.018*maj),r)*.5;
  c+=(l+tk)*fa*mix(vec3(.42,.72,.9),vec3(1.,.8,.6),step(.5,fract(id*.2))*0.)*.5;}
 // sparse dust falling past
 for(int l=0;l<2;l++){float s=fract(z*.5+float(l)*.5);vec2 q=p/exp2(s*3.-1.5)*4.+float(l)*17.+floor(z*.5+float(l)*.5)*5.3;vec2 id=floor(q),f=fract(q)-.5;vec3 h=h33(ivec3(id,3));float d=length(f-(h.xy-.5)*.7);c+=step(.93,h.z)*exp(-d*d*900./(1.+0.*s))*sin(s*PI)*.35*vec3(.6,.8,1.);}
 o=vec4(c*amt,1.);}'''
class Desert:
    def __init__(s,E): s.E=E; s.p=E.prog(DES)
    def draw(s,t,dst,z=0.,amt=1.): s.E.draw(s.p,dst,z=z,amt=amt,t=t)
FOAM='''vec3 pal3(float h){h=fract(h);vec3 a=vec3(.02,.055,.10),b=vec3(.16,.40,.52),d=vec3(.86,.93,.95),e=vec3(1.05,.50,.16);return h<.35?mix(a,b,ss(0.,.35,h)):h<.62?mix(b,d,ss(.35,.62,h)):h<.82?mix(d,e,ss(.62,.82,h)):mix(e,a,ss(.82,1.,h));}
uniform float zoom,vox,bh,beam,amt,flash;uniform mat3 cm;uniform vec3 ro;
float F(vec3 p){p*=1.75;vec3 q=p*3.1;q+=.55*sin(q.yzx*.9+t*.5)+.25*sin(q.zxy*2.1-t*.8);float g=dot(sin(q),cos(q.yzx))*.62;q=p*7.3+2.;q+=.5*sin(q.zxy*1.1-t*.9);float h=dot(sin(q),cos(q.zxy))*.30;q=p*17.+t*.8;float m=dot(sin(q),cos(q.yzx))*.10;return g+h+m;}
float map(vec3 p){return (abs(F(p))-mix(.022,.17,ss(.62,1.25,distance(p,ro))))*.075;}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 rd=normalize(cm*vec3(p,1.35));vec3 c=vec3(0);float T=1.;float b=length(p);
 float dark=0.,ring=0.;if(bh>0.){float rs=bh;dark=ss(rs*1.02,rs*.985,b);vec2 dir=p/max(b,1e-4);float df=rs*rs*1.25/max(b,rs*.8);rd=normalize(cm*vec3(p-dir*df*1.5,1.35));ring=exp(-pow((b-rs*1.035)/(.010+.02*rs),2.))*2.2+exp(-max(b-rs,0.)*9./(.2+rs))*.35;}
 const float X0=.62;float x=X0;bool hit=false;vec3 q;
 if(vox<.5){for(int i=0;i<96;i++){q=ro+rd*x;float d=map(q);if(d<.0009*x+.0004){hit=true;break;}x+=max(d,.002);if(x>5.5)break;}
  if(hit){bool cut=x<=X0+1e-5;if(!cut)for(int k=0;k<4;k++){x+=map(ro+rd*x)*1.6;}q=ro+rd*x;vec2 e=vec2(.002+.0012*x,0);vec3 n=normalize(vec3(map(q+e.xyy)-map(q-e.xyy),map(q+e.yxy)-map(q-e.yxy),map(q+e.yyx)-map(q-e.yyx)));float cv=0.;if(cut){n=-rd;cv=1.-abs(F(q))/.022;}float ct=sat(-dot(n,rd));
   float ao=sat(map(q+n*.05)*22.)*.6+sat(map(q+n*.14)*8.)*.4;float ph=(1.1+.55*F(q*.5+3.)+ct*1.35);vec3 ir=pal3(ph*.8);
   vec3 L=normalize(vec3(.4,.8,-.3));float dl=sat(dot(n,L)*.6+.4);float fr=pow(1.-ct,2.5);float sp=pow(sat(dot(reflect(rd,n),L)),24.);
   c=(ir*(.16+.9*fr+.30*dl)+sp*.5)*ao*exp(-x*.62)*1.35;if(cut)c=vec3(1.0,.55,.22)*(.35+.75*cv);}
 }else{float S=vox;vec3 P=ro*S;ivec3 ip=ivec3(floor(P));vec3 iv=1./rd,sg=sign(rd),sd=(vec3(ip)+max(sg,0.)-P)*iv,de=abs(iv);float tt=0.;vec3 n=vec3(0);
  for(int i=0;i<150;i++){if(sd.x<sd.y&&sd.x<sd.z){tt=sd.x;sd.x+=de.x;ip.x+=int(sg.x);n=vec3(-sg.x,0,0);}else if(sd.y<sd.z){tt=sd.y;sd.y+=de.y;ip.y+=int(sg.y);n=vec3(0,-sg.y,0);}else{tt=sd.z;sd.z+=de.z;ip.z+=int(sg.z);n=vec3(0,0,-sg.z);}
   if(tt>5.5*S)break;q=(vec3(ip)+.5)/S;if(tt>.5&&abs(F(q))<.17){hit=true;break;}}
  if(hit){vec3 h=ro*S+rd*tt;vec3 f=abs(fract(h)-.5);f=mix(f,vec3(0),abs(n));float ed=max(f.x,max(f.y,f.z));x=tt/S;float bev=ss(.5,.43,ed);float ph=1.1+.55*F(q*.5+3.)+sat(-dot(n,rd))*1.0+h31(ip)*.12;vec3 ir=pal3(ph*.8);
   float ao=0.;for(int j=0;j<3;j++){vec3 a=q+(n*(float(j)+1.))/S;ao+=step(.17,abs(F(a)));}ao=.25+.25*ao;float dl=sat(dot(n,normalize(vec3(.4,.8,-.3)))*.6+.4);c=ir*(.10+.9*dl)*ao*(.35+.65*bev)*exp(-x*.62)*1.25;}}
 c=mix(c,vec3(0),dark);c+=ring*vec3(1.2,.72,.36)*(1.-dark);
 if(beam>0.){float w=exp(-abs(p.y)*(70.))*2.2+exp(-abs(p.y)*600.)*9.;float reach=ss(1.8*(1.-beam)-.02,1.8*(1.-beam)+.25,abs(p.x));c+=vec3(1.1,.72,.42)*w*reach*(1.-dark);}
 c+=flash*vec3(1.4,1.05,.75)*(exp(-b*b*6.)*3.+.25)*(1.-dark);
 o=vec4(c*amt,1.);}'''
class Foam:
    def __init__(s,E): s.E=E; s.p=E.prog(FOAM)
    def draw(s,t,dst,z=0.,vox=0.,bh=0.,beam=0.,flash=0.,amt=1.,roll=0.,scale=1.):
        ro=np.array([.3+.1*np.sin(z*.3),.2,z]); R=look(ro,ro+np.array([.12*np.sin(z*.4),.1*np.cos(z*.31),1.]),roll); b=s.E.fbo('foam',scale); s.E.draw(s.p,b,ro=tuple(ro),cm=R.astype('f4').tobytes(),vox=vox,bh=bh,beam=beam,flash=flash,amt=amt,t=t); s.E.draw(s.E.copy,dst,{'a':b.color_attachments[0]},g=1.)
