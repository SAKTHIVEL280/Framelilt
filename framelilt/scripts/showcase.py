"""Frame a software capture and measure caption clearance from visible ink."""
from functools import lru_cache
from PIL import Image, ImageDraw, ImageOps
from render import blank, place, roundbox, shade


@lru_cache(1)
def body():
    a = blank(1200, 690)
    d = ImageDraw.Draw(a)
    for inset, color in enumerate(("#58585a", "#c7c7ca", "#fdfdfd", "#99999a", "#19191a")):
        d.rounded_rectangle((79+inset, 7+inset, 1121-inset, 654), 34-inset, color)
    d.rounded_rectangle((86, 14, 1114, 648), 28, "#080809")
    for y in range(38):
        for x in range(1200):
            k = min(255, int((217-y*.94 if y<19 else 200-(y-19)*5)
                             + (30 if 15<x<25 or 1174<x<1184 else 0)
                             - max(0, 1-min(x,1199-x)/58)*76))
            d.point((x, 644+y), (k,k,k+1))
    d.rounded_rectangle((470,634,730,658),12,"#a1a1a5")
    d.line((479,659,721,659),"#ebebec",2)
    for y in range(18):
        w = round((y/17)**2*73)
        for x in (0,1200-w):
            d.rectangle((x,664+y,x+w,664+y), (0,0,0,0))
    return a


@lru_cache(1)
def shell():
    return shade(body())


def laptop(capture):
    """Return a shadowed RGBA laptop. Its metal body is 1200 x 690 before scaling."""
    a = shell().copy()
    screen = ImageOps.contain(capture.convert("RGB"), (1000,600), Image.Resampling.LANCZOS)
    a.paste(screen,(306+(1000-screen.width)//2,235+(600-screen.height)//2))
    d = ImageDraw.Draw(a)
    d.rounded_rectangle((741,229,871,252),9,"#080809")
    d.ellipse((802,237,810,245),"#262639")
    return a


def ink_bounds(words):
    """Measure the full caption, ignoring soft shadows and entrance opacity."""
    edges = []
    for bitmap, _, y, _, _ in words:
        box = bitmap.getchannel("A").point(lambda v: 255 if v>127 else 0).getbbox()
        if box:
            edges.extend(y-bitmap.height/2+box[j] for j in (1,3))
    if not edges:
        raise ValueError("Caption has no visible ink")
    return min(edges), max(edges)


def anchor(bounds, center, height, gap=100, above=False):
    lo, hi = bounds
    if above:
        return center-height/2-gap-hi
    return center+height/2+gap-lo


@lru_cache(4)
def capture(path):
    with Image.open(path) as source:
        return laptop(source)


def paint(im, b, base, words, u):
    scale = b.get("width", 910)/1200*(.95+.05*u)
    y = b.get("center", 1010 if b.get("above") else 704)
    place(im, capture(base/"assets"/b["file"]), 540, y, scale)
    return anchor(ink_bounds(words), y, 690*scale, b.get("gap", 100), b.get("above"))


def validate(b, words):
    """Check both extremes of the push, including full caption ink."""
    above = b.get("above", False)
    y = b.get("center", 1010 if above else 704)
    h = 690*b.get("width", 910)/1200
    lo, hi = ink_bounds(words)
    cy = anchor((lo, hi), y, h, b.get("gap", 100), above)
    if not (min(y-h/2, cy+lo) >= 135 and max(y+h/2, cy+hi) <= 1520):
        raise ValueError("Move the laptop and caption inside y=135–1520 or shorten the caption")


def track(im, start, end, progress, pivot=850, paper="#f2f2f2"):
    """Reframe the composition before adding the stationary credit.

    Poses contain scale and vertical offset. A linear component keeps a slow
    approach after the initial fast arrival.
    """
    p = min(1, max(0, progress))
    q = .38*p + .62*(1-(1-p)**7)
    z, shift = [a+(b-a)*q for a,b in zip(start,end,strict=True)]
    if z <= 0:
        raise ValueError("Scale must be positive")
    x = im.width/2
    return im.transform(im.size, Image.Transform.AFFINE,
                        (1/z, 0, x-x/z, 0, 1/z, pivot-(pivot+shift)/z),
                        Image.Resampling.BILINEAR, fillcolor=paper)
