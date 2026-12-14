"""Project-specific motion design for the FrameLilt explainer. Output is 1080 x 1920."""
import math, json
from pathlib import Path
from functools import lru_cache as cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import studio as s
import camera,layouts
from render import roundbox, shade, place, blank, ease, pop, label, MONO
P=Path(__file__).resolve().parent
ink='#17132D'; violet='#7142F5'; lime='#C1FB70'; grey='#807f89'; paper='#f2f2f2'
clamp=s.clamp
def soft(t):
    v=clamp(t); return v*v*(3-2*v)
def txt(im,x,y,v,size=48,w=600,c=ink,anchor="mm"):
    s.text(im,(x,y),v,size,w,c,anchor)
def mono(im,x,y,v,k=37,c=ink,anchor="mm",limit=890):
    label(im,x,y,v,k,c,MONO,anchor,limit)
def line(im,pts,c=ink,w=4):
    ImageDraw.Draw(im).line(pts,c,w,joint="curve")
@cache(12)
def bg(style=1):
    a=Image.new("RGB",(1080,1920),paper)
    d=ImageDraw.Draw(a)
    if style:
        for x in range(60,1080,96):
            for y in range(126,1590,96):
                v=int(242-max(0,1-((x-540)/566)**4-((y-760)/758)**4)*40)
                if style==2:
                    d.ellipse((x-2,y-2,x+2,y+2),fill=(v,)*3)
                else:
                    for dx,dy in [(7,0),(0,7)]: d.line((x-dx,y-dy,x+dx,y+dy),(v,)*3,2)
    return a
@cache(32)
def chip(v,k=48,fill=ink,c='white'):
    w=round(s.sans(k,640).getlength(v)+k*1.05); h=round(k*1.58)
    a=roundbox(w,h,round(h*.28),fill)
    txt(a,w/2,h*.47,v,k,640,c)
    return a
@cache(2)
def sphere():
    n=660
    yy,xx=np.mgrid[-1:1:n*1j,-1:1:n*1j]
    zz=np.sqrt(np.maximum(0,1-xx*xx-yy*yy))
    l=np.maximum(0,-.47*xx-.68*yy+.49*zz)
    rgb=np.array([39.,6,122])+l[:,:,None]*[92,75,150]
    rgb+=(np.maximum(0,-.29*xx-.46*yy+.839*zz)**48)[:,:,None]*[141,165,116]
    rgb+=((1-zz)**2)[:,:,None]*[85,76,130]
    rgb+=(np.exp(-((yy-.73)**2+(xx-.12)**2)/.122))[:,:,None]*[55,10,97]
    a=np.clip(1.004-np.sqrt(xx**2+yy**2),0,.006)/.006
    return Image.fromarray(np.clip(np.dstack((rgb,a*255)),0,255).astype("uint8"))
@cache(1)
def contact():
    a=blank(640,180)
    ImageDraw.Draw(a).ellipse((90,70,550,110),fill=(27,6,63,205))
    return a.filter(ImageFilter.GaussianBlur(19))
def ball(im,x,y,r,floor=None,squash=0):
    if floor is not None:
        gap=max(0,floor-y-r)
        place(im,contact(),x+12,floor, r/188+.11+gap/2050,.9/(1+gap/138))
    a=sphere().resize((round(2*r*(1+squash*.65)),round(2*r*(1-squash))),Image.Resampling.LANCZOS)
    place(im,a,x,y+r*squash)
def pulse(im,x,y,t,c=violet):
    if 0<=t<.32:
        p=t/.32; r=60+120*ease(p)
        a=blank(400,400)
        ImageDraw.Draw(a).ellipse((200-r,200-r*.22,200+r,200+r*.22),outline=c,width=max(1,round(9*(1-p))))
        place(im,a,x,y,1,(1-p)**.8)
@cache(2)
def badge():
    a=Image.open(P/'assets/frame.png').convert('RGBA')
    return shade(a)
@cache(1)
def mouse():
    a=blank(172,200); d=ImageDraw.Draw(a)
    pts=[(25,17),(29,151),(62,123),(90,182),(122,166),(93,112),(141,109),(25,17)]
    d.polygon(pts,ink);d.line(pts,'white',10,joint='curve')
    return shade(a)
def pointer(im,x,y,scale=.82):
    place(im,mouse(),x+61*scale,y+83*scale,scale)
