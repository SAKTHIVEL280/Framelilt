"""Render a timed storyboard to a vertical MP4. Coordinates are in 1080 x 1920 pixels."""

import json
import math
import os
import subprocess as sp
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont
from sound import FPS

ROOT = Path(__file__).resolve().parents[1]
INK = "#202125"
BLUE = "#2265ef"
GREEN = "#047954"
RED = "#d63337"
PAPER = "#f1f1f1"
MONO = "Mono-Bold"
B = "-Bold"
R = "-Regular"


@lru_cache(None)
def font(size, face=B):
    return ImageFont.truetype(str(ROOT / "assets" / ("NotoSans" + face + ".ttf")), size)


def label(img, x, y, s, size, fill=INK, face=B, anchor="mm", limit=None, stroke=0):
    f = font(size, face)
    if limit and f.getlength(s) > limit:
        f = font(int(size * limit / f.getlength(s)), face)
    ImageDraw.Draw(img).text(
        (x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke
    )


def blank(w, h):
    return Image.new("RGBA", (w, h))


def roundbox(w, h, r, color, bottom=None):
    box = blank(w, h)
    if bottom:
        grad = Image.new("RGB", (1, 2))
        for j, c in enumerate([color, bottom]):
            ImageDraw.Draw(grad).point((0, j), c)
        box.paste(grad.resize((w, h)))
    else:
        box.paste(color, (0, 0, w, h))
    mask = Image.new("L", (w, h))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), r, 255)
    box.putalpha(mask)
    return box


def shade(im):
    w, h = im.size
    plate = blank(w + 412, h + 412)
    mask = im.getchannel("A")
    for x, y, r, a in [(50, 77, 43, 0.26), (18, 26, 15, 0.22), (5, 9, 5, 0.12)]:
        m = Image.new("L", plate.size)
        m.paste(mask, (206 + x, 206 + y))
        plate.paste(
            (13, 14, 18, 255),
            (0, 0, *plate.size),
            m.filter(ImageFilter.GaussianBlur(r)).point(lambda z: z * a),
        )
    plate.alpha_composite(im, (206, 206))
    return plate


def place(im, layer, x, y, scale=1, alpha=1):
    if scale <= 0 or alpha <= 0:
        return
    if abs(scale - 1) > 0.001:
        layer = layer.resize(
            (max(1, round(layer.width * scale)), max(1, round(layer.height * scale))),
            Image.Resampling.BICUBIC,
        )
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda a: a * alpha))
    im.paste(layer, (round(x - layer.width / 2), round(y - layer.height / 2)), layer)


def keycap():
    a = blank(584, 536)
    for y in range(68, -1, -4):
        a.alpha_composite(
            roundbox(580, 465, 121, "#101c54", "#388efc" if y > 53 else "#1432ac"),
            (2, y),
        )
    a.alpha_composite(roundbox(580, 465, 121, "#90dfff", "#265fe8"), (2, 0))
    a.alpha_composite(roundbox(572, 455, 118, "#459cff", "#104dea"), (6, 5))
    d = ImageDraw.Draw(a)
    for j, color in [(10, "#143bb4"), (0, "white")]:
        d.line(
            [(126, 139 + j), (220, 230 + j), (126, 321 + j)],
            fill=color,
            width=44,
            joint="curve",
        )
        d.rounded_rectangle((275, 289 + j, 455, 332 + j), 12, color)
    return a.rotate(9, Image.Resampling.BICUBIC, expand=True)


def cart(v):
    a = roundbox(802, 508, 42, "white", "#fbfbfc")
    d = ImageDraw.Draw(a)
    label(a, 51, 65, "Your cart", 46, anchor="lm")
    label(a, 749, 66, "01", 32, "#92949a", MONO, "rm")
    d.line((48, 121, 754, 121), "#dddfe4", 3)
    # Product miniature with a handle, a curved rim and glazed highlights
    cup = blank(210, 190)
    c = ImageDraw.Draw(cup)
    c.ellipse((110, 42, 201, 141), "#193dbd")
    c.ellipse((128, 60, 182, 122), "white")
    cup.alpha_composite(roundbox(148, 145, 38, "#437dfa", "#142791"), (8, 22))
    c.ellipse((8, 4, 156, 52), "#86baff")
    c.ellipse((14, 9, 150, 46), "#172f97")
    c.ellipse((22, 19, 145, 45), "#284fc1")
    c.rounded_rectangle((27, 54, 36, 119), 5, "#719fff")
    place(a, cup, 140, 247, 0.86)
    label(a, 253, 222, "Studio mug", 40, anchor="lm")
    label(a, 253, 280, "$18.00", 36, "#777982", R, "lm")
    d.rounded_rectangle((552, 206, 757, 292), 43, "#eeeff2")
    label(a, 592, 247, "−", 37)
    label(a, 654, 247, "1" if v == "initial" else "0", 42)
    label(a, 716, 247, "+", 37)
    d.line((48, 360, 754, 360), "#dddfe4", 3)
    label(a, 51, 428, "Total", 46, anchor="lm")
    label(
        a,
        748,
        425,
        "$0.00" if v == "fixed" else "$18.00",
        63,
        GREEN if v == "fixed" else RED if v == "1" else INK,
        B,
        "rm",
    )
    return a


