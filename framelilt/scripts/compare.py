"""Compare a film audit folder with one or more reference audit folders."""

from pathlib import Path
import sys, json
import numpy as np


def profile(folder):
    data = np.loadtxt(folder / "frames.csv", skiprows=1, delimiter=",")
    summary = json.loads((folder / "summary.json").read_text())
    cuts = summary["motion_peaks"]
    delta = data[1:, 2]
    return np.array(
        [
            summary["seconds"],
            summary["median_gray"],
            np.median(delta),
            np.percentile(delta, 90),
            100 * np.mean(delta < 0.08),
            100 * np.mean(data[:, 5]),
            100 * np.mean(data[:, 6]),
            100 * np.mean(data[:, 8]),
            np.median(np.diff(cuts)) if len(cuts) > 1 else np.nan,
            summary["rms_dbfs"],
            summary["side_dbfs"],
        ]
    )


def compare(target, refs):
    labels = [
        "Duration (s)",
        "Median gray",
        "Median frame change",
        "90th percentile frame change",
        "Near-still frames (%)",
        "Upper dark area (%)",
        "Lower dark area (%)",
        "Color area (%)",
        "Large change spacing (s)",
        "Mono RMS (dBFS)",
        "Stereo side RMS (dBFS)",
    ]
    film = profile(target)
    ref = np.array([profile(p) for p in refs])
    print("# Measured comparison\n")
    print(
        f"Film **{target.name}** compared with "
        + ", ".join(p.name for p in refs)
        + ".\n"
    )
    print("|Measure|Film|Reference median|Reference range|")
    print("|---|---:|---:|---:|")
    for label, value, values in zip(labels, film, ref.T):
        print(
            f"|{label}|{value:.2f}|{np.nanmedian(values):.2f}|{np.nanmin(values):.2f}–{np.nanmax(values):.2f}|"
        )
    print(
        "\nEach reference contributes one value. Near-still means mean absolute RGB change below 0.08 on a 0–255 scale after resizing to 90 × 160. Excludes frame zero from frame change calculations. Compression and capture resolution affect the result. Upper and lower dark area use the top 85 and next 45 rows, including graphics and shadows. Stereo side energy includes music and effects. Spacing is undefined with fewer than two large changes. These measures guide review and cannot certify a style match."
    )


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit("Use compare.py film_audit reference_audit [...]")
    compare(Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]])
