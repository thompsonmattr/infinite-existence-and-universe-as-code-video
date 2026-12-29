import numpy as np, moderngl, struct
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
TEX='assets/tex/'
def sm(a,b,x): x=np.clip((x-a)/(b-a),0,1); return float(x*x*(3-2*x))
def lerp(a,b,x): return a+(b-a)*x
def ease(x): x=np.clip(x,0,1); return float(x*x*x*(x*(6*x-15)+10))
STAR='''
vec3 starf(vec3 d,float N,float amt){vec3 a=abs(d);float m=max(a.x,max(a.y,a.z));vec3 q=d/m;vec2 f;float fc;
 if(m==a.x){f=q.yz;fc=d.x>0.?1.:2.;}else if(m==a.y){f=q.xz;fc=d.y>0.?3.:4.;}else{f=q.xy;fc=d.z>0.?5.:6.;}
 vec3 c=vec3(0);float px=1.7/res.y;for(int l=0;l<2;l++){float n=N*(l==0?1.:2.3);vec2 g=(f*.5+.5)*n,i=floor(g);vec3 r=h33(ivec3(i,int(fc)*10+l));
 vec2 o_=.2+.6*r.xy;float dd=length(g-i-o_)/n*2.;float s=max(px,.0008);float b=pow(r.z,90.)*amt*(l==0?1.:.5);float h=fract(r.z*917.);
 c+=b*exp(-dd*dd/(s*s)*1.6)*mix(vec3(1.,.72,.5),vec3(.62,.78,1.),h)*4.5;}return c;}
'''
CELL='''
uniform vec4 C[16];uniform int nc;uniform float sk,dist,yaw,zona,warm,lit;uniform vec2 off;
float sminf(float a,float b,float q){float h=max(q-abs(a-b),0.)/q;return min(a,b)-h*h*q*.25;}
float map(vec3 p){float d=1e3;for(int i=0;i<nc;i++)d=sminf(d,length(p-C[i].xyz)-C[i].w,sk);return d;}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.)-off;vec3 ro=vec3(0,0,-dist),rd=normalize(vec3(p*.36,1.));
 float r0=length(p);
 vec3 bg=mix(vec3(.0015,.005,.010),vec3(.006,.030,.048),exp(-dot(p-vec2(.5,.45),p-vec2(.5,.45))*.6))*(.8+.5*fbm(vec3(p*1.1,t*.05),3)) ; bg*=lit;
 vec3 L=normalize(vec3(.55,.62,.42)); L.xz=rot(-yaw)*L.xz; ro.xz=rot(-yaw)*ro.xz;rd.xz=rot(-yaw)*rd.xz;
 float RO=1.24*zona+(1.-zona)*1.0,RI=1.07;vec2 so=sph(ro,rd,RO),si=sph(ro,rd,RI);vec3 col=bg;
 if(so.y>so.x){ float path=(so.y-so.x)-max(0.,si.y-si.x);
  vec3 a=ro+rd*so.x,n=a/RO;float fr=pow(1.-abs(dot(n,rd)),3.)*ss(0.,.13,abs(dot(n,rd)));
  float fib=.75+.5*ns(a*16.)*ns(a*41.);
  vec3 pearl=mix(vec3(.07,.20,.27),vec3(1.05,.86,.66),pow(sat(dot(n,L)*.55+.5),1.7));
  vec3 zc=pearl*(path*.085*fib+fr*.26)*zona*lit; float sp=pow(sat(dot(reflect(rd,n),L)),60.)*.7*zona*lit;
  col=col*mix(1.,exp(-path*1.1),zona)+zc+sp*vec3(1.,.95,.88);
  // inner line
  float il=abs(length(cross(ro,rd))-RI);col+=vec3(.9,.8,.66)*exp(-il*il*9000.)*.10*zona*lit;
  vec2 s=sph(ro,rd,1.12); if(s.y>s.x){float T=1.;vec3 ac=vec3(0);const int N=44;float dt=(s.y-s.x)/float(N);float tt=s.x+dt*dith();bool hit=false;
   for(int i=0;i<N;i++){vec3 q=ro+rd*tt;float d=map(q);
    if(d<0.){ if(!hit){hit=true;vec2 e=vec2(.015,0.);float ta=tt-dt,tb=tt;for(int k=0;k<5;k++){float tm_=.5*(ta+tb);if(map(ro+rd*tm_)<0.)tb=tm_;else ta=tm_;}vec3 qs=ro+rd*tb;vec3 nn=normalize(vec3(map(qs+e.xyy)-map(qs-e.xyy),map(qs+e.yxy)-map(qs-e.yxy),map(qs+e.yyx)-map(qs-e.yyx)));
      float cs=-dot(nn,rd),f=pow(1.-sat(cs),2.6);ac+=T*lit*ss(.02,.24,cs)*(f*vec3(1.,.55,.25)*1.5*(.12+.88*pow(sat(dot(nn,L)*.6+.45),1.6))+vec3(1.,.9,.8)*pow(sat(dot(reflect(rd,nn),L)),34.)*.35);}
     float g=ns(q*13.+t*.12)*.6+ns(q*31.-t*.1)*.55;float gr=ns(q*52.);float dn=ss(0.,.085,-d)*(.25+2.1*g*g+gr*gr*gr*.9)*2.6;
     float nd=1e3;float no=1e3;for(int j=0;j<nc;j++){float l=length(q-C[j].xyz*.97-vec3(.05,.03,-.02)*C[j].w);nd=min(nd,l/C[j].w);}
     float nu=ss(.36,.30,nd),nl=ss(.12,.09,nd);dn=mix(dn,1.1,nu);dn+=nl*9.;
     float od=ss(.02,-.05,map(q+L*.12))*.22+ss(.02,-.05,map(q+L*.36))*.32+ss(.02,-.05,map(q+L*.72))*.42+ss(.02,-.05,map(q+L*1.2))*.5;float sh=exp(-od*2.7);
     vec3 cc=mix(vec3(.40,.085,.035),vec3(1.15,.60,.20),sat(sh*1.35+g*.3-.12));cc=mix(cc,vec3(.98,.62,.40),nu*.75);cc=mix(cc,vec3(.55,.12,.07),nl);
     cc=mix(cc.bgr*vec3(.7,1.,1.),cc,warm);
     float al=1.-exp(-dn*dt);ac+=T*al*cc*(.10+1.25*sh)*lit;T*=1.-al;if(T<.02)break;}
    tt+=dt;}
   col=col*T+ac;}
 }
 o=vec4(col,1.);}'''
