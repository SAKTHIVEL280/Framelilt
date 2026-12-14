"""Portable entrypoint. Pass a project directory, not the story path."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess as sp
import sys
from pathlib import Path

import scenes, layouts, camera

HERE = Path(__file__).resolve().parent
EXAMPLE = HERE.parent / "examples" / "commands"
STAGES = set(
    "hook title bridge question outro number promise timeline phone inspect save attach type last interrupt prompt terminal diff repair detail ruler reveal compare recap sequence spotlight playback".split()
)
STAGES.update(scenes.STYLES)
STAGES.update(layouts.NAMES)
STAGES.update(("cover","laptop"))
CUES = set("swipe key pop land bell snap drop lift".split())


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def run(*args):
    sp.run(args, check=True)


def doctor():
    from importlib.util import find_spec

    for dep in ["numpy", "PIL"]:
        if find_spec(dep) is None:
            raise ValueError("Install NumPy and Pillow in this Python environment")
    import numpy
    from PIL import __version__

    print(
        "Python",
        sys.version.split()[0],
        "Pillow",
        __version__,
        "NumPy",
        numpy.__version__,
        flush=True,
    )
    for name in ("ffmpeg", "ffprobe"):
        if not shutil.which(name):
            raise ValueError("Missing executable on PATH: " + name)
    for flag, feature in [
        ("-encoders", "libx264"),
        ("-encoders", "aac"),
        ("-bsfs", "setts"),
        ("-filters", "ebur128"),
    ]:
        output = sp.check_output(
            ["ffmpeg", "-hide_banner", flag], text=True, errors="replace"
        )
        if feature not in output:
            raise ValueError("Your FFmpeg build lacks " + feature)
    from studio import sans

    sans(62, 750)
    print(
        "FFmpeg and variable fonts ready. Moonshine speech package:",
        "present" if find_spec("moonshine_voice") else "optional, absent",
        flush=True,
    )


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def validate(base, book, cfg, timed=False):
    from PIL import Image
    from studio import sans, typography
    from diction import dictionary, plan
    from assets import validate_brand
    validate_brand(base, cfg)
    rules = dictionary(base)

    def file(name):
        p = base / "assets" / name
        require(p.is_file(), f"missing asset {p.name}")
        if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            with Image.open(p) as im:
                im.verify()
        return p

    require(isinstance(book, list) and book, "story.json needs a nonempty array")
    if cfg.get("mark"):
        file(cfg["mark"])
    require(
        re.fullmatch("#[0-9a-fA-F]{6}", cfg.get("accent", "#2465ee")),
        "use a hex accent such as #216aff",
    )
    errors = []
    for i, b in enumerate(book):
        try:
            if b.get("say") and not b.get("voice"):
                _, _, risks = plan(b, rules)
                if risks and not timed:
                    print(f"Check the reading of beat {i+1}: {risks}")
            stage = b["stage"]
            require(stage in STAGES, "unknown stage " + stage)
            require(
                b.get("voice") or b.get("say") or b.get("seconds", 0) > 0,
                "add say, voice or seconds",
            )
            if b.get("voice"):
                require((base / b["voice"]).is_file(), "missing narration clip")
            lines = b["caption"].split("/")
            require(
                all(x.strip() and x.count("*") % 2 == 0 for x in lines),
                "empty line or unmatched emphasis within a line",
            )
            require(len(b.get("sizes", lines)) == len(lines), "one size per line")
            for field in ("italic", "pill"):
                if field in b:
                    require(
                        0 <= b[field] < len(lines), "line index out of range: " + field
                    )
            if "marks" in b:
                marks = b["marks"]
                require(
                    len(marks) == sum(len(x.split()) for x in lines)
                    and marks == sorted(marks)
                    and marks[0] >= 0,
                    "marks must increase and match the word count",
                )
            if "cues" in b:
                for s, name, gain, pan in b["cues"]:
                    require(
                        name in CUES and -1 <= pan <= 1 and 0 <= gain <= 1,
                        "check effect name, gain and pan",
                    )
            camera.validate_motion(b,b["frames"]/30 if timed else None)
            if stage == "laptop":
                file(b["file"])
                require(520 <= b.get("width",910) <= 1050 and 40 <= b.get("gap",100) <= 300, "check laptop width and gap")
                require(isinstance(b.get("above",False),bool), "above must be boolean")
                require(not {"camera","caption_y","caption_keys","arrive","depart"}.intersection(b), "laptop manages its own framing")
            if stage in layouts.NAMES:
                layouts.valid(b,file,require,sans,b["frames"]/30 if timed else None)
            if "camera" in b:
                require(stage != "cover", "keep the thumbnail still")
                camera.validate(b["camera"], b["frames"]/30 if timed else None)
            require(b.get("entrance", "rise") in ("rise", "slide", "soft", "stamp"),
                    "caption entrance should be rise, slide, soft or stamp")
            if "lead" in b:
                require(0 <= b["lead"] <= 10 and (b.get("voice") or b.get("say")),
                        "lead needs speech and 0–10 seconds")
            if stage == "waveform":
                require(b.get("say") or b.get("voice"), "waveform needs narration")
            if stage == "impact":
                at = b.get("at", .75)
                require(.25 <= at <= 2, "set impact at 0.25–2 seconds")
                if timed:
                    require(at+.3 < b["frames"]/30, "hold the shot through impact")
            if stage == "replay":
                shot = b["shot"]
                require(type(shot) is int and 1 <= shot <= i, "choose a previous shot, counting from 1")
                source = book[shot-1]
                require(source["stage"] != "replay", "do not nest replays")
                require(0 < b.get("rate",1) <= 4 and b.get("offset",0) >= 0,
                        "use a positive rate up to 4 and nonnegative offset")
                if timed:
                    require(b.get("offset",0) < source["frames"]/30, "offset exceeds source duration")
            if stage == "cover":
                import covers
                settings = covers.config(base)
                if timed:
                    require(b["frames"] >= 30, "hold the cover for at least one second")
                    require(settings.get("approach",0) <= (b["frames"]-8)/30, "finish the approach before the thumbnail frame")
                    require(not b.get("cut"), "leave the selectable cover frame sharp")
            if stage in scenes.STYLES:
                scenes.check(b, file, require, sans)
            if stage == "number":
                require("num" in b, "missing num")
            if stage in ("promise", "timeline", "recap"):
                require(len(b["items"]) == 3 and all(b["items"]), "supply 3 items")
            if stage in ("promise", "timeline") and "icons" in b:
                require(len(b["icons"]) == 3, "supply 3 icons")
                for f in b["icons"]:
                    file(f)
            if stage in ("type", "interrupt", "last", "attach", "playback"):
                require(
                    0 < len(b["command"]) <= 44,
                    "use a short readable command (1–44 characters)",
                )
            if stage in (
                "inspect",
                "phone",
                "save",
                "attach",
                "detail",
                "reveal",
                "ruler",
                "compare",
            ):
                file(b["asset"] + ".png")
                if stage in ("reveal", "compare"):
                    file(b["other"] + ".png")
            if stage in ("detail", "reveal", "ruler") and cfg.get("theme") != "codex":
                x, y, right, bottom = b["crop"]
                for asset in [b["asset"]] + ([b["other"]] if stage == "reveal" else []):
                    with Image.open(file(asset + ".png")) as im:
                        require(
                            0 <= x < right <= im.width and 0 <= y < bottom <= im.height,
                            "crop must fit the source",
                        )
                require(
                    abs((right - x) / (bottom - y) - 842 / 445) < 0.08,
                    "crop aspect ratio should be about 1.89",
                )
                if stage == "ruler":
                    require(b.get("chip"), "supply the measured length as chip")
            if stage == "terminal":
                s = file(b["file"] + ".txt").read_text(encoding="utf-8")
                require(
                    any(
                        b["focus"] in x and x.strip().startswith("-")
                        for x in s.splitlines()
                    ),
                    "focus must occur on an option line",
                )
                require(b.get("chip") or b.get("items"), "add chip or items")
                if cfg.get("theme") != "codex":
                    require(b.get("query"), "supply a truthful help command as query")
            if stage == "playback":
                rows = file(b["file"]).read_text(encoding="utf-8").splitlines()
                require(
                    1 <= len(rows) <= 7 and max(map(len, rows)) <= 56,
                    "select 1–7 lines of at most 56 characters",
                )
                require(
                    0 <= b.get("highlight", 0) < len(rows),
                    "highlight is outside captured output",
                )
            if stage in ("diff", "repair"):
                require(
                    b.get("before") and b.get("after"), "add before and after lines"
                )
                if cfg.get("theme") != "codex":
                    require(
                        len(b.get("source", [])) == 5
                        and b.get("file_title")
                        and b.get("chip"),
                        "supply source (5 lines), file_title and chip",
                    )
            if stage == "prompt":
                require(
                    1 <= len(b["rows"]) <= 2
                    and all(sans(42, 491).getlength(s) < 807 for s in b["rows"]),
                    "shorten prompt to two lines within 806 pixels",
                )
            if stage == "spotlight":
                with Image.open(file(b["file"])) as im:
                    x, y, w, h = b["target"]
                    require(
                        0 <= x < x + w <= im.width and 0 <= y < y + h <= im.height,
                        "target must fit the image in source pixels",
                    )
            if stage == "sequence":
                require(b["layers"], "add a layer")
                for l in b["layers"]:
                    if "file" in l:
                        file(l["file"])
                    else:
                        require(l.get("text"), "each layer needs text or file")
                    require(l.get("curve", "smooth") in ("smooth", "soft", "flow"),
                            "layer curve must be smooth, soft or flow")
                    keys = l["keys"]
                    if "until" in l:
                        require(
                            l["until"] > keys[0][0],
                            "layer until must follow its first key",
                        )
                    require(
                        keys
                        and all(
                            len(k) == 6 and k[0] >= 0 and k[3] >= 0 and 0 <= k[5] <= 1
                            for k in keys
                        ),
                        "use [s,x,y,scale,angle,opacity]",
                    )
                    require(
                        all(x[0] < y[0] for x, y in zip(keys, keys[1:])),
                        "key times must increase",
                    )
                for c in b.get("paths", []) + b.get("rings", []):
                    require(
                        c["duration"] > 0
                        and len(c.get("ellipse", c.get("points", []))) == 4,
                        "check duration and geometry",
                    )
            if timed:
                words = typography(b)
                if stage == "laptop":
                    import showcase
                    showcase.validate(b,words)
                end = b["frames"] / 30
                if min(a.height for a, _, _, _, plate in words if not plate) < 120:
                    print(f"Inspect beat {i + 1}: fitted caption below 60 px")
                for shape in b.get("paths", []) + b.get("rings", []):
                    if shape["at"] + shape["duration"] > end:
                        print(f"Inspect beat {i + 1}: annotation interrupted by cut")
                if "proof_at" in b:
                    require(0 <= b["proof_at"] < end, "proof_at outside beat")
                for l in b.get("layers", []):
                    if l["keys"][-1][0] > end:
                        print(
                            f"Check beat {i + 1}: some movement continues beyond the cut"
                        )
                require(
                    end > 0 and max(z[3] for z in words) < end,
                    "caption arrives after shot end",
                )
                if max(z[3] for z in words) > end - 0.31:
                    print(f"Inspect final word of beat {i + 1} before cut")
                if any(c[0] >= end for c in b.get("cues", [])):
                    print(f"Check sound spill in beat {i + 1}")
        except (
            ValueError,
            KeyError,
            IndexError,
            TypeError,
            AttributeError,
            OSError,
        ) as e:
            errors.append(f"Beat {i + 1}: {e}")
    if errors:
        raise ValueError("\n".join(errors))
    print("Checked", len(book), "shots", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["doctor", "new", "demo", "check", "voice", "cover", "proof", "render"]
    )
    parser.add_argument("project", type=Path, nargs="?")
    parser.add_argument("--name", default="Studio")
    parser.add_argument("--brand", help="Exact brand or product name requiring verified artwork")
    parser.add_argument("--accent", default="#2465ee")
    parser.add_argument(
        "--example", choices=["commands", "git-switch", "pixels"], default="commands"
    )
    args = parser.parse_args()
    doctor()
    if args.action == "doctor":
        return
    if not args.project:
        parser.error("Give a project directory")
    base = args.project.resolve()
    if args.action in ("new", "demo"):
        require(
            not base.is_relative_to(EXAMPLE.parent),
            "Choose a destination outside the installed examples",
        )
        require(
            re.fullmatch("#[0-9a-fA-F]{6}", args.accent),
            "accent must look like #2465ee",
        )
        require(
            not base.exists(),
            "Choose a new destination directory to avoid overwriting an existing project",
        )
        if args.action == "new":
            (base / "assets").mkdir(parents=True)
            (base / "studio.json").write_text(
                json.dumps(
                    dict(
                        credit=args.name,
                        accent=args.accent,
                        **({"brand": args.brand} if args.brand else {"title_text": args.name}),
                        tab=args.name,
                        folder="~/project",
                        status="main",
                    ),
                    indent=2,
                )
            )
            (base / "story.json").write_text("[]")
            print("Write the storyboard in", base / "story.json")
            return
        shutil.copytree(EXAMPLE.parent / args.example, base)
    import covers
    if args.action == "cover":
        covers.variants(base)
        return
    src = base / "story.json"
    cfg = read(base / "studio.json") if (base / "studio.json").exists() else {}
    book = read(src)
    if args.action == "voice":
        from sound import edit
        require(isinstance(book, list) and book, "Add at least one narration beat")
        for i, beat in enumerate(book):
            require(beat.get("voice") or beat.get("say") or beat.get("seconds", 0) > 0,
                    f"Beat {i+1} needs voice, say or seconds")
        folder = base / "build"
        folder.mkdir(exist_ok=True)
        edit(book, base, folder)
        print(folder / "voice.wav", folder / "pronunciation-report.json")
        return
    validate(base, book, cfg)
    if args.action == "check":
        return
    folder = base / "build"
    folder.mkdir(exist_ok=True)
    if args.action == "demo":
        shutil.copyfile(base / "timing.json", folder / "timeline.json")
        run(
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            base / "narration.flac",
            folder / "voice.wav",
        )
        run(sys.executable, HERE / "sound.py", src, "--remix")
    else:
        from importlib.util import find_spec

        if any(b.get("say") and not b.get("voice") for b in book):
            require(
                find_spec("moonshine_voice") is not None,
                "Install requirements.txt for new narration or provide a voice clip per spoken beat. The demo action works without Moonshine.",
            )
        run(sys.executable, HERE / "sound.py", src)
    timeline = read(folder / "timeline.json")
    require(
        len(timeline) == len(book)
        and all(
            all(t.get(k) == v for k, v in b.items()) for t, b in zip(timeline, book)
        ),
        "timeline is stale",
    )
    validate(base, timeline, cfg, True)
    run(sys.executable, HERE / "studio.py", src, "--proof")
    if args.action == "proof":
        return
    run(sys.executable, HERE / "studio.py", src)
    run(sys.executable, HERE / "review.py", src)
    run(
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-i",
        base / "film.mp4",
        "-vf",
        "fps=4,scale=155:276,tile=8x4",
        "-frames:v",
        "1",
        base / "opening.jpg",
    )
    covers.export(base)
    sha = hashlib.sha256((base / "film.mp4").read_bytes()).hexdigest()
    print(base / "film.mp4", sha)
    if args.action == "demo":
        expected = (base / "reference.sha256").read_text().strip()
        print(
            "Exact sample file match"
            if sha == expected
            else "Different encode. Compare the proof and decoded frames. Encoder versions can change file hashes."
        )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        sys.exit(str(e))
