"""Choreographed software explainer. Use a story with stages and a local assets directory."""

import json
import math
import os
import subprocess as sp
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

# Scene modules must share this worker's project settings when executed as a script.
if __name__ in ("__main__", "__mp_main__"):
    sys.modules["studio"] = sys.modules[__name__]

from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont, ImageOps
from render import MONO, ROOT, blank, ease, font, label, place, pop, roundbox, shade
from sound import FPS
import scenes, layouts
import camera

PAPER = "#f3f3f3"
INK = "#161616"
BLUE = "#2465ee"
MUTE = "#b3b3b3"
clamp = lambda x: min(1, max(0, x))


@lru_cache(160)
def sans(size, w=410, italic=False):
    f = ImageFont.truetype(
        str(
            ROOT
            / "assets"
            / ("AdwaitaSans-" + ("Italic" if italic else "Regular") + ".ttf")
        ),
        size,
    )
    f.set_variation_by_axes([32, w])
    return f


def text(a, xy, s, size=46, w=500, c=INK, anchor="mm", italic=False):
    ImageDraw.Draw(a).text(xy, s, font=sans(size, w, italic), fill=c, anchor=anchor)


@lru_cache(128)
def tile(s, size=52, black=False):
    f = sans(size, 620)
    w = math.ceil(f.getlength(s)) + size
    a = roundbox(w, round(size * 1.55), round(size * 0.27), INK if black else "white")
    text(a, (w / 2, a.height * 0.47), s, size, 620, "white" if black else INK)
    return shade(a)


# Each render worker handles a single project at a time.
PROJECT = {}


