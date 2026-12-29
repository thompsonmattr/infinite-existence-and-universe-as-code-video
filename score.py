# Original score, synthesized from scratch. The melody in the "code" half is the Danish infinity series
# (Per Norgard's self-similar integer rule), ticks come from Rule 110, and rising/falling Shepard tones carry the zooms.
import numpy as np, json, soundfile as sf, sys
from scipy.signal import fftconvolve, butter, sosfilt, sosfiltfilt, resample_poly
SR=48000; TM={o['id']:o for o in json.load(open('build/timing.json'))}; A=lambda i:TM[i]['t0']; B=lambda i:TM[i]['t1']; END=B('h3')+16.6; N=int(END*SR)
rng=np.random.default_rng(3); T=np.arange(N)/SR
dry=np.zeros((N,2),np.float32); wet=np.zeros((N,2),np.float32)
mt=lambda n:440*2**((n-69)/12)
def put(x,t,pan=0.,g=1.,rev=.35,bus=None):
    i=int(t*SR); x=x if x.ndim==2 else np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.0
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: dry[i:i+n]+=x[:n]*g*(1-rev*.5); wet[i:i+n]+=x[:n]*g*rev
def env(n,a,r): e=np.ones(n); a=int(a*SR); r=int(r*SR); e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; e[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2; return e
def lp(x,f,o=2): return sosfilt(butter(o,min(f,SR*.45),'low',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x,axis=0)
_wt={}
def wtab(f,cut):
    key=(round(f,1),cut)
    if key not in _wt:
        x=np.arange(4097)/4096*2*np.pi; a=np.zeros(4097); b=np.zeros(4097)
        for h in range(1,14):
            if f*h>9000: break
            am=(1/h**1.25)*np.exp(-(f*h/cut)**1.5); a+=am*np.sin(h*x+h); b+=am*np.sin(h*x+h*2.3)*(1.6 if h%2 else .4)
        _wt[key]=(a.astype('f4'),b.astype('f4'))
    return _wt[key]
def pad(notes,t,d,g=.05,cut=1400,a=2.5,r=3.5,bright=.0):
    n=int((d+r)*SR); tt=np.arange(n)/SR; out=np.zeros((n,2),'f4')
    for k in notes:
        f=mt(k); wa,wb=wtab(f,cut)
        for v in range(5):
            dt=1+(v-2)*.0017+rng.normal(0,.0003); ph=(f*dt*tt+rng.random())%1.0*4096; ix=ph.astype(np.int32); m=(.5+.5*np.sin(2*np.pi*(.05+.02*v)*tt+k+v)).astype('f4')
            s_=(wa[ix]*(1-m)+wb[ix]*m); p=(v-2)/2*.8; out[:,0]+=s_*np.float32(np.cos((p+1)*np.pi/4)); out[:,1]+=s_*np.float32(np.sin((p+1)*np.pi/4))
    put(out*env(n,a,r)[:,None]/5,t,g=g,rev=.7)
def sub(k,t,d,g=.16,a=1.5,r=2.5): n=int((d+r)*SR); tt=np.arange(n)/SR; f=mt(k); put((np.sin(2*np.pi*f*tt)+.22*np.sin(4*np.pi*f*tt))*env(n,a,r),t,g=g,rev=.08)
_pc={}
def piano(k,t,v=.5,pan=0.,rev=.45,ln=5.):
    key=(k,round(v,1))
    if key not in _pc:
        f=mt(k); n=int(ln*SR); tt=np.arange(n)/SR; s=np.zeros(n); Bq=.00035*(1+(k-60)/40 if k>60 else 1)
        for h in range(1,22):
            fh=f*h*np.sqrt(1+Bq*h*h)
            if fh>11000: break
            am=np.exp(-h/(2.2+5*v))*(1-.75*(h%7==0)); dc=(.55+.42*h)*(f/260)**.55; s+=am*(np.sin(2*np.pi*fh*tt+h)*.6*np.exp(-dc*tt)+.4*np.sin(2*np.pi*fh*1.0006*tt+2*h)*np.exp(-dc*.38*tt))
        nz=lp(rng.normal(size=n),1800)*np.exp(-tt*70)*.35; s=(s+nz)*np.minimum(1,tt/.004)*np.minimum(1,(ln-tt)/.6); _pc[key]=s
    put(_pc[key]*v,t,pan,.16,rev)
def bell(k,t,v=.4,pan=0.,d=5.):
    f=mt(k); n=int(d*SR); tt=np.arange(n)/SR; s=sum(a*np.sin(2*np.pi*f*r*tt+i)*np.exp(-tt*c) for i,(r,a,c) in enumerate(((1,1,1.1),(2.003,.45,1.8),(2.76,.35,2.7),(5.4,.18,4.5),(8.93,.08,7)))); put(s*np.minimum(1,tt/.003)*v,t,pan,.055,.75)
def pluck(k,t,v=.4,pan=0.,rev=.3,dc=7.):
    f=mt(k); n=int(.9*SR); tt=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*h*tt)/h**1.1*np.exp(-tt*(dc+2.4*h)) for h in range(1,9)); put(s*np.minimum(1,tt/.002)*v,t,pan,.075,rev)
