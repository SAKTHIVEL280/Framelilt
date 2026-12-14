"""Additional scene layouts. Times are local seconds and coordinates are output pixels."""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from render import blank, roundbox, place, shade, ease, label, MONO

STYLES = ("product", "branch", "ledger", "editorial")


@lru_cache(18)
def artwork(path, width, height, monochrome=False, shadow=True):
    src = Image.open(path).convert("RGBA")
    src = ImageOps.contain(src, (width, height), Image.Resampling.LANCZOS)
    if monochrome:
        alpha = src.getchannel("A")
        src = ImageOps.grayscale(src).convert("RGBA")
        src.putalpha(alpha)
    return shade(src) if shadow else src


@lru_cache(1)
def paper():
    sheet = Image.new("RGB", (1080, 1920), "#f9f9f7")
    grid = sheet.copy()
    d = ImageDraw.Draw(grid)
    for x in range(0, 1080, 44):
        d.line((x, 0, x, 1920), "#cdcdc8", 1)
    for y in range(0, 1920, 44):
        d.line((0, y, 1080, y), "#cdcdc8", 1)
    mask = Image.new("L", sheet.size)
    ImageDraw.Draw(mask).rectangle((80, 270, 960, 1550), fill=255)
    sheet.paste(grid, mask=mask.filter(ImageFilter.GaussianBlur(105)))
    return sheet


@lru_cache(24)
def row_image(row, active, accent):
    from studio import text
    card = roundbox(870, 154, 22, "#ffffff")
    text(card, (44, 74), row[0], 50, 580, anchor="lm")
    if active:
        card.alpha_composite(roundbox(290, 124, 15, accent), (564, 15))
    ink = "#151515"
    if active:
        from PIL import ImageColor
        def linear(v):
            x = v / 255
            return x / 12.92 if x <= 0.04045 else ((x + 0.055)/1.055)**2.4
        if sum(w * linear(c) for w,c in zip((0.2126,0.7152,0.0722),ImageColor.getrgb(accent))) < .18:
            ink = "#ffffff"
    text(card, (709, 74), row[1], 55, 750, ink)
    return shade(card)


def compose(im, b, base, t, u, accent):
    from studio import text, tile
    stage = b["stage"]
    folder = base / "assets"
    d = ImageDraw.Draw(im)
    if stage == "ledger":
        rows = b["rows"]
        first = 663 - (len(rows)-1)*97
        focus = b.get("highlight", len(rows)-1)
        label(im, 540, first-162, b["heading"], 39, "#565656", MONO, limit=790)
        for i, row in enumerate(rows):
            r = ease((t-i*.145)/.4)
            y = first+i*194+62*(1-r)
            place(im, row_image(tuple(row),False,accent),540,y,1,r)
            if i == focus:
                a = ease((t-b.get("at", .4+.145*len(rows)))/.24)
                if a:
                    place(im, row_image(tuple(row),True,accent),540,y,1,a)
        return im, 1320
    path = folder / b["file"]
    shadow = b.get("shadow", True)
    if stage == "branch":
        nodes = b["nodes"]
        for i, node in enumerate(nodes):
            x = 540 + (i-(len(nodes)-1)/2) * (340 if len(nodes)==3 else 450)
            r = ease((t-.23-i*.09)/.48)
            d.line((540, 477, 540+(x-540)*r, 477+318*r), "#565656", 4)
            p = ease((t-.58-i*.09)/.36)
            a = (artwork(folder/node["file"], 195, 190, False, node.get("shadow", False))
                 if "file" in node else tile(node["text"], 49))
            place(im,a,x,820+35*(1-p),.84+.16*p,p)
            if "label" in node and p > 0:
                label(im,x,986,node["label"],38,"#343434",limit=275)
        place(im,artwork(path,413,340,False,shadow),540,382,.9+.1*ease(t/.44))
        return im, 1320
    if stage == "editorial":
        im = paper().copy()
        d = ImageDraw.Draw(im)
        flip = b.get("reverse", False)
        y, center = (1280, 621) if flip else (465, 1110)
        a = artwork(path, 854, 689, True, shadow)
        r = ease(t/.41)
        place(im, a, 540+(1-r)*112, center, .9+.1*r+.035*u, .7+.3*r)
        for x in range(97, 982, 20):
            for edge in (y-187, y+187):
                d.line((x, edge, x+9, edge), "#474747", 3)
        for top in range(y-187,y+187,20):
            for edge in (97,982):
                d.line((edge,top,edge,top+9),"#474747",3)
        if b.get("tag"):
            place(im,tile(b["tag"],46,True),540,y+189,1,ease((t-.6)/.3))
        return im, y
    hero = artwork(path, 880, 705, False, shadow)
    r = ease(t/.56)
    place(im,hero,540,646+50*(1-r),.88+.12*r+.035*u)
    if b.get("tag"):
        p = ease((t-b.get("at",.55))/.32)
        place(im,tile(b["tag"],46,True),540,1050+25*(1-p),.92+.08*p,p)
    return im, 1380


def check(b, file, require, sans):
    stage = b["stage"]
    def fits(s, size, width, weight=620):
        require(isinstance(s,str) and s.strip() and sans(size,weight).getlength(s) <= width,
                f"Shorten label to fit {width} px at size {size}")
    if stage != "ledger":
        file(b["file"])
    if b.get("tag"):
        fits(b["tag"],46,750)
    if stage == "branch":
        require(len(b["nodes"]) in (2,3), "use two or three destinations")
        for item in b["nodes"]:
            if "file" in item:
                file(item["file"])
            else:
                fits(item["text"],49,255)
            if "label" in item:
                fits(item["label"],38,255)
    if stage == "ledger":
        fits(b["heading"],39,780)
        require(2 <= len(b["rows"]) <= 4, "use two to four rows")
        require(0 <= b.get("highlight",0) < len(b["rows"]), "check highlighted row")
        for row in b["rows"]:
            require(isinstance(row,list) and len(row)==2, "use [label, value] pairs")
            fits(row[0],50,490,580)
            fits(row[1],55,245,750)
    if stage == "editorial":
        lines = b["caption"].split("/")
        require(len(lines)<=2 and "pill" not in b, "use at most two lines without a pill")
        for line, size in zip(lines,b.get("sizes",[94]*len(lines))):
            require(60 <= size <= 125, "editorial size must be 60–125 px")
            fits(line.replace("*",""),size,805,750)