@lru_cache(20)
def badge(n=400, muted=False, sticker=False):
    if PROJECT.get("mark"):
        src = Image.open(PROJECT["mark"]).convert("RGBA")
        src.thumbnail((n, n), Image.Resampling.LANCZOS)
        a = blank(n, n)
        a.alpha_composite(src, ((n - src.width) // 2, (n - src.height) // 2))
        if muted and not PROJECT.get("brand"):
            alpha = a.getchannel("A")
            a = a.convert("L").convert("RGBA")
            a.putalpha(alpha)
        return a
    if PROJECT.get("brand") or PROJECT.get("title_text"):
        title = PROJECT.get("brand") or PROJECT["title_text"]
        a = blank(n, n)
        size = max(1, int(min(n * 0.22, 0.90 * n * 100 / max(1, sans(100, 650).getlength(title)))))
        text(a, (n/2, n/2), title, size, 650, INK)
        return a
    if PROJECT.get("monogram"):
        a = blank(n, n)
        color = "#9a9a9a" if muted else BLUE
        rgb = ImageColor.getrgb(color)
        mix = lambda v: tuple(round(c + (255 - c) * v) for c in rgb)
        tile_size = round(n * 0.83)
        for offset, c in [(n * 0.05, tuple(round(x * 0.62) for x in rgb)), (0, color)]:
            size = tile_size
            shape = roundbox(
                size, size, round(n * 0.22), mix(0.29) if offset == 0 else c, c
            )
            a.alpha_composite(shape, (round(0.085 * n), round(0.065 * n + offset)))
        glyph = PROJECT["monogram"]
        text(
            a,
            (n * 0.5, n * 0.46),
            glyph,
            round(n * (0.53 if len(glyph) == 1 else 0.34)),
            790,
            "white",
        )
        return a
    # Lobed terminal mark with shaded enamel edge and inset glyph.
    n = 2 * round(n / 2)
    mask = Image.new("L", (n * 2, n * 2))
    d = ImageDraw.Draw(mask)
    pts = []
    for j in range(720):
        th = math.radians(j / 2)
        r = n * (0.842 + 0.058 * math.cos(6 * th))
        pts.append((n + r * math.cos(th), n + r * math.sin(th)))
    d.polygon(pts, 255)
    mask = mask.resize((n, n), Image.Resampling.LANCZOS)
    a = blank(n, n)
    if sticker:
        a.paste("white", (0, 0, n, n), mask.filter(ImageFilter.MaxFilter(17)))
    for off, c in [(int(n * 0.025), "#1543a4"), (int(n * 0.012), "#3168de"), (0, None)]:
        g = roundbox(
            n,
            n,
            0,
            "#7cb9ff" if not muted else "#aaa",
            "#1052ef" if not muted else "#8c8c8c",
        )
        if c:
            g.paste(c if not muted else "#888", (0, 0, n, n))
        g.putalpha(mask)
        a.alpha_composite(g, (0, off))
    d = ImageDraw.Draw(a)
    for off, c in [(0.012, "#245ac4" if not muted else "#888"), (0, "white")]:
        for p, q in [
            ((0.29, 0.37), (0.41, 0.5)),
            ((0.41, 0.5), (0.29, 0.63)),
            ((0.51, 0.63), (0.716, 0.63)),
        ]:
            coords = [(round(n * x), round(n * (y + off))) for x, y in (p, q)]
            d.line(coords, c, round(n * 0.078))
            r = n * 0.039
            for x, y in coords:
                d.ellipse((x - r, y - r, x + r, y + r), c)
    return a


def spin(im, a, x, y, angle=0, scale=1, alpha=1):
    if angle:
        a = a.rotate(angle, Image.Resampling.BICUBIC, expand=True)
    place(im, a, x, y, scale, alpha)


@lru_cache(4)
def grid(style):
    a = Image.new("RGB", (1080, 1920), PAPER)
    d = ImageDraw.Draw(a)
    pitch = 96 if style == 1 else 159
    for j in range(-7, 8):
        for k in range(-6, 7):
            x = 540 + k * pitch
            y = 894 + j * pitch
            s = max(0, 1 - ((x - 540) / 600) ** 4 - ((y - 894) / 700) ** 4)
            if s <= 0:
                continue
            if style == 2:
                for m in range(8, pitch - 4, 11):
                    v = round(243 - 28 * s)
                    d.line((x + m, y, x + m + 4, y), (v,) * 3, 2)
                    d.line((x, y + m, x, y + m + 4), (v,) * 3, 2)
            v = round(243 - 59 * s)
            d.line((x - 9, y, x + 9, y), (v,) * 3, 2)
            d.line((x, y - 9, x, y + 9), (v,) * 3, 2)
    return a


def typography(b):
    words = []
    lines = b["caption"].split("/")
    sizes = b.get("sizes", [94] * len(lines))
    total = 0
    for j, line in enumerate(lines):
        bold = False
        group = []
        for item in line.split():
            if item.startswith("*"):
                bold = True
            group.append((item.strip("*"), 750 if bold else 421))
            if item.endswith("*"):
                bold = False
        size = sizes[j]
        pill = j == b.get("pill")
        while True:
            fs = [sans(size, w, j == b.get("italic")) for _, w in group]
            widths = [f.getlength(s) for f, (s, w) in zip(fs, group)]
            gap = size * 0.205
            width = sum(widths) + gap * (len(group) - 1)
            if width <= (862 if pill else 950):
                break
            size -= 1
            if size < 42:
                raise ValueError(line)
        x = -width / 2
        if pill:
            plate = roundbox(
                math.ceil(width) + 77, round(size * 1.37), round(size * 0.19), "#202020"
            )
            words.append((shade(plate), 0, j, total, True, size))
        for (s, w), f, ww in zip(group, fs, widths):
            a = blank(math.ceil(ww) + 46, 2 * size)
            ImageDraw.Draw(a).text(
                (23, size * 0.94), s, font=f, anchor="lm", fill="white" if pill else INK
            )
            words.append((a, x + ww / 2, j, total, False, size))
            x += ww + gap
            total += len(s) ** 0.58 + 1.3
    heights = [
        max(z[5] for z in words if z[2] == j) * (1.48 if j == b.get("pill") else 1.095)
        for j in range(len(lines))
    ]
    result = []
    i = 0
    for a, x, j, wt, plate, size in words:
        y = sum(heights[:j]) + heights[j] / 2 - sum(heights) / 2
        lead = b.get("lead", 0)
        at = lead + wt / total * b.get("span", b["speech"] - lead - 0.12)
        if "marks" in b:
            at = b["marks"][i]
        if not plate:
            i += 1
        result.append((a, x, y, at, plate))
    return result


def lettering(im, words, t, cy, progress, zoom=1, entrance="rise"):
    for a, x, y, at, plate in words:
        r = ease((t - at + 0.105) / 0.365)
        if r <= 0:
            continue
        xx = 540 + x * zoom
        yy = cy + y * zoom + 46 * (0.5 - progress)
        if entrance == "slide":
            place(im, a, xx + 112 * (1-r), yy, zoom, r)
        elif entrance == "soft":
            if r < .85:
                a = a.filter(ImageFilter.GaussianBlur(7 * (1-r)))
            place(im, a, xx, yy + 25*(1-r), zoom, r)
        elif entrance == "stamp":
            progress_in = pop((t-at+.08)/.34)
            place(im, a, xx, yy, zoom*(.65+.35*progress_in), r)
        elif plate:
            place(im, a, xx, yy, zoom * (0.85 + 0.15 * r), r)
        else:
            if r < 0.78:
                a = a.filter(ImageFilter.GaussianBlur(5.5 * (1 - r)))
            place(im, a, xx + 14 * (1 - r), yy + 81 * (1 - r), zoom, r)


@lru_cache(12)
def phone(path):
    src = Image.open(path).convert("RGBA").resize((540, 1020), Image.Resampling.LANCZOS)
    a = roundbox(592, 1162, 90, "#a7a9ae", "#393b40")
    a.alpha_composite(roundbox(580, 1150, 86, "#09090a"), (6, 6))
    body = roundbox(544, 1114, 70, "#faf9f5")
    body.alpha_composite(src, (2, 64))
    d = ImageDraw.Draw(body)
    d.rounded_rectangle((184, 14, 360, 59), 23, "#090909")
    text(body, (75, 40), "9:41", 22, 700)
    for j in range(4):
        d.rounded_rectangle((403 + j * 7, 46 - j * 4, 407 + j * 7, 50), 2, INK)
    d.rounded_rectangle((446, 31, 486, 51), 6, outline=INK, width=2)
    d.rounded_rectangle((450, 35, 479, 47), 3, INK)
    d.rounded_rectangle((183, 1096, 361, 1103), 4, INK)
    a.alpha_composite(body, (24, 24))
    return shade(a)


@lru_cache(16)
def strip(path, crop=(0, 1422, 1080, 1992)):
    a = roundbox(858, 473, 38, "white")
    src = (
        Image.open(path)
        .convert("RGBA")
        .crop(crop)
        .resize((842, 445), Image.Resampling.LANCZOS)
    )
    src.putalpha(roundbox(842, 445, 29, "white").getchannel("A"))
    a.alpha_composite(src, (8, 12))
    return shade(a)


def shell(h=570, title="ticket-shop   —   zsh"):
    a = roundbox(866, h, 36, "white", "#cdcdcd")
    a.alpha_composite(roundbox(852, h - 14, 30, "#212226", "#111215"), (7, 7))
    d = ImageDraw.Draw(a)
    d.line((8, 78, 857, 78), "#424347", 2)
    for j, c in enumerate(["#ff6359", "#ffc042", "#38cc58"]):
        d.ellipse((34 + 34 * j, 34, 55 + 34 * j, 55), c)
    text(a, (437, 43), title, 27, 510, "#b3b3b5")
    return a


@lru_cache(12)
def help_page(path, focus, header, query):
    lines = Path(path).read_text().splitlines()
    pos = next(
        i
        for i, v in enumerate(lines)
        if focus in v
        and v.strip().startswith("-")
        and (focus != "--last" or v.strip() == focus)
    )
    a = shell(652, header)
    label(
        a,
        40,
        130,
        query
        or "> codex " + ("" if path.stem == "cli" else path.stem + " ") + "--help",
        33,
        "#95cbff",
        MONO,
        "lm",
    )
    y = 202
    for k in range(pos - 4, pos + 6):
        if k in (pos, pos + 1):
            ImageDraw.Draw(a).rectangle((28, y - 22, 836, y + 22), "#213d66")
        s = lines[k].strip() if 0 <= k < len(lines) else ""
        opt = s.startswith("-")
        label(
            a,
            46 if opt else 78,
            y,
            s,
            27,
            "#f2f2f2" if opt else "#adb0b7",
            MONO,
            "lm",
            744,
        )
        y += 43
    return shade(a)


def dashed(im, points, r):
    d = ImageDraw.Draw(im)
    for j in range(int(120 * clamp(r))):
        u = j / 120
        if j % 6 > 2:
            continue

        def point(t):
            return tuple(
                sum(
                    v * math.comb(3, k) * (1 - t) ** (3 - k) * t**k
                    for k, v in enumerate(z)
                )
                for z in zip(*points)
            )

        d.line((point(u), point(u + 1 / 120)), INK, 4)


def mark(im, x, y, rx, ry, r, color="#fc4627"):
    pts = []
    for j in range(int(clamp(r) * 135)):
        a = j * 0.053 - 1.87
        pts.append(
            (x + rx * math.cos(a), y + ry * math.sin(a) - 14 * math.cos(a) + 0.09 * j)
        )
    if len(pts) > 1:
        ImageDraw.Draw(im).line(pts, color, 10, joint="curve")


def command_frame(cmd, count, cursor=True):
    a = shell(470, PROJECT.get("tab", "ticket-shop   —   zsh"))
    label(
        a,
        39,
        143,
        PROJECT.get("folder", "~/projects/ticket-shop"),
        36,
        "#72c5ff",
        MONO,
        "lm",
    )
    label(
        a,
        39,
        211,
        PROJECT.get("status", "main  ±  1 file changed"),
        31,
        "#afaeb5",
        MONO,
        "lm",
    )
    label(a, 39, 333, ">", 45, "#7adeaa", MONO, "lm")
    n = min(48, int(730 / (0.61 * len(cmd))))
    s = cmd[:count]
    label(a, 88, 333, s, n, "#fff", MONO, "lm")
    x = 90 + font(n, MONO).getlength(s)
    if cursor:
        ImageDraw.Draw(a).rectangle((x, 333 - n * 0.52, x + 6, 333 + n * 0.57), "#eee")
    return a


@lru_cache(5)
def chip_icon(n):
    a = roundbox(216, 216, 108, "white", "#ededed")
    d = ImageDraw.Draw(a)
    if n == 0:
        d.rounded_rectangle((50, 59, 166, 156), 16, outline=BLUE, width=10)
        d.ellipse((78, 79, 98, 99), BLUE)
        d.line([(57, 137), (93, 111), (110, 126), (141, 97), (162, 123)], BLUE, 9)
    elif n == 1:
        d.arc((52, 52, 164, 164), -148, 153, BLUE, 11)
        d.polygon([(49, 53), (52, 97), (94, 91)], BLUE)
        d.line([(108, 74), (108, 108), (137, 123)], BLUE, 10)
    else:
        d.ellipse((49, 47, 139, 137), outline=BLUE, width=11)
        d.line((129, 129, 169, 169), BLUE, 14)
        d.line([(69, 94), (88, 111), (117, 76)], BLUE, 9)
    return shade(a)


@lru_cache(16)
def cmd_base(cmd):
    return shade(command_frame(cmd, 0, False))


def typing(im, cmd, x, y, dt, scale=1):
    layer = cmd_base(cmd).copy()
    layer.alpha_composite(
        command_frame(cmd, round(len(cmd) * clamp((dt - 0.19) / 1.02)), dt % 1 < 0.65),
        (206, 206),
    )
    place(im, layer, x, y, scale)


@lru_cache(24)
def logo(n):
    if PROJECT.get("brand"):
        return badge(n)
    return shade(badge(n, False, True))


def corners(im, t, mono=False):
    if PROJECT.get("brand") or PROJECT.get("title_text"):
        return
    r = ease((t + 0.18) / 0.68)
    for sign in [-1, 1]:
        spin(
            im,
            badge(511, mono),
            540 + sign * (570 - 124 * r),
            951 + sign * (985 - 123 * r),
            sign * (42 - 34 * r - 9 * t),
            1,
            0.72 if mono else 1,
        )


def pointer(im, x, y, r=1):
    d = ImageDraw.Draw(im)
    pts = [
        (x + r * a, y + r * b)
        for a, b in [
            (0, 0),
            (7, 74),
            (23, 57),
            (42, 87),
            (55, 79),
            (37, 50),
            (63, 49),
            (0, 0),
        ]
    ]
    d.polygon(pts, "#171717")
    d.line(pts, "white", 4)


@lru_cache(16)
def art_file(path, width, shadow):
    src = Image.open(path).convert("RGBA")
    src = src.resize(
        (width, round(src.height * width / src.width)), Image.Resampling.LANCZOS
    )
    return shade(src) if shadow else src


def tangent(keys, i, axis):
    """Monotone Hermite slope with rest at endpoints and direction changes."""
    if i == 0 or i == len(keys) - 1:
        return 0.0
    a, b, c = keys[i - 1:i + 2]
    h, k = b[0] - a[0], c[0] - b[0]
    left, right = (b[axis] - a[axis]) / h, (c[axis] - b[axis]) / k
    if left * right <= 0:
        return 0.0
    return 3 * (h + k) / ((2 * k + h) / left + (k + 2 * h) / right)


def pose(keys, t, curve="smooth"):

    if t < keys[0][0]:
        return None
    for i, (start, end) in enumerate(zip(keys, keys[1:])):
        if end[0] <= start[0]:
            raise ValueError("Key times must increase")
        if t <= end[0]:
            v = (t - start[0]) / (end[0] - start[0])
            r = v * v * (3 - 2 * v)
            if curve == "soft":
                r = v**3 * (10 + v * (6 * v - 15))
            values = [a + (b - a) * r for a, b in zip(start[1:], end[1:])]
            if curve == "flow":
                dt = end[0] - start[0]
                for j in range(len(values)):
                    m = tangent(keys, i, j + 1)
                    n = tangent(keys, i + 1, j + 1)
                    values[j] += dt * v * (1 - v) * ((1 - v) * m - v * n)
            return values
    return keys[-1][1:]


@lru_cache(8)
def number_icon(i):
    a = roundbox(202, 202, 101, "white", "#efefef")
    text(a, (101, 97), str(i), 108, 780, BLUE)
    return shade(a)


@lru_cache(8)
def screenshot(path):
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


def spotlight(im, b, base, t):
    src = screenshot(base / "assets" / b["file"])
    x, y, w, h = b["target"]
    # Keep the target anchored in screenshot coordinates throughout the camera move.
    aw, ah = src.size
    ratio = aw / ah
    pw = 892
    ph = round(pw / max(1.28, min(2.05, ratio)))
    phase = ease((t - b.get("at", 0.44)) / b.get("duration", 0.77))
    full = max(aw / pw, ah / ph)
    end = max(w / (pw * 0.78), h / (ph * 0.61))
    scale = full + (min(full, end) - full) * phase

    def center(dim, extent, target):
        half = extent * scale * 0.5
        goal = min(max(target, half), dim - half) if half < dim / 2 else dim / 2
        return dim * 0.5 + (goal - dim * 0.5) * phase

    left = center(aw, pw, x + w / 2) - pw * scale / 2
    top = center(ah, ph, y + h / 2) - ph * scale / 2
    pic = src.transform(
        (pw, ph),
        Image.Transform.AFFINE,
        (scale, 0, left, 0, scale, top),
        Image.Resampling.BICUBIC,
        fillcolor="#fcfcfc",
    )
    pic.putalpha(roundbox(pw, ph, 22, "white").getchannel("A"))
    canvas = roundbox(pw + 20, ph + 20, 32, "white")
    canvas.alpha_composite(pic, (10, 10))
    place(im, shade(canvas), 540, 667)
    tx = 540 + (x + w / 2 - left) / scale - pw / 2
    ty = 667 + (y + h / 2 - top) / scale - ph / 2
    if b.get("point", True):
        ring_time = b.get("at", 0.44) + b.get("duration", 0.77)
        mark(
            im,
            tx,
            ty,
            w / scale / 2 + 14,
            h / scale / 2 + 15,
            (t - ring_time) / 0.35,
            BLUE,
        )
        q = ease((t - ring_time + 0.3) / 0.55)
        pointer(
            im,
            920 * (1 - q) + (tx + w / scale * 0.39) * q,
            1020 * (1 - q) + (ty + h / scale * 0.48) * q,
            0.82,
        )


@lru_cache(12)
def transcript(path):
    return path.read_text(encoding="utf-8").splitlines()


def playback(im, b, base, t):
    lines = transcript(base / "assets" / b["file"])
    cmd = b["command"]
    h = round(246 + len(lines) * 79)
    a = shell(h, PROJECT.get("tab", "Terminal"))
    pace = b.get("type_seconds", 0.63)
    n = round(len(cmd) * clamp((t - 0.12) / pace))
    label(
        a,
        41,
        145,
        "> " + cmd[:n],
        min(53, round(1220 / (len(cmd) + 2))),
        "#97ceff",
        MONO,
        "lm",
        782,
    )
    for j, row in enumerate(lines):
        q = ease((t - pace - 0.18 - j * 0.15) / 0.21)
        if q <= 0:
            continue
        y = 232 + j * 79
        active = j == b.get("highlight", 0)
        if active:
            ImageDraw.Draw(a).rounded_rectangle(
                (24, y - 35, 24 + int(808 * q), y + 36), 10, BLUE
            )
        label(
            a,
            49,
            y + 15 * (1 - q),
            row,
            43,
            "white" if active else "#e1e1e1",
            MONO,
            "lm",
            765,
        )
    place(im, shade(a), 540, 650, 0.9 + 0.1 * pop(t / 0.44))
    if b.get("chip"):
        place(
            im,
            tile(b["chip"], 52),
            610,
            693 + h / 2,
            pop((t - pace - len(lines) * 0.15 - 0.23) / 0.32),
        )


def stage_frame(b, base, words, t):
    stage = b["stage"]
    if stage == "cover":
        from covers import poster
        return poster(base, t)
    length = b["frames"] / FPS
    u = t / length
    im = (
        grid(2 if stage in ["title", "bridge", "number", "recap"] else 1).copy()
        if stage
        in [
            "hook",
            "title",
            "bridge",
            "number",
            "recap",
            "attach",
            "terminal",
            "type",
            "promise",
            "last",
            "timeline",
        ]
        else Image.new("RGB", (1080, 1920), PAPER)
    )
    d = ImageDraw.Draw(im)
    cy = 887
    zoom = 1
    f = base / "assets" / (b.get("asset", "") + ".png")
    r = ease((t + 0.015) / 0.43)
    if stage == "laptop":
        import showcase
        cy = showcase.paint(im,b,base,words,u)
        u = .5
    elif stage in layouts.NAMES:
        im,cy = layouts.paint(im,b,base,t)
    elif stage in scenes.STYLES:
        im, cy = scenes.compose(im, b, base, t, u, BLUE)
    elif stage in ("spotlight", "playback"):
        cy = b.get("caption_y", 1320)
        if b.get("grid", 1):
            im = grid(b.get("grid", 1)).copy()
        if stage == "spotlight":
            spotlight(im, b, base, t)
        else:
            playback(im, b, base, t)
    elif stage == "sequence":
        cy = b.get("caption_y", 1320)
        if b.get("grid"):
            im = grid(b["grid"]).copy()
        for layer in b["layers"]:
            if t >= layer.get("until", length):
                continue
            v = pose(layer["keys"], t, layer.get("curve", "smooth"))
            if v is None:
                continue
            x, y, scale, angle, alpha = v
            if "file" in layer:
                source = art_file(
                    base / "assets" / layer["file"],
                    layer.get("width", 740),
                    layer.get("shadow", True),
                )
            else:
                source = tile(
                    layer["text"], layer.get("size", 55), layer.get("dark", False)
                )
            spin(im, source, x, y, angle, scale, alpha)
        for cue in b.get("paths", []):
            dashed(im, cue["points"], (t - cue["at"]) / cue["duration"])
        for cue in b.get("rings", []):
            mark(
                im,
                *cue["ellipse"],
                (t - cue["at"]) / cue["duration"],
                cue.get("color", BLUE),
            )
    elif stage in ["hook", "title", "bridge", "question", "outro"]:
        if stage != "question":
            corners(im, t, stage == "hook")
        if stage == "hook":
            cy = 831
            z = pop((t - 0.25) / 0.52)
            if PROJECT.get("brand") or PROJECT.get("title_text"):
                cy = 1075
                place(im, logo(420), 540, 518, 0.90 + 0.10 * ease(t / 0.44))
            elif z > 0:
                spin(
                    im,
                    logo(391),
                    314 + 40 * u,
                    1480 - 176 * z,
                    42 * z - 65 + 13 * u,
                    0.25 + 0.75 * z,
                )
        if stage == "outro":
            place(im, logo(354), 540, 509, 0.7 + 0.3 * pop(t / 0.45))
            cy = 1008
        zoom = 0.86 + 0.16 * ease(t / 0.58) + 0.024 * u
    elif stage == "number":
        cy = 680
        n = b["num"]
        text(im, (540, 275 + 100 * (1 - r)), f"#{n}", 173, 775, BLUE, italic=True)
        a = ease((t - 0.17) / 0.59)
        if PROJECT.get("brand") or PROJECT.get("title_text"):
            place(im, badge(420), 540, 1240, 0.90 + 0.10 * a, a)
        else:
            d.line((540, 875, 540, 875 + 582 * a), BLUE, 6)
            spin(im, badge(945), 540, 2210 - 424 * a, 64 * (1 - a) - 10 * u, 0.78 + 0.37 * a)
        zoom = 0.73 + 0.27 * pop((t + 0.04) / 0.5)
    elif stage in ["promise", "timeline"]:
        cy = 1150
        d.line((0, 661, 1080 * ease(t / 0.93), 661), INK, 7)
        for j, name in enumerate(b["items"]):
            z = pop((t - 0.02 - 0.46 * j) / 0.41)
            if z <= 0:
                continue
            x = 200 + 340 * j + 42 * (0.5 - u)
            if "icons" in b:
                icon = art_file(base / "assets" / b["icons"][j], 196, True)
            elif PROJECT.get("theme") == "codex":
                icon = chip_icon(j)
            else:
                icon = number_icon(j + 1)
            place(im, icon, x, 661, z)
            text(im, (x, 834 + 41 * (1 - z)), name, 43, 630)
        if stage == "timeline":
            # Miniaturize the entire diagram into a phone bezel.
            q = ease((t - 0.98) / 0.78)
            if q:
                canvas = im
                lettering(canvas, words, t, cy, u)
                im = Image.new("RGB", (1080, 1920), PAPER)
                z = 1.56 - 0.945 * q
                plate = roundbox(1152, 2050, 165, "#292a2c", "#0c0c10")
                mask = roundbox(1080, 1920, 134, "white").getchannel("A")
                plate.paste(canvas, (36, 65), mask)
                ImageDraw.Draw(plate).rounded_rectangle((350, 112, 802, 192), 44, INK)
                place(im, plate, 540, 835, z)
                cy = None
    elif stage in ["phone", "inspect"]:
        cy = 390 if stage == "phone" else 1373
        if stage == "phone":
            spin(
                im,
                phone(f),
                540,
                1017 + 345 * (1 - r),
                -10 * (1 - r),
                0.68 + 0.165 * r + 0.028 * u,
            )
            if PROJECT.get("theme") == "codex" or b.get("ellipse"):
                mark(im, *b.get("ellipse", [751, 1330, 108, 84]), (t - 0.64) / 0.36)
        else:
            place(im, phone(f), 540, 596 - 24 * u, 0.68 + 0.19 * r + 0.045 * u)
    elif stage in ["detail", "reveal", "ruler"]:
        crop = tuple(b.get("crop", [0, 1422, 1080, 1992]))
        cy = 1225
        if stage == "reveal":
            q = ease((t - 0.31) / 0.58)
            a = strip(base / "assets" / (b["other"] + ".png"), crop).copy()
            z = round(a.width * q)
            a.paste(strip(f, crop).crop((0, 0, z, a.height)), (0, 0))
            place(im, a, 540, 720)
            if 0 < q < 1:
                x = 540 - a.width / 2 + z
                d.line((x, 458, x, 975), BLUE, 8)
        else:
            place(
                im,
                strip(f, crop),
                540,
                716,
                0.74 + 0.25 * pop((t + 0.09) / 0.47) + 0.043 * u,
            )
        if stage == "ruler":
            x = 540 - 435 * ease(t / 0.45)
            d.line((x, 353, 1080 - x, 353), INK, 5)
            for a in [x, 1080 - x]:
                d.line((a, 326, a, 382), INK, 5)
            place(
                im,
                tile(b.get("chip", "360 px"), 54, True),
                540,
                353,
                pop((t - 0.15) / 0.4),
            )
        elif b.get("ellipse"):
            mark(im, *b["ellipse"], (t - 0.46) / 0.32, BLUE)
        elif PROJECT.get("theme") != "codex":
            pass
        elif b.get("ring"):
            mark(im, 929, 767, 104, 123, (t - 0.46) / 0.32)
        else:
            mark(im, 737, 746, 224, 108, (t - 0.43) / 0.43, "#008d59")
            pointer(
                im,
                1010 - 173 * ease((t - 0.5) / 0.53),
                1033 - 219 * ease((t - 0.5) / 0.53),
            )
    elif stage == "save":
        cy = 1324
        spin(im, phone(f), 540, 546, -11 + 13 * r, 0.79 - 0.21 * r)
        place(
            im,
            tile(
                b.get(
                    "filename",
                    "bug.png"
                    if PROJECT.get("theme") == "codex"
                    else b["asset"] + ".png",
                ),
                74,
                True,
            ),
            540,
            942,
            pop((t - 0.55) / 0.42),
        )
    elif stage == "attach":
        cy = 1378
        spin(im, phone(f), 538, 332, -9 * (1 - r), 0.31 + 0.1 * (1 - r))
        dashed(im, [(539, 534), (945, 625), (170, 698), (440, 815)], (t - 0.15) / 0.81)
        typing(im, b["command"], 540, 970, t, 0.87 + 0.066 * r)
        if PROJECT.get("theme") == "codex" or b.get("ellipse"):
            mark(im, *b.get("ellipse", [500, 1061, 264, 68]), (t - 1.32) / 0.39, BLUE)
    elif stage in ["type", "last", "interrupt"]:
        cy = 1211
        close = ease((t - 0.92) / 0.36) if stage == "interrupt" else 0
        z = (0.75 + 0.21 * pop((t + 0.08) / 0.49) + 0.035 * u) * (1 - close)
        if z > 0.01:
            typing(
                im,
                b["command"],
                540,
                688 + 403 * close,
                t if stage != "interrupt" else 1.37,
                z,
            )
        if stage == "interrupt":
            q = ease(t / 0.88)
            if not close:
                pointer(im, 917 - 759 * q, 1030 - 536 * q)
            if close:
                spin(im, logo(443), 540, 671, 0 if PROJECT.get("brand") else 28 * (1 - close), close)
        if stage == "last":
            dashed(
                im, [(688, 774), (831, 863), (957, 975), (710, 988)], (t - 0.78) / 0.72
            )
            place(
                im,
                tile(b.get("chip", b["command"].split()[-1]), 56),
                604,
                981,
                pop((t - 1.26) / 0.31),
            )
    elif stage == "prompt":
        cy = 1140
        place(im, logo(307), 540, 328, 0.85 + 0.15 * r)
        a = roundbox(884, 300, 48, "white", "#fcfcfc")
        for j, v in enumerate(b["rows"]):
            text(
                a,
                (44, 67 + j * 65),
                v[: max(0, round(45 * (t - 0.8 * j)))],
                42,
                491,
                INK,
                "lm",
            )
        ImageDraw.Draw(a).ellipse((773, 191, 849, 267), INK)
        text(a, (811, 222), "↑", 49, 660, "white")
        text(
            a,
            (47, 228),
            b.get(
                "hint",
                "+   Ask Codex" if PROJECT.get("theme") == "codex" else "+   Ask",
            ),
            32,
            480,
            "#8b8b8b",
            "lm",
        )
        place(im, shade(a), 540, 712 + 115 * (1 - r))
        pointer(
            im, 968 - 64 * ease((t - 1.2) / 0.55), 1070 - 271 * ease((t - 1.2) / 0.55)
        )
    elif stage == "terminal":
        page = help_page(
            base / "assets" / (b["file"] + ".txt"),
            b["focus"],
            b.get(
                "header",
                "Codex CLI    —    help"
                if PROJECT.get("theme") == "codex"
                else "Terminal",
            ),
            b.get("query"),
        )
        if "items" in b:
            cy = 348
            place(im, page, 540, 767, 0.7 + 0.16 * r + 0.06 * u)
            for j, v in enumerate(b["items"]):
                q = ease((t - 0.55 - 0.86 * j) / 0.41)
                if q <= 0:
                    continue
                x = 161
                y = 1172 + j * 143
                star = [
                    (x + q * dx, y + q * dy)
                    for dx, dy in [
                        (0, -42),
                        (10, -12),
                        (41, 0),
                        (10, 12),
                        (0, 42),
                        (-10, 12),
                        (-41, 0),
                        (-10, -12),
                    ]
                ]
                d.polygon(star, INK)
                text(im, (234, y + 43 * (1 - q)), v, 68, 480, INK, "lm")
        else:
            cy = 1377
            place(im, page, 540, 571, 0.69 + 0.31 * r + 0.075 * u)
            dashed(
                im,
                [(602, 627), (1030, 823), (322, 849), (587, 1068)],
                (t - 0.41) / 0.69,
            )
            place(im, tile(b["chip"], 58), 645, 1071, pop((t - 0.87) / 0.4))
            q = ease((t - 0.22) / 0.57)
            pointer(im, 867 - 237 * q, 865 - 236 * q)
    elif stage in ["diff", "repair"]:
        cy = 1290
        a = shell(576, b.get("file_title", "checkout.css"))
        for j, line in enumerate(
            b.get(
                "source",
                [
                    ".buy {",
                    "  display: flex;",
                    "  " + b["before"],
                    "  margin-top: 21px;",
                    "}",
                ],
            )
        ):
            label(
                a,
                68,
                152 + j * 84,
                line,
                47,
                "#98c8ff" if j == 0 else "#f7f6ff",
                MONO,
                "lm",
            )
        place(im, shade(a), 540, 655, 0.87 + 0.13 * r + 0.035 * u)
        q = ease((t - 0.48) / 0.41)
        if stage == "diff":
            # Open the source in context, then draw the eye to the single declaration.
            mark(im, 440, 683, 281, 74, (t - 0.6) / 0.39)
            place(
                im, tile(b.get("chip", "456 px"), 54), 761, 981, pop((t - 1.96) / 0.37)
            )
        elif q:
            plate = roundbox(818, 103, 9, "#183b30")
            label(plate, 105, 50, b["after"], 47, "#8ff1b8", MONO, "lm")
            place(im, plate, 540 + 45 * (1 - q), 686, 1, q)
    elif stage == "compare":
        cy = 1373
        for j, key in enumerate(["other", "asset"]):
            x = 292 + 496 * j
            z = pop((t - 0.39 * j + 0.10) / 0.5)
            if z <= 0:
                continue
            place(im, phone(base / "assets" / (b[key] + ".png")), x, 686, 0.696 * z)
            place(im, tile(["Before", "After"][j], 48, j == 1), x, 1117, z)
    elif stage == "recap":
        cy = 422
        for j, v in enumerate(b["items"]):
            z = pop((t - 0.46 * j) / 0.45)
            if z <= 0:
                continue
            a = roundbox(895, 161, 28, "#26272b", "#131417")
            size = min(53, int(762 / (0.608 * len(v))))
            label(a, 48, 77, ">", 44, "#74d2a4", MONO, "lm")
            label(a, 105, 77, v, size, "white", MONO, "lm")
            place(im, shade(a), 540, 801 + 235 * j + (1 - z) * 131, 0.81 + 0.19 * z, z)
    else:
        raise ValueError(stage)
    im = camera.carry(camera.move(im, b, t), b,t,PAPER)
    if cy is not None:
        cy,zoom=camera.words_pose(b,t,b.get("caption_y", cy),zoom)
        lettering(im, words, t, cy, u, zoom, b.get("entrance","rise"))
    if "track" in b:
        import showcase
        im = showcase.track(im,*b["track"],t/length,paper=PAPER)
    im = camera.transition(im,b,t,PAPER)
    if stage != "number":
        text(
            im,
            (540, 1650),
            b.get("credit", PROJECT.get("credit", "Codex CLI")),
            64,
            665,
            "#b3b3b3",
        )
    if b.get("cut") == "whip" and length - t < 0.2:
        q = (1 - (length - t) / 0.2) ** 2
        end = Image.new("RGB", im.size, PAPER)
        for v in [0.82, 1, 1.18]:
            layer = Image.new("RGB", im.size, PAPER)
            layer.paste(im, (-round(v * 710 * q), 0))
            end = Image.blend(end, layer, 0.49)
        im = end
    if b.get("cut") == "blur" and length - t < 0.24:
        im = im.filter(ImageFilter.GaussianBlur(25 * (1 - (length - t) / 0.24) ** 1.5))
    return im


def work(args):
    i, b, base, proof, resume = args
    global PROJECT, BLUE
    cfg = base / "studio.json"
    PROJECT = json.loads(cfg.read_text()) if cfg.is_file() else {}
    badge.cache_clear()
    logo.cache_clear()
    BLUE = PROJECT.get("accent", "#2465ee")
    if PROJECT.get("theme") != "codex":
        PROJECT.setdefault("credit", "")
        PROJECT.setdefault("folder", "~/project")
        PROJECT.setdefault("tab", "Terminal")
        PROJECT.setdefault("status", "main")
        PROJECT.setdefault("monogram", PROJECT["credit"][:1].upper() or "+")
    if PROJECT.get("mark"):
        PROJECT["mark"] = base / "assets" / PROJECT["mark"]
    words = typography(b)
    if proof:
        t = b.get("proof_at", min(b["speech"], max(0, (b["frames"] - 8) / FPS)))
        return stage_frame(b, base, words, t).resize(
            (216, 384), Image.Resampling.LANCZOS
        )
    out = base / "build" / f"stage{i:03d}.mp4"
    if resume and out.is_file() and str(i) not in os.environ.get("REDO", "").split(","):
        result = sp.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=nb_read_frames",
                "-of",
                "csv=p=0",
                str(out),
            ],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0 and result.stdout.strip() == str(b["frames"]):
            return out.name
    p = sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pixel_format",
            "rgb24",
            "-video_size",
            "1080x1920",
            "-framerate",
            "30",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-threads",
            "2",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            str(out),
        ],
        stdin=sp.PIPE,
    )
    for k in range(b["frames"]):
        im = stage_frame(b, base, words, k / FPS)
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError(out)
    return out.name


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve().parent
    build = base / "build"
    book = json.loads((build / "timeline.json").read_text())
    proof = "--proof" in sys.argv
    with ProcessPoolExecutor(max_workers=int(os.environ.get("JOBS", 5))) as pool:
        results = list(
            pool.map(
                work,
                [
                    (i, b, base, proof, "--resume" in sys.argv)
                    for i, b in enumerate(book)
                ],
            )
        )
    if proof:
        sheet = Image.new("RGB", (216 * 6, 384 * math.ceil(len(book) / 6)), "white")
        for i, a in enumerate(results):
            sheet.paste(a, (i % 6 * 216, i // 6 * 384))
        sheet.save(base / "proof.jpg", quality=94)
    else:
        (build / "stages.txt").write_text("".join(f"file '{n}'\n" for n in results))
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "concat",
                "-i",
                str(build / "stages.txt"),
                "-i",
                str(build / "mix.wav"),
                "-c:v",
                "copy",
                "-bsf:v",
                "setts=pts=round(PTS*TB*30)/(30*TB):dts=round(DTS*TB*30)/(30*TB)",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
                "-ar",
                "48000",
                "-movflags",
                "+faststart",
                str(base / "film.mp4"),
            ],
            check=True,
        )
