from PIL import Image, ImageDraw, ImageFont
import os, json
from pathlib import Path

A = Path("assets")
F = Path(os.environ["K"]) / "assets"
ink = "#171823"
orange = "#ff5227"


def art(w, h):
    global im, d
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)


def save(name):
    im.save(A / (name + ".png"))


def txt(x, y, s, n, color="white", anchor="mm"):
    d.text(
        (x, y),
        s,
        font=ImageFont.truetype(str(F / "NotoSansMono-Bold.ttf"), n),
        anchor=anchor,
        fill=color,
    )


def box(x, y, w, h, r, c):
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, c)


art(1000, 1000)
for r, c in [(498, "white"), (466, "#b42c10"), (450, orange)]:
    d.ellipse((500 - r, 500 - r, 500 + r, 500 + r), c)
d.line([(350, 265), (350, 735)], "white", 67)
d.line([(350, 615), (650, 440), (650, 265)], "white", 67)
for x, y in [(350, 265), (350, 735), (650, 265)]:
    for r, c in [(107, "white"), (45, ink)]:
        d.ellipse((x - r, y - r, x + r, y + r), c)
save("mark")
branch = (A / "back.txt").read_text().strip()
main = (A / "start.txt").read_text().strip()
art(1000, 320)
box(0, 0, 1000, 320, 45, ink)
txt(54, 80, "PREVIOUS BRANCH", 35, orange, "lm")
txt(54, 196, branch, 58, "white", "lm")
save("long")
art(1000, 580)
box(0, 0, 1000, 580, 66, ink)
box(56, 70, 170, 440, 85, "#363749")
for y, label, desc in [(155, "CHECKOUT", branch), (425, "MAIN", main)]:
    box(90, y - 50, 100, 100, 50, ink)
    txt(275, y - 35, label, 76, "white", "lm")
    txt(275, y + 49, desc, 43, "#c6c6d3", "lm")
save("track")
for i, cmd in enumerate(["", "git", "git switch", "git switch -"]):
    art(960, 236)
    box(0, 0, 960, 236, 45, ink)
    txt(62, 112, ">", 85, orange, "lm")
    txt(162, 112, cmd, 94, "white", "lm")
    if i < 3:
        box(165 + round(len(cmd) * 56.4), 69, 8, 99, 3, orange)
    save("cmd" + str(i))
book = json.load(open("story.json"))


def L(name, w, *keys):
    return dict(
        file=name + ".png", width=w, keys=[[*k, *[1, 0, 1][len(k) - 3 :]] for k in keys]
    )


def toggle(at, up=False, cy=660):
    a, b = (cy - 119, cy + 119)
    if up:
        a, b = b, a
    return [
        L("track", 880, [0, 540, cy]),
        L(
            "mark",
            141,
            [0, 224, a],
            [at, 224, a],
            [at + 0.29, 224, b, 1.1, -18],
            [at + 0.43, 224, b],
        ),
    ]


def cmd(y):
    return L("cmd3", 860, [0, 540, y])


book[0].update(sizes=[135, 154], pill=1, span=0.75, cues=[[0.38, "pop", 0.09, -0.3]])
book[1].update(
    grid=2,
    layers=[
        L("long", 928, [0, 590, 616, 0.86, -5], [0.34, 540, 660], [2.2, 540, 670, 1.03])
    ],
    sizes=[101, 145],
    span=1.25,
    rings=[dict(at=0.6, duration=0.43, ellipse=[540, 697, 455, 78], color=orange)],
)
book[2].update(
    layers=toggle(1.93),
    sizes=[90, 142],
    marks=[0.45, 1, 1.85, 2.1],
    cues=[[2.24, "snap", 0.12, 0.1]],
)
book[3].update(
    grid=1,
    layers=[L("mark", 320, [0, 950, 10, 1, 18], [2.8, 900, 52, 1, 25])]
    + [
        L("cmd" + str(i), 860, [t, 540, 790])
        for i, t in enumerate([0, 0.81, 1.1, 2.22])
    ],
    sizes=[100, 145],
    marks=[1.26, 1.41, 1.92, 2.16],
    rings=[dict(at=2.28, duration=0.34, ellipse=[805, 790, 56, 65], color=orange)],
    cues=[[0.81, "key", 0.09, 0], [1.1, "key", 0.1, 0], [2.22, "key", 0.15, 0.3]],
    seconds=3.14,
)
for i, t in enumerate([0.81, 1.1, 2.22]):
    book[3]["layers"][1 + i]["keys"].extend(
        [[t - 0.002, 540, 790, 1, 0, 1], [t, 540, 790, 1, 0, 0]]
    )
book[4].update(
    layers=toggle(0.49, True, 565) + [cmd(1018)],
    caption="The *previous*/branch.",
    sizes=[103, 113],
    caption_y=1410,
    span=1.4,
    cues=[[0.81, "snap", 0.13, -0.3]],
)
book[5].update(
    layers=toggle(1.87, False, 565) + [cmd(1018)],
    caption_y=1410,
    marks=[0, 0.45, 1.69, 1.92, 2.21],
    cues=[[1.7, "key", 0.11, 0], [2.22, "bell", 0.11, 0.2]],
)
book[6].update(
    grid=2,
    layers=toggle(0.83, True, 850),
    caption_y=1360,
    sizes=[134],
    pill=0,
    span=0.46,
    seconds=3.45,
    cues=[[1.13, "snap", 0.1, -0.2]],
)
book[6]["layers"] += [
    dict(
        text="Last two branches",
        size=66,
        keys=[[0, 540, 342, 0.8, 4, 0], [0.39, 540, 395, 1, 0, 1]],
    )
]
json.dump(book, open("story.json", "w"), indent=2)
json.dump(
    dict(mark="mark.png", credit="", folder="~/demo", status="main", tab="demo"),
    open("studio.json", "w"),
)
