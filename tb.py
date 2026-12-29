from engine import *; from shots_b import *; from sheet import sheet
E=Engine(960,540); g=Galaxy(E); w=Web(E); b=Bubbles(E,w)
sheet(E,[lambda d:g.draw(3.,d,dist=.03,inc=.5,az=.4,ta=g.sun),lambda d:g.draw(3.,d,dist=.5,inc=.32,az=.4,ta=g.sun*.6),lambda d:g.draw(3.,d,dist=2.0,inc=.95,az=.2),lambda d:w.draw(3.,d,dist=6.,f=1.8),
 lambda d:w.draw(3.,d,dist=45.,el=.4),lambda d:w.draw(3.,d,dist=60.,el=.4,cmb=.6,gain=.7),lambda d:b.draw(3.,d,dist=1.0,el=.25),lambda d:b.draw(3.,d,dist=2.2,el=.3,az=.3,others=1.,grid=1.)],'build/b.jpg')