@cache(1)
def button():
    a=roundbox(484,176,88,'#5631cb','#3e179e')
    a.alpha_composite(roundbox(484,151,76,'#885bff',violet))
    txt(a,242,72,'Play',77,710,'white')
    return shade(a)
@cache(2)
def folder():
    a=blank(546,422);d=ImageDraw.Draw(a)
    d.rounded_rectangle((0,8,246,186),32,fill='#4621b0')
    d.rounded_rectangle((0,49,545,415),36,fill='#4621b0')
    for i in range(3):
        sheet=roundbox(457,240,18,'#ffffff','#e8e3ff')
        a.alpha_composite(sheet.rotate(4-i*3,expand=True,resample=Image.Resampling.BICUBIC),(34,64+i*12))
    a.alpha_composite(roundbox(546,277,38,'#9f82ff','#6439ef'),(0,143))
    mono(a,273,272,'framelilt',57,'white')
    return shade(a)
@cache(8)
def panel(w,h,fill='white',radius=38):
    return shade(roundbox(w,h,radius,fill))
@cache(6)
def fileicon(ext,color):
    a=blank(282,344)
    d=ImageDraw.Draw(a)
    d.rounded_rectangle((0,0,281,343),27,fill='white')
    d.polygon([(199,-2),(285,85),(285,-2)],fill=(0,0,0,0))
    d.polygon([(198,0),(281,84),(198,84)],fill='#dfdcec')
    for j in range(3):
        d.rounded_rectangle((40,122+j*24,235-j*22,130+j*24),4,fill='#d6d3df')
    d.rounded_rectangle((26,216,255,305),16,fill=color)
    mono(a,141,258,ext,48,'white')
    return shade(a)
@cache(1)
def beats():
    return json.loads((P/'build/timeline.json').read_text())
@cache(1)
def waves():
    from sound import read
    return read(P/'build/voice.wav')
def wave(im,b,t,x,y,w,steps=55):
    a=waves()[b['start']*800:(b['start']+b['frames'])*800]
    p=clamp(t*30/b['frames']); d=ImageDraw.Draw(im)
    for j,chunk in enumerate(np.array_split(a,steps)):
        h=7+min(110,510*np.mean(abs(chunk))**.82)
        x0=x+w*j/steps
        d.rounded_rectangle((x0,y-h,x0+w/steps*.63,y+h),6,fill=lime if j/steps<p else '#5b5379')
    d.line((x+w*p,y-142,x+w*p,y+142),'white',3)
def accent(im,t):
    for j in range(5):
        w=math.radians(j*37-143)
        r=215+55*ease(t/.33)
        dx,dy=math.cos(w),math.sin(w)
        line(im,[540+dx*r,614+dy*r,540+dx*(r+50),614+dy*(r+50)],violet,10)
def code(im,x,y,heading,rows,t,focus=-1):
    h=166+len(rows)*82
    place(im,panel(881,h,ink),x,y)
    left=x-389; top=y-h/2
    for i,c in enumerate(['#ff796f','#ffc664',lime]):
        ImageDraw.Draw(im).ellipse((left+i*36,top+44,left+21+i*36,top+65),fill=c)
    mono(im,x+40,top+53,heading,34,'#d2cce9')
    for j,row in enumerate(rows):
        y0=top+145+j*82
        if j==focus:
            r=ease((t-.47)/.44)
            if r>.02:
                ImageDraw.Draw(im).rounded_rectangle((left-12,y0-31,left+785*r,y0+34),11,fill='#453677')
        mono(im,left+8,y0,row,43,lime if j==focus else '#ffffff','lm',752)
@cache(10)
def captions(i):
    return s.typography(beats()[i])
def thumb(i,t):
    b=beats()[i]
    return frame(b,P,captions(i),t,True)
@cache(6)
def card(i):
    a=roundbox(312,564,27,'white')
    pic=thumb(i,[.74,.59,.66][i]).resize((290,516),Image.Resampling.LANCZOS)
    a.paste(pic,(11,18))
    mono(a,156,537,'0'+str(i+1),19,ink)
    return shade(a)