def shep(t,d,direction,g=.03,rate=.09,base=27.5,a=2.,r=2.):
    n=int(d*SR); tt=np.arange(n)/SR; out=np.zeros((n,2))
    for i in range(9):
        p=(i+direction*rate*tt)%9; am=np.exp(-.5*((p-4.2)/1.5)**2); f=base*2**p; ph=2*np.pi*np.cumsum(f)/SR; s=np.sin(ph)*am; out[:,0]+=s; out[:,1]+=np.sin(ph*1.0015+1)*am
    put(out*env(n,a,r)[:,None],t,g=g,rev=.6)
def whoosh(t,d,g=.12,up=True,lo=150,hi=5000,peak=.75):
    n=int(d*SR); x=rng.normal(size=(n,2)); u=np.arange(n)/n; e=np.where(u<peak,(u/peak)**2.4,((1-u)/(1-peak))**1.6); out=np.zeros((n,2)); fr=lo*(hi/lo)**(np.sin(np.pi*np.clip(u/peak/2,0,1)) if up else 1-u)
    L=2048; w=np.hanning(L)[:,None]
    for i in range(0,n-L,L//2):
        F=np.fft.rfft(x[i:i+L]*w,axis=0); ff=np.fft.rfftfreq(L,1/SR); c=fr[i+L//2]; F*=np.exp(-.5*(np.log2(np.maximum(ff,20)/c)/.75)**2)[:,None]; out[i:i+L]+=np.fft.irfft(F,L,axis=0)*w
    put(out*e[:,None],t,g=g*2.2,rev=.35)
def boom(t,g=.5,f0=70,f1=30,d=3.5):
    n=int(d*SR); tt=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-tt*9); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*1.5)*np.minimum(1,tt/.004); s+=lp(rng.normal(size=n),240)*np.exp(-tt*7)*.8; put(np.tanh(s*1.4),t,g=g*.5,rev=.4)
def heart(t,g=.3):
    for o,v in ((0,1.),(.27,.7)):
        n=int(.5*SR); tt=np.arange(n)/SR; s=np.sin(2*np.pi*np.cumsum(38+30*np.exp(-tt*28))/SR)*np.exp(-tt*11)*np.minimum(1,tt/.006); put(s*v,t+o,g=g*.55,rev=.25)
def tick(t,g=.05,f=3800,pan=0.): n=int(.05*SR); tt=np.arange(n)/SR; put((np.sin(2*np.pi*f*tt)*np.exp(-tt*170)+rng.normal(size=n)*np.exp(-tt*420)*.6),t,pan,g,.22)
PART=int(sys.argv[1]); K=int(sys.argv[2]); _n=[0]
def split(fn):
    def w(*a,**k):
        _n[0]+=1; global rng
        if _n[0]%K==PART: rng=np.random.default_rng(_n[0]); fn(*a,**k)
    return w
pad,sub,piano,bell,pluck,shep,whoosh,boom,heart,tick=map(split,(pad,sub,piano,bell,pluck,shep,whoosh,boom,heart,tick)); put_=put
def put(*a,**k):
    _n[0]+=0; put_(*a,**k)