SPR_V='''#version 450
in vec3 pos;in float rad;in vec3 rnd;uniform mat4 M;uniform float asp,H,focus,yaw;out float blur;out vec3 cr;out float dep;
void main(){vec3 q=pos;float c=cos(yaw),s=sin(yaw);q.xz=mat2(c,-s,s,c)*q.xz;vec4 g=M*vec4(q,1);gl_Position=g;float px=rad*H/(.36*g.w);blur=clamp(abs(g.w-focus)*.22,.03,.75);gl_PointSize=min(px*(1.+blur)*1.2,900.);cr=rnd;dep=q.z;}'''
SPR_F='''#version 450
in float blur;in vec3 cr;in float dep;out vec4 o;uniform float amt;uniform vec3 L;
void main(){vec2 p=(gl_PointCoord*2.-1.)*vec2(1,-1)*1.2;float r=length(p);if(r>1.2)discard;float b=blur;float m=smoothstep(1.+b*.2,1.-b,r);
 float z=sqrt(max(0.,1.-min(r*r,1.)));vec3 n=vec3(p,-z);float rim=pow(1.-z,2.2)*(1.-b*.7);float lt=clamp(dot(n,L)*.5+.55,0.,1.);
 vec2 no=(cr.xy-.5)*.5;float nu=smoothstep(.42+b*.3,.30-b*.2,length(p-no));
 float hl=pow(clamp(dot(n,L)*.6+.5,0.,1.),2.2);vec3 c=mix(vec3(.012,.05,.075),vec3(.60,.36,.20),hl)*(.6+.6*cr.z);c+=rim*mix(vec3(.02,.10,.14),vec3(1.3,.80,.44),hl)*.55;c+=nu*vec3(.40,.13,.06)*(.2+hl);
 float a=m*(.42+.25*rim+.25*nu);o=vec4(c*a*amt,a*amt*.8);}'''
