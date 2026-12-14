"""Build phone-size cover comparisons and export an actual selectable frame."""
import json
import math
import subprocess as sp
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps, ImageStat
from render import place, roundbox, shade, ease

NAMES = ("focus", "type", "press")


def config(base):
    obj = json.loads((base/"cover.json").read_text(encoding="utf-8"))
    if obj.get("design","focus") not in NAMES:
        raise ValueError("Use focus, type or press in cover.json")
    if not all(isinstance(obj.get(k),str) and obj[k].strip() for k in ("file","line","punch")):
        raise ValueError("Cover needs file, line and punch")
    if not (base/"assets"/obj["file"]).is_file():
        raise ValueError("Missing cover artwork")
    if not isinstance(obj.get("approach",0),(float,int)) or not 0 <= obj.get("approach",0) <= 10:
        raise ValueError("Cover approach must be 0–10 seconds")
    return obj


def fit(value, maxsize, weight, width=865):
    from studio import sans
    for size in range(maxsize, min(54,maxsize-10), -2):
        f = sans(size,weight)
        if f.getlength(value) <= width:
            return f
    raise ValueError("Shorten the cover line: " + value)


@lru_cache(6)
def layers(base, design):
    from studio import grid
    cfg=config(base)
    studio=json.loads((base/"studio.json").read_text())
    accent=studio.get("accent","#6236eb")
    bg=grid(2 if design=="press" else 1).copy()
    ink="#181524"
    a=Image.open(base/"assets"/cfg["file"]).convert("RGBA")
    art=ImageOps.contain(a,(888,730),Image.Resampling.LANCZOS)
    if cfg.get("shadow",True):
        art=shade(art)
    fg=Image.new("RGBA",bg.size)
    d=ImageDraw.Draw(fg)
    first, second=cfg["line"],cfg["punch"]
    top=design=="type"
    cy=539 if top else 1210
    y=1126 if top else 621
    f=fit(first,133,510)
    g=fit(second,168,790,805)
    d.text((540,cy-103),first,font=f,anchor="mm",fill=ink)
    w=round(g.getlength(second))
    if design=="focus":
        h=round(g.size*1.35)
        plate=roundbox(w+76,h,round(h*.16),ink)
        place(fg,plate,540,cy+100)
        d.text((540,cy+94),second,font=g,anchor="mm",fill="white")
    else:
        d.text((540,cy+94),second,font=g,anchor="mm",fill=ink)
        if design=="type":
            for x in range(w):
                v=round(cy+g.size*.74+90-14*math.sin(x*math.pi/w))
                d.line((540-w/2+x,v,540-w/2+x,v+9),accent,2)
        else:
            for x in range(65,1005,20):
                for edge in (cy-219,cy+223):
                    d.line((x,edge,x+10,edge),ink,3)
            for y0 in range(cy-219,cy+223,20):
                for edge in (65,1005):
                    d.line((edge,y0,edge,y0+10),ink,3)
    credit=cfg.get("credit",studio.get("credit",""))
    if credit:
        d.text((540,1588),credit,font=fit(credit,48,610,790),anchor="mm",fill="#898791")
    return bg,art,y,fg


def poster(base, t=1, design=None):
    if design is None:
        design=config(base).get("design","focus")
    bg,art,y,fg=layers(base,design)
    im=bg.copy()
    p=ease(t/.38)
    approach=config(base).get("approach",0)
    if approach:
        p*=.35+.65*min(1,t/approach)
    place(im,art,540,y+42*(1-p),.94+.06*p)
    place(im,fg,540,960+34*(1-p),1,.54+.46*p)
    return im


def sheet(images):
    a=Image.new("RGB",(36+228*len(images),424),"#222229")
    for i,im in enumerate(images):
        a.paste(im.resize((216,384),Image.Resampling.LANCZOS),(24+i*228,20))
    return a


def variants(base):
    candidates=[poster(base,10,k) for k in NAMES]
    sheet(candidates).save(base/"cover-options.jpg",quality=95)
    candidates[NAMES.index(config(base).get("design","focus"))].save(base/"cover.png")


def frame(base, index):
    import io
    raw=sp.check_output(["ffmpeg","-v","error","-ss",f"{index/30:.6f}","-i",
        base/"film.mp4","-frames:v","1","-f","image2pipe","-vcodec","png","-"])
    return Image.open(io.BytesIO(raw)).convert("RGB")


def export(base):
    if (base/"cover.json").exists():
        variants(base)
    book=json.loads((base/"build/timeline.json").read_text())
    chosen=next((b for b in book if b["stage"]=="cover"),None)
    if chosen:
        index=chosen["start"]+max(0,chosen["frames"]-8)
        image=frame(base,index)
    else:
        pool=[]
        for beat in book:
            offset=min(beat["frames"]-1,max(0,round(beat.get("proof_at",beat["frames"]/30*.7)*30)))
            pool.append(beat["start"]+offset)
        points=[pool[round(i*(len(pool)-1)/max(1,min(5,len(pool))-1))] for i in range(min(5,len(pool)))]
        pics=[frame(base,i) for i in points]
        sheet(pics).save(base/"frame-options.jpg",quality=93)
        def score(im):
            center=im.crop((90,265,990,1480)).resize((108,146)).convert("L")
            return ImageStat.Stat(center).stddev[0]
        i=max(range(len(points)), key=lambda j:score(pics[j]))
        image,index=pics[i],points[i]
        if (base/"cover.json").exists():
            print("Artwork is standalone. Use a cover stage to include it in the film.")
        print("Preview frames from left to right",points)
    image.save(base/"thumbnail.jpg",quality=97,subsampling=0)
    (base/"thumbnail-time.txt").write_text(f"Frame {index} at {index/30:.2f} seconds (30 fps)\n")
    print("Review thumbnail.jpg at", round(index/30,2),"seconds")