def mini(im,local_t):
    sec=local_t%4.833
    i=0 if sec<1.4 else (1 if sec<3.2 else 2)
    pic=thumb(i,sec-[0,1.4,3.2][i]).resize((408,725),Image.Resampling.LANCZOS)
    a=roundbox(442,786,68,ink)
    a.paste(pic,(17,29),roundbox(408,725,52,'white').getchannel('A'))
    ImageDraw.Draw(a).rounded_rectangle((154,43,288,68),13,fill=ink)
    ImageDraw.Draw(a).rounded_rectangle((146,733,296,740),5,fill=ink)
    place(im,panel(442,786,ink,68),540,650)
    place(im,a,540,650)

def ruler(im,t,onset,ok):
    left=217; right=863
    x=left+(right-left)*onset/.78
    head=left+(right-left)*clamp(t/.78)
    color='#237344' if ok else '#b23b29'
    line(im,[left,996,right,996],'#cbc6d9',4)
    line(im,[left,996,head,996],ink,5)
    for j in range(27):
        tick=left+j*(right-left)/26
        line(im,[tick,997,tick,1007+9*(j%5==0)],grey,2)
    line(im,[right,957,right,1021],violet,6)
    if t>=onset:
        d=ImageDraw.Draw(im)
        d.ellipse((x-13,983,x+13,1009),fill=color)
        if not ok:line(im,[x,972,head,972],color,4)
    if t>.78:pulse(im,right,995,t-.78,violet)