def ease(t):
    return 1 - (1 - min(1, max(0, t))) ** 3


def pop(t):
    if t <= 0:
        return 0.0
    t = min(1, max(0, t)) - 1
    return 1 + 2.55 * t**3 + 1.55 * t * t


def make_art(b, base):
    kind = b["art"]
    rows = b.get("rows", [])
    layers = []

    def add(a, x=540, y=602, at=0, shadow=True):
        layers.append((shade(a) if shadow else a, x, y, at))

    if kind == "text":
        return layers
    if kind == "image":
        a = Image.open(base / b["file"]).convert("RGBA")
        a.thumbnail((870, 790), Image.Resampling.LANCZOS)
        add(a)
    elif kind == "layers":
        for item in b["items"]:
            a = Image.open(base / item["file"]).convert("RGBA")
            w = item.get("width", 360)
            a = a.resize((w, round(a.height * w / a.width)), Image.Resampling.LANCZOS)
            add(a, item["x"], item["y"], item.get("at", 0), item.get("shadow", True))
    elif kind == "table":
        if not 1 <= len(rows) <= 5:
            raise ValueError("Use 1–5 pairs")
        title = blank(830, 100)
        label(title, 415, 50, b.get("title", ""), 49, INK, B, limit=790)
        y0 = 600 - len(rows) * 81
        add(title, 540, y0 - 35, 0, False)
        for j, (left, right) in enumerate(rows):
            card = roundbox(796, 126, 19, "white", "#fdfdfd")
            label(card, 40, 60, left, 48, INK, MONO, "lm", 428)
            chip = roundbox(
                268,
                104,
                15,
                ("#ffe4df" if b.get("error") else "#e2f4ec")
                if j == len(rows) - 1
                else "#e9edf4",
            )
            label(
                chip,
                134,
                50,
                right,
                53,
                (RED if b.get("error") else GREEN) if j == len(rows) - 1 else INK,
                B,
                limit=239,
            )
            card.alpha_composite(chip, (515, 11))
            add(card, 540, y0 + 101 + 162 * j, 0.41 * j)
    elif kind == "steps":
        if len(rows) != 3:
            raise ValueError("Use three labels")
        for j, text in enumerate(rows):
            tile = roundbox(
                528,
                162,
                36,
                "#2f333e" if j == 0 else "white",
                "#111319" if j == 0 else "#fafafa",
            )
            badge = roundbox(96, 96, 48, BLUE)
            label(badge, 48, 46, str(j + 1), 49, "white")
            tile.alpha_composite(badge, (31, 33))
            label(tile, 151, 78, text, 52, "white" if j == 0 else INK, B, "lm", 349)
            add(tile, 390 + 150 * j, 307 + 294 * j, 0.51 * j)
    elif kind == "list":
        for j, s in enumerate(rows):
            a = blank(834, 137)
            ImageDraw.Draw(a).polygon(
                [
                    (64, 17),
                    (75, 52),
                    (110, 63),
                    (75, 74),
                    (64, 109),
                    (53, 74),
                    (18, 63),
                    (53, 52),
                ],
                INK,
            )
            label(a, 143, 63, s, 67, INK, R, "lm", 670)
            add(a, 540, 600 + (j - (len(rows) - 1) / 2) * 158, j * 0.41, False)
    elif kind == "hero":
        add(keycap(), 540, 527)
        a = blank(750, 160)
        label(a, 375, 77, b.get("name", "Codex CLI"), 107)
        add(a, 540, 967, 0.27, False)
    elif kind == "cart":
        add(
            cart(
                "initial"
                if b["value"] == "0"
                else "1"
                if b["value"] == "fixed"
                else b["value"]
            )
        )
        if b["value"] != "1":
            add(cart(b["value"]), 540, 602, 1.05, False)
    elif kind == "tree":
        a = keycap()
        a.thumbnail((325, 320))
        add(a, 540, 331)
        for j, s in enumerate(rows):
            tile = roundbox(354, 175, 27, "white", "#fafafa")
            label(tile, 177, 87, s, 46, INK, MONO, limit=307)
            add(tile, 316 + 448 * j, 808, 0.48 + 0.24 * j)
    elif kind in ["terminal", "prompt"]:
        dark = kind == "terminal"
        h = max(420, 190 + len(rows) * 89)
        a = roundbox(
            843, h, 32, "#2a2d36" if dark else "white", "#11141a" if dark else "#fafafa"
        )
        d = ImageDraw.Draw(a)
        for j, c in enumerate(["#fa736b", "#fabe53", "#6acc82"]):
            d.ellipse((36 + 37 * j, 37, 57 + 37 * j, 58), c)
        label(
            a,
            422,
            46,
            b.get("title", "Prompt"),
            32,
            "#bec1ca" if dark else "#757680",
            R,
            limit=477,
        )
        d.line((0, 96, 843, 96), "#41434a" if dark else "#dddfe4", 2)
        add(a)
        for j, s in enumerate(rows):
            line = blank(770, 100)
            color = (
                ("#8ab9ff" if j == 0 else "#ff7c73" if s.startswith("×") else "#edf1f9")
                if dark
                else (BLUE if j > 1 else INK)
            )
            label(line, 6, 49, s, 53, color, MONO if dark else B, "lm", 755)
            if dark and s.startswith(("- ", "+ ")):
                line = blank(770, 100)
                label(
                    line,
                    6,
                    49,
                    s,
                    53,
                    "#ff918a" if s[0] == "-" else "#75e5b6",
                    MONO,
                    "lm",
                    755,
                )
            delay = (
                0
                if len(rows) > 2 and j < 2 and not dark
                else j * 0.33
                if dark
                else j % 2 * 0.53
            )
            add(
                line,
                540,
                602 - h / 2 + 176 + j * 89,
                0 if b.get("continuous") else delay,
                False,
            )
    elif kind == "code":
        a = roundbox(798, 269, 34, "#2f333e", "#111319")
        w = sum(font(95, MONO).getlength(s) for s in rows)
        x = (798 - w) / 2
        for j, s in enumerate(rows):
            label(
                a,
                x,
                128,
                s,
                95,
                ("#ff9480" if s == "||" else "#7ae3b9") if j == 1 else "white",
                MONO,
                "lm",
            )
            x += font(95, MONO).getlength(s)
        add(a, 540, 470 if "result" in b else 602)
        if "result" in b:
            disk = roundbox(184, 184, 92, "white")
            label(disk, 92, 85, b["result"], 105, RED if rows[1] == "||" else GREEN)
            add(disk, 540, 884, min(1.25, b["speech"] * 0.58))
    elif kind == "diff":
        for j, s in enumerate(rows):
            a = roundbox(795, 207, 27, ["#ffe5e2", "#d7f8e9"][j])
            label(a, 397, 99, s, 81, [RED, GREEN][j], MONO, limit=735)
            add(a, 540, 453 + 277 * j, j * 1.09)
    elif kind == "pass":
        a = roundbox(392, 392, 196, "#38d793", "#047956")
        ImageDraw.Draw(a).line(
            [(89, 197), (165, 267), (304, 117)], "white", 42, joint="curve"
        )
        add(a)
    else:
        raise ValueError(kind)
    return layers