# ---------------- material: D dorian/aeolian world
Dm9=[50,57,60,64,65]; Bb=[46,53,57,60,62]; F=[41,53,57,60,64]; C=[48,55,59,62,64]; Gm=[43,55,58,62,65]; Am=[45,52,57,60,64]; Dsus=[50,57,62,64,67]; DM=[50,57,61,64,66]; A7s=[45,52,57,59,62]
theme=[(0,69),(1.5,72),(3,76),(5,74),(6.5,72),(8,69),(10,67),(12,69)]
# I. the egg
for i in range(int((A('a1')-1.2)/1.18)): heart(1.2+i*1.18,.32*min(1,.35+i/9))
pad(Dm9,0.5,12,.05,900,4.,4.); sub(26,1.,11.5,.14); pad(Bb,12.4,8,.055,1100); sub(34,12.4,8,.13); pad(Gm,20.6,A('o7')-20.6,.055,1300); sub(31,20.6,4.5,.13)
for t,k in theme[:5]: piano(k,B('o1')+2+t*1.05,.35,-.1)
for q,k in ((A('o4')+.3,38),(A('o5')+.2,86),(A('o7')-.02,62),(A('o7')-.02,74),(A('o7')-.02,50)): bell(k if k>45 else 45,q,.5)
boom(A('o7')-.02,.55); boom(B('o7')+.75,.5); pad(DM,B('o7')+.6,4.6,.075,2200,.8,3.); sub(26,B('o7')+.6,4.6,.2,.3)
for i,k in enumerate((62,66,69,74,76,81)): piano(k,B('o7')+.75+i*.31,.5,(i-3)*.15)
# II. outward
o=A('a2')-.35; whoosh(o-.9,2.2,.13); whoosh(A('a3')-1.0,2.2,.15); whoosh(A('a4')-1.1,3.8,.12); whoosh(A('a6')-.5,2.6,.10)
shep(o-.5,A('a9')+4.9-o+.5,1,.022,.075,a=4.,r=.6)
prog=[Dm9,Bb,F,C,Dm9,Bb,Gm,Am]; t=o; d=(A('a8')-.2-o)/8
for i,c in enumerate(prog): pad(c,t,d,.048+.004*i,900+260*i,1.6,2.6); sub(c[0]-12 if c[0]>40 else c[0],t,d,.14+.008*i,.8,1.2); t+=d
bp=.42; i=0; t=o+.8
arp=[0,2,4,3,1,3,4,2]
while t<A('a8')-.3:
    c=prog[min(7,int((t-o)/d))]; g=min(1,(t-o)/22); piano(c[arp[i%8]]+12+(12 if i%16>=8 else 0),t,.20+.24*g,.45*np.sin(i*.7)); 
    if g>.5 and i%2==0: pluck(c[arp[(i*3)%8]]+24,t+bp/2,.35*g,-.5*np.sin(i*.9))
    t+=bp; i+=1
