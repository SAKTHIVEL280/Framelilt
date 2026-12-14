"""Local narration, synthesized cues, stereo backing and sample-accurate edit list."""

import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

SR = 24000
FPS = 30
STEP = SR // FPS


def save(path, x):
    with wave.open(str(path), "wb") as w:
        w.setparams((1 if x.ndim == 1 else 2, 2, SR, 0, "NONE", ""))
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def read(path):
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(path),
                "-ar",
                str(SR),
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )


def cue(name):
    rng = np.random.default_rng(25)
    t = np.arange(SR) / SR
    sine = lambda a: np.sin(2 * np.pi * a)
    noise = rng.normal(size=len(t))
    if name == "swipe":
        soft = np.convolve(noise, np.hanning(23), "same")
        x = soft * np.exp(-(((t - 0.14) / 0.069) ** 2)) * sine(130 * t + 1800 * t * t)
    elif name == "snap":
        # Short mechanical detent and return.
        high = np.diff(noise, prepend=0)
        x = high * np.exp(-t * 240) + 0.63 * np.roll(high * np.exp(-t * 160), 820)
    elif name == "drop":
        x = sine(73 * t - 10 * np.exp(-20 * t)) * np.exp(-8 * t)
        x += 0.24 * np.convolve(noise, np.ones(9) / 3, "same") * np.exp(-t * 36)
    elif name == "lift":
        x = noise * np.exp(-(((t - 0.23) / 0.085) ** 2))
        x += np.convolve(noise, np.ones(20) / 4, "same") * np.exp(
            -(((t - 0.19) / 0.105) ** 2)
        )
        x *= np.clip((0.3 - t) * 32, 0, 1)
    elif name == "key":
        x = (noise * 0.33 + sine(670 * t) + 0.4 * sine(2240 * t)) * np.exp(-t * 115)
    elif name == "pop":
        x = sine(410 * t - 12 * np.exp(-25 * t)) * np.exp(-t * 18)
    elif name == "land":
        x = (
            sine(58 * t - 5 * np.exp(-38 * t)) + 0.19 * noise * np.exp(-t * 95)
        ) * np.exp(-t * 11)
    elif name == "bell":
        x = (
            sine(830.61 * t) + 0.47 * sine(1244.5 * t) + 0.22 * sine(1661.22 * t)
        ) * np.exp(-t * 5)
    else:
        raise ValueError(name)
    x *= np.minimum(1, t * 900) * np.minimum(1, (1 - t) * 50)
    return x / abs(x).max()


def edit(book, base, folder):
    from diction import dictionary, plan, synthesis
    rules = dictionary(base)
    report = []
    tts = phonemizer = None
    pos = 0
    tracks = []
    for i, b in enumerate(book):
        if "voice" in b:
            a = read(base / b["voice"])
        elif b.get("say"):
            if tts is None:
                from moonshine_voice import TextToSpeech

                tts = TextToSpeech().language("en_us").voice("kokoro_af_heart")
                tts.load()
            parts, used, inspect = plan(b, rules)
            if phonemizer is None and any(isinstance(p, dict) for p in parts):
                from moonshine_voice.g2p import GraphemeToPhonemizer
                phonemizer = GraphemeToPhonemizer("en_us")
            text, ipa = synthesis(parts, phonemizer)
            speed = b.get("speed", 1.05)
            if ipa:
                samples, rate = tts.synthesize_from_phonemes(ipa, speed=speed)
            else:
                samples, rate = tts.synthesize(text, speed=speed)
            report.append(dict(beat=i+1, at=round(pos/FPS, 3), say=b["say"],
                               text=text, ipa=ipa, applied=used, inspect=inspect))
            if used or inspect:
                print(f"Speech {i+1}: rules {used}, review {inspect}")
            assert rate == SR
            a = np.array(samples)
        else:
            a = np.zeros(round(SR * b["seconds"]))
        nz = np.flatnonzero(abs(a) > 0.006)
        if not len(nz) and (b.get("say") or b.get("voice")):
            raise ValueError(f"Silent narration at beat {i+1}")
        if len(nz):
            a = a[max(0, nz[0] - 720) : nz[-1] + 1200]
            a = a * min(0.125 / max(0.001, np.mean(a * a) ** 0.5), 0.85 / abs(a).max())
        lead = b.get("lead", 0)
        if lead:
            if not (b.get("voice") or b.get("say")) or not 0 <= lead <= 10:
                raise ValueError("lead must be 0–10 seconds on a spoken beat")
            a = np.pad(a, (round(lead * SR), 0))
        frames = max(
            round(b.get("seconds", 0) * FPS),
            int(np.ceil(len(a) / STEP)) + (b.get("hold", 8) if len(nz) else 0),
        )
        b.update(start=pos, frames=frames, speech=round(len(a) / SR, 4))
        print(
            i, round(pos / FPS, 2), round(frames / FPS, 2), b.get("say", ""), flush=True
        )
        pos += frames
        tracks.append(np.pad(a, (0, frames * STEP - len(a))))
    if tts:
        tts.close()
    if phonemizer:
        phonemizer.close()
    (folder / "pronunciation-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    (folder / "timeline.json").write_text(
        json.dumps(book, indent=2, ensure_ascii=False)
    )
    save(folder / "voice.wav", np.concatenate(tracks))