def caption(b):
    lines = b["caption"].split("/")
    allwords = []
    size = b.get("type_size", 115 if b["art"] == "text" else 91)
    if len(lines) >= 3 and b["art"] != "text":
        size = min(size, 98)
    for line in lines:
        words = []
        bold = False
        for token in line.split():
            if token.startswith("*"):
                bold = True
            words.append((token.strip("*"), bold))
            if token.endswith("*"):
                bold = False
        allwords.append(words)

    def metrics(words):
        return [
            font(round(size * (1.17 if heavy else 1)), B if heavy else R).getlength(s)
            for s, heavy in words
        ]

    while max(
        sum(metrics(row)) + (len(row) - 1) * size * 0.21 for row in allwords
    ) > b.get("line_width", 904):
        size -= 1
    assert size >= 45, "Break long captions into shorter lines"
    y = (897 if b["art"] == "text" else 1322) - (len(lines) - 1) * size * 0.67
    result = []
    time = 0
    for row in allwords:
        widths = metrics(row)
        x = (1080 - sum(widths) - (len(row) - 1) * size * 0.21) / 2
        for w, (s, heavy) in zip(widths, row):
            a = blank(math.ceil(w) + 28, size * 2)
            label(
                a,
                14,
                size,
                s,
                round(size * (1.17 if heavy else 1)),
                INK,
                B if heavy else R,
                "lm",
                stroke=b.get("ink", 0) if not heavy else 0,
            )
            result.append((a, x + w / 2, y, time))
            x += w + size * 0.21
            time += len(s) ** 0.68 + 1
        y += size * 1.34
    marks = b.get(
        "marks", [t / time * max(0.1, b["speech"] - 0.06) for a, x, y, t in result]
    )
    assert len(marks) == len(result)
    return [(a, x, y, t) for (a, x, y, _), t in zip(result, marks)]


