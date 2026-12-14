"""Stack, checklist and hub graphics. Only project-supplied assets are used."""
from functools import lru_cache
from math import hypot
from PIL import ImageDraw
from render import blank, ease, place, shade, roundbox

NAMES = ("stack", "checklist", "hub", "arc")


def valid(b, file, require, sans, end=None):
    stage=b["stage"]
    if stage=="arc":
        file(b["file"])
        times=b["contacts"]
        require(isinstance(times,list) and 2<=len(times)<=4 and times[0]>=0 and
                all(.32<=v-u<=1.5 for u,v in zip(times,times[1:])),
                "use 2–4 contact times spaced 0.32–1.5 seconds apart")
        require(96<=b.get("size",150)<=205,"arc size must be 96–205 pixels")
        finish=times[-1]+.1
    elif stage=="stack":
        files=b["files"]
        require(isinstance(files,list) and 2<=len(files)<=5,"use 2–5 files")
        for f in files:
            file(f)
        require(0<=b.get("at",.38),"negative stack time")
        finish=b.get("at",.38)+.65
    elif stage=="hub":
        file(b["file"])
        require(2<=len(b["icons"])<=4,"use 2–4 outer icons")
        for f in b["icons"]:
            file(f)
        finish=1.05
    else:
        file(b["file"])
        rows=b["items"]
        require(2<=len(rows)<=4,"use two to four short actions")
        for line in rows:
            require(isinstance(line,str) and line.strip() and sans(60,570).getlength(line)<715,
                    "shorten checklist item")
        times=b.get("times",[.35+.36*i for i in range(len(rows))])
        require(len(times)==len(rows) and times[0]>=0 and all(x<y for x,y in zip(times,times[1:])),
                "supply a rising time per item")
        finish=times[-1]+.33
    if end:
        require(finish<end,"hold the final item longer or start earlier")


@lru_cache(40)
def bullet(value):
    from studio import text
    a=blank(834,96)
    d=ImageDraw.Draw(a)
    d.line([(13,47),(66,47)], "#19191c",6)
    d.line([(44,25),(67,47),(44,69)],"#19191c",6,joint="curve")
    text(a,(104,46),value,60,570,anchor="lm")
    return a


def checklist(im, items, times, t, y=963):
    for i,(name,start) in enumerate(zip(items,times)):
        p=ease((t-start)/.33)
        if p>0:
            place(im,bullet(name),540+56*(1-p),y+i*102+18*(1-p),1,p)


def spread(im, images, t, at=.38, y=655, stride=218, scale=1):
    """Fan from a single registered stack. Front is the first image."""
    count=len(images)
    for j in reversed(range(count)):
        p=ease((t-at-.04*j)/.55)
        i=j-(count-1)/2
        x=540+38*j*(1-p)+stride*i*p
        q=ease((t+.035-.045*j)/.32)
        place(im,images[j],x,y-18*j*(1-p)+36*abs(i)*p+180*(1-q),
              scale*q*((1-p)*(1.17-.06*j)+p*(1-.06*abs(i))),q)


def hub(im, core, nodes, t, y=656):
    # Four corners, a triangular flow or a pair. Draw connecting lines behind art.
    from studio import spin
    targets={
        2:[(213,136),(867,136)],
        3:[(223,-238),(857,-238),(540,282)],
        4:[(224,-232),(856,-232),(224,232),(856,232)]
    }[len(nodes)]
    d=ImageDraw.Draw(im)
    for i,((x,dy),obj) in enumerate(zip(targets,nodes)):
        p=ease((t-.11*i-.08)/.51)
        dx=x-540
        twist=65*p*(1-p)
        u=540+dx*p-twist*dy/300
        v=y+dy*p+twist*dx/300
        if p>0:
            d.line((540,y,u,v),"#4a474e",4)
            place(im,obj,u,v,.7+.3*p,p)
    place(im,core,540,y,.83+.17*ease(t/.39))


def arc_pose(times,t):
    """Use constant gravity between contacts, with shorter hops rising less."""
    step=660/(len(times)-1)
    if t<times[0]:
        return 210, 310*(1-(t/times[0])**2)
    for i,(a,b) in enumerate(zip(times,times[1:])):
        if t<=b:
            p=(t-a)/(b-a)
            return 210+step*(i+p), min(350,900*(b-a)**2)*4*p*(1-p)
    return 870,0


def arc(im,obj,times,t,floor,accent):
    from PIL import ImageFilter
    d=ImageDraw.Draw(im)
    d.line((106,floor,974,floor),"#adaab8",3)
    x,h=arc_pose(times,t)
    for j in range(61):
        at=times[0]+(times[-1]-times[0])*j/60
        a,rise=arc_pose(times,at)
        y=floor-rise-obj.height/2
        d.ellipse((a-3,y-3,a+3,y+3),fill=accent if at<=t else "#ccc8d8")
    shadow=blank(340,86)
    ImageDraw.Draw(shadow).ellipse((65,34,275,52),fill=(30,18,54,175))
    place(im,shadow.filter(ImageFilter.GaussianBlur(10)),x,floor,
          obj.width/185+h/1400,1/(1+h/90))
    for i,at in enumerate(times):
        p=(t-at)/.29
        if 0<=p<1:
            cx=210+660*i/(len(times)-1)
            r=48+83*ease(p)
            d.ellipse((cx-r,floor-r*.16,cx+r,floor+r*.16),
                      outline=accent,width=max(1,round(8*(1-p))))
    place(im,obj,x,floor-h-obj.height/2)


def paint(im,b,base,t):
    from scenes import artwork
    assets=base/"assets"
    top=b.get("above",False)
    y=1065 if top else 665
    if b["stage"]=="arc":
        from studio import BLUE
        size=b.get("size",150)
        obj=artwork(assets/b["file"],size,size,False,False)
        arc(im,obj,b["contacts"],t,1220 if top else 890,BLUE)
        return im,506 if top else 1150
    if b["stage"]=="hub":
        core=artwork(assets/b["file"],305,258,False,b.get("shadow",False))
        nodes=[artwork(assets/f,180,173,False,False) for f in b["icons"]]
        hub(im,core,nodes,t,y)
    elif b["stage"]=="stack":
        n=len(b["files"])
        stride=863/n
        imgs=[artwork(assets/f,round(stride*1.05),530,False,b.get("shadow",True)) for f in b["files"]]
        spread(im,imgs,t,b.get("at",.38),y,stride)
    else:
        items=b["items"]
        times=b.get("times",[.35+.36*i for i in range(len(items))])
        obj=artwork(assets/b["file"],784,383,False,b.get("shadow",True))
        p=ease(t/.44)
        place(im,obj,540,800 if top else 434,.88+.12*p,p)
        checklist(im,items,times,t,1090 if top else 735)
    return im,432 if top else 1325
