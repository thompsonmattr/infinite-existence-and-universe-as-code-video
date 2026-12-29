import sys
from engine import *; from shots_b import Web; from shots_c import Foam,Proton,Atom; from shots_d import *; from sheet import sheet
E=Engine(960,540); w=Web(E,2_000_000); c=Cantor(E); l=Life(E); b=Bit(E); h=Hole(E); o=Holo(E,w); k=Code(E); i=Iris(E,w); f=Foam(E); p=Proton(E)
sheet(E,[lambda d:c.draw(3.,d,dist=5.,el=.3),lambda d:c.draw(6.,d,dist=9.,el=.42),lambda d:l.draw(3.,d,now=120,dist=230,el=1.45,az=0.,gridl=1.),lambda d:l.draw(3.,d,now=330,dist=420,el=.42,az=.7),
 lambda d:b.draw(3.,d,er=-1),lambda d:b.draw(3.,d,er=1.1),lambda d:h.draw(3.,d),lambda d:h.draw(3.,d,dist=6.5,tiles=1.,el=.2),lambda d:o.draw(3.,d,lift=0.,el=.7),lambda d:o.draw(3.,d,lift=1.,el=.35),
 lambda d:k.draw(3.,d,mv=(.2,.1)),lambda d:k.draw(3.,d,er=.7),lambda d:i.draw(3.,d),lambda d:f.draw(3.,d,z=1.),lambda d:f.draw(3.,d,z=1.,vox=16.),lambda d:p.draw(3.,d)],'build/d.jpg',cols=2)
