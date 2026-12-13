"""Link stereo peaks to picture changes and suggest original, auditionable accents."""

import csv, json, sys
from pathlib import Path


def map_events(folder):
    summary = json.loads((folder / "summary.json").read_text())
    with (folder / "accents.csv").open() as f:
        peaks = list(csv.DictReader(f))
    with (folder / "frames.csv").open() as f:
        frames = list(csv.DictReader(f))
    rows = []
    for t in summary["motion_peaks"]:
        frame = min(frames, key=lambda r: abs(float(r["seconds"]) - t))
        near = [
            e
            for e in peaks
            if -0.24 <= float(e["seconds"]) - t <= 0.25
            and abs(float(e["seconds"]) - t - float(e["motion_offset_seconds"]))
            < 0.0011
        ]
        entry = dict(
            seconds=t,
            frame=int(frame["frame"]),
            changed_percent=round(float(frame["changed_share"]) * 100, 1),
            observations=near,
            cues=[],
        )
        if near:
            strongest = max(near, key=lambda e: float(e["side_dbfs"]))
            lag = float(strongest["seconds"]) - t
            width = int(strongest["width_ms_at_minus6db"])
            band = strongest["profile"]
            if width > 110 and band != "low":
                cue = "lift" if band == "bright" else "swipe"
                delay = 0.22 if cue == "lift" else 0.14
            elif band == "low":
                cue, delay = "drop", 0.01
            elif band == "bright":
                cue, delay = "snap", 0
            else:
                cue, delay = ("key", 0) if width < 50 else ("pop", 0.01)
            entry["cues"] = [
                [round(lag - delay, 3), cue, 0.12 if band != "low" else 0.16, 0]
            ]
        rows.append(entry)
    (folder / "cue-map.json").write_text(json.dumps(rows, indent=2))
    print(
        folder.name,
        len(rows),
        "changes,",
        sum(bool(e["cues"]) for e in rows),
        "with nearby stereo peaks",
    )


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        map_events(Path(arg))
