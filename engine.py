import moderngl, numpy as np, os, struct
W,H=1920,1080
PRE='''#version 450
#define PI 3.14159265
in vec2 uv; layout(location=0) out vec4 o;
uniform float t; uniform float k; uniform vec2 res;
float sat(float x){return clamp(x,0.,1.);} vec3 sat(vec3 x){return clamp(x,0.,1.);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
uint hu(uvec3 q){q=q*uvec3(1597334673U,3812015801U,2798796415U);uint n=(q.x^q.y^q.z)*1597334673U;return n^(n>>15);}
float h31(ivec3 p){return float(hu(uvec3(p))&0xffffffU)/16777215.;}
float h21(vec2 p){return h31(ivec3(floor(p),7));} float h11(float p){return h31(ivec3(int(floor(p)),3,11));}
vec3 h33(ivec3 p){uint n=hu(uvec3(p));uvec3 u=uvec3(n,n*16807U,n*48271U);return vec3((u>>8)&0xffffU)/65535.;}
float ns(vec3 x){vec3 f=fract(x);ivec3 i=ivec3(floor(x));f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+ivec3(1,0,0)),f.x),mix(h31(i+ivec3(0,1,0)),h31(i+ivec3(1,1,0)),f.x),f.y),
 mix(mix(h31(i+ivec3(0,0,1)),h31(i+ivec3(1,0,1)),f.x),mix(h31(i+ivec3(0,1,1)),h31(i+ivec3(1,1,1)),f.x),f.y),f.z);}
const mat3 M3=mat3(0.,.8,.6,-.8,.36,-.48,-.6,-.48,.64);
float fbm(vec3 p,int n){float a=.5,s=0.;for(int i=0;i<n;i++){s+=a*ns(p);p=M3*p*2.02;a*=.5;}return s;}
vec2 sph(vec3 ro,vec3 rd,float r){float b=dot(ro,rd),c=dot(ro,ro)-r*r,d=b*b-c;if(d<0.)return vec2(1e9,-1e9);d=sqrt(d);return vec2(-b-d,-b+d);}
float dith(){vec2 p=gl_FragCoord.xy;return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))+t*7.31));}
vec3 bb(float T){ // blackbody-ish, T in kK
 float x=1./T;vec3 c=vec3(1.,.39*log(T*10.)-.63,T<1.9?0.:.543*log(T*10.-10.)-1.19);if(T>6.6){c.r=1.29*pow(T*10.-60.,-.1332);c.g=1.13*pow(T*10.-60.,-.0755);c.b=1.;}return pow(sat(c),vec3(2.2));}
mat3 cam(vec3 ro,vec3 ta,float r){vec3 w=normalize(ta-ro),u=normalize(cross(w,vec3(sin(r),cos(r),0.))),v=cross(u,w);return mat3(u,v,w);}
'''
VS='''#version 450
in vec2 p; out vec2 uv; void main(){uv=p*.5+.5;gl_Position=vec4(p,0,1);}'''
class Engine:
    def __init__(s,w=W,h=H):
        s.w,s.h=w,h
        s.ctx=moderngl.create_standalone_context(backend='egl',require=450)
        s.vb=s.ctx.buffer(struct.pack('8f',-1,-1,1,-1,-1,1,1,1)); s.progs={}; s.pool={}
        s.post=s.prog(POST); s.down=s.prog(DOWN); s.up=s.prog(UP); s.copy=s.prog('uniform sampler2D a;uniform float g;void main(){o=texture(a,uv)*g;}'); s.mix2=s.prog('uniform sampler2D a,b;uniform float wa,wb;void main(){o=texture(a,uv)*wa+texture(b,uv)*wb;}')
        s.hud=s.ctx.texture((w,h),4); s.black=s.ctx.texture((1,1),4,data=b'\0\0\0\0')
        from glyphs import atlas
        g=atlas(); s.glyph=s.ctx.texture((g.shape[1],g.shape[0]),1,g.tobytes()); s.glyph.build_mipmaps(); s.glyph.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
    def prog(s,fs,vs=None):
        if fs not in s.progs:
            p=s.ctx.program(vertex_shader=vs or VS,fragment_shader=PRE+fs); s.progs[fs]=(p,s.ctx.vertex_array(p,[(s.vb,'2f','p')]))
        return s.progs[fs]
    def fbo(s,name,sc=1.0,n=4,depth=False,dt='f2'):
        key=(name,sc,n,depth)
        if key not in s.pool:
            sz=(max(1,int(s.w*sc)),max(1,int(s.h*sc))); tx=s.ctx.texture(sz,n,dtype=dt); tx.filter=(moderngl.LINEAR,moderngl.LINEAR); tx.repeat_x=tx.repeat_y=False
            d=None
            if depth: d=s.ctx.depth_texture(sz); d.compare_func=''; d.filter=(moderngl.LINEAR,moderngl.LINEAR)
            s.pool[key]=s.ctx.framebuffer([tx],d)
        return s.pool[key]
    def draw(s,prog,fbo,tex={},blend=False,**u):
        p,va=prog; fbo.use(); s.ctx.disable(moderngl.DEPTH_TEST)
        if blend: s.ctx.enable(moderngl.BLEND); s.ctx.blend_func=moderngl.ONE,moderngl.ONE
        else: s.ctx.disable(moderngl.BLEND)
        u.setdefault('res',(fbo.width,fbo.height))
        for i,(n,x) in enumerate(tex.items()):
            if n in p: x.use(i); p[n]=i
        for n,v in u.items():
            if n in p:
                if isinstance(v,(bytes,np.ndarray)): p[n].write(v if isinstance(v,bytes) else v.astype('f4').tobytes())
                else: p[n]=v
        va.render(moderngl.TRIANGLE_STRIP)
    def tex(s,arr,mip=True,rep=False,dt=None):
        arr=np.ascontiguousarray(arr); n=1 if arr.ndim==2 else arr.shape[2]
        dt=dt or {'uint8':'f1','float16':'f2','float32':'f4'}[str(arr.dtype)]
        x=s.ctx.texture((arr.shape[1],arr.shape[0]),n,arr.tobytes(),dtype=dt,alignment=1); x.repeat_x=x.repeat_y=rep
        x.filter=(moderngl.LINEAR,moderngl.LINEAR)
        if mip: x.build_mipmaps(); x.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); x.anisotropy=4
        return x
    def finish(s,src,hud=None,t=0.,**u):
        """bloom + grade + bits + hud -> uint8 rgb"""
        mips=[s.fbo(f'b{i}',.5**(i+1)) for i in range(7)]; a=src
        for m in mips: s.draw(s.down,m,{'a':a},px=(1/a.width,1/a.height),first=float(a is src)); a=m.color_attachments[0]
        for i in range(5,-1,-1): s.draw(s.up,mips[i],{'a':mips[i+1].color_attachments[0]},blend=True,px=(1/mips[i+1].width,1/mips[i+1].height),g=[.95,1.,1.05,1.1,1.1,1.][i])
        if hud is not None: s.hud.write(np.ascontiguousarray(hud))
        else: s.hud.write(np.zeros((s.h,s.w,4),np.uint8))
        out=s.fbo('out',1.,3,dt='f1'); d=dict(bloom=.10,exposure=1.,bits=0.,cell=12.,sat_=1.,vig=1.,grain=1.,ca=1.,fade=1.); d.update(u)
        s.draw(s.post,out,{'a':src,'b':mips[0].color_attachments[0],'hud':s.hud,'gl':s.glyph,'lo':mips[2].color_attachments[0]},t=t,**d)
        return np.frombuffer(out.read(components=3),np.uint8).reshape(s.h,s.w,3)[::-1]
