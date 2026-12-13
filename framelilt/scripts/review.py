"""Check the encoded movie against the timeline and write SRT and review sheets."""

import json, re, sys
import subprocess as sp
from pathlib import Path
from PIL import Image


def stamp(frame):
    s, ms = divmod(round(frame * 1000 / 30), 1000)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def review(src):
    base = src.resolve().parent
    film = base / "film.mp4"
    timeline = json.loads((base / "build/timeline.json").read_text())
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", film]
        )
    )["streams"]
    v, a = streams
    count = sum(b["frames"] for b in timeline)
    assert (v["width"], v["height"], v["avg_frame_rate"], int(v["nb_frames"])) == (
        1080,
        1920,
        "30/1",
        count,
    )
    assert abs(float(a["duration"]) - count / 30) < 1 / 30
    levels = sp.run(
        [
            "ffmpeg",
            "-xerror",
            "-i",
            film,
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        stderr=sp.PIPE,
        text=True,
        check=True,
    ).stderr
    loudness = float(re.findall(r"I:\s+([-0-9.]+) LUFS", levels)[-1])
    peak = float(re.findall(r"Peak:\s+([-0-9.]+) dBFS", levels)[-1])
    print(f"{count} frames, {count / 30:.3f} s, {loudness} LUFS, true peak {peak} dBFS")
    if peak > -1 or not -16 <= loudness <= -14:
        print("Check mix levels")
    targets = {}
    with (base / "captions.srt").open("w", encoding="utf-8") as srt:
        for i, b in enumerate(timeline):
            start = b["start"]
            end = start + b["frames"]
            print(i + 1, file=srt)
            print(stamp(start), "-->", stamp(end), file=srt)
            print(
                b.get("subtitle", b["caption"].replace("*", "").replace("/", "\n")),
                file=srt,
            )
            print(file=srt)
            for k, frame in enumerate(
                [
                    start,
                    (start + end) // 2,
                    max(start, end - (7 if b.get("exit") else 2)),
                ]
            ):
                targets.setdefault(frame, []).append((i, k))
    reader = sp.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            film,
            "-an",
            "-vf",
            "scale=162:288",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    )
    pages = {}
    for frame in range(count):
        data = reader.stdout.read(162 * 288 * 3)
        if frame in targets:
            for i, k in targets[frame]:
                p = i // 10
                if p not in pages:
                    pages[p] = Image.new("RGB", (162 * 6, 288 * 5), "white")
                pages[p].paste(
                    Image.frombytes("RGB", (162, 288), data),
                    ((i % 2 * 3 + k) * 162, i % 10 // 2 * 288),
                )
    assert not reader.stdout.read() and reader.wait() == 0
    for page, img in pages.items():
        img.save(base / f"review-{page + 1}.jpg", quality=94)


if __name__ == "__main__":
    review(Path(sys.argv[1]))