def render(args):
    i, b, base, folder = args
    art = make_art(b, base)
    words = caption(b)
    back = Image.new("RGB", (1080, 1920), b.get("paper", PAPER))
    label(back, 540, 1644, b.get("footer", ""), 45, "#bababa", R)
    name = folder / f"{i:03}.mp4"
    encoder = sp.Popen(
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
            str(FPS),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-threads",
            "2",
            "-preset",
            "veryfast",
            "-crf",
            "15",
            "-pix_fmt",
            "yuv420p",
            str(name),
        ],
        stdin=sp.PIPE,
    )

    # Preserve a common focal point when the crop changes.
    def focus(im, x, y, r, color):
        if r <= 0:
            return
        d = ImageDraw.Draw(im)
        pts = [
            (x - 143 + j * 5, y + 17 * ((j - 28) / 28) ** 2)
            for j in range(round(58 * r))
        ]
        if len(pts) > 1:
            d.line(pts, fill=color, width=8)

    for frame in range(b["frames"]):
        t = frame / FPS
        im = back.copy()
        d = ImageDraw.Draw(im)
        if b["art"] == "steps":
            for k in range(2):
                q = ease((t - 0.19 - 0.51 * k) / 0.42)
                if q:
                    xx = 390 + 150 * k
                    yy = 307 + 294 * k
                    d.line((xx, yy, xx, yy + 147 * min(1, 2 * q)), INK, 5)
                    if q > 0.5:
                        d.line(
                            (xx, yy + 147, xx + 150 * min(1, (q - 0.5) * 4), yy + 147),
                            INK,
                            5,
                        )
                    if q > 0.75:
                        d.line(
                            (
                                xx + 150,
                                yy + 147,
                                xx + 150,
                                yy + 147 + 147 * (q - 0.75) * 4,
                            ),
                            INK,
                            5,
                        )
        if b["art"] == "tree":
            for x in (316, 764):
                r = ease((t - 0.14) / 0.43)
                d.line(
                    (
                        540,
                        455,
                        540,
                        455 + 145 * r,
                        540 + (x - 540) * r,
                        600,
                        540 + (x - 540) * r,
                        600 + 140 * r,
                    ),
                    INK,
                    5,
                )
        if b["art"] == "code" and "result" in b:
            d.line((540, 580, 540, 580 + 230 * ease((t - 0.35) / 0.48)), INK, 5)
        for j, (a, x, y, at) in enumerate(art):
            dt = t - at
            if dt < 0:
                continue
            if b["art"] == "cart":
                zoom = 1 + 0.1 * (1 - ease(t / 0.52)) if i == 0 else 1
                if b["value"] == "1":
                    z = ease((t - 0.14) / 0.59)
                    zoom = 1 + 0.145 * z
                    x -= 38 * z
                    y -= 15 * z
                place(im, a, x, y, zoom)
                if j == 1 and dt < 0.38:
                    px, py = (793, 598) if b["value"] == "0" else (785, 775)
                    rr = round(57 + 65 * ease(dt / 0.38))
                    d.ellipse(
                        (px - rr, py - rr, px + rr, py + rr),
                        outline=BLUE if b["value"] == "0" else GREEN,
                        width=max(1, round(8 * (1 - dt / 0.38))),
                    )
                if b["value"] == "1":
                    focus(im, 790, 861, ease((t - 0.84) / 0.29), RED)
            elif b["art"] == "layers":
                item = b["items"][j]
                r = ease(dt / item.get("duration", 0.42))
                x += item.get("dx", 0) * (1 - r)
                y += item.get("dy", 60) * (1 - r)
                place(im, a, x, y, 1 + item.get("zoom", 0) * (1 - r), r)
            elif b["art"] in ["terminal", "prompt"]:
                if b.get("continuous"):
                    place(im, a, x, y)
                    continue
                place(
                    im,
                    a,
                    x,
                    y + 32 * (1 - ease(dt / 0.24)),
                    1,
                    ease((dt + 0.09) / 0.21),
                )
            else:
                scale = (
                    0.86 + 0.14 * pop(dt / 0.36)
                    if j == 0
                    else 0.65 + 0.35 * pop(dt / 0.32)
                )
                place(
                    im,
                    a,
                    x,
                    y + 22 * (1 - ease(dt / 0.28)) - 10 * math.sin(t * 2),
                    scale,
                    ease((dt + 0.05) / 0.17),
                )
        if b["art"] == "code" and "result" not in b:
            focus(im, 598, 675, ease((t - 0.56) / 0.3), RED)
        if b["art"] == "tree":
            for k in [-1, 1]:
                q = (t - 0.91) / 0.64
                if 0 < q < 1:
                    x = 540 + k * 224 * min(1, max(0, (q - 0.32) / 0.45))
                    y = 455 + 145 * min(1, q / 0.32) + 130 * max(0, (q - 0.77) / 0.23)
                    d.ellipse((x - 10, y - 10, x + 10, y + 10), BLUE)
        # Move the assembled subject and all pointers through the same lens.
        u = min(1, frame / max(1, b["frames"] - 1 - b.get("settle", 0)))
        travel = b.get(
            "push", 0 if b.get("continuous") or b["art"] == "text" else 0.065
        )
        punch = b.get("punch", 0)
        if travel or punch:
            # A short camera arrival followed by a slower push into the proof.
            z = (
                1
                + abs(travel) * (u if travel > 0 else 1 - u)
                + punch * (1 - ease(t / 0.47))
            )
            box = (540 - 540 / z, 600 - 600 / z, 540 + 540 / z, 600 + 600 / z)
            im.paste(im.resize((1080, 1200), Image.Resampling.BICUBIC, box=box), (0, 0))
        if b.get("enter"):
            # Match a directional cut with a brief high-speed pan, braking at the subject.
            if b.get("pan_in"):
                shift = int(930 * (1 - min(t / 0.48, 1)) ** 2)
            else:
                shift = int((1 - ease(t / 0.36)) * 525)
            if shift:
                entering = im.crop((0, 0, 1080, 1200))
                im.paste(back.crop((0, 0, 1080, 1200)), (0, 0))
                im.paste(entering, (shift, 0))
                if b.get("pan_in") and shift > 20:
                    distance = int(math.sqrt(shift) * 0.8)
                    for step in [-distance, distance]:
                        trail = back.crop((0, 0, 1080, 1200))
                        trail.paste(entering, (shift + step, 0))
                        im.paste(
                            Image.blend(im.crop((0, 0, 1080, 1200)), trail, 0.22),
                            (0, 0),
                        )
        for a, x, y, at in words:
            r = ease((t - at + b.get("lead", 0.065)) / 0.34)
            if r:
                rise = 1 - r
                drift = (u - 0.5) * b.get("lift", 36)
                place(im, a, x + 24 * rise, y + 72 * rise - drift, 1 - 0.09 * rise, r)
        # A short directional exit is opt-in to preserve matched cuts.
        if b.get("exit"):
            q = max(0, 1 - (b["frames"] - frame) / 6) ** 2
            if q:
                departing = im
                im = back.copy()
                for weight in (0.8, 1, 1.2):
                    shifted = back.copy()
                    shifted.paste(departing, (int(-q * weight * 740), 0))
                    im = Image.blend(im, shifted, 0.5)
        encoder.stdin.write(im.tobytes())
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError(name)
    return name


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve().parent / "build"
    book = json.loads((folder / "timeline.json").read_text())
    with ProcessPoolExecutor(max_workers=int(os.environ.get("JOBS", 4))) as pool:
        paths = list(
            pool.map(
                render, [(i, b, folder.parent, folder) for i, b in enumerate(book)]
            )
        )
    (folder / "list.txt").write_text("".join(f"file '{p.name}'\n" for p in paths))
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-i",
            str(folder / "list.txt"),
            "-i",
            str(folder / "mix.wav"),
            "-c:v",
            "copy",
            "-bsf:v",
            "setts=pts=round(PTS*TB*30)/(30*TB):dts=round(DTS*TB*30)/(30*TB)",
            "-c:a",
            "aac",
            "-ar",
            "48000",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(folder.parent / "film.mp4"),
        ],
        check=True,
    )