def frame(b,base,words,t,small=False):
    if b["stage"]=="cover":
        import covers
        return covers.poster(base,t)
    name=b['scene']; length=b['frames']/30; u=t/length
    im=bg(2 if name in ('bounce','watch','cards','click','replay','end') else (0 if name in ('words','question','before','after') else 1)).copy()
    d=ImageDraw.Draw(im); cy=1280; zoom=1
    if name=='watch':
        # Hand off at the exact entry position and radius of the first arc.
        move=soft((t-.97)/(length-.97-1/30))
        r=(148+42*ease((t+.08)/.42))*(1-move)+70*move
        x=540-338*move
        y=(563-45*math.sin(u*math.pi))*(1-move)+492*move
        ball(im,x,y,r,904-12*move)
        cy=1205
    elif name=='bounce':
        cy=1168
        for i in range(66):
            q=i/65
            h=4*(q*2%1)*(1-q*2%1)
            x=202+676*q; y=822-325*h
            d.ellipse((x-3,y-3,x+3,y+3),fill=violet if t>.3+q*1.2 else '#c5bfd7')
        line(im,[116,892,964,892],'#b8afc8',3)
        q=(t-.3)/.6; fr=q%1
        x=202+338*min(2,q) if q>=0 else 202
        y=822-325*4*fr*(1-fr) if 0<=q<=2 else (822-330*(1-(t/.3)**2) if q<0 else 822-55*max(0,1-((t-1.63)/.13)**2))
        for j in range(3):pulse(im,202+338*j,892,t-.3-.6*j)
        ball(im,x,y,70,892,.16*max(0,1-min(fr,1-fr)*8))
    elif name=='click':
        r=math.exp(-((t-.39)/.083)**2)
        place(im,button(),540,660+9*r,1-.07*r)
        q=soft(t/.36)
        pointer(im,849-195*q,941-255*q,1-.08*r)
        if .36<t<.65:
            for i in range(5):
                angle=math.radians(i*44+155)
                for r1 in [54+180*(t-.36)]:
                    line(im,[654+r1*math.cos(angle),686+r1*math.sin(angle),654+(r1+31)*math.cos(angle),686+(r1+31)*math.sin(angle)],ink,5)
    elif name=='words':
        cy=878
        for j in range(5):
            p=soft((t-.11*j)/.38)
            h=(48+abs(88*math.sin(5*t+j*.98)))*p
            d.rounded_rectangle((413+54*j,480-h/2,448+54*j,480+h/2),17,fill=violet if j==1 else ink)
        if t>1.17: line(im,[306,1208,306+465*ease((t-1.17)/.44),1208],violet,8)
    elif name=='code':
        code(im,540,650,'motion.py',['for frame in frames:', '    draw_dot(x, y)', '    render(frame)'],t,1)
        pointer(im,835-100*ease(t/.53),815-116*ease(t/.51))
    elif name=='badge':
        z=pop((t+.02)/.58)
        place(im,badge(),540,628-32*u,.44+.39*z)
        if .23<t<.83:
            r=clamp((t-.23)/.60)
            for j in range(8):
                angle=j*math.pi/4+.2
                dx,dy=math.cos(angle),math.sin(angle)
                dist=275+ease(r)*103
                tail=dist+60*math.sin(r*math.pi)
                line(im,[540+dx*dist,609+dy*dist,540+dx*tail,609+dy*tail],violet if j%2 else ink,max(1,round(10*(1-r))))
        cy=1105
    elif name=='kit':
        # The three orbiting symbols are drawn for the subject.
        nodes=[]
        for j in range(3):
            a=roundbox(183,183,91,'white')
            draw=ImageDraw.Draw(a)
            if j==0:
                draw.polygon([(44,132),(87,55),(117,96),(132,83),(152,132)],ink)
                draw.ellipse((106,37,140,71),fill=violet)
            elif j==1:
                for k,h in enumerate([24,52,90,66,36]):
                    x=37+k*23
                    draw.rounded_rectangle((x,91-h/2,x+15,91+h/2),7,fill=violet if k==2 else ink)
            else:
                draw.polygon([(66,45),(66,137),(143,91)],violet)
                draw.line((44,58,44,124),ink,8)
            nodes.append(shade(a))
        core=folder().resize((549,476),Image.Resampling.LANCZOS)
        layouts.hub(im,core,nodes,t,615)
        cy=1273
    elif name=='install':
        q=soft((t-.44)/.87)
        place(im,panel(893,311),540,810)
        mono(im,540,723,'.agents/skills/',47,grey)
        mono(im,540,850,'framelilt/',66,violet)
        if t>1.44:
            s.mark(im,540,849,238,73,(t-1.44)/.59,violet)
        if q<1:
            place(im,folder(),540,361+413*q,.66-.45*q,1-q**3)
            pointer(im,699-36*q,413+412*q,.73)
        if t>1.29:
            place(im,chip('SKILL.md',46,ink,lime),540,978,pop((t-1.29)/.32))
            place(im,badge(),540,390,.4*pop((t-1.29)/.36))
        cy=1322
    elif name=='prompt':
        place(im,panel(868,580),540,673)
        mono(im,173,468,'CODEX',36,grey,'lm')
        for j,v in enumerate(['Make a Short about','FrameLilt. Use the video','itself as the demo.']):
            n=round(len(v)*clamp((t-.04-j*.35)/.39))
            txt(im,173,585+94*j,v[:n],69,585,ink,'lm')
        d.ellipse((816,830,924,938),fill=violet)
        line(im,[870,911,870,854,850,874,870,854,890,874],'white',7)
        pointer(im,915-35*ease((t-1.75)/.77),1007-114*ease((t-1.75)/.77),.80*ease((t-.65)/.28))
        pulse(im,873,878,t-2.52)
    elif name=='cards':
        layouts.spread(im,[card(i) for i in range(3)],t,.55,611,318,.94)
    elif name=='voice':
        place(im,panel(874,500,ink),540,686)
        mono(im,166,506,'voice.wav',38,'white','lm')
        mono(im,924,506,f'{min(t,b["speech"]):.2f} s',32,lime,'rm')
        wave(im,b,t,161,730,764)
        cy=1228
    elif name=='sound':
        place(im,panel(885,474,ink),540,659)
        mono(im,173,498,'CLICK',31,lime,'lm')
        q=soft((t-.5)/1.12)
        x=290+422*q
        mono(im,908,498,f'{.17+.61*q:.2f} s',43,'white','rm')
        for j in range(33):
            x0=158+j*23.8
            line(im,[x0,571,x0,571+(35 if j%4==0 else 15)],'#c0b9de',3)
        d.rounded_rectangle((158,644,921,791),24,fill='#393453')
        for j in range(74):
            xx=181+j*9.8
            h=4+44*math.exp(-abs(xx-712)/46)*abs(math.sin(j*1.92))
            line(im,[xx,716-h,xx,716+h],'#8f86ad',5)
        line(im,[712,552,712,818],lime,4)
        mono(im,632,849,'LAND',26,lime,'rm')
        place(im,chip('click',50,violet),x,715)
        pointer(im,x+8,727,.78)
    elif name in ('before','after'):
        ok=name=='after'; onset=b['cues'][0][0]
        y=327+503*min(1,t/.78)**2
        if t>.78:
            y-=64*max(0,1-((t-.93)/.15)**2)
        line(im,[178,917,902,917],ink,4)
        ball(im,540,y,87,917,.14*math.exp(-((t-.78)/.04)**2))
        pulse(im,540,917,t-.78)
        q=ease((t-onset)/.12)
        place(im,chip('click!',53, '#237344' if ok else '#b23b29'),792,735,.75+.25*q,q*(1-.52*soft((t-onset-.26)/.3)))
        # The time ruler is identical on both takes. The marker follows the actual cue.
        ruler(im,t,onset,ok)
        cy=1182
        place(im,chip(f'{onset:.2f} s',49,ink,lime if ok else 'white'),540,1379,pop((t-onset)/.33))
    elif name=='timeline':
        code(im,540,651,'story.json',['"cues": [','  [0.78, "snap",0.18,0]',']'],t,1)
        if t>.69:
            w=round(120*ease((t-.69)/.42))
            line(im,[232,701,232+w,701],lime,6)
            pointer(im,419-100*ease((t-.69)/.39),798-87*ease((t-.69)/.39))
        cy=1173
    elif name=='render':
        for j in range(-1,2):
            f=round(t*30)+j+1
            x=540+j*335
            if j==0:place(im,roundbox(328,510,29,violet),x,626)
            place(im,panel(310,490,'white',22),x,626)
            phase=(f%18)/18
            yy=714-240*4*phase*(1-phase)
            line(im,[x-115,766,x+115,766],'#d6cfe8',3)
            ball(im,x,yy,51,768)
            mono(im,x,822,f'{f:03d}',31,grey)
        mono(im,540,980,'30 FPS',45,ink)
    elif name=='export':
        q=soft((t-.66)/.67)
        for j,(ext,c) in enumerate([('MP4',violet),('SRT',ink)]):
            r=pop((t-.03-j*.84)/.45)
            if r>0:
                place(im,fileicon(ext,c),540+(-166 if not j else 166)*q,565-100*q+110*(1-r),r*(1.14-.28*q))
        layouts.checklist(im,["Local render","1080 × 1920 video","Separate captions"],[.92,1.58,2.68],t,787)
        cy=1332
    elif name=='question':
        cy=918
        for j in range(2):
            q=soft((t-.18)/.55)
            x=151+j*778; y=449+j*938
            sign=1-2*j
            line(im,[x,y+sign*q*94,x,y,x+sign*q*94,y],violet,9)
    elif name=='replay':
        mini(im,t+0.28)
        cy=1304
    elif name=='end':
        place(im,badge(),540,525,.64+.1*pop(t/.5))
        cy=936
        if t>.33:place(im,chip('on GitHub',62,ink,lime),540,1115,pop((t-.33)/.5))
        mono(im,540,1318,"SAKTHIVEL280/Framelilt",48,ink)
    if name in ('prompt','voice','cards','click'):
        offset={'prompt':424,'voice':396,'cards':425,'click':393}[name]
        lower=Image.new('RGB',im.size,paper)
        lower.paste(im,(0,offset))
        im=lower
    im=camera.carry(camera.move(im,b,t),b,t,paper)
    cy,zoom=camera.words_pose(b,t,cy,zoom)
    if name in ("words","question"):
        zoom=.85+.15*ease(t/.47)+.038*u
    s.lettering(im,words,t,cy,.5 if name=='end' else u,zoom,b.get("entrance","rise"))
    im=camera.transition(im,b,t,paper)
    if not small:
        txt(im,540,1588,"merely a solo dev",48,610,"#99979f")
    if name=="end" and t>length-.86:
        r=soft((t-length+.86)/(.86-1/30))
        fresh=bg(2).copy()
        txt(fresh,540,1588,"merely a solo dev",48,610,"#99979f")
        im=Image.blend(im,fresh,soft(r/.53))
        # Bring the dot back to its opening position and velocity.
        x=540+196*math.sin(math.pi*r)
        y=525-184*math.sin(math.pi*r)+38*r
        ball(im,x,y,round(26+140*r),904)
        s.lettering(im,captions(0),-.105*(1-soft((r-.68)/.32)),1205,0,1)
        if r>.84:im=Image.blend(im,frame(beats()[0],P,captions(0),0),soft((r-.84)/.16))
    return im