for q in (A('a2')+.2,A('a3')+.4): boom(q,.42)
fl=A('a9')+4.9; pad(Bb+[70,74],A('a8')-.2,fl-A('a8')-.4,.075,2600,2.8,1.); sub(34,A('a8')-.2,fl-A('a8')-.4,.2,2.); whoosh(fl-2.8,3.3,.22,peak=.84); boom(fl,.85,80,26,5.)
pad([38,50,57,62,69],fl+.1,A('a12')-fl-.6,.050,1200,1.2,3.); sub(26,fl+.1,A('a12')-fl-.6,.15)
for i,(q,k) in enumerate(((A('a11')+1.7,74),(A('a11')+2.2,77),(A('a11')+2.7,81))): bell(k,q,.5,(i-1)*.6)
pr2=[F,C,Gm,Dm9,Bb,Gm]; t=A('a12'); d=(A('b1')-t)/6
for i,c in enumerate(pr2): pad(c+[c[2]+24],t,d,.056,1900+120*i,1.4,2.4); sub(c[0]-12 if c[0]>40 else c[0],t,d,.17,.6,1.); t+=d
i=0; t=A('a12')
while t<A('b1')-.2: c=pr2[min(5,int((t-A('a12'))/d))]; piano(c[(i*2)%5]+24,t,.24,.7*np.sin(i)); piano(c[(i*2)%5]+24,t+bp*1.5,.12,-.7*np.sin(i)); t+=bp; i+=1
bell(86,A('a14')+4.4,.8,.4); bell(74,A('a14')+2.4,.6,-.1)
for j,q in enumerate((0,1.0,2.0)): boom(A('a15')+q,.45+.12*j); bell(62+12*j,A('a15')+q,.7)
# III. inward
rv=A('b1')+.55; shep(rv-.2,3.6,-1,.05,.9,a=.3,r=.5); whoosh(rv-.4,2.6,.20,peak=.8); whoosh(rv+1.6,1.6,.14); boom(rv+2.1,.6); whoosh(A('b2')-1.6,2.0,.15,peak=.8)
shep(A('b2'),A('b11')-A('b2'),-1,.018,.06,a=4.,r=3.)
gl=[74,81,76,88,79,83,86,93]; pr3=[[62,69,74,76],[60,67,74,79],[58,65,72,76],[57,64,71,76]]; seg=[A('b2')-.3,A('b5')-.2,A('b7')-.1,A('b9')]
pad([50,62,69,76],seg[0],seg[1]-seg[0],.038,1700,1.5,2.); pad([48,60,67,74],seg[1],seg[2]-seg[1],.036,1500,1.5,2.); pad([46,58,65,69,73],seg[2],seg[3]-seg[2],.045,1300,1.5,2.); sub(38,seg[0],seg[1]-seg[0],.10); sub(36,seg[1],seg[2]-seg[1],.10); sub(34,seg[2],seg[3]-seg[2],.16)
from random import Random
R=Random(4); SEQ="ATGGTGCATCTGACTCCTGAGGAGAAGTCTGCCGTTACTGCCCTGTGGGGCAAGGTGAACGTGGATGAAGTTGGTGGTGAGGCCCTGGGCAGG"; mp=dict(A=74,T=76,G=81,C=79)
for i in range(int((A('b5')-.8-A('b3'))*4.5)): pluck(mp[SEQ[i]]+(12 if i%4==0 else 0),A('b3')-.2+i/4.5,.42,.6*np.sin(i*1.3),.5,5.)
t=A('b5')
while t<A('b7')-.8: bell(R.choice([72,76,79,84,88,91]),t,.22+.2*R.random(),R.uniform(-.8,.8),3.); t+=R.uniform(.12,.5)
x=rng.normal(size=(int((A('b9')+1.4-A('b7')+.2)*SR),2)); tt=np.arange(len(x))/SR; x=lp(x,420)*(1+.8*np.sin(2*np.pi*tt*.7)*np.sin(2*np.pi*tt*1.9))[:,None]*env(len(x),1.4,1.4)[:,None]; PART==0 and put(x,A('b7')-.2,g=.24,rev=.4)
for i in range(24): boom(A('b7')+.5+i*.44+R.uniform(-.1,.1),.10+.05*R.random(),60,34,1.)
whoosh(A('b9')-.6,2.2,.12)
# the empty decades: one struck tone per power of ten, falling, almost nothing else
sub(26,A('b9')+1.,A('b11')-A('b9')-1.,.09,2.,1.)
def ez(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
a,b=B('b9')+.4,A('b11')+.3; last=19
for q in np.arange(a,b,.01):
    e=int(round(19+16*ez((q-a)/(b-a))))
    if e!=last: bell(98-(e-19)*2,q,.42,.5*np.sin(e*1.7),4.); tick(q,.03,2500); last=e
# foam
pad([38,45,51,57,63],A('b11')-.3,A('b12')+5.3-A('b11'),.05,1100,1.,.6); sub(26,A('b11')-.3,A('b12')+5.3-A('b11'),.18)
hit=A('b12')+5.35; shep(hit-3.8,3.8,1,.05,.55,a=2.5,r=.05); whoosh(hit-3.4,3.7,.20,peak=.90); boom(hit,.95,95,24,5.)
for v,q in enumerate(np.linspace(A('b13')+.1,A('b14')-.05,5)[:4]):
    for m in range(8): tick(q+m*.066/(1+.3*v),.07,900*1.5**v,.5*(-1)**m)
pad([50,57,64,69,71],A('b14')-.1,4.2,.05,2300,.8,2.5); whoosh(A('b14')+.2,3.4,.08)
# IV. Cantor: one melody at two speeds at once (small = large)
t=A('c1')+1.3
bell(81,t,.5); ser=[69,72,76,74,72,69,67,69,72,76,79,76,74,72,74,69]
c2=A('c2'); ms=c2+5.1; e=A('d1')+1.2
pad([50,57,62,65],c2-.6,5.6,.030,800,2.,2.); pr4=[Dm9,F,C,Bb,Dm9]; d=(e-ms)/5
for i,c in enumerate(pr4): pad(c,ms+i*d,d,.052,1300+150*i,1.2,2.4); sub(c[0]-12 if c[0]>40 else c[0],ms+i*d,d,.15,.8,1.)
for i,k in enumerate(ser*2):
    if ms+i*.40<e-.5: piano(k+12,ms+i*.40,.26,.5)
for i,k in enumerate(ser):
    if ms+i*1.20<e-.5: piano(k-12,ms+i*1.20,.42,-.4)
boom(ms+.1,.45); 
# V. code: the infinity series
def inf(n): return 0 if n==0 else (-inf(n//2) if n%2==0 else inf(n//2)+1)
sc=[0,2,3,5,7,9,10]; deg=lambda k,b: b+12*(k//7)+sc[k%7]
de=B('d2')-.75
for j in range(3): tick(de+j*.11,.10,2600)
boom(de,.5); r110=np.zeros(64,int); r110[-1]=1; row=[r110]
for _ in range(400): r=row[-1]; a_,b_,c_=np.roll(r,1),r,np.roll(r,-1); row.append(np.array([(110>>(4*x+2*y+z))&1 for x,y,z in zip(a_,b_,c_)]))
s16=.1395; t=A('d3')-.4; i=0; t0=t; tE=A('e1')-.4
pr5=[Dm9,Bb,F,C]*8; bar=s16*32
for j in range(int((tE-t0)/bar)+1):
    c=pr5[j]; dd=min(bar,tE-t0-j*bar)
    if dd>.5: g=min(1,j/4); pad(c,t0+j*bar,dd,.040+.024*g,1000+500*g,.8,1.6); sub(c[0]-12 if c[0]>40 else c[0],t0+j*bar,dd,.16,.15,.5)
while t<tE:
    g=min(1,(t-t0)/14); dz=1 if t<A('d5')-.2 or t>B('d5')+.8 else .35
    pluck(deg(inf(i),62),t,(.34+.25*g)*dz,.55*np.sin(i*.4),.32,7.5-3*g)
    if i%4==0: pluck(deg(inf(i//4),50),t,.55*dz,-.3,.25,3.5)
    if i%16==0: piano(deg(inf(i//16),74),t,.42*dz,.2)
    if g>.35 and row[(i//32)%400][-(1+i%32)]: tick(t,.022*g*dz,5200 if i%4 else 3100,.6*(-1)**i)
    if t>A('d6')-.2 and i%8==0: heart(t,.20)
    t+=s16; i+=1
whoosh(A('d3')+1.,4.,.07); boom(A('d6')+.1,.5); boom(A('d7')-.1,.5)
# VI. physics
er=A('e2')+2.0; pad([50,57,62,69],A('e1')-.2,er-A('e1'),.03,900,1.5,1.); bell(74,A('e1')+.3,.5)
x=rng.normal(size=(int(4.6*SR),2)); tt=np.arange(len(x))/SR; PART==0 and put(hp(lp(x,2600),300)*((np.minimum(1,tt/.5))*np.exp(-np.maximum(0,tt-.7)*.95)*(1+.5*np.sin(tt*23+3*np.sin(tt*5))))[:,None],er,g=.085,rev=.5); boom(er+.2,.4); sub(29,er,A('e3')-er,.17); pad([41,53,60,65,69],er+.6,A('e3')-er-.8,.045,1200,1.6,1.8)
pad([38,45,50,56,62],A('e3')-.3,A('e5')-A('e3'),.058,1000,2.,2.); sub(26,A('e3')-.3,A('e5')-A('e3'),.24,1.5); whoosh(A('e3')-1.,3.,.13); shep(A('e3'),A('e5')-A('e3'),-1,.030,.05,a=3.,r=2.); boom(A('e3')+.3,.8,70,24,5.)
i=0; t=A('e3')+4.2
while t<A('e5')-.2: tick(t,.025+.02*R.random(),R.choice([1800,2400,3200,4300]),R.uniform(-.9,.9)); t+=R.choice([.0697,.1395,.1395,.279]); i+=1
whoosh(A('e5')-1.6,2.4,.16); boom(A('e5')+.4,.5)
pr6=[Gm,Dm9,Bb,F,C,Dm9]; t=A('e5')+.1; d=(A('e7')+.8-t)/6
for i,c in enumerate(pr6): pad(c+[c[1]+12],t,d,.054+.004*i,1500+200*i,1.3,2.2); sub(c[0]-12 if c[0]>40 else c[0],t,d,.16,.7,1.); t+=d
t=A('e5')+1.8; i=0
while t<A('e7')+.4: g=min(1,(t-A('e5'))/12); pluck(deg(inf(i+64),62),t,.30+.18*g,.6*np.sin(i*.37),.4,6.); (i%4==0) and piano(deg(inf(i//4+8),62),t,.30,-.3); t+=s16*(2 if t<A('e6') else 1); i+=1
whoosh(A('e6')+6.4,2.,.10); [bell(k,A('e6')+10.4+j*.12,.5,(j-1)*.5) for j,k in enumerate((74,81,86))]
# it. from. bit.
for q,k in ((A('e8')-.02,38),(A('e8')+.52,38),(A('e8')+.80,26)): boom(q,.75,90,30,2.6); piano(k+24,q,.8); piano(k+12,q,.8); bell(k+48,q,.6)
t=A('f1')-.35; i=0; tE=A('g1')-.55; pr7=[Dm9,Bb,C,Dm9]; d=(tE-t)/4; t0=t
for j,c in enumerate(pr7): pad(c+[c[0]+24,c[1]+24],t0+j*d,d,.082,3000,.3,1.); sub(c[0]-12 if c[0]>40 else c[0],t0+j*d,d,.24,.05,.5)
while t<tE: pluck(deg(inf(i),62),t,.62,.6*np.sin(i*.4),.3,5.); (i%2==0) and pluck(deg(inf(i//2),74),t,.40,-.5,.3); (i%4==0) and (heart(t,.30),piano(deg(inf(i//4),50),t,.6)); row[(i//32)%400][-(1+i%32)] and tick(t,.035,4800,.5*(-1)**i); t+=s16; i+=1
for q in ('f1','f2','f3'): boom(A(q)-.25,.6)
boom(tE,.7,80,24,5.)
# VII. honesty, and home
for t_,k in ((.3,69),(2.2,72),(4.0,76),(6.3,74),(8.0,72)): piano(k,A('g1')+t_,.38,0.,.6)
pad([50,57,64],A('g1')-.2,9.6,.026,800,2.5,3.); sub(26,A('g1'),9.,.08,3.)
pad([46,53,62,65],A('g3')-.3,A('g4')-A('g3'),.040,1100,1.5,2.); sub(34,A('g3')-.3,A('g4')-A('g3'),.12)
for j,k in enumerate((62,65,69,74,77,81)): piano(k,A('g3')+.2+j*.42,.34,(j-3)*.2)
whoosh(A('g4')-.7,1.4,.10); pad([48,55,64,67,71],A('g4')-.2,3.2,.065,2200,.6,1.6); sub(36,A('g4')-.2,3.2,.17,.4)
h0=A('h1')-.4; ht=B('h3')+7.2
for i in range(int((B('h3')-1.6-h0)/1.18)): heart(h0+i*1.18,.36)
pr8=[Dm9,Bb,F]; d=(B('h3')-1.3-h0)/3
for i,c in enumerate(pr8): pad(c,h0+i*d,d,.055+.006*i,1300+350*i,1.4,2.2); sub(c[0]-12 if c[0]>40 else c[0],h0+i*d,d,.17,.8,1.)
for t_,k in theme[:6]: piano(k,h0+.6+t_*1.02,.42,-.1)
for q in (A('h1')+2.7,A('h2')+.3,A('h2')+1.75,A('h2')+3.1): bell(86,q+.5,.45,.3); bell(74,q+.5,.4,-.3)
ir=B('h3')-1.35; whoosh(ir-1.,2.,.12); pad(C+[76],ir,3.2,.075,2300,.8,1.8); sub(36,ir,3.2,.2,.4); pad(A7s+[74],ir+3.2,ht-ir-3.2,.075,2700,1.,1.6); sub(33,ir+3.2,ht-ir-3.2,.2,.4); whoosh(ht-3.6,4.2,.17,peak=.82); shep(ir+2.,ht-ir-2.,1,.03,.12,a=2.,r=.6)
boom(ht,.85,80,26,6.); pad(DM+[69,74,78],ht,5.2,.080,2600,.4,5.5); sub(26,ht,6.,.24,.1,4.)
for i,k in enumerate((62,66,69,74,76,81,86,90)): piano(k,ht+.05+i*.31,.55,(i-4)*.14)
for i,k in enumerate((78,76,74,69,66,62)): piano(k,ht+4.6+i*.78,.30,0.,.6)

np.save(f'build/dry_{PART}.npy',dry); np.save(f'build/wet_{PART}.npy',wet)
