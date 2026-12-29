import json, numpy as np, math, os
from engine import Engine
from hud import *
from shots_a import *; from shots_b import *; from shots_c import *; from shots_d import *
TM={o['id']:o for o in json.load(open('build/timing.json'))}
A=lambda i:TM[i]['t0']; B=lambda i:TM[i]['t1']
END=B('h3')+16.6; FPS=30
CSS=float(os.environ.get('CSS','1.0'))
def win(t,a,b,fi=.6,fo=.6): return sm(a,a+fi,t)*(1-sm(b-fo,b,t))
def xl(a,b,x): return a*(b/a)**x   # exponential interpolation (constant zoom rate)
def sat(x): return min(1.,max(0.,x))
AZ,EL=.1186,.3526
class Film:
    def __init__(s,w=1920,h=1080,lazy=True): s.E=Engine(w,h); s.h=Hud(w,h); s.o={}; s.w,s.hh=w,h
    def g(s,n):
        if n not in s.o:
            E=s.E; s.o[n]={'cell':lambda:Cell(E),'earth':lambda:Earth(E),'sun':lambda:Sun(E),'gal':lambda:Galaxy(E),'web':lambda:Web(E),'bub':lambda:Bubbles(E,s.g('web')),'dna':lambda:DNA(E),'atom':lambda:Atom(E),'prot':lambda:Proton(E),'des':lambda:Desert(E),'foam':lambda:Foam(E),'can':lambda:Cantor(E),'man':lambda:Mandel(E,os.environ.get('MTAG','hi')),'life':lambda:Life(E),'bit':lambda:Bit(E),'hole':lambda:Hole(E),'holo':lambda:Holo(E,s.g('web')),'code':lambda:Code(E),'iris':lambda:Iris(E,s.g('web'))}[n]()
        return s.o[n]
    def layers(s,t,run):
        """-> [(weight, supersample, fn(dst))], post dict"""
        L=[]; P={}; g=s.g; add=lambda w,fn,ss=1.: run(w,ss,fn) if w>.002 else None
        # --- egg
        a1,a2,a3,a4,a6,a8,a9,a10,a11,a12,a13,a14,a15=[A('a%d'%i) for i in (1,2,3,4,6,8,9,10,11,12,13,14,15)]
        x2=a2-.35
        if t<x2+.9:
            d=lerp(2.05,4.75,ease((t-.2)/11.)) if t<13 else 4.75-.25*sm(13,A('o7'),t)
            z=sm(B('a1')-.7,x2+.9,t); d=xl(d,60.,z**1.6)
            ti=win(t,B('o7')+.55,a1+.3,1.2,.8); op=.015+.16*sm(5,30,t)
            add(1-sm(x2+.1,x2+.85,t),lambda f:g('cell').draw(t,f,dist=d,yaw=.25+.035*t,open_=op,lit=sm(.3,3.2,t)*(1-.62*ti),corona=1.),CSS)
        # --- Earth
        if x2-.1<t<a3+.6:
            R=xl(6.5,.72,ease((t-x2+.1)/1.7)) if t<x2+1.7 else .72*xl(1,.80,sat((t-x2-1.7)/2.0)); z=sm(a3-.95,a3+.5,t); R=xl(R,.0064,z**1.5)
            add(sm(x2,x2+.75,t)*(1-sm(a3+.0,a3+.45,t)),lambda f:g('earth').draw(t,f,R=R,yaw=-1.35+.05*(t-a2),tilt=.42,sunA=.42,stars=sm(3.,.9,R) if 0 else 1-sm(.9,2.5,R)),1.5)
        # --- Sun
        if a3-.75<t<a4+.4:
            u=(t-a3+.75); R=xl(9.,.70,ease(u/2.0)) if u<2 else .70*xl(1,.86,sat((u-2)/2.)); z=sm(a4-1.05,a4+.3,t); R=xl(R,.004,z**1.7)
            add(sm(a3-.7,a3+.25,t)*(1-sm(a4-.05,a4+.35,t)),lambda f:g('sun').draw(t,f,R=R,stars=1-sm(.9,2.5,R),pl=((-.46+.10*u)*R/.7*1.,.16*R/.7,R*.00917)),1.)
        # --- galaxy
        if a4-.6<t<a6+1.3:
            u=sat((t-a4+.6)/4.8); q=ease(u); d=xl(.006,2.15,q) if u<1 else 2.15+.10*(t-a4-4.2); z=sm(a6-.5,a6+1.25,t); d=xl(d,60.,z**1.7); f_=1-ease((u-.15)/.85)
            add(sm(a4-.55,a4+.35,t)*(1-sm(a6+.35,a6+1.2,t)),lambda f:g('gal').draw(t,f,dist=d,inc=lerp(.62,1.02,ease((t-a4)/9.)),az=.25+.055*(t-a4),ta=g('gal').sun*f_,rotg=-.022*max(0,t-a4)))
        # --- web, then the wall of light behind it
        fl=a9+4.9   # flash: we pass through the wall
        if a6+.1<t<fl+.35:
            u=sat((t-a6-.1)/6.2); d=xl(1.6,66.,1-(1-u)**1.8); d=d*(1+.012*max(0,t-a6-6)); w=sm(a8-.1,a8+3.4,t); pre=sm(fl-2.2,fl,t)
            add(sm(a6+.15,a6+1.1,t)*(1-sm(fl,fl+.3,t)),lambda f:g('web').draw(t,f,dist=d,el=.32+.012*(t-a6),az=.15+.026*(t-a6),cmb=w*(.80+1.1*pre),gain=1.-.72*w,f=1.8+1.2*pre**2))
            P['exposure']=1+2.2*sm(fl-.55,fl+.05,t)
        # --- the observable universe from outside, flat space, endless repetition
        b1=A('b1'); rv=b1+.55
        if fl<=t<rv+.45:
            u=t-fl; d=xl(.36,1.12,1-(1-sat(u/2.6))**2.4); d+=.02*max(0,u-2.6); o=sm(a12-.1,a12+2.6,t); d=xl(d,2.3,ease((t-a11+.2)/4.)) if t>a11-.2 else d
            if t>a12: d=lerp(2.3,7.3,ease((t-a12)/(a14-a12+3.)))
            tw=win(t,a14+1.8,b1+.4,1.4,.5); z=sm(b1+.05,rv+.35,t); d=xl(d,.30,z**2)
            el=lerp(.12,EL,ease((t-a10)/5.)); gr=win(t,a11-.1,a14+2.5,2.2,3.)
            s._bub=(d,el); add(1-sm(rv,rv+.4,t),lambda f:g('bub').draw(t,f,dist=d,az=AZ-.10*(1-ease((t-fl)/10)),el=el,others=o,grid=gr,twin=tw,amt=1.),1.5)
            P['exposure']=1+3.4*math.exp(-u*3.2)+0.
        # --- the way back: everything again, fast
        w4=.52
        if rv<t<rv+3.3:
            u=t-rv; seg=lambda i:sat((u-i*w4+.12)/(w4+.24)); W=lambda i:sm(i*w4-.12,i*w4+.12,u)*(1-sm((i+1)*w4-.12,(i+1)*w4+.12,u))
            if W(0)>.002: add(W(0),lambda f:g('web').draw(t,f,dist=xl(64,2.5,seg(0)**1.5),az=.6,cmb=0.))
            if W(1)>.002: add(W(1),lambda f:g('gal').draw(t,f,dist=xl(5.,.01,seg(1)**1.4),inc=1.0,az=.8,ta=g('gal').sun*ease(seg(1)*1.6)))
            if W(2)>.002: add(W(2),lambda f:g('sun').draw(t,f,R=xl(.02,7.,seg(2)**1.2),stars=1.))
            if W(3)>.002: add(W(3),lambda f:g('earth').draw(t,f,R=xl(.01,8.,seg(3)**1.2),yaw=-1.2,tilt=.42,sunA=.6,stars=1.))
        c0=rv+4*w4; b2=A('b2')
        if c0-.15<t<b2-.0:
            u=(t-c0+.15); T_=b2-c0+.0; d=xl(60.,1.55,1-(1-sat(u/(T_*.62)))**2.2); v=sm(T_*.55,T_*1.05,u); d=xl(d,.36,v**1.5); P['exposure']=1.-.25*v
            add(sm(c0-.12,c0+.14,t)*(1-sm(b2-.65,b2-.05,t)),lambda f:g('cell').draw(t,f,dist=d,yaw=.9+.3*u,open_=.12,corona=1-sm(3.,1.6,d) if 0 else sm(1.35,2.1,d)),1.)
        # --- DNA
        b5=A('b5'); b7=A('b7'); b9=A('b9')
        if b2-.7<t<b5+.35:
            u=(t-b2+.7)/(b5-b2+.6); z0=-215+300*u*.55
            hd=g('dna'); e=ease((t-b5+1.9)/2.0); base_ta=np.array([0,0,z0+42]); ro=np.array([lerp(52,40,u)*math.cos(.25+u*1.15),lerp(38,20,u)*math.sin(.35+u*1.0)+4,z0])
            at=s.atom_target(z0+36); dirv=ro-at; dn=np.linalg.norm(dirv); ta=base_ta*(1-ease(e*1.5))+at*ease(e*1.5); ro=at+dirv/dn*xl(dn,3.6,e**1.3) if e>0 else ro
            add(sm(b2-.65,b2+.1,t)*(1-sm(b5-.18,b5+.33,t)),lambda f:hd.draw(t,f,ro=ro,ta=ta,ap=1.5*min(1.,float(np.linalg.norm(ro-ta))/60.),fog=.0085,f=2.,expo=.92))
        # --- atom
        if b5-.25<t<b7+.35:
            u=t-b5; k=u/1.75; w=[0]*6; seq=[5,4,3,1,2,0]; i=int(np.clip(math.floor(k),0,4)); f_=sm(.55,1.,k-i); w[seq[i]]+=1-f_; w[seq[min(i+1,5)]]+=f_
            z=sm(b7-1.5,b7+.25,t); d=xl(lerp(2.5,3.0,sat(u/6)),.02,z**1.8)
            add(sm(b5-.2,b5+.45,t)*(1-sm(b7-.05,b7+.33,t)),lambda f:g('atom').draw(t,f,w=w,dist=d,az=.3+.17*u,el=.28+.05*math.sin(u*.5),nuc=1+6*z,gain=1.1*(1-.75*sm(.4,1.,z))))
        # --- proton
        if b7-.1<t<b9+1.2:
            u=t-b7; d=xl(40.,2.9,1-(1-sat((u+.1)/1.5))**2.2); d-=.03*max(0,u-1.4); z=sm(b9-.35,b9+1.15,t); d=xl(d,.55,z**1.5)
            add(sm(b7-.05,b7+.4,t)*(1-sm(b9+.25,b9+1.15,t)),lambda f:g('prot').draw(t,f,dist=d,az=.12*u,el=.25))
        # --- empty scales
        b11=A('b11'); b12=A('b12'); b13=A('b13'); b14=A('b14'); c1=A('c1')
        if b9+.4<t<b11+.4: add(win(t,b9+.5,b11+.35,1.1,.8),lambda f:g('des').draw(t,f,z=s.desz(t)))
        # --- foam
        c1m=c1+1.2
        if b11-.5<t<c1m:
            u=t-b11; hit=b12+5.35; bm=sm(b12+1.9,hit,t); fz=math.exp(-max(0,t-hit)*3.4)*(1. if t>hit else 0); bh=.36*ease((t-hit)/1.1)*(1-ease((t-b13+.75)/.8)); v=0.
            if b13+.1<t<b14-.05: v=[7,10,15,22][min(3,int((t-b13-.1)/((b14-b13-.15)/4)))]
            z=.6+.16*u+(1.4*max(0,t-b14)**1.6)
            add(sm(b11-.45,b11+.7,t)*(1-sm(c1-.35,c1m,t)),lambda f:g('foam').draw(t,f,z=z,vox=float(v),bh=bh,beam=bm if t<hit+.1 else 0.,flash=fz,roll=.05*u),1.25)
        # --- Cantor
        c2=A('c2'); c3=A('c3'); c4=A('c4'); d1=A('d1'); ms=c2+5.1
        if ms-.2<t<d1+2.2:
            d,az,el=s.cancam(t); on=sm(ms,ms+1.6,t); add(sm(ms-.1,ms+.9,t)*(1-sm(d1+.3,d1+2.1,t)),lambda f:g('can').draw(t,f,dist=d,az=az,el=el,ta=(0,s.canty(t),0),plane=on,air=on,glow=.35+.65*on),1.)
        # --- Mandelbrot
        d2=A('d2'); d3=A('d3'); d6=A('d6')
        if d3-1.<t<d6+.5:
            q=s.manz(t); add(sm(d3-.8,d3+.8,t)*(1-sm(d6-.25,d6+.45,t)),lambda f:g('man').draw(t,f,scale=q,rot=.05*(t-d3)))
        # --- Life
        d7=A('d7'); e1=A('e1')
        if d6-.3<t<e1+.2:
            u=t-d6; now=70+u*13.; tl=ease((t-d7+2.2)/5.5); d=lerp(118,205,tl)+18*sm(d7+2,e1,t)
            add(sm(d6-.2,d6+.6,t)*(1-sm(e1-.6,e1+.15,t)),lambda f:g('life').draw(t,f,now=now,dist=d,el=lerp(1.5,.38,tl),az=.0+.95*tl+.02*u,depth=lerp(7,250,tl**1.5),gridl=1-tl,ta=np.array([88,now*.34-lerp(0,26,tl),88])),2.)
        # --- one bit
        e2=A('e2'); e3=A('e3'); er=e2+2.0
        if e1<t<e3+.2: add(win(t,e1,e3+.15,.8,.9),lambda f:g('bit').draw(t,f,er=t-er,zero=sm(er+1.6,er+3.4,t),dist=3.5-.04*(t-e1),az=.18*math.sin((t-e1)*.35),appear=sm(e1,e1+2.,t)))
        # --- black hole
        e4=A('e4'); e5=A('e5')
        if e3-.5<t<e5+.7:
            u=(t-e3+.5)/(e5-e3+.5); d=xl(26.,6.4,ease(u*1.25)); d=xl(d,2.6,sm(e5-1.4,e5+.6,t)**1.4); tl=sm(e3+4.2,e3+8.,t)
            add(sm(e3-.45,e3+.7,t)*(1-sm(e5-.05,e5+.65,t)),lambda f:g('hole').draw(t,f,dist=d,el=lerp(.10,.24,u),az=.06*(t-e3),tiles=tl,disk=1-.35*tl,f=2.,roll=.12*(1-u),scale=.8,stars=.45),1.)
            P['exposure']=1-.38*sm(12,7,d)
        # --- hologram
        e6=A('e6')
        if e5-.1<t<e6+.3: u=t-e5; add(sm(e5+.0,e5+.8,t)*(1-sm(e6-.5,e6+.25,t)),lambda f:g('holo').draw(t,f,lift=sat((u-1.9)/4.8),dist=lerp(2.0,3.1,ease(u/6.)),el=lerp(1.05,.30,ease(u/7.5)),az=.35+.07*u),1.)
        # --- pentagon code
        e7=A('e7'); e8=A('e8'); f1=A('f1')
        if e6-.4<t<e8+.2:
            u=t-e6; q=ease((t-e6-4.8)/2.2); mv=(.62*(1-q)*math.cos(.4+.32*u),.62*(1-q)*math.sin(.4+.32*u)); er_=.78*sm(e6+6.9,e6+8.2,t)*(1-sm(e6+10.3,e6+11.6,t))
            add(sm(e6-.35,e6+.7,t)*(1-sm(e7+.9,e8-.1,t)),lambda f:g('code').draw(t,f,mv=mv,er=er_,era=.75,spin=.05*u,scale=lerp(1.02,.86,ease(u/5.))),1.5)
            b=sm(e6+11.2,e7+1.6,t); 
            if b>0: P.update(bits=b,cell=16.)
        # --- the world, printed in bits
        f2=A('f2'); f3=A('f3'); g1=A('g1'); g2=A('g2'); g3=A('g3'); g4=A('g4'); h1=A('h1')
        if e8+1.2<t<g1-.1: P.update(bits=1.,cell=16.,exposure=1.15 if f2-.2<t<f3-.2 else 2.0)
        if f1-.35<t<f2-.1: add(win(t,f1-.3,f2-.1,.35,.2),lambda f:g('atom').draw(t,f,w=(1,0,0,0,0,0),dist=2.2,az=.4*(t-f1),el=.25,gain=2.2))
        if f2-.3<t<f3-.1: add(win(t,f2-.3,f3-.1,.2,.2),lambda f:g('gal').draw(t,f,dist=2.0-.1*(t-f2),inc=.85,az=.3,rotg=-.35*(t-f2)))
        if f3-.3<t<g1-.1: u=t-f3; now=230+u*22; add(win(t,f3-.3,g1-.15,.2,.7),lambda f:g('life').draw(t,f,now=now,dist=190,el=.70,az=.7+.05*u,depth=190,ta=np.array([88,now*.34-14,88])),1.)
        # --- looking for pixels
        if g1-.5<t<g3+.1:
            u=t-g1; cs=[40.,20.,10.,5.,2.5][int(np.clip((t-g1-1.4)/(g2+.4-g1)*4,0,4))]; bt=1-sm(g2+1.5,g2+2.6,t); P.update(bits=bt,cell=cs,exposure=lerp(1.0,1.35,bt)); R=xl(.86,1.75,ease((t-g1)/9.8))
            add(win(t,g1-.4,g3+.0,.9,.8),lambda f:g('earth').draw(t,f,R=R,yaw=2.35+.035*u,tilt=.30,sunA=.40,stars=1.),1.5)
        # --- and out of them came...
        if g4-.2<t<g4+1.55: u=t-g4; add(win(t,g4-.2,g4+1.5,.45,.35),lambda f:g('gal').draw(t,f,dist=xl(1.15,1.35,u/1.5),inc=.80,az=1.1+.10*u,ta=(.05,0,.05)))
        if g4+1.1<t<g4+2.6: u=t-g4-1.1; add(win(t,g4+1.15,g4+2.55,.35,.35),lambda f:g('earth').draw(t,f,R=2.7,yaw=.42+.03*u,tilt=.12,sunA=1.05,stars=0.,off=(-.9,-1.35)),1.5)
        # --- the egg divides
        h2=A('h2'); h3=A('h3'); ir=B('h3')-1.35
        if g4+2.15<t<ir+.6:
            u=t-g4-2.2; dv=0.; ts=[h1+2.7,h2+.3,h2+1.75,h2+3.1]; 
            for q in ts: dv+=ease((t-q)/1.25)
            z=sm(ir-1.0,ir+.55,t); d=xl(lerp(4.1,4.9,ease(u/9)),1.0,z**1.6)
            add(sm(g4+2.2,g4+2.65,t)*(1-sm(ir-.05,ir+.55,t)),lambda f:g('cell').draw(t,f,dist=d,yaw=.4+.10*u,g=min(dv,3.999),corona=1-sm(h1+.2,h1+2.6,t),open_=.10+.8*sm(h1,h1+2.6,t)),CSS)
        # --- the eye
        if ir-.05<t<END:
            u=t-ir; z=ease((u-3.4)/4.6); R=xl(xl(3.6,2.15,1-(1-sat(u/2.6))**2.),18.,z); pp=lerp(.46,.33,sm(.1,1.3,u))+.10*sm(2.0,4.2,u)+.006*math.sin(u*4.); 
            add(sm(ir,ir+.6,t),lambda f:g('iris').draw(t,f,R=R,pup=pp,refl=sm(1.8,4.6,u)*1.0,wd=lerp(74,40,ease((u-1.8)/13.)))); tt=B('h3')+7.2; P['exposure']=1-.72*sm(tt-1.2,tt+.4,t)-.18*sm(tt+3.6,tt+4.6,t)
        P['fade']=(1-sm(END-1.6,END-.2,t))
        return P
    def atom_target(s,z):
        if not hasattr(s,'_at'):
            P,Q,C=helix(s.g('dna').n0); P=P-[0,0,s.g('dna').len/2]; k=np.hypot(P[:,0],P[:,1])>8.6; k&=P[:,0]>5; k&=P[:,1]>2; s._at=P[k]
        if not hasattr(s,'_ats'): zt=-215+300*.55*.93+36; i=np.argmin(np.abs(s._at[:,2]-zt)); s._ats=s._at[i].astype(float)
        return s._ats
    def desz(s,t): return 18*ease((t-A('b9')-1.2)/(A('b11')-A('b9')-1.0))
    def cancam(s,t):
        c2,c3,c4,d1=A('c2'),A('c3'),A('c4'),A('d1'); ms=c2+5.1; u=ease((t-ms)/3.6); v=ease((t-c4+.4)/6.5)
        return lerp(lerp(4.6,8.2,u),19.,v),.35+.045*(t-ms),lerp(lerp(.06,.36,u),.62,v)
    def canty(s,t): return lerp(1.,.75,ease((t-A('c2')-5.1)/3.6))
    def manz(s,t): d3=A('d3'); T0=d3+2.0; T1=A('d6')+.45; u=sat((t-T0)/(T1-T0)); r=.12; v=(u*u/(2*r) if u<r else u-r/2)/(1-r/2); return 1.32*math.exp(-v*math.log(1.32/2.2e-11))
    # ------------------------------------------------ typography
    def ruler_e(s,t):
        K=[(A('o7')-.1,-4),(A('a1')+.5,-4),(A('a2')+.6,7),(A('a3')-.6,7),(A('a3')+.6,9),(A('a4')-.6,9),(A('a4')+4.,21),(A('a6')-.2,21),(A('a6')+5,24.4),(A('a8')-.2,24.4),(A('a8')+2.2,26),(A('b1')+.4,27),(A('b1')+2.75,-4),(A('b1')+3.4,-4),(A('b2')+.2,-9),(A('b5')-1.2,-9),(A('b5')+.4,-10),(A('b7')-1.2,-10),(A('b7')+.6,-15),(A('b9')-.2,-15),(B('b9')-.6,-19),(B('b9')+.4,-19),(A('b11')+.3,-35),(999,-35)]
        for (a,x),(b,y) in zip(K,K[1:]):
            if a<=t<b: return lerp(x,y,ease((t-a)/(b-a)))
        return -4
    def hud(s,t):
        h=s.h; h.begin(); f=h.font; W=1920; g=s.g
        # opening ruler: ends, then meet in the middle
        o1,o2,o4,o5,o6,o7,a1=[A(x) for x in ('o1','o2','o4','o5','o6','o7','a1')]
        if t<a1+.4:
            sz=win(t,o2+.2,o2+4.2,.6,.6); h.line(960-150,905,960+150,905,sz*.9,BONE,1.6); h.line(810,897,810,913,sz*.9); h.line(1110,897,1110,913,sz*.9); h.text([("0.1 millimeter",f(0,40),0)],960,962,sz,BONE,'c')
            ap=sm(o4,o4+1.,t); 
            if ap>0:
                aa=ap; h.ruler(-4,aa,num=False,mark=0,ends=0)
                p=ease((t-o6)/(o7-o6+.1)); 
                for sg,on,e0,lab,num in ((-1,o4+.3,-35,"Planck length","−35"),(1,o5+.2,27,"observable universe","27")):
                    q=sm(on,on+.8,t); x=lerp(h.rx(e0),h.rx(-4),p); h.line(x,h.Y-30,x,h.Y+9,q*(1-sm(o7,o7+.4,t)),AMB,2.4)
                    fo=q*(1-sm(o6+.6,o6+1.8,t)); runs=[("10",f(0,54),0,2),(num,f(0,33),-21,10),("m",f(0,36,True),0)]; h.text(runs,h.rx(e0),h.Y-48,fo,BONE,'c'); h.text([(lab,f(0,36,True),0)],h.rx(e0),h.Y-108,fo,BONE,'c')
                h.ruler(-4,sm(o7-.05,o7+.35,t)*(1-sm(a1-.2,a1+.4,t)*0),ends=0,num=True,name='')
            ti=win(t,B('o7')+.75,a1+.25,1.1,.7); k=sat((t-B('o7')-.75)/5)
            if ti>0:
                s1,s2=f(0,132),f(0,132,True); h.text([("The Middle ",s1,0),("of",s2,0),(" Everything",s1,0)],960,540+38,ti,BONE,'c',.5,blur=10*(1-sm(B('o7')+.75,B('o7')+1.9,t)))
        # travelling ruler
        NM=[(a1+.4,A('a2')-.3,''),(A('a2')+.2,A('a3')-.4,'a planet'),(A('a3')+.3,A('a4')-.3,'a star'),(A('a4')+2.6,A('a6')-.1,'the Milky Way'),(A('a7')-.1,A('a8')-.1,'the cosmic web'),(A('a8')+1.8,A('a9')+4.6,'the oldest light'),(A('a10')-.2,A('a11')+.2,'the observable universe'),(A('b2')+.1,A('b5')-.5,'DNA'),(A('b5')+.3,A('b7')-.5,'an atom'),(A('b7')+.7,A('b9')-.1,'a proton'),(A('b11')+.2,A('b13')-.5,'the Planck length')]
        r1=win(t,a1+.399,A('a11')+.3,.001,.6)+win(t,A('b1')+.6,A('b13')-.2,.5,.6)
        if r1>0:
            nm,na='',0
            for a,b,n in NM:
                w=win(t,a,b,.5,.35)
                if w>na: nm,na=n,w
            e=s.ruler_e(t); lv=int(np.clip((-e-15)/20*6.99,0,6)) if t>A('b1') and e<-15 else 0
            des=win(t,B('b9')-.5,A('b11')+.2,.4,.4); h.ruler(e,r1,name=nm if na>0 else '',na=na,lv=lv,num=des<.5,ends=sm(a1+.4,a1+1.1,t))
            if des>0:  # the count falls through the center of the rings
                n=f(lv,150); u=f(lv,92); h.text([("10",n,0,4),(f"−{abs(int(round(e)))}",u,-58,0)],960,590,des,BONE,'c')
        # Earth against the Sun
        L=lambda a,b,lines,fi=.6,fo=.5,**k: h.cite(lines,win(t,a,b,fi,fo),**k)
        a3=A('a3'); u=t-a3+.75
        if a3+1.0<t<A('a4')-.5: R=.70*xl(1,.86,sat((u-2)/2.)) if u>2 else .7; x=960+(-.46+.10*u)*R/.7*540; y=540-.16*R/.7*540; w=win(t,a3+1.1,A('a4')-.6,.4,.4); h.circle(x,y,13,w*.9,BONE,1.6); h.line(x-10,y-9,x-250,y-190,w*.8,BONE,1.4); h.text([("Earth, to scale",f(0,38,True),0)],x-262,y-186,w,BONE,'r')
        a5=A('a5'); w=win(t,a5+1.3,B('a5')+.3,.5,.5)
        if w>0 and s.o.get('gal'):
            u=t-A('a4'); d=2.15+.10*(t-A('a4')-4.2); inc=lerp(.62,1.02,ease(u/9.)); az=.25+.055*u; ro=d*np.array([np.cos(inc)*np.sin(az),np.sin(inc),np.cos(inc)*np.cos(az)]); q=-.022*u; c,k=np.cos(q),np.sin(q); S=g('gal').sun; P=np.array([S[0]*c+S[2]*k,0,-S[0]*k+S[2]*c]); (x,y),_=project(P,ro,look(ro,(0,0,0)),2.2,16/9); x*=1920; y*=1080
            h.circle(x,y,15,w,BONE,1.8); h.line(x+12,y-10,x+92,y-74,w*.8,BONE,1.4); h.text([("the Sun",f(0,36,True),0)],x+100,y-78,w)
        L(A('a7')-.2,A('a8')-.2,["Gravity simulation: 16.7 million particles of dark matter"])
        L(A('a9')+.3,A('a9')+4.6,["Cosmic microwave background","13.8 billion years old"],k=.68)
        # flat triangle: angles add to 180
        a11=A('a11'); w=win(t,a11+1.2,A('a12')+1.4,.8,.7)
        if w>0 and hasattr(s,'_bub'):
            d,el=s._bub; az=AZ-.10*(1-ease((t-(A('a9')+4.9))/10)); ro=d*np.array([np.cos(el)*np.sin(az),np.sin(el),np.cos(el)*np.cos(az)]); R=look(ro,(0,0,0)); T3=[np.array([.62*math.sin(q),0,.62*math.cos(q)]) for q in (.2,.2+2.094,.2+4.189)]; Q=[project(p,ro,R,1.8,16/9)[0]*[1920,1080] for p in T3]
            gr=sat((t-a11-1.2)/1.6); pts=[Q[0]]; 
            for i in range(3):
                q=sat(gr*3-i)
                if q>0: pts.append(Q[i]+(Q[(i+1)%3]-Q[i])*q)
            h.path([tuple(p) for p in pts],w,AMB,2.6,glow=8.)
            for i in range(3):
                q=win(t,a11+1.7+.5*i,A('a12')+1.4,.5,.7); v=Q[i]-np.array([960,540]); v=v/np.linalg.norm(v); h.text([("60°",f(0,46),0)],Q[i][0]+v[0]*62,Q[i][1]+v[1]*44+14,q,BONE,'c')
            h.cite(["Planck Collaboration, 2018","curvature = 0.0007 ± 0.0019","60° + 60° + 60° = 180°: space is flat"],w)
        L(A('a13')+.4,A('a14')-.2,["Max Tegmark, 2003","the “Level I” multiverse, if space is infinite"])
        a14,a15=A('a14'),A('a15'); w=win(t,a14+2.2,A('b1')+.05,.7,.5)
        if w>0 and hasattr(s,'_bub'):
            d,el=s._bub; ro=d*np.array([np.cos(el)*np.sin(AZ),np.sin(el),np.cos(el)*np.cos(AZ)]); R=look(ro,(0,0,0)); (p0,_),(p1,z1)=project((0,0,0),ro,R,1.8,16/9),project((1.928,1.981,3.949),ro,R,1.8,16/9); p0=p0*[1920,1080]; p1=p1*[1920,1080]; r1=.27*1.8/z1*540; r0=.27*1.8/d*540; v=(p1-p0)/np.linalg.norm(p1-p0); a_=p0+v*(r0+10); b_=p1-v*(r1+12); q=ease((t-a14-2.4)/2.2)
            h.circle(*p0,r0+8,w,AMB,2.2); h.line(*a_,*(a_+(b_-a_)*q),w,AMB,2.4); h.circle(*p1,r1+10,w*sm(a14+4.3,a14+4.8,t),AMB,2.4); h.text([("you",f(0,46,True),0)],p0[0]-r0-24,p0[1]+14,w,BONE,'r'); h.text([("also you",f(0,46,True),0)],p1[0]+r1+26,p1[1]+14,w*sm(a14+4.3,a14+4.8,t),BONE,'l')
        w=win(t,a15,A('b1')-.1,.5,.6)
        if w>0:
            g_=skia.GradientShader.MakeLinear([skia.Point(0,560),skia.Point(0,1080)],[col((0,0,0),0),col((0,0,0),.86*w)]); h.c.drawRect(skia.Rect.MakeXYWH(0,560,1920,520),skia.Paint(Shader=g_))
            q=[sm(a15+.0,a15+.4,t),sm(a15+1.0,a15+1.4,t),sm(a15+2.0,a15+2.4,t)]; x,y=610,985
            h.text([("10",f(0,300),0)],x,y,w*q[0],BONE,'l'); h.text([("10",f(0,190),0)],x+306,y-128,w*q[1],BONE,'l'); h.text([("29",f(0,120),0)],x+504,y-232,w*q[2],AMB,'l'); h.text([("meters",f(0,72,True),0)],x+440,y,w*q[2],BONE,'l')
        # DNA letters
        b2,b3,b5=A('b2'),A('b3'),A('b5')
        def letters(a,b,y,rate=9.,size=40,c_=None):
            w=win(t,a,b,.6,.5)
            if w<=0: return
            n=int((t-a)*rate); m=34; C=dict(A=(255,186,84),T=(255,104,64),G=(84,206,190),C=(120,170,255)); fo=f('mono',size); st=max(0,n-m); cw=fo.measureText('A')*1.12; x0=960-m*cw/2
            for i in range(st,n): ch=SEQ[i%len(SEQ)]; fr=min(1,(n-i)/3); h.text([(ch,fo,0)],x0+(i-st)*cw,y,w*(.35+.65*fr)*min(1,(i-st+1)/4 if n>m else 1),C[ch],'l',.8)
        letters(b3-.2,b5-.6,196); L(b3+.4,b5-.6,["Opening letters of the human gene for hemoglobin (HBB)"])
        L(A('b6')-.2,A('b7')-.8,["Hydrogen: real solutions of the Schrödinger equation"])
        L(A('b8')-.1,A('b9')-.2,["Three quarks, bound by gluons","about 99% of the mass is energy"])
        L(A('b9')+1.4,B('b9')+.5,["Large Hadron Collider","the smallest scale ever probed"])
        w=win(t,A('b13')+.1,A('b14')-.05,.2,.15); h.text([("grains?",f(6,120,False),0)],960,575,w,BONE,'c',.8); w=win(t,A('b14')+.1,A('c1')+.4,.5,.6); h.text([("or forever?",f(0,120,True),0)],960,575,w,BONE,'c',.8)
        # Cantor: one inch becomes a circle becomes a sphere
        c2,c3,c4,d1=A('c2'),A('c3'),A('c4'),A('d1'); ms=c2+5.1
        if A('c1')+1.0<t<ms+.9:
            w=win(t,A('c1')+1.1,ms+.8,.5,.7); bn=ease((t-c2-3.5)/1.55); d,az,el=s.cancam(ms); ro,R=g('can').cam(d,az,el,(0,1,0)); rad=1/np.sqrt(d*d-1)*2.0*540; n=160; Lg=2*math.pi*rad*lerp(.62,1,bn)*max(.002,ease((t-A('c1')-1.2)/3.2)); th=2*math.pi*bn; pts=[]
            for i in range(n+1):
                q=(i/n-.5)
                if th<1e-3: pts.append((960+q*Lg,540))
                else: rr=Lg/th; pts.append((960+rr*math.sin(q*th),540+rad*bn-rr*(1-math.cos(q*th))*1.+0))
            pts=[(x,1080-y) for x,y in pts] if 0 else pts
            h.path(pts,w,BONE,2.6,glow=10.); q=w*(1-sm(c2+3.2,c2+3.9,t)); X=Lg/2; h.line(960-X,526,960-X,554,q); h.line(960+X,526,960+X,554,q); h.text([("one inch",f(3,46,True),0)],960,612,q,BONE,'c')
        L(c2+.6,c2+5.0,["Georg Cantor, 1874–1878"])
        w=win(t,c3-.1,c4+3.9,.7,.8)
        if w>0:
            d,az,el=s.cancam(t); ro,R=g('can').cam(d,az,el,(0,s.canty(t),0)); N=np.array([0,2.,0]); u=t-c3
            for j,(ph,sp,col_) in enumerate(((.9,.42,AMB),(-.55,.36,ICE),(2.5,.30,BONE))):
                rr=2.0*math.exp(sp*.62*max(0,u-.35*j))+.4; ph+=az+.05*u; Pp=np.array([rr*math.sin(ph),0,rr*math.cos(ph)]); k=4/(rr*rr+4); Sp=N+(Pp-N)*k; (a_,z1),(b_,z2),(n_,z3)=[project(q,ro,R,2.,16/9) for q in (Sp,Pp,N)]
                if min(z1,z2)<.3: continue
                a_,b_,n_=[q*[1920,1080] for q in (a_,b_,n_)]; ww=w*sm(c3+.35*j-.1,c3+.35*j+.4,t); h.line(*n_,*b_,ww*.9,col_,2.8); 
                for q in (a_,b_): h.circle(*q,8,ww,col_,1,True); h.circle(*q,17,ww*.8,col_,2)
            h.cite(["Every point on the sphere has exactly one partner on the plane","stereographic projection"],w)
        # the single line
        d2,d3,d6=A('d2'),A('d3'),A('d6'); de=B('d2')-.75
        full=["z","→","z² + c"]; w=win(t,de,A('d5')+2.0,.05,.8)
        if w>0:
            n=int(sat((t-de)/1.0)*9.99); mv=ease((t-d3+.6)/1.4); sz=lerp(190,64,mv); y=lerp(600,130,mv); mt=r"$z\;\rightarrow\;z^2+c$"; h.edge(w*mv); h.eqn(mt,960,y,sz*1.0,w*sm(de,de+.35,t),BONE)
        w=win(t,A('d4')-.4,d6+.1,.6,.5)
        if w>0: z=1.32/s.manz(t); ex=int(math.floor(math.log10(max(z,1.)))); h.edge(w,False); h.text([("magnified ",f(3,40,True),0),("10",f(3,46),0,2),(str(ex),f(3,30),-18,8),("times",f(3,40,True),0)],960,1010,w,BONE,'c',.9)
        w=win(t,A('d6')+2.6,A('d7')+.6,.6,.5); h.cite(["Two or three neighbors: a square lives","Exactly three: a new one is born","Anything else: it dies, or stays empty"],w); L(A('d7')+1.6,A('e1')-.3,["Conway’s Game of Life","height is time: each layer is one step"])
        L(A('e2')+.2,A('e3')-.3,["Rolf Landauer, 1961"]); h.eqn(r"$E\;\geq\;k_B\,T\,\ln 2$",960,985,54,win(t,A('e2')+4.0,A('e3')-.3,.7,.5))
        L(A('e3')+.6,A('e5')-.4,["Bekenstein, 1972 · Hawking, 1974"],k=.60); h.scrim(70,150,520,130,win(t,A('e3')+4.6,A('e5')-.4,.7,.5),.55); h.eqn(r"$S\;=\;\frac{k_B\,c^3}{4\,G\,\hbar}\,A$",96,232,58,win(t,A('e3')+4.6,A('e5')-.4,.7,.5),align='l')
        L(A('e5')+4.9,A('e6')-.3,["The holographic principle","’t Hooft, 1993 · Susskind, 1995"]); L(A('e6')+1.6,A('e7')-.3,["Almheiri, Dong and Harlow, 2015","erase part of the edge: the center survives"])
        # it from bit
        e8=A('e8'); f1=A('f1'); w=1-sm(f1-.75,f1-.35,t)
        if e8-.3<t<f1: 
            T=[e8-.02,e8+.52,e8+.80]; X=[(470,"it",5),(870,"from",5),(1430,"bit",6)]
            xs=[("it",f(2,340)),("from",f(3,340)),("bit",f(4,340))]; tot=sum(q[1].measureText(q[0]) for q in xs)+2*70; x=960-tot/2
            for (st,fo),tt in zip(xs,T): h.text([(st,fo,0)],x,640,w*sm(tt,tt+.12,t),AMB if st=="bit" else BONE,'l',0); x+=fo.measureText(st)+70
            h.text([("John Archibald Wheeler, 1989",f('mono',26),0)],960,800,w*sm(e8+1.3,e8+1.8,t),DIM,'c',0)
        L(A('g2')+2.2,A('g3')-.3,["For example: Faizal, Krauss, Shabir and Marino, 2025"])
        # the T-shirt
        g3=A('g3'); g4=A('g4'); w=win(t,g3-.1,g4+.0,.7,.45)
        if w>0:
            EQ=[r"$\mathcal{L}\;=\;-\frac{1}{4}\,F_{\mu\nu}F^{\mu\nu}\;+\;i\,\bar{\psi}\,\gamma^\mu D_\mu\,\psi$",r"$+\;\;\bar{\psi}_i\,y_{ij}\,\psi_j\,\phi\;+\;\mathrm{h.c.}\;+\;|D_\mu\phi|^2\;-\;V(\phi)$",r"$R_{\mu\nu}\;-\;\frac{1}{2}R\,g_{\mu\nu}\;+\;\Lambda\,g_{\mu\nu}\;=\;\frac{8\pi G}{c^4}\,T_{\mu\nu}$"]
            for i,(e,y) in enumerate(zip(EQ,(350,480,720))): h.eqn(e,960,y,84,w*sm(g3+.35*i,g3+.35*i+.9,t),BONE)
            for y,st,q in ((570,"every known particle, and every force but gravity",.8),(810,"gravity",1.4)): h.text([(st,f(0,38,True),0)],960,y,w*sm(g3+q,g3+q+.7,t),DIM,'c')
        h2=A('h2'); h3=A('h3'); w=win(t,A('h1')+.4,h2-.2,.7,.5); 
        if w>0: h.ruler(-4,w,name='')
        letters(h2-.1,B('h3')-1.2,1000,16.)
        # end card
        tt=B('h3')+7.2; w=win(t,tt,tt+4.6,1.4,.8)
        if w>0: s1,s2=f(0,132),f(0,132,True); h.text([("The Middle ",s1,0),("of",s2,0),(" Everything",s1,0)],960,578,w,BONE,'c',.5,blur=10*(1-sm(tt,tt+1.2,t)))
        w=win(t,tt+4.5,END-.3,.7,1.)
        if w>0:
            y=250; h.text([("Read the originals",f(0,54,True),0)],960,y,w,BONE,'c')
            R=[("Tegmark, “Parallel Universes”","2003"),("Planck Collaboration, “Cosmological parameters”","2018"),("Landauer, “Irreversibility and Heat Generation”","1961"),("Bekenstein, “Black Holes and Entropy”","1973"),("Wheeler, “Information, Physics, Quantum”","1989"),("Susskind, “The World as a Hologram”","1995"),("Lloyd, “Computational Capacity of the Universe”","2002"),("Almheiri, Dong, Harlow, “Bulk Locality and Quantum Error Correction”","2015")]
            for i,(a_,b_) in enumerate(R): h.text([(a_,f(0,32),0)],340,y+84+i*52,w,BONE,'l'); h.text([(b_,f('mono',26),0)],1580,y+84+i*52,w,DIM,'r')
            h.text([("Earth imagery: NASA. Narration: synthetic voice. Everything else was computed for this film.",f(0,28,True),0)],960,y+84+8*52+40,w,DIM,'c')
        return h.premul()
    def frame(s,t):
        E=s.E; out=E.fbo('comp',1.); out.use(); out.clear(0,0,0,1)
        def run(w,ss,fn): d=E.fbo(f'lay{ss}',ss); d.use(); d.clear(0,0,0,1); fn(d); E.draw(E.copy,out,{'a':d.color_attachments[0]},blend=True,g=w)
        P=s.layers(t,run)
        return E.finish(out.color_attachments[0],s.hud(t),t=t,**P)
