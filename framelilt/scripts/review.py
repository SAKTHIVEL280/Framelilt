"""Check the encoded movie against the timeline and write SRT and review sheets."""

import json, re, sys
import subprocess as sp
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np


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
            print(stamp(start + round(b.get("lead",0)*30)), "-->", stamp(end), file=srt)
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
    # A row spans the same cut at -6, -2, -1, 0, +2 and +6 frames.
    cuts = {}
    for i, beat in enumerate(timeline[1:]):
        for col, offset in enumerate((-6, -2, -1, 0, 2, 6)):
            frame = beat["start"] + offset
            if 0 <= frame < count:
                cuts.setdefault(frame, []).append((i, col))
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
    pages, strips = {}, {}
    previous = None
    changes = []
    still = 0
    flags = []
    boundaries = {b["start"] for b in timeline}
    for frame in range(count):
        data = reader.stdout.read(162 * 288 * 3)
        current = np.frombuffer(data, dtype=np.uint8).astype(np.int16)
        if current.size != 162 * 288 * 3:
            reader.wait()
            raise ValueError(f"Video decode ended early at frame {frame}")
        delta = float(np.abs(current - previous).mean()) if frame else 0
        previous = current
        changes.append(delta)
        if frame in boundaries or delta >= 0.12:
            if still >= 30:
                flags.append([frame - still, "Near-still for %d frames" % still])
            still = 0
        else:
            still += 1
        for row, col in cuts.get(frame, []):
            page = row // 5
            if page not in strips:
                strips[page] = Image.new("RGB", (972, 1540), "#16161b")
            sheet = strips[page]
            x, y = col * 162, row % 5 * 308
            sheet.paste(Image.frombytes("RGB", (162, 288), data), (x, y))
            ImageDraw.Draw(sheet).text((x + 5, y + 290), f"#{frame}   {frame/30:.2f}s",
                                       fill="#93f8ce" if col == 3 else "white")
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
    if still >= 30:
        flags.append([count - still, f"Near-still for {still} frames"])
    for i in range(1, count - 1):
        if i not in boundaries and i + 1 not in boundaries:
            if changes[i] > max(12, 4 * max(changes[i - 1], changes[i + 1])):
                flags.append([i, "Isolated jump inside shot"])
            if min(changes[i], changes[i + 1]) > 24 and max(changes[i-1], changes[min(count-1,i+2)]) < 4:
                flags.append([i, "Possible single-frame flash"])
    report = dict(frames=count, loudness_lufs=loudness, true_peak_dbfs=peak,
                  mix_in_range=-16 <= loudness <= -14 and peak <= -1,
                  inspect=sorted(flags), mean_rgb_steps=[round(v, 3) for v in changes])
    (base / "motion.json").write_text(json.dumps(report, indent=2))
    print(f"Motion review: {len(flags)} candidates in motion.json")
    for page, img in strips.items():
        rows = min(5, len(timeline) - 1 - page * 5)
        img.crop((0, 0, 972, rows * 308)).save(base / f"cuts-{page + 1}.jpg", quality=94)
    for page, img in pages.items():
        img.save(base / f"review-{page + 1}.jpg", quality=94)


if __name__ == "__main__":
    review(Path(sys.argv[1]))
