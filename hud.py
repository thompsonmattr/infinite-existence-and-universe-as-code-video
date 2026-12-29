import skia, numpy as np, os, io
from glyphs import tf
BONE=(236,229,214); DIM=(150,165,172); AMB=(255,176,92); ICE=(140,200,220)
def col(c,a): return skia.Color(int(c[0]),int(c[1]),int(c[2]),int(255*max(0,min(1,a))))
LV=['redaction','redaction-10','redaction-20','redaction-35','redaction-50','redaction-70','redaction-100']
def ramp(y0,y1,k):  # eased shade, so its start never shows as a line
    u=[i/10 for i in range(11)]; return skia.GradientShader.MakeLinear([skia.Point(0,y0),skia.Point(0,y1)],[col((0,0,0),k*(x*x*(3-2*x))) for x in u],u)
class Hud:
    def __init__(s,W=1920,H=1080):
        s.W,s.H=W,H; s.k=H/1080; s.su=skia.Surface(W,H); s.c=s.su.getCanvas(); s.fc={}; s.eq={}
    def begin(s): s.c.restoreToCount(1); s.c.clear(skia.ColorTRANSPARENT); s.c.save(); s.c.scale(s.k,s.k)
    def end(s): return np.ascontiguousarray(s.su.toarray(colorType=skia.kRGBA_8888_ColorType))
    def premul(s):
        a=s.end().astype(np.uint16); a[...,:3]=a[...,:3]*a[...,3:4]//255; return a.astype(np.uint8)
    def font(s,lv,size,it=False,w=400):
        key=(lv,round(size,1),it,w)
        if key not in s.fc:
            f=skia.Font(tf('mono',weight=w) if lv=='mono' else tf(LV[lv] if isinstance(lv,int) else lv,it,w),size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); s.fc[key]=f
        return s.fc[key]
    def width(s,runs): return sum(r[1].measureText(r[0])+(r[3] if len(r)>3 else 0) for r in runs)
    def text(s,runs,x,y,a=1.,c=BONE,align='l',shadow=.55,blur=0.):
        """runs: [(str,font,dy)]"""
        if a<=.003: return 0
        w=s.width(runs); x0=x-(w/2 if align=='c' else w if align=='r' else 0)
        for ps in ((1,0) if shadow>0 else (0,)):
            xx=x0
            for r in runs:
                p=skia.Paint(AntiAlias=True,Color=col((0,0,0),a*shadow) if ps else col(r[4] if len(r)>4 and r[4] else c,a))
                if ps: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,9))
                elif blur>.05: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
                s.c.drawString(r[0],xx,y+r[2],r[1],p); xx+=r[1].measureText(r[0])+(r[3] if len(r)>3 else 0)
        return w
    def line(s,x0,y0,x1,y1,a,c=BONE,w=1.5):
        if a>.003: s.c.drawLine(x0,y0,x1,y1,skia.Paint(AntiAlias=True,Color=col(c,a),StrokeWidth=w,Style=skia.Paint.kStroke_Style))
    def circle(s,x,y,r,a,c=BONE,w=1.5,fill=False):
        if a>.003: s.c.drawCircle(x,y,r,skia.Paint(AntiAlias=True,Color=col(c,a),StrokeWidth=w,Style=skia.Paint.kFill_Style if fill else skia.Paint.kStroke_Style))
    def path(s,pts,a,c=BONE,w=2.,close=False,glow=0.):
        if a<=.003: return
        p=skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; close and p.close()
        if glow: s.c.drawPath(p,skia.Paint(AntiAlias=True,Color=col(c,a*.5),StrokeWidth=w*3,Style=skia.Paint.kStroke_Style,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,glow)))
        s.c.drawPath(p,skia.Paint(AntiAlias=True,Color=col(c,a),StrokeWidth=w,Style=skia.Paint.kStroke_Style,StrokeJoin=skia.Paint.kRound_Join,StrokeCap=skia.Paint.kRound_Cap))
    def rect(s,x,y,w,h,a,c=(0,0,0)): 
        if a>.003: s.c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),skia.Paint(Color=col(c,a)))
    # --- components
    X0,X1,Y=360.,1560.,1012.
    def rx(s,e): return s.X0+(e+35)/62*(s.X1-s.X0)
    def ruler(s,e,a,name='',num=True,lv=0,ends=1.,draw=1.,mark=1.,ex=None,na=1.):
        if a<=.003: return
        Y=s.Y; g=ramp(Y-260,1080,.66*a); s.c.drawRect(skia.Rect.MakeXYWH(0,Y-260,1920,1080-Y+260),skia.Paint(Shader=g))
        mid=(s.X0+s.X1)/2
        for i in range(63):
            x=s.rx(i-35); u=abs(i-31)/31
            if u>draw+1e-6: continue
            h=15 if i==31 else 9 if (i-31)%5==0 else 5; s.line(x,Y-h,x,Y,a*(.9 if i==31 else .55),BONE if i==31 else DIM,1.4)
        s.line(mid-(mid-s.X0)*draw,Y,mid+(mid-s.X0)*draw,Y,a*.5,DIM,1.2)
        f=s.font('mono',24)
        if ends>0:
            s.text([("smallest",f,0)],s.X0-18,Y+4,a*.72*ends,DIM,'r',.4); s.text([("largest",f,0)],s.X1+18,Y+4,a*.72*ends,DIM,'l',.4)
        if mark>0:
            x=s.rx(e); s.line(x,Y-30,x,Y+9,a*mark,AMB,2.4)
            n=s.font(lv,54); u=s.font(lv,33); es=(ex if ex is not None else f"{int(round(e))}").replace('-','−'); runs=[("10",n,0,2),(es,u,-21,10),("m",s.font(lv,36,True),0)]
            nm=[(name,s.font(0,36,True),0)]; w=max(s.width(runs) if num else 0,s.width(nm) if name else 0); xc=min(max(x,96+w/2),1824-w/2)
            if num: s.text(runs,xc,Y-48,a*mark,BONE,'c')
            if name: s.text(nm,xc,Y-108,a*mark*na,BONE,'c')
    def cite(s,lines,a,x=96,y=100,align='l',k=.42):
        if a<=.003: return
        f=s.font('mono',24); n=len(lines); w=max(f.measureText(l) for l in lines); s.c.drawRect(skia.Rect.MakeXYWH(x-40,y-46,w+90,34*n+36),skia.Paint(Color=col((0,0,0),a*k),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,28+24*(k>.5))))
        for i,l in enumerate(lines): s.text([(l,f,0)],x,y+i*36,a*(.95 if i==0 else .80),BONE if i==0 or k>.5 else DIM,align,.7)
    def edge(s,a,top=True,k=.55,hh=230):
        if a>.003:
            y0,y1=(0,hh) if top else (1080,1080-hh); y1=y0+(y1-y0)*1.3; g=ramp(y1,y0,k*1.05*a); s.c.drawRect(skia.Rect.MakeXYWH(0,min(y0,y1),1920,hh*1.3),skia.Paint(Shader=g))
    def scrim(s,x,y,w,hh,a,k=.5,b=40):
        if a>.003: s.c.drawRect(skia.Rect.MakeXYWH(x,y,w,hh),skia.Paint(Color=col((0,0,0),a*k),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b)))
    def math(s,tex,size=60):
        if tex not in s.eq:
            import matplotlib; matplotlib.use('Agg'); from matplotlib.mathtext import MathTextParser; from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
            matplotlib.rcParams['mathtext.fontset']='cm'; tp=TextPath((0,0),tex,size=100,prop=FontProperties(size=100)); p=skia.Path(); v,cd=tp.vertices,tp.codes; i=0
            while i<len(v):
                c=cd[i]
                if c==1: p.moveTo(v[i][0],-v[i][1]); i+=1
                elif c==2: p.lineTo(v[i][0],-v[i][1]); i+=1
                elif c==3: p.quadTo(v[i][0],-v[i][1],v[i+1][0],-v[i+1][1]); i+=2
                elif c==4: p.cubicTo(v[i][0],-v[i][1],v[i+1][0],-v[i+1][1],v[i+2][0],-v[i+2][1]); i+=3
                else: p.close(); i+=1
            p.setFillType(skia.PathFillType.kWinding); s.eq[tex]=p
        return s.eq[tex]
    def eqn(s,tex,x,y,size,a,c=BONE,align='c',shadow=.6):
        if a<=.003: return
        p=s.math(tex); b=p.getBounds(); k=size/100; X=x-(b.centerX()*k if align=='c' else b.left()*k); s.c.save(); s.c.translate(X,y); s.c.scale(k,k)
        if shadow: s.c.drawPath(p,skia.Paint(AntiAlias=True,Color=col((0,0,0),a*shadow),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,14)))
        s.c.drawPath(p,skia.Paint(AntiAlias=True,Color=col(c,a))); s.c.restore()
