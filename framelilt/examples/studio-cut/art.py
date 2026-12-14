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
        h=4+min(64,305*np.mean(abs(chunk))**.82)
        x0=x+w*j/steps
        d.rounded_rectangle((x0,y-h,x0+w/steps*.63,y+h),6,fill=lime if j/steps<p else '#5b5379')
    d.line((x+w*p,y-90,x+w*p,y+90),'white',3)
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
import showcase as show
from render import font
@cache(1)
def desktop():
    y,x=np.mgrid[-1:1:600j,-1:1:1000j]
    rgb=np.zeros((600,1000,3))+[12,9,54]
    for i,c in enumerate([[37,68,245],[125,66,249],[237,154,255],[79,122,255],[211,232,255]]):
        z=y+.45*np.sin(3*x+i*.58)+x*.5+.67-i*.34
        p=(z>0)*np.exp(-np.abs(z)*(3+i*.8))
        rgb=rgb*(1-p[:,:,None])+np.array(c)*p[:,:,None]
    rgb+=np.random.default_rng(6).normal(size=(600,1000,1))*1.5
    a=Image.fromarray(np.uint8(np.clip(rgb,0,255))).convert('RGBA')
    d=ImageDraw.Draw(a);d.rectangle((0,0,999,26),'#171632')
    txt(a,19,12,'  FrameLilt      File      Edit      View      Window      Help',15,580,'white','lm')
    txt(a,979,12,'100%     Mon   9:41 AM',15,580,'white','rm')
    a.alpha_composite(roundbox(470,51,14,'#ffffff57'),(265,542))
    for j,c in enumerate(['#0695fe','#16161b','#409fff','#fafafa','#fd4c4c','#231730','#ffa525','#484855','#2bca77','#4ca5ff']):
        x=277+j*46
        a.alpha_composite(roundbox(36,36,8,c),(x,549))
        if j==5:place(a,mark(),x+18,567,36/512)
        else:txt(a,x+18,566,['/','>_','@','14','▶','','♫','+','✓','↗'][j],17,750,'#ec4555' if j==3 else 'white')
    return a
@cache(1)
def mark():return Image.open(P/'assets/frame.png').convert('RGBA')
def dots(a,x=25,y=25):
    for j,c in enumerate(['#ff6059','#ffbe2c','#27ca40']):
        ImageDraw.Draw(a).ellipse((x+j*25-8,y-8,x+j*25+8,y+8),fill=c)
@cache(4)
def editor(typ):
    a=roundbox(906,484,16,'#20212a','#101117');d=ImageDraw.Draw(a)
    dots(a);mono(a,462,24,'solo-short    /    '+typ.replace('edit.json','story.json'),19,'#d3d3da')
    line(a,[0,50,906,50],'#43444a',1)
    d.rectangle((0,51,202,459),fill='#24252e')
    mono(a,20,77,'EXPLORER',16,'#ababba','lm')
    for j,f in enumerate(['v solo-short','  › assets','  › build','    art.py','    build.py','    captions.srt','    dry.wav','    film.mp4','    story.json','    studio.json']):
        y=113+33*j
        if f.strip()==typ.replace('edit.json','story.json'):d.rectangle((0,y-15,201,y+15),fill='#4b416c')
        mono(a,12,y,f,17,'#fdfdff' if f.strip()==typ else '#c1c1ce','lm')
        if j>2:d.rectangle((31,y-6,42,y+6),fill=['#7ec9ff','#7ec9ff','#91ce92','#f2b6d2','#ba9dff','#f9cf6a','#f9cf6a'][j-3])
    mono(a,21,469,'main   ok     Python                                      UTF-8      Ln 12, Col 8',16,'#9aa2c1','lm')
    if typ=='art.py':
        lines=(P/'art.py').read_text().split('def ball(')[1].split('def pulse')[0]
        lines=('def ball('+lines).splitlines()
    else: lines=['{','  "scene": "after",','  "caption": "There we *go*",','  "stage": "sequence",','  "click_at": 0.78,','  "lead": 0.97,','  "seconds": 2.36,','  "span": 0.6','}']
    if typ=='edit.json': lines=[l.replace('0.78','0.17') for l in lines]
    for j,l in enumerate(lines):
        y=89+j*36
        mono(a,246,y,str(j+1),17,'#777a89','rm')
        mono(a,271,y,l[:46],21,['#bb90ff','#83ded1','#f8c989','#cfcfdf'][j%4],'lm')
    return a
