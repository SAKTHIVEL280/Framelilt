from build import *
from art import *
a=blank(1060,866)
place(a,panel(840,435,ink,49),526,517)
mono(a,180,402,'motion.py',42,'#b2abc9','lm')
for j,v in enumerate(['def bounce(t):','    draw(dot, t)']):
    mono(a,179,520+j*91,v,63,lime if j==0 else "white","lm")
for j in range(3):
    x=787+j*41
    ImageDraw.Draw(a).ellipse((x,391,x+19,410),fill='#a89dbd')
ball(a,734,211,187,420)
pointer(a,740,631,1.19)
for j in range(3):
    angle=(-145+28*j)*math.pi/180
    x,y=512,299
    line(a,[x+79*math.cos(angle),y+79*math.sin(angle),x+154*math.cos(angle),y+154*math.sin(angle)],violet,14)
a.save(P/'assets/cover-art.png')