def mix(folder):
    book = json.loads((folder / "timeline.json").read_text())
    voice = read(folder / "voice.wav")
    n = len(voice)
    fx = np.zeros((n, 2))
    music = np.zeros_like(fx)
    events = {
        name: cue(name)
        for name in ["swipe", "key", "pop", "land", "bell", "snap", "drop", "lift"]
    }
    for name, a in events.items():
        save(folder / (name + ".wav"), a)

    def add(target, start, x, pan):
        j = round(start * SR)
        lo = max(0, -j)
        hi = min(n - j, len(x))
        if hi > lo:
            target[j + lo : j + hi] += x[lo:hi, None] * np.sqrt([1 - pan, 1 + pan])

    for i, b in enumerate(book):
        start = b["start"] / FPS
        for offset, name, gain, pan in b.get("cues", [[0, "pop", 0.1, 0]]):
            add(fx, start + offset, events[name] * gain, pan)
            if name in ("swipe", "lift", "drop", "bell"):
                add(
                    fx,
                    start + offset + 0.026,
                    events[name] * gain * 0.5,
                    -0.85 if pan >= 0 else 0.85,
                )
    # Four suspended chords, soft pluck with a delayed reflection and a low pulse.
    t = np.arange(SR * 2) / SR
    for j, s in enumerate(np.arange(0, n / SR, 0.3)):
        notes = [
            [45, 52, 59, 64],
            [41, 48, 57, 60],
            [48, 55, 62, 64],
            [43, 50, 57, 62],
        ][j // 8 % 4]
        k = [0, 2, 1, 3, 0, 1, 3, 2][j % 8]
        f = 440 * 2 ** ((notes[k] - 69) / 12)
        p = 2 * np.pi * f * t
        a = (
            (np.sin(p) + 0.28 * np.sin(2.002 * p) + 0.13 * np.sin(3 * p))
            * np.exp(-t * (3 + k))
            * np.minimum(t * 140, 1)
        )
        pan = 0.45 * (-1) ** j
        add(music, s, a * (0.045 if k == 0 else 0.018), pan)
        add(music, s + 0.45, a * 0.006, -pan)
        if j % 4 == 0:
            add(music, s, events["land"] * 0.037, 0)
    # Detuned stereo keys with separate attacks. Thin the arrangement for the reveal.
    rng = np.random.default_rng(97)
    t = np.arange(round(SR * 3.5)) / SR
    for j, s in enumerate(np.arange(0, n / SR, 2.4)):
        notes = [
            [45, 52, 59, 64],
            [41, 48, 57, 60],
            [48, 55, 62, 64],
            [43, 50, 57, 62],
        ][j % 4]
        env = np.minimum(1, t * 9) * np.exp(-t * 0.85) * np.clip((3.5 - t) * 3, 0, 1)
        for k, note in enumerate(notes):
            f = 440 * 2 ** ((note - 69) / 12)
            for sign in (-1, 1):
                phase = 2 * np.pi * (f + sign * (0.61 + 0.12 * k)) * t
                tone = (
                    np.sin(phase) + 0.38 * np.sin(2 * phase) + 0.16 * np.sin(4 * phase)
                )
                add(
                    music,
                    s + 0.036 * k,
                    env * tone * (0.057 if k == 0 else 0.031),
                    sign * 0.96,
                )
        for beat in range(8):
            if j % 4 == 3 and beat > 4:
                break
            hat = np.diff(rng.normal(size=len(t)), prepend=0) * np.exp(-t * 55)
            add(music, s + 0.15 + beat * 0.3, hat * 0.016, (-1) ** beat * 0.86)
            if beat % 4 == 2:
                add(music, s + beat * 0.3, events["snap"] * 0.079, 0.75)
    music *= np.clip((n - np.arange(n)) / (SR * 1.1), 0, 1)[:, None]
    for b in book:
        start = b["start"] * STEP
        end = start + b["frames"] * STEP
        # Stereo width preserves the mono fold-down and centered narration.
        side = (music[start:end, 0] - music[start:end, 1]) * 0.5
        width = b.get("width", 1)
        music[start:end, 0] += (width - 1) * side
        music[start:end, 1] -= (width - 1) * side
    save(folder / "music.wav", music)
    save(folder / "effects.wav", fx)
    save(folder / "mix.wav", 0.835 * np.tanh(voice[:, None] * 1.35 + fx + music))


if __name__ == "__main__":
    src = Path(sys.argv[1])
    folder = src.parent / "build"
    folder.mkdir(exist_ok=True)
    if "--remix" not in sys.argv:
        edit(json.loads(src.read_text()), src.parent, folder)
    mix(folder)