@cache(5)
def desk(typ):
    a=desktop().copy()
    place(a,shade(editor('art.py' if typ=='prompt' else 'story.json')),500,284,.95)
    if typ=='prompt':
        w=roundbox(744,287,18,'#17191e','#23252c')
        dots(w); mono(w,372,24,'Terminal  —  solo-short',19,'#ceced7')
        mono(w,35,93,'>  codex',29,lime,'lm')
        mono(w,35,158,'Make a Short about FrameLilt.',32,'white','lm')
        mono(w,35,207,'Use this video as the demo.',32,'white','lm')
        place(a,shade(w),500,311)
    if typ=='files':
        w=files(True)
        place(a,shade(w),520,294,.85)
    return a
@cache(5)
def device(typ):return show.laptop(desk(typ))
@cache(2)
def files(done):
    a=roundbox(852,440,23,'#fcfcfd','#ececf0');d=ImageDraw.Draw(a)
    dots(a,33,36);txt(a,222,34,'‹     ›      '+('solo-short' if done else '.agents / skills'),27,650,ink,'lm')
    txt(a,792,34,'≡',38,480,grey)
    d.rectangle((0,70,851,437),fill='white');d.rectangle((0,70,183,437),fill='#e9e9ed')
    for j,z in enumerate(['Favorites','  Desktop','  Projects','  Downloads','  Documents','Locations','  Local disk']):
        txt(a,16,106+j*46,z,19 if j in (0,5) else 24,580,grey if j in (0,5) else ink,'lm')
    for i,z in enumerate(['Name','Date modified','Kind']):
        txt(a,[212,502,688][i],98,z,19,520,grey,'lm')
    for j,z in enumerate(['assets','build','film.mp4','captions.srt','story.json'] if done else ['framelilt','  assets','  references','  scripts','  SKILL.md']):
        y=152+j*56; x=212+(30 if not done and j else 0)
        sel=j in ([2,3] if done else [0])
        if sel or j%2==0:d.rounded_rectangle((192,y-26,843,y+26),7,fill='#2876eb' if sel else '#f3f3f5')
        if '.' in z:
            if j==2:place(a,sphere(),x+16,y,.051)
            else:d.rectangle((x+5,y-17,x+28,y+15),fill='white',outline='#aaaaac');line(a,[x+10,y,x+23,y],'#787878',2)
        else:
            d.rounded_rectangle((x,y-14,x+19,y-3),4,fill='#1086ea')
            a.alpha_composite(roundbox(36,24,4,'#9ce4ff','#1ca5f5'),(x,y-10))
        for xx,v,k in [(x+49,z.strip(),29),(503,'Today, 9:41',21),(688,'Folder' if '.' not in z else z.split('.')[-1].upper(),21)]:
            txt(a,xx,y,v,k,540,'white' if sel else ink if k>22 else grey,'lm')
    return a
