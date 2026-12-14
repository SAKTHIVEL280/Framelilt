"""Regenerate the outlines and raster exports with fontTools and librsvg."""
from pathlib import Path
import subprocess
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

root=Path(__file__).resolve().parent
asset=root.parent/'framelilt/assets'
ink='#17132D'
acid='#C1FB70'
iris='#7142F5'
glow='#A48AFF'
white='#F8F6FF'
def svg(w,h,content):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{content}</svg>'

def export(name,w,h,content,raster=None):
    path=root/(name+'.svg')
    path.write_text(svg(w,h,content)+'\n')
    if raster:
        subprocess.run(['rsvg-convert','-w',str(raster),str(path),'-o',str(root/(name+'.png'))],check=True)

def shape(main=acid,back=glow,orb=white):
    return f'''<path fill="{back}" d="M129 172L230 121L174 381Q171 394 158 399L76 427Z"/>
<path fill="{main}" d="M139 137Q142 121 160 116L380 67Q396 64 392 80L381 131Q378 146 361 150L122 204Z"/>
<path fill="{main}" d="M113.4 247L287 208Q299 205 296 218L284 274Q282 286 270 289L96.5 328Z"/>
<circle fill="{orb}" cx="374" cy="228" r="41"/>'''
def icon():
    return f'<rect width="512" height="512" rx="114" fill="{ink}"/>'+shape()
def group(obj,x,y,scale=1):
    return f'<g transform="translate({x} {y}) scale({scale})">{obj}</g>'

face=TTFont(asset/'AdwaitaSans-Regular.ttf')
print([a.axisTag for a in face['fvar'].axes])
font=instantiateVariableFont(face,{'wght':735,**({'opsz':32} if 'opsz' in [a.axisTag for a in face['fvar'].axes] else {})})
glyphs=font.getGlyphSet()
def lettering(value,height,fill,tracking=-.035):
    k=height/font['OS/2'].sCapHeight
    n=0
    shapes=[]
    for c in value:
        name=font.getBestCmap()[ord(c)]
        glyph=glyphs[name]
        pen=SVGPathPen(glyphs)
        glyph.draw(TransformPen(pen,(k,0,0,-k,n,height)))
        shapes.append(f'<path d="{pen.getCommands()}"/>')
        n+=glyph.width*k+height*tracking
    return f'<g fill="{fill}">'+''.join(shapes)+'</g>',n
def word(c):
    return lettering('FrameLilt',109,c,-.048)[0]
export('icon',512,512,icon(),512)
export('symbol',512,512,shape(iris,ink,iris),1024)
export('mono',512,512,shape(ink,ink,ink))
for name,c in [('wordmark',ink),('wordmark-inverse',white)]:
    export(name,842,184,group(icon(),0,0,184/512)+group(word(c),211,39),1684)
print(lettering("FrameLilt",109,ink,-.048)[1])
# A wide banner with a series of frames that follow a bouncing point.
from math import sin, pi
back=f'<rect width="1600" height="550" rx="42" fill="{ink}"/>'
for x in range(862,1584,52):
    for y in range(18,550,52):
        back+=f'<circle cx="{x}" cy="{y}" r="1.8" fill="#3F356B"/>'
for j in range(12):
    t=j/11
    x=938+539*t
    y=357-214*4*t*(1-t)
    a=-28+55*t
    back+=f'<rect x="{x-58}" y="{y-76}" width="116" height="152" rx="22" fill="{ink}" stroke="{glow}" stroke-width="3" opacity="{.36+t*.60}" transform="rotate({a} {x} {y})"/>'
    if 0<j<11:
        back+=f'<circle cx="{x}" cy="{y}" r="5" fill="{white}"/>'
back+=f'<circle cx="1477" cy="357" r="46" fill="{acid}"/>'
back+=group(shape(),60,121,.51)+group(word(white),313,190,.82)
back+=group(lettering('Motion graphics, written in code.',32,white,-.02)[0],104,364)
export("banner",1600,550,back,1600)
# Visual reference page
sheet=f'<rect width="1280" height="970" fill="#F0EFF5"/>'
sheet+=group(back,40,40,.75)
sheet+=group(icon(),52,505,.45)
sheet+=group(shape(iris,ink,iris),330,505,.45)
sheet+=group(shape(ink,ink,ink),600,505,.45)
for i,size in enumerate([96,48,32,16]):
    sheet+=group(icon(),871+[0,119,192,253][i],623-size/2,size/512)
for i,(v,c) in enumerate([('Ink',ink),('Iris',iris),('Lilac',glow),('Lime',acid),('Paper',white)]):
    x=40+244*i
    sheet+=f'<rect x="{x}" y="795" width="224" height="132" rx="19" fill="{c}"/>'
    for y,cap,sz in [(822,v,24),(876,c,17)]:
        sheet+=group(lettering(cap,sz,ink if i>=2 else white)[0],x+22,y)
export("identity",1280,970,sheet,1280)
(asset/'framelilt.png').write_bytes((root/'icon.png').read_bytes())