class Cell:
    def __init__(s,E):
        s.E=E; s.p=E.prog(CELL); rng=np.random.default_rng(4)
        n=1500; d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; r=1.33+rng.exponential(.30,n); r=np.clip(r,1.32,3.2); P=d*r[:,None]; rad=rng.uniform(.055,.125,n)*np.where(r<1.6,1,.8)
        # relax so that neighbours touch rather than overlap
        for _ in range(60):
            D=P[:,None]-P[None]; l=np.linalg.norm(D,axis=2)+np.eye(n)*9; mn=(rad[:,None]+rad[None])*.93; o=np.clip(mn-l,0,None); P+=(D/l[:,:,None]*o[:,:,None]).sum(1)*.35; q=np.linalg.norm(P,axis=1); P*=(np.maximum(q,1.24+rad)/q)[:,None]
        s.P=P.astype('f4'); s.rad=rad.astype('f4'); s.rnd=rng.random((n,3)).astype('f4')
        s.sp=E.ctx.program(vertex_shader=SPR_V,fragment_shader=SPR_F); s.buf=E.ctx.buffer(reserve=n*28); s.va=E.ctx.vertex_array(s.sp,[(s.buf,'3f 1f 3f','pos','rad','rnd')]); s.n=n
    def cells(s,g):
        """positions for division stage g: 0->1 cell,1->2,2->4,3->8,4->16"""
        G=[np.zeros((1,3))]
        ax=[(1,.15,.1),(.1,1,.35),(.2,-.3,1),(.8,.5,-.6)]
        rs=[.98,.61,.50,.415,.335]; sep=[0,.50,.40,.30,.24]
        for i in range(4):
            a=np.array(ax[i],float); a/=np.linalg.norm(a); P=G[-1]; q=[]
            for j,c in enumerate(P):
                v=a if i<2 else a+.55*np.array([np.sin(j*2.1),np.cos(j*1.7),np.sin(j*3.3+1)]); v=v/np.linalg.norm(v); q+= [c+v*sep[i+1],c-v*sep[i+1]]
            q=np.array(q); lim=1.035-rs[i+1]; l=np.linalg.norm(q,axis=1)+1e-6; q*=np.minimum(1,lim/l)[:,None]
            for _ in range(40):
                D=q[:,None]-q[None]; l=np.linalg.norm(D,axis=2)+np.eye(len(q))*9; o_=np.clip(rs[i+1]*1.70-l,0,None); q=q+(D/l[:,:,None]*o_[:,:,None]).sum(1)*.25; l=np.linalg.norm(q,axis=1)+1e-6; q*=np.minimum(1,lim/l)[:,None]
            G.append(q)
        i=int(min(np.floor(g),3)); f=ease(g-i); A=np.repeat(G[i],2,0); B=G[i+1]; P=A+(B-A)*f; r=np.full(len(P),lerp(rs[i],rs[i+1],f)); 
        if g<=0: return np.array([[0,0,0,.98]])
        return np.concatenate([P,r[:,None]],1)
    def draw(s,t,dst,dist=4.2,yaw=0.,g=0.,corona=1.,open_=0.,lit=1.,zona=1.,warm=1.,off=(0,0),sk=None):
        E=s.E; C=np.zeros((16,4),'f4'); c=s.cells(g); C[:len(c)]=c
        fr=g-np.floor(g); E.draw(s.p,dst,C=C,nc=len(c),sk=sk if sk else .035+.22*(1-abs(2*fr-1)) ,dist=dist,yaw=yaw,zona=zona,warm=warm,lit=lit,off=off,t=t)
        if corona>0:
            q=np.linalg.norm(s.P,axis=1); P=s.P*(1+open_*(.35+.5*s.rnd[:,:1])*3) ; P=P+.02*np.sin(t*.5+s.rnd*20)
            c_,s_=np.cos(yaw),np.sin(yaw); zz=-s_*P[:,0]+c_*P[:,2]; xx=c_*P[:,0]+s_*P[:,2]
            keep=(zz+dist>.25)&~((zz<-.1)&(np.hypot(xx,P[:,1])<1.22+.25*s.rnd[:,1])&(s.rnd[:,2]>.10)) ; od=np.argsort(-zz[keep])
            a=np.concatenate([P,s.rad[:,None],s.rnd],1)[keep][od].astype('f4'); s.buf.orphan(); s.buf.write(a.tobytes())
            asp=dst.width/dst.height; n_,f_=.1,50.
            M=np.array([[1/(.36*asp),0,0,0],[0,1/.36,0,0],[0,0,(f_+n_)/(f_-n_),-2*f_*n_/(f_-n_)+dist*(f_+n_)/(f_-n_)],[0,0,1,dist]],'f4')
            s.sp['M'].write(M.T.tobytes()); s.sp['H']=dst.height; s.sp['focus']=dist; s.sp['yaw']=yaw; s.sp['amt']=corona*lit; s.sp['L']=(.55/.93,.62/.93,.42/.93)
            dst.use(); E.ctx.enable(moderngl.BLEND|moderngl.PROGRAM_POINT_SIZE); E.ctx.blend_func=moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA; s.va.render(moderngl.POINTS,vertices=len(a)); E.ctx.disable(moderngl.BLEND)
