"""Art-plane camera with fixed captions. Values are seconds, zoom, pivot x, pivot y."""
import math
from PIL import Image


def validate(keys, end=None):
    if not isinstance(keys, list) or len(keys) < 2:
        raise ValueError("Plan at least two camera poses")
    last = -1
    for key in keys:
        if not isinstance(key, list) or len(key) != 4 or not all(
            isinstance(x,(int,float)) and math.isfinite(x) for x in key
        ):
            raise ValueError("Use camera poses [seconds, zoom, pivot_x, pivot_y]")
        t, z, x, y = key
        if not (0 <= t and t > last and 1 <= z <= 3 and 0 <= x <= 1080 and 0 <= y <= 1920):
            raise ValueError("Check camera time order, zoom 1–3 and on-canvas pivot")
        last = t
    if end is not None and last > end + 1e-6:
        raise ValueError("Camera continues past the end of the shot")


def lens(keys,t):
    from studio import pose
    z,x,y = pose(keys,max(t,keys[0][0]),"flow")
    return (x*(1-1/z), y*(1-1/z), (x+(1080-x)/z), (y+(1920-y)/z))


def move(im, b, t):
    keys = b.get("camera")
    if not keys:
        return im
    box = lens(keys,t)
    if box == (0,0,1080,1920):
        return im
    return im.resize(im.size, Image.Resampling.BICUBIC, box=box)


def transition(im,b,t,paper):
    """Short directional change with three time samples. Keep the credit stationary."""
    length = b["frames"] / 30
    velocity = 0
    if b.get("enter_move") and t < .27:
        velocity = (1-t/.27)**3
    elif b.get("exit_move") and length-t < .2:
        velocity = -((t-length+.2)/.2)**3
    if abs(velocity) < .002:
        return im
    from PIL import ImageFilter
    radius=abs(velocity)
    shifted=Image.new("RGB",im.size,paper)
    for i,weight in enumerate((.80,1,1.20)):
        tmp=Image.new("RGB",im.size,paper)
        tmp.paste(im,(round(220*velocity*weight),0))
        shifted=tmp if i==0 else Image.blend(shifted,tmp,1/(i+1))
    if radius>.04:
        shifted=shifted.filter(ImageFilter.GaussianBlur(radius*7))
    return shifted
