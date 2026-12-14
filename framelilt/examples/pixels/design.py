"""Original layered alpine illustration for a resolution demonstration."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFilter
from random import Random

root = Path(__file__).parent / "assets"
root.mkdir(exist_ok=True)
rng = Random(73)
w,h = 1600,1000
sky = Image.new("RGB",(1,4))
sky.putdata([(18,71,112),(74,182,210),(251,212,149),(246,104,48)])
im = sky.resize((w,h))
d = ImageDraw.Draw(im)
d.ellipse((902,124,1258,480), fill="#fff0b4")
for x,y,size in [(257,172,118),(467,280,65),(1186,322,67),(1412,209,39)]:
    for i in range(5):
        a,b = x+i*size*.61,y+rng.randrange(12)
        d.ellipse((a,b,a+size,b+size*.18), fill="#faeed2")
for i,(x,y,r,color) in enumerate([(330,242,470,"#4e8499"),(821,329,438,"#458593"),(1365,389,505,"#316574")]):
    d.polygon([(x-r,670),(x-r*.42,y+119),(x-r*.23,y+132),(x,y),
               (x+r*.21,y+111),(x+r*.30,y+94),(x+r,670)],fill=color)
    d.polygon([(x,y),(x+r*.21,y+111),(x+r*.30,y+94),(x+r,670),(x+73,670)],fill="#23556b")
    d.polygon([(x-r*.23,y+132),(x,y),(x+r*.21,y+111),(x+39,y+84),
               (x+15,y+116),(x-14,y+80),(x-40,y+118)], fill="#fff3da")
d.rectangle((0,648,w,h),fill="#50b4bc")
for _ in range(390):
    x,y = rng.randrange(w),rng.randrange(650,h)
    d.line((x,y,x+rng.randrange(8,91),y),fill="#ffedbb" if abs(x-1090)<110 else "#85d2c2",width=rng.randint(1,5))
for i,ink in enumerate(["#164a53","#0f383b","#052934"]):
    for x in range(0,w,6):
        y = 674+113*i+round(74*math.sin(x/240+i*.45))
        if 640-i*150 < x < 1300+i*103:
            continue
        height = rng.randint(12,35+90*i)
        d.polygon([(x-20,y),(x,y-height),(x+20,y)],fill=ink)
        d.rectangle((x,y-2,x+6,h),fill=ink)
d.polygon([(837,750),(939,750),(921,766),(859,766)],fill="#152936")
d.polygon([(896,740),(896,611),(838,740)],fill="#ff522c")
d.polygon([(905,740),(905,648),(944,740)],fill="#ffe6a3")
frame=Image.new("RGBA",(1680,1080),"white")
frame.paste(im,(40,40))
frame.save(root/"lake.png")
for side in ("width","height"):
    a=Image.new("RGBA",(420,420))
    dr=ImageDraw.Draw(a)
    dr.rounded_rectangle((16,16,404,404),76,"#19242b")
    dr.rectangle((81,117,339,303),outline="#f8f3e8",width=8)
    for x,sign in [(53,-1),(367,1)]:
        dr.line((x,210,210,210),fill="#ff663a",width=17)
        dr.polygon([(x,210),(x-51*sign,173),(x-51*sign,247)],fill="#ff663a")
    if side=="height":
        a=a.transpose(Image.Transpose.ROTATE_90)
    a.save(root/(side+".png"))
