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


def carry(im, beat, t, paper):
    """Let only the artwork travel. The incoming action can continue under a new caption."""
    start = beat.get("arrive", 0)
    end = beat.get("depart", 0)
    remaining = (beat["frames"]-1)/30 - t
    dy = start * max(0, 1-t/.44)**3 + end * max(0, 1-remaining/.31)**3
    if abs(dy) < .5:
        return im
    out = Image.new("RGB", im.size, paper)
    out.paste(im, (0,round(dy)))
    return out


def words_pose(b,t,cy,zoom):
    if not b.get("caption_keys"):
        return cy,zoom
    from studio import pose
    keys=b["caption_keys"]
    return pose(keys,max(t,keys[0][0]),"flow")


def validate_motion(b, end=None):
    keys=b.get("caption_keys")
    if keys is not None:
        if not isinstance(keys,list) or len(keys)<2:
            raise ValueError("Add two or more caption_keys")
        prev=-1
        for key in keys:
            if not isinstance(key,list) or len(key)!=3:
                raise ValueError("Use [seconds, center_y, scale] for caption_keys")
            t,y,z=key
            if not (0<=t and prev<t and 140<=y<=1570 and .6<=z<=1.4):
                raise ValueError("Check caption key times, center and scale")
            prev=t
        if end and prev>end:
            raise ValueError("Caption keys continue past the shot")
    for name in ("arrive","depart"):
        if name in b and not -900<=b[name]<=900:
            raise ValueError("Use a vertical offset within 900 px")
    if "track" in b:
        poses = b["track"]
        if b.get("stage") in ("cover","laptop") or len(poses) != 2 or any(
            len(p) != 2 or not .6 <= p[0] <= 1.4 or not -240 <= p[1] <= 240 for p in poses
        ):
            raise ValueError("Use two track poses [scale, y offset] on a standard shot")
    if b.get("stage")=="cover" and any(k in b for k in ("arrive","depart","caption_keys")):
        raise ValueError("Keep covers still")
