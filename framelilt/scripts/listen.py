"""Local speech recognition for spotting lines worth auditioning."""
import argparse
import json
from pathlib import Path
import re
import numpy as np
from sound import read, SR, STEP


def normalize(text):
    return re.sub(r"[\W_]+", "", text.casefold())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    base = parser.parse_args().project / "build"
    from moonshine_voice import ModelArch, Transcriber, get_model_for_language
    path, arch = get_model_for_language("en", ModelArch.SMALL_STREAMING)
    model = Transcriber(path, arch)
    book = json.loads((base / "timeline.json").read_text())
    voice = read(base / "voice.wav")
    results = []
    for i, beat in enumerate(book):
        if not (beat.get("say") or beat.get("voice")):
            continue
        start = beat["start"] * STEP
        clip = voice[start:start + beat["frames"] * STEP]
        padded = np.pad(clip, (SR // 5, SR // 3))
        lines = model.transcribe_without_streaming(padded.tolist(), SR).lines
        heard = " ".join(line.text.strip() for line in lines)
        expected = beat.get("say") or beat.get("subtitle") or beat["caption"].replace("/", " ")
        inspect = normalize(heard) != normalize(expected)
        results.append(dict(beat=i+1, seconds=beat["start"]/30, expected=expected,
                            recognized=heard, inspect=inspect))
        print(i+1, "Review" if inspect else "Matched", heard)
    (base / "speech-check.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print("Compare discrepancies with voice.wav. Recognition can mishear names and homophones.")


if __name__ == "__main__":
    main()
