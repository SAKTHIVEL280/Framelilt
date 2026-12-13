"""Search strong stereo accents for repeated waveforms across the local reference set."""

import csv, sys, subprocess as sp
from pathlib import Path
import numpy as np


def clips(root, path):
    raw = sp.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-i",
            path,
            "-ac",
            "2",
            "-ar",
            "12000",
            "-f",
            "f32le",
            "-",
        ]
    )
    a = np.frombuffer(raw, "<f4").reshape(-1, 2)
    side = np.pad((a[:, 0] - a[:, 1]) / 2, 2400)
    with (root / path.stem / "accents.csv").open() as f:
        for row in csv.DictReader(f):
            t = float(row["seconds"])
            pos = 2400 + round(t * 12000)
            segment = side[pos - 900 : pos + 1500] * np.hanning(2400)
            spec = np.fft.rfft(segment, 4096)
            # Gentle whitening reduces the contribution from sustained bass.
            spec[:20] = 0
            spec /= np.maximum(abs(spec), abs(spec).max() * 0.025 + 1e-9) ** 0.55
            spec /= np.linalg.norm(spec) + 1e-9
            yield (
                (path.stem, t, row["profile"], row["motion_offset_seconds"]),
                spec.astype("complex64"),
            )


def match(root, paths):
    records = [r for p in paths for r in clips(root, p)]
    labels = [r[0] for r in records]
    spectra = np.array([r[1] for r in records])
    with (root / "repeats.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "source",
                "time",
                "band",
                "motion_offset",
                "other_source",
                "other_time",
                "other_band",
                "other_motion_offset",
                "correlation",
                "lag_ms",
            ]
        )
        for i, spec in enumerate(spectra):
            candidates = np.array(
                [j for j in range(i) if labels[j][0] != labels[i][0]], int
            )
            if not len(candidates):
                continue
            # Cauchy bound before the more expensive lag search.
            upper = (abs(spectra[candidates]) * abs(spec)).sum(1)
            candidates = candidates[upper >= 0.53]
            if not len(candidates):
                continue
            corr = np.fft.irfft(spectra[candidates] * spec.conj(), axis=1) * 2048
            corr = np.concatenate([corr[:, -480:], corr[:, :481]], axis=1)
            for j, row in zip(candidates, corr):
                k = row.argmax()
                if row[k] >= 0.53:
                    w.writerow(
                        [
                            *labels[j],
                            *labels[i],
                            round(float(row[k]), 4),
                            round((k - 480) / 12, 2),
                        ]
                    )


if __name__ == "__main__":
    match(Path(sys.argv[1]), [Path(x) for x in sys.argv[2:]])