DOWN='''uniform sampler2D a;uniform vec2 px;uniform float first;
void main(){vec4 c=vec4(0);float w=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec4 q=texture(a,uv+vec2(x,y)*px*1.2);float g=(x==0?2.:1.)*(y==0?2.:1.);if(first>.5){q=min(q,vec4(60.));g/=1.+.25*max(q.r,max(q.g,q.b));}c+=q*g;w+=g;}o=c/w;}'''
UP='''uniform sampler2D a;uniform vec2 px;uniform float g;
void main(){vec4 c=vec4(0);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)c+=texture(a,uv+vec2(x,y)*px)*(x==0?2.:1.)*(y==0?2.:1.);o=c/16.*g;}'''
POST='''uniform sampler2D a,b,hud,gl,lo;uniform float bloom,exposure,bits,cell,sat_,vig,grain,ca,fade;
vec3 tm(vec3 x){ // filmic with highlight desaturation
 float l=dot(x,vec3(.2126,.7152,.0722));x=mix(x,vec3(l),sat((l-1.)*.09)*.6);
 x*=.82;return sat((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14));}
vec3 scene(vec2 q){vec2 d=(q-.5);vec3 c;if(ca>0.){vec2 e=d*dot(d,d)*.0045*ca;c=vec3(texture(a,q+e).r,texture(a,q).g,texture(a,q-e).b);}else c=texture(a,q).rgb;
 return mix(c,texture(b,q).rgb/4.2,bloom);}
void main(){vec2 asp=vec2(res.x/res.y,1.);vec2 d=(uv-.5)*asp;
 float v=1.-vig*.42*ss(.35,1.12,length(d));
 vec3 c=scene(uv)*exposure*v; vec3 g=tm(c);
 if(bits>0.){vec2 P=vec2(uv.x,1.-uv.y)*vec2(1920.,1080.);vec2 id=floor(P/cell),f=fract(P/cell);
  vec2 cu=(id+.5)*cell/vec2(1920.,1080.);cu.y=1.-cu.y; float lod=log2(max(cell,2.)*res.x/1920.);
  vec3 s=vec3(0);for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++)s+=texture(a,cu+vec2(i,j)*.33*cell/vec2(1920.,1080.)).rgb;s/=9.;s=mix(s,texture(b,cu).rgb/4.2,.12);
  vec3 q=tm(s*exposure*v*1.25);float l=pow(dot(q,vec3(.3,.6,.1)),.92);
  float th=h31(ivec3(id,int(floor(t*7.)+floor(h31(ivec3(id,5))*9.))))*.62+.14;float one=step(th,l);
  float cpx=cell*res.x/1920.;float gg=textureLod(gl,vec2((clamp(f.x,.02,.98)+one)*.5,f.y),clamp(log2(64./cpx),0.,5.)).r;gg=mix(.62*step(.12,min(f.x,f.y)),gg*1.25,ss(6.,10.,cpx));
  vec3 iq=q/max(max(q.r,max(q.g,q.b)),.05);float il=dot(iq,vec3(.2126,.7152,.0722));iq=max(vec3(0.),mix(vec3(il),iq,1.45));vec3 ink=mix(vec3(.93,.9,.84),iq,.80);
  vec3 cc=ink*gg*mix(.010+.60*l,.40+.92*l,one); float on=step(h31(ivec3(id,9)),bits*1.001); g=mix(g,cc,on);}
 float l=dot(g,vec3(.2126,.7152,.0722));g=mix(vec3(l),g,sat_);
 g=mix(g,g*g*(3.-2.*g),.18); g+=vec3(.0009,.0011,.0018)*(1.-l);
 g=pow(g,vec3(1./2.2))*1.;
 vec4 h=texture(hud,vec2(uv.x,1.-uv.y)); g=g*(1.-h.a)+h.rgb;
 float n=h31(ivec3(gl_FragCoord.xy,int(t*30.)))-h31(ivec3(gl_FragCoord.xy+99.,int(t*30.)+7)); g+=n*.011*grain*(1.-.5*l);
 o=vec4(g*fade,1.);}'''
