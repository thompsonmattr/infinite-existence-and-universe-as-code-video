from engine import *; from shots_c import *; from sheet import sheet
E=Engine(960,540); d_=DNA(E); a=Atom(E); p=Proton(E); q=Desert(E); f=Foam(E)
sheet(E,[lambda d:d_.draw(3.,d,ro=(58,26,30),ta=(0,0,0),ap=1.2),lambda d:d_.draw(3.,d,ro=(1.5,1.,-290),ta=(0,0,0),f=9.,ap=0.,fog=.004,focus=60),lambda d:a.draw(3.,d),lambda d:a.draw(3.,d,w=(0,0,1,0,0,0),az=.5,el=.5),
 lambda d:a.draw(3.,d,w=(0,1,0,0,0,0),az=.5,el=.3),lambda d:p.draw(3.,d),lambda d:q.draw(3.,d,z=5.3),lambda d:f.draw(3.,d,z=1.),lambda d:f.draw(3.,d,z=1.,bh=.4),lambda d:f.draw(3.,d,z=1.,vox=16.)],'build/c.jpg')