EARTH=STAR+'''
uniform sampler2D day,night,cloud,nrm,spec;uniform float R,yaw,tilt,sunA,stars;uniform vec2 off;uniform float bright;
vec2 ll(vec3 n){return vec2(atan(n.z,n.x)/(2.*PI)+.5,acos(clamp(n.y,-1.,1.))/PI);}
vec3 tx(sampler2D s,vec2 u,float l){return textureLod(s,u,l).rgb;}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.)-off;vec3 L=normalize(vec3(cos(sunA),.22,-sin(sunA)));vec3 col=starf(normalize(vec3(p*.45,1.)),70.,stars);
 float r=length(p)/R;float lod=max(0.,log2(4096./(2.*PI*R*res.y*.5))-.3);
 float mu=dot(normalize(vec3(p,0.)+1e-5),L);
 if(r<1.){vec3 n=vec3(p/R,-sqrt(1.-r*r));vec3 g=n;g.yz=rot(tilt)*g.yz;vec3 m=g;m.xz=rot(yaw)*m.xz;vec2 u=ll(m);
  vec3 m2=g;m2.xz=rot(yaw+t*.004)*m2.xz;vec2 uc=ll(m2);
  vec3 d=pow(tx(day,u,lod),vec3(2.1))*1.2;d=mix(d,d*vec3(.75,1.05,1.0),.6);float sp=tx(spec,u,lod-1.).r;vec3 nt=tx(nrm,u,lod-1.)*2.-1.;
  vec3 e1=normalize(cross(vec3(0,1,0),n)),e2=cross(n,e1);vec3 nn=normalize(n+(e1*nt.x+e2*nt.y)*.55*(1.-sp));
  float c=tx(cloud,uc,lod-1.).r;vec2 us=uc+vec2(-.0016,.0012);float cs=tx(cloud,us,lod-.5).r;
  float ndl=dot(nn,L),ng=dot(n,L);float li=sat(ndl*1.05+.03)*ss(-.06,.12,ng);
  vec3 H=normalize(L-vec3(0,0,1));float s=pow(sat(dot(n,H)),90.)*sp*.55+pow(sat(dot(n,H)),12.)*sp*.10;
  vec3 warm=mix(vec3(1.,.42,.16),vec3(1.,.96,.9),ss(-.02,.32,ng));
  col=d*li*warm*(1.-.55*cs)*1.7+s*warm*(1.-c)*ss(0.,.1,ng);
  vec3 cl=vec3(1.)*warm*sat(ng*1.15+.05)*1.0;col=mix(col,cl,c*.92*ss(-.1,.05,ng)*1.);
  float nl=ss(.05,-.16,ng);vec3 nt2=tx(night,u,lod);float ni=pow(max(0.,nt2.r*1.15-.10),1.5);col+=nl*(ni*vec3(1.9,1.0,.42)*3.4*(1.-.6*c)+d*.006*vec3(.4,.6,1.));
  float f=pow(1.-sqrt(1.-r*r),2.4);col+=f*vec3(.20,.46,1.)*sat(ng*1.4+.28)*1.5; col+=f*f*vec3(1.,.4,.15)*exp(-ng*ng*60.)*1.2;
 }
 float h=(r-1.)*R;if(r>.995){float a=exp(-h*46./max(R,.02)*R)*ss(.995,1.003,r);a=exp(-(r-1.)*55.)*ss(.994,1.002,r);col+=a*vec3(.16,.42,1.)*sat(mu*1.3+.35)*1.5+a*a*vec3(.5,.7,1.)*sat(mu)*1.;}
 o=vec4(col*bright,1.);}'''
