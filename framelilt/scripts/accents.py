"""Measure stereo side events, which can expose accents obscured by centered dialogue."""

import csv
import json
import subprocess as sp
import sys
from pathlib import Path

import numpy as np


def scan(p, folder):
    summary = json.loads((folder / "summary.json").read_text())
    data = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(p),
            "-vn",
            "-ac",
            "2",
            "-ar",
            "24000",
            "-f",
            "f32le",
            "-",
        ]
    )
    a = np.frombuffer(data, "<f4").reshape(-1, 2)
    side = (a[:, 0] - a[:, 1]) / 2
    blocks = np.lib.stride_tricks.sliding_window_view(np.pad(side, 240), 480)[::240]
    rms = 20 * np.log10(np.maximum(1e-7, np.mean(blocks**2, axis=1) ** 0.5))
    spec = np.abs(np.fft.rfft(blocks * np.hanning(480), axis=1))
    centroid = spec @ np.arange(0, 12001, 50) / (spec.sum(1) + 1e-6)
    peaks = []
    threshold = max(-54, np.percentile(rms, 85))
    for i in np.argsort(-rms):
        if rms[i] < threshold:
            break
        if all(abs(i - j) > 20 for j in peaks):
            peaks.append(int(i))
    cuts = np.array(summary["motion_peaks"])
    count = 0
    with (folder / "accents.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "seconds",
                "side_dbfs",
                "centroid_hz",
                "width_ms_at_minus6db",
                "motion_offset_seconds",
                "profile",
            ]
        )
        for i in sorted(peaks):
            l = r = i
            while l > 0 and rms[l - 1] > rms[i] - 6:
                l -= 1
            while r + 1 < len(rms) and rms[r + 1] > rms[i] - 6:
                r += 1
            delta = (
                i / 100 - cuts[np.argmin(abs(i / 100 - cuts))]
                if len(cuts)
                else float("nan")
            )
            count += int(abs(delta) <= 0.16)
            width = (r - l + 1) * 10
            w.writerow(
                [
                    i / 100,
                    round(float(rms[i]), 2),
                    int(centroid[i]),
                    width,
                    round(delta, 3),
                    "low"
                    if centroid[i] < 700
                    else "bright"
                    if centroid[i] > 3000
                    else "mid",
                ]
            )
    print(p.name, len(peaks), count)


if __name__ == "__main__":
    for arg in sys.argv[2:]:
        p = Path(arg)
        scan(p, Path(sys.argv[1]) / p.stem)
