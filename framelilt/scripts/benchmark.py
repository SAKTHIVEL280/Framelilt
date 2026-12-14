"""Measure a render against a set of local examples, independently of filenames."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess as sp

import numpy as np
from analyze import analyze
from accents import scan
from compare import profile


def audit(movie, root):
    with movie.open("rb") as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    out = root / digest
    out.mkdir(parents=True, exist_ok=True)
    if not (out / 'summary.json').exists():
        analyze(movie, out)
    if not (out / 'accents.csv').exists():
        scan(movie, out)
    return out


def assessment(film, examples, timeline=None):
    target = profile(film)
    refs = np.array([profile(p) for p in examples])
    metrics = [
        ("Duration (s)", "", ""),
        ("Median gray", "Review background brightness", "Review washed-out detail"),
        ("Median motion", "Follow a changing detail or move through an intermediate key",
         "Hold the result before moving again"),
        ("90th percentile motion", "Check the scale of arrivals and transitions",
         "Inspect for disruptive jumps or flashes"),
        ("Near-still frames (%)", "Preserve enough time to read", "Inspect holds after the subject settles"),
        ("Dark area above (%)", "Inspect subject scale and separation", "Check crowding in the upper field"),
        ("Dark area below (%)", "Check phone-size type", "Look for dense text and heavy shadows"),
        ("Color area (%)", "Check whether the accent is visible", "Check for competing accents"),
        ("Spacing of large changes (s)", "Let the evidence settle", "Check for consecutive similar layouts"),
        ("Mono RMS (dBFS)", "Audition voice against backing", "Check peaks and loudness"),
        ("Stereo side RMS (dBFS)", "Check stereo bed and cues", "Check mono compatibility"),
    ]
    report = ["# Render comparison", "",
              f"Measured {len(examples)} distinct local clips. Values describe this sample. "
              "Camera motion, typography, compression, frame rate and subject matter all affect these measurements.",
              "", "|Metric|Film|Sample median|Observed range|Review|", "|---|---:|---:|---:|---|"]
    for (name, low, high), val, data in zip(metrics,target,refs.T):
        data = data[np.isfinite(data)]
        if not len(data) or not np.isfinite(val):
            report.append(f"|{name}|—|—|—|Insufficient data|")
            continue
        a, b = min(data), max(data)
        note = low if val < a else high if val > b else ""
        report.append(f"|{name}|{val:.2f}|{np.median(data):.2f}|{a:.2f}–{b:.2f}|{note}|")
    if timeline:
        frames = np.loadtxt(film/"frames.csv",delimiter=",",skiprows=1,ndmin=2)
        if len(frames) != sum(b["frames"] for b in timeline):
            raise ValueError("Wrong timeline for this render")
        report.extend(["", "## Inspect these holds", "",
            "Near-still means mean absolute RGB change below 0.08 after scaling to 90 × 160. "
            "Review each hold in context. Keep intentional reading beats, end cards and covers.", ""])
        for i,b in enumerate(timeline):
            k=b["start"]
            v=frames[k+1:k+b["frames"],2]
            start=None
            for j,quiet in enumerate([*list(v<.08),False]):
                if quiet and start is None:
                    start=j
                if not quiet and start is not None:
                    if j-start>=12:
                        report.append(f"- Shot {i+1} ({b.get('scene',b['stage'])}) at "
                                      f"{(k+1+start)/30:.2f}–{(k+1+j)/30:.2f} s")
                    start=None
    report.extend(["","Inspect keyframes, timing, narration and actual evidence before revising. "
                   "These measurements cannot certify a percentage of stylistic similarity."])
    return "\n".join(report)+"\n"


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("project",type=Path)
    ap.add_argument("clips",nargs="+",type=Path)
    args=ap.parse_args()
    project=args.project
    root=project/"build"/"measurements"
    ref=set()
    film=audit(project/"film.mp4",root)
    for path in args.clips:
        files=sorted(path.iterdir()) if path.is_dir() else [path]
        for f in files:
            if not f.is_file() or f.suffix.lower() not in (".mp4",".webm",".mkv",".mov"):
                continue
            try:
                ref.add(audit(f,root))
            except (ValueError,sp.CalledProcessError,IndexError,KeyError) as exc:
                print("Skipped",f.name,exc)
    ref.discard(film)
    if not ref:
        raise SystemExit("No distinct reference clips with audio and video")
    timeline=project/"build"/"timeline.json"
    report=assessment(film, sorted(ref), json.loads(timeline.read_text()) if timeline.exists() else None)
    dest=project/"comparison.md"
    dest.write_text(report,encoding="utf-8")
    print(dest)


if __name__=="__main__":
    main()