class Earth:
    def __init__(s,E):
        s.E=E; s.p=E.prog(EARTH); L=lambda f,g=False:E.tex(np.array(Image.open(TEX+f).convert('L' if g else 'RGB')),rep=True)
        s.tx=dict(day=L('g_earth-blue-marble.jpg'),night=L('g_earth-night.jpg'),cloud=L('earth_clouds_2048.png',True) if 0 else s.clouds(E),nrm=L('earth_normal_2048.jpg'),spec=L('earth_specular_2048.jpg',True))
    def clouds(s,E):
        im=Image.open(TEX+'earth_clouds_2048.png'); a=np.array(im)
        a=a[:,:,3] if a.ndim==3 and a.shape[2] in(2,4) else (a if a.ndim==2 else a[:,:,0])
        if a.dtype!=np.uint8: a=(a/a.max()*255).astype(np.uint8)
        return E.tex(a.copy(),rep=True)
    def draw(s,t,dst,R=.8,yaw=0.,tilt=.35,sunA=.6,stars=1.,off=(0,0),bright=1.):
        s.E.draw(s.p,dst,s.tx,R=R,yaw=yaw,tilt=tilt,sunA=sunA,stars=stars,off=off,bright=bright,t=t)
SUN=STAR+'''
uniform float R,stars,bright;uniform vec3 pl;
float gran(vec3 q,float T){vec3 w=vec3(fbm(q*2.2+T*.10,3),fbm(q*2.2+17.-T*.08,3),fbm(q*2.2+31.,3))-.45;
 float a=fbm(q*5.+w*2.4+vec3(0,T*.05,0),4);float b=ns(q*30.+w*9.+T*.35),c=ns(q*63.+w*12.-T*.5);return a*.80+(b*.34+c*.30)-.18;}
void main(){vec2 p=(uv*2.-1.)*vec2(res.x/res.y,1.);vec3 col=starf(normalize(vec3(p*.45,1.)),70.,stars);float r=length(p)/R;float an=atan(p.y,p.x);
 vec3 dr=vec3(cos(an),sin(an),0.);
 if(r<1.){vec3 n=vec3(p/R,-sqrt(1.-r*r));vec3 q=n;q.xz=rot(t*.015+.6)*q.xz;q.yz=rot(.3)*q.yz;float g=gran(q,t);float mu=sqrt(1.-r*r);
  float lat=abs(q.y);float ar=ss(.60,.78,fbm(q*2.6+5.,4)+.18*exp(-pow((lat-.32)*5.,2.)));float spt=ss(.70,.78,fbm(q*6.+9.,3)+ar*.1)*ar;
  g=sat((g-.28)*1.75);float I=mix(.10,1.05,g*g*.7+g*.3)*(.30+.70*pow(mu,.6));I+=ar*pow(g,2.2)*1.7;I*=1.-.9*spt;
  vec3 c=mix(vec3(.70,.05,.004),vec3(1.75,.40,.045),ss(.0,.55,I));c=mix(c,vec3(2.6,1.45,.50),ss(.55,1.7,I));col=c*(I*1.15+.03);col+=vec3(1.3,.26,.035)*pow(1.-mu,2.6)*.55;
 }
 float h=max(r-1.,0.);if(r>.985){float s1=fbm(vec3(dr.xy*3.2,t*.05+h*.5),5),s2=fbm(vec3(dr.xy*11.,h*2.-t*.12),4);
  float cor=exp(-h*3.4)*(.18+1.1*pow(s1,1.6))+exp(-h*16.)*.8*s2+.08*exp(-h*1.3);
  col+=vec3(1.3,.36,.09)*cor*.8*ss(.985,1.004,r);
  // prominences
  vec3 q=vec3(dr.xy*4.,h*9.-t*.05);float lp=pow(sat(1.-abs(fbm(q*1.6+3.,5)-.47)*7.),2.)*ss(.52,.72,fbm(vec3(dr.xy*2.2,4.),3))*exp(-h*13.)*ss(0.,.012,h);col+=vec3(2.6,.55,.16)*lp*2.4;}
 // planet in transit, drawn to scale radius pl.z
 float d=length(p-pl.xy);float e=1.5/res.y;col*=ss(pl.z-e,pl.z+e,d);
 o=vec4(col*bright,1.);}'''
class Sun:
    def __init__(s,E): s.E=E; s.p=E.prog(SUN)
    def draw(s,t,dst,R=.8,stars=1.,pl=(9,9,.001),bright=1.): s.E.draw(s.p,dst,R=R,stars=stars,pl=pl,bright=bright,t=t)