@cache(6)
def surface(kind):
    if kind=='install':return shade(files(False))
    if kind=='prompt':return shade(desk('prompt'))
    if kind in ('timeline','edit.json'):return shade(editor('story.json' if kind=='timeline' else kind))
    a=roundbox(872,458,22,'#222328','#101015')
    dots(a,34,31);mono(a,436,32,'FrameLilt    /    '+kind,22,'#cac9d4')
    line(a,[0,62,872,62],'#3c3b44',2)
    for j in range(49):
        x=60+15.65*j
        line(a,[x,95,x,95+(23 if j%6==0 else 10)],'#9896a6',2)
        if j%6==0:mono(a,x,138,str(j//6),19,'#9896a6')
    for j,c in enumerate(['#453577','#183e3a']):
        a.alpha_composite(roundbox(772,109,9,c),(50,175+j*124))
    return shade(a)
def place_group(im,layer,y,width,w,h,words,gap=100,above=False):
    scale=width/w
    place(im,layer,540,y,scale)
    return show.anchor(show.ink_bounds(words),y,h*scale,gap,above)
def falling(im,t,x=540,y=920,r=111):
    p=min(1,t/.78); h=446*(1-p*p)
    h+=88*max(0,1-((t-.947)/.167)**2) if t>.78 else 0
    ball(im,x,y-r-h,r,y,.16*math.exp(-((t-.78)/.05)**2))
    pulse(im,x,y,t-.78)
def frame(b,base,words,t,small=False):
    if b["stage"]=="cover":
        import covers
        return covers.poster(base,t)
    name=b['scene']; length=b['frames']/30; u=t/length
    im=bg(0).copy(); d=ImageDraw.Draw(im); cy=1160
    if name=='open':
        p=soft((t-1.25)/.56)
        z=.655+.124*ease(t/.48)+.038*u
        cy=place_group(im,device('prompt'),674-68*p,1200*z,1200,690,words,111)
        pointer(im,833-96*ease(t/1.37),880-139*ease(t/1.37),.58*(1-.15*math.exp(-((t-1.38)/.065)**2)))
        if p>.02:
            place(im,panel(300,516,'#fcfcfc',14),809,568+162*(1-p),p)
            ball(im,809,508+162*(1-p)+105*(1-u),round(63*p)+1)
            txt(im,809,714+162*(1-p),'film.mp4',max(1,round(36*p)),630)
    elif name=='problem':
        q=ease(t/.53)
        y=705+95*q
        for j in range(45):
            x=185+j*16
            h=(15+100*abs(math.sin(j*.36+t*3))**4*math.sin(math.pi*j/44))*(.4+.6*q)
            d.rounded_rectangle((x,y-h,x+8,y+h),4,fill='#b9b9bd' if j/45>u else violet)
        ball(im,540,y-233*q,71+round(22*q))
        cy=1081
    elif name in ('before','after'):
        ok=name=='after'; hit=b["click_at"]
        line(im,[183,920,897,920],'#afaeb5',3)
        falling(im,t)
        q=ease((t-hit)/.105)
        if q:
            place(im,chip('click',41,'#167655' if ok else '#dc4737'),750,736-86*q,q,1-.62*soft((t-hit-.23)/.35))
        x=183+714*min(1,t/1.15)
        line(im,[183,974,x,974],ink,4)
        for j in range(24):
            xx=183+31*j;line(im,[xx,975,xx,985+10*(j%4==0)],grey,2)
        if q:line(im,[183+714*hit/1.15,942,183+714*hit/1.15,996],'#167655' if ok else '#dc4737',9)
        cy=1130
    elif name in ('explain','voice','render'):
        y=1019 if name=='voice' else 692
        place(im,surface('voice.wav' if name=='voice' else 'film.mp4'),540,y)
        if name=='voice':
            mono(im,192,y-5,'voice.wav',31,'white','lm')
            wave(im,b,t,174,y+101,749,109)
        else:
            for j in range(10):
                x=205+74*j; p=(j/9 if name=='explain' else (j+int(t*30))%30/30)
                d.rounded_rectangle((x-34,y-47,x+33,y+46),5,fill='white')
                ball(im,x,y-25+round(52*p*p),15)
            start=270 if name=='explain' else 182
            for j in range(175):
                x=179+4.1*j
                h=2+37*abs(math.sin(j*3.89))*math.exp(-max(0,x-start)/36) if x>=start else 2
                line(im,[x,y+125-h,x,y+125+h],lime,2)
            if name=='explain':
                for j,(x,v,col) in enumerate([(270,'click   0.17','#ffc69b'),(862,'land   0.78',lime)]):
                    if t>.14+j*.99:
                        line(im,[x,y-61,x,y+197],col,4)
                        place(im,chip(v,35,ink,col),x-65*j,y+245, pop((t-.14-j*.99)/.32))
            else:mono(im,816,y-121,f'{int(t*30):03d} f',36,'white','rm')
            x=176+736*min(1,u*1.28)
            line(im,[x,y-96,x,y+193],'white',3)
        cy=show.anchor(show.ink_bounds(words),y,458,142 if name=='explain' else 108,name=='voice')
    elif name=='timeline':
        z=1+.54*soft((t-.09)/.73)-.13*soft((t-1.51)/.5)
        place(im,surface('timeline' if t>=1.22 else 'edit.json'),540+65*(z-1),695,z)
        a=roundbox(800,115,16,'#2c2a3b');q=ease((t-.32)/.33)
        a.alpha_composite(roundbox(140,72,7,'#62579a'),(574,21))
        mono(a,400,55,'"click_at": 0.'+('17' if t<1.12 else '7 ' if t<1.22 else '78')+',',61,lime if t>=1.22 else 'white')
        place(im,shade_cached(),540,699,q)
        place(im,a,540,699,q)
        pointer(im,829-41*ease(t/.72),908-184*ease(t/.77),.68)
        cy=show.anchor(show.ink_bounds(words),695,484*z,93)
    elif name=='badge':
        q=ease(t/.52)

        cy=place_group(im,badge(),685,512*(.27+.51*q+.083*u),512,512,words,135)
    elif name=='kit':
        y=600
        for j,(x,obj,cap) in enumerate([(290,files(False),'SKILL.md'),(790,editor('art.py'),'scripts')]):
            q=ease((t-.25-j*.22)/.52)
            line(im,[540,y,540,y+193,540+(x-540)*q,y+193,540+(x-540)*q,y+383],ink,3)
            place(im,smallpane(j),x,y+378,.5*q)
            if q>.9:mono(im,x,y+540,cap,34,ink)
        place(im,badge(),540,y,.55+.04*u)
        cy=1316
    elif name in ('install','prompt'):
        top=name=='prompt'
        y=1014 if top else 690
        z=(.89 if top else 1)+.082*ease(t/.56)+.035*u
        cy=place_group(im,surface(name),y,z,1,600 if top else 440,words,111,top)
        q=soft(t/1.32)
        pointer(im,862-395*q,y+151-234*q,.68)
        if not top and t<1.3:place(im,folder(),815-395*q,y+90-234*q,.35*(1-soft((t-1)/.3)))
    elif name=='cards':
        for j,i in enumerate([0,5,6]):
            q=soft((t-.18-j*.09)/.6)
            place(im,card(i),540+(j-1)*322*q,988+abs(j-1)*55*q,.91+.04*u)
        cy=505
    elif name=='export':
        z=1-.24*soft((t-1.44)/.64)+.038*u
        cy=place_group(im,device('files'),677,1200*z,1200,690,words,110)
        pointer(im,826-184*ease(t/1.1),857-128*ease(t/1.25),.55)
    elif name=='question':cy=902
    elif name=='replay':
        pic=thumb(0,t+.32).resize((416,740),Image.Resampling.LANCZOS)
        a=roundbox(442,770,60,'#101010')
        a.paste(pic,(13,15),roundbox(416,740,49,'white').getchannel('A'))
        d2=ImageDraw.Draw(a);d2.rounded_rectangle((162,26,280,51),15,fill='black')
        d2.rounded_rectangle((161,730,281,736),3,fill='black')
        z=.91+.11*ease(t/.45)+.05*u
        place(im,panel(442,770,ink,60),540,701,z)
        cy=place_group(im,a,701,z,1,770,words,98)
    elif name=='end':
        cy=place_group(im,badge(),583,338+27*ease(t/.6)+39*u,512,512,words,122)
        place(im,chip('SAKTHIVEL280/Framelilt',48,ink,lime),540,1258,pop((t-.9)/.43))
    im=camera.carry(im,b,t,paper)
    s.lettering(im,words,t,cy,.5,1,'soft')
    if "track" in b:
        im=show.track(im,*b['track'],u,paper=paper)
    im=camera.transition(im,b,t,paper)
    txt(im,540,1633,'merely a solo dev',53,590,'#adadb0')
    if name=='end' and t>length-.42:
        r=soft((t-length+.42)/.39)
        im=Image.blend(im,thumb(0,0),r)
    return im
@cache(1)
def shade_cached():return shade(roundbox(800,115,16,'#2c2a3b'))
@cache(2)
def smallpane(j):return shade(editor('art.py') if j else files(False))
@cache(3)
def card(i):
    a=roundbox(312,559,19,'white')
    a.paste(thumb(i,[2.21,0,0,0,0,1.58,1.85][i]).resize((294,522),Image.Resampling.LANCZOS),(9,9))
    mono(a,156,540,{0:'01',5:'06',6:'07'}[i],17,ink)
    return shade(a)
