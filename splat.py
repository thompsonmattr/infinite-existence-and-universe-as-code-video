import numba as nb, numpy as np
@nb.njit(fastmath=True,nogil=True)
def splat(X,C,wt,R,ro,f,w,h,asp,acc,near,zf,focus,coc,maxr,fz):
    """X[n,3]; C[n,3] colours; perspective splat with depth of field; acc[h,w,3]"""
    hw=w*.5; hh=h*.5
    for i in range(X.shape[0]):
        x=X[i,0]-ro[0]; y=X[i,1]-ro[1]; z=X[i,2]-ro[2]
        c=R[2,0]*x+R[2,1]*y+R[2,2]*z
        if c<near: continue
        a=R[0,0]*x+R[0,1]*y+R[0,2]*z; b=R[1,0]*x+R[1,1]*y+R[1,2]*z
        s=f*hh/c; px=a*s+hw; py=b*s+hh
        if px<-maxr or py<-maxr or px>=w+maxr or py>=h+maxr: continue
        g=wt[i]*np.exp(-c*zf)
        if fz>0: g*=min(1.,(c-near)*fz)
        r=coc*abs(1/c-1/focus)*hh
        if r<.75:
            px-=.5; py-=.5; ix=int(np.floor(px)); iy=int(np.floor(py))
            if ix<0 or iy<0 or ix>=w-1 or iy>=h-1: continue
            fx=px-ix; fy=py-iy
            for (dx,dy,q) in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
                q*=g
                acc[iy+dy,ix+dx,0]+=C[i,0]*q; acc[iy+dy,ix+dx,1]+=C[i,1]*q; acc[iy+dy,ix+dx,2]+=C[i,2]*q
        else:
            r=min(r,maxr); q=g/(3.14159*r*r); r2=r*r
            for jy in range(max(0,int(py-r)),min(h,int(py+r)+2)):
                dy=jy+.5-py; 
                for jx in range(max(0,int(px-r)),min(w,int(px+r)+2)):
                    dx=jx+.5-px; d=dx*dx+dy*dy
                    e=(r2-d)/(r2*.35)
                    if e>0:
                        e=min(e,1.)*q
                        acc[jy,jx,0]+=C[i,0]*e; acc[jy,jx,1]+=C[i,1]*e; acc[jy,jx,2]+=C[i,2]*e
def look(ro,ta,roll=0.):
    w=np.asarray(ta,float)-ro; w/=np.linalg.norm(w); u=np.cross(w,[np.sin(roll),np.cos(roll),0.]); u/=np.linalg.norm(u); v=np.cross(u,w); return np.stack([u,v,w])
class Splatter:
    def __init__(s,E): s.E=E; s.acc=np.zeros((E.h,E.w,3),'f4'); s.t=E.ctx.texture((E.w,E.h),3,dtype='f4'); s.t.filter=(9729,9729); s.p=E.prog('uniform sampler2D a,bg;uniform float g,lg,bw;void main(){vec3 c=texture(a,uv).rgb*g;float l=max(c.r,max(c.g,c.b))+1e-9;c*=mix(1.,log(1.+l*lg)/(lg*l)*1.,step(1e-4,lg));o=vec4(c+texture(bg,uv).rgb*bw,1.);}')
    def clear(s): s.acc[:]=0
    def add(s,X,C,wt,R,ro,f=2.4,near=1e-6,zf=0.,focus=1.,coc=0.,maxr=30,fz=0.):
        splat(X,C,wt,R.astype('f8'),np.asarray(ro,'f8'),f,s.E.w,s.E.h,s.E.w/s.E.h,s.acc,near,zf,focus,coc,maxr,fz)
    def out(s,dst,gain=1.,lg=0.,bg=None,bw=1.):
        s.t.write(s.acc.tobytes()); s.E.draw(s.p,dst,{'a':s.t,'bg':bg if bg is not None else s.E.black},g=gain,lg=lg,bw=bw if bg is not None else 0.)
