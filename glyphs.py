import skia, numpy as np
FD='assets/fonts/'
_c={}
def tf(name,italic=False,weight=400):
    key=(name,italic,weight)
    if key not in _c:
        if name=='mono': _c[key]=skia.FontMgr().matchFamilyStyle('JetBrains Mono',skia.FontStyle(weight,5,skia.FontStyle.kUpright_Slant))
        else:
            import glob; p=f"{FD}{name}/package/files/{name}-latin-{weight}-{'italic' if italic else 'normal'}.ttf"
            _c[key]=skia.Typeface.MakeFromFile(p); assert _c[key],p
    return _c[key]
def atlas(sz=64):
    s=skia.Surface(sz*2,sz); c=s.getCanvas(); c.clear(skia.ColorBLACK); f=skia.Font(tf('redaction-100',weight=700),sz*1.0); f.setEdging(skia.Font.Edging.kAntiAlias)
    pt=skia.Paint(Color=skia.ColorWHITE,AntiAlias=True)
    for i,g in enumerate('01'):
        b=skia.Rect(); w=f.measureText(g,bounds=b); c.drawString(g,sz*(i+.5)-b.centerX(),sz/2-b.centerY(),f,pt)
    return np.ascontiguousarray(s.toarray()[:,:,0])
