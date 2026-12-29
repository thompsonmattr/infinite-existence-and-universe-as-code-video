from engine import *; from shots_a import *; from sheet import sheet
E=Engine(960,540); c=Cell(E); e=Earth(E); s=Sun(E)
sheet(E,[lambda d:c.draw(3.,d,dist=4.4,yaw=.3),lambda d:c.draw(3.,d,dist=4.4,yaw=.6,g=1.0,corona=0),lambda d:e.draw(3.,d,R=.78,yaw=2.2,sunA=.35),lambda d:s.draw(3.,d,R=.72,pl=(.2,.1,.009)),lambda d:c.draw(3.,d,dist=4.4,yaw=.6,g=2.5,corona=0),(lambda d:c.draw(3.,d,dist=4.4,yaw=.3),dict(bits=1.,cell=12.))],'build/a.jpg')
