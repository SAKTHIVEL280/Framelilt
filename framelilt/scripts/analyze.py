"""Decode every frame and scan overlapping 20 ms audio windows. Pass output directory and media paths."""

import csv
import gzip
import json
import subprocess as sp
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np


def run(*args):
    return sp.check_output(list(map(str, args)))


def analyze(path, out):
    meta = json.loads(
        run(
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "frame=best_effort_timestamp_time:stream=avg_frame_rate,width,height,nb_frames",
            "-of",
            "json",
            path,
        )
    )
    st = meta["streams"][0]
    times = np.array([float(f["best_effort_timestamp_time"]) for f in meta["frames"]])
    fps = float(Fraction(st["avg_frame_rate"]))
    raw = run(
        "ffmpeg",
        "-loglevel",
        "error",
        "-i",
        path,
        "-vn",
        "-ac",
        "2",
        "-ar",
        "24000",
        "-f",
        "f32le",
        "-",
    )
    stereo = np.frombuffer(raw, "<f4").reshape(-1, 2)
    snd = stereo.mean(1)
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(snd, (240, 240)), 480)[
        ::240
    ]
    fft = abs(np.fft.rfft(windows * np.hanning(480), axis=1)) / 120
    flux = np.maximum(0, np.diff(fft, axis=0, prepend=fft[:1])).sum(1)
    db = lambda x: 20 * np.log10(np.maximum(1e-7, x))
    rms = db(np.sqrt((windows**2).mean(1)))
    bands = np.stack(
        [np.linalg.norm(fft[:, i:j], axis=1) for i, j in [(1, 4), (4, 60), (60, 241)]],
        1,
    )
    peaks = []
    threshold = np.percentile(flux, 94)
    for i in np.argsort(-flux):
        if flux[i] < threshold:
            break
        if all(abs(i - j) > 12 for j in peaks):
            peaks.append(int(i))
    with gzip.open(out / "audio.csv.gz", "wt") as file:
        w = csv.writer(file)
        w.writerow(
            ["seconds", "rms_dbfs", "flux", "50_150", "200_2950", "3000_12000", "peak"]
        )
        for i, row in enumerate(bands):
            w.writerow(
                [
                    i / 100,
                    round(float(rms[i]), 2),
                    round(float(flux[i]), 4),
                    *np.round(row, 4),
                    int(i in peaks),
                ]
            )
    p = sp.Popen(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            str(path),
            "-an",
            "-vf",
            "scale=90:160",
            "-fps_mode",
            "passthrough",
            "-pix_fmt",
            "rgb24",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    )
    rows = []
    last = None
    for i, t in enumerate(times):
        a = (
            np.frombuffer(p.stdout.read(43200), np.uint8)
            .reshape(160, 90, 3)
            .astype("i2")
        )
        d = np.abs(a - (last if i else a)).mean(2)
        last = a
        gray = a.mean(2)
        s = slice(
            max(0, round(t * 100)),
            max(1, round((times[i + 1] if i + 1 < len(times) else t + 1 / fps) * 100)),
        )
        rows.append(
            [
                i,
                t,
                d.mean(),
                (d > 30).mean(),
                np.median(gray),
                *(
                    np.mean(gray[u:v] < 150)
                    for u, v in [(0, 85), (85, 130), (130, 160)]
                ),
                np.mean(np.ptp(a, axis=2) > 45),
                flux[s].max(initial=0),
            ]
        )
    assert (
        not p.stdout.read()
        and p.wait() == 0
        and len(rows) == int(st.get("nb_frames", len(rows)))
    )
    np.savetxt(
        out / "frames.csv",
        rows,
        fmt=["%d"] + ["%.6f"] * 9,
        delimiter=",",
        header="frame,seconds,mean_delta,changed_share,median_gray,dark_top,dark_caption,dark_footer,color_share,flux",
        comments="",
    )
    data = np.array(rows)
    jumps = []
    for i in np.argsort(-data[:, 2]):
        if data[i, 2] < 10:
            break
        if all(abs(times[i] - j) > 0.32 for j in jumps):
            jumps.append(times[i])
    result = dict(
        source=path.name,
        frames=len(rows),
        fps=fps,
        seconds=round(times[-1] + 1 / fps, 3),
        median_gray=np.median(data[:, 4]),
        median_color_percent=round(100 * np.median(data[:, 8]), 2),
        audio_windows=len(flux),
        rms_dbfs=round(float(db(np.sqrt(np.mean(snd**2)))), 2),
        side_dbfs=round(float(db(np.std(stereo[:, 0] - stereo[:, 1]) / 2)), 2),
        motion_peaks=sorted(np.round(jumps, 3)),
        onsets=sorted(i / 100 for i in peaks),
    )
    (out / "summary.json").write_text(json.dumps(result, indent=2))
    print(path.name, list(result.values())[1:-2], len(jumps), len(peaks), flush=True)


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        path = Path(arg)
        out = Path(sys.argv[1]) / path.stem
        out.mkdir(exist_ok=True, parents=True)
        analyze(path, out)
