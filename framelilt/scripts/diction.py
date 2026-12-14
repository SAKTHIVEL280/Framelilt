"""Keep visible copy separate from English speech and its phoneme overrides."""
import json
import re
from pathlib import Path

LETTERS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "ˈeɪ bˈi sˈi dˈi ˈi ˈɛf dʒˈi ˈeɪtʃ ˈaɪ dʒˈeɪ kˈeɪ ˈɛl ˈɛm ˈɛn ˈoʊ pˈi kjˈu ˈɑɹ ˈɛs tˈi jˈu vˈi dˈʌbəɫju ˈɛks wˈaɪ zˈi".split()))
INITIALS = """AI API CLI CSS HTML HTTP HTTPS UI UX SDK PDF SVG CPU GPU USB URL DNS IP
IDE LLM OS SSH SSL TTS OCR CDN JWT RGB CSV XML JS TS PHP SQL npm npx GPT
AWS GCP VS VFX SFX FPS PNG JPG QR VPS VPN""".split()
DEFAULTS = {key: {"ipa": " ".join(LETTERS[c] for c in key.upper())}
            for key in INITIALS if key.isalpha()}
DEFAULTS.update({
    "OpenAI": {"ipa": "ˈoʊpən ˈeɪ ˈaɪ"}, "GitHub": {"ipa": "ɡˈɪt hˌʌb"},
    "Codex": {"ipa": "kˈoʊdɛks"}, "ChatGPT": {"ipa": "tʃˈæt dʒˈi pˈi tˈi"},
    "JSON": {"ipa": "dʒˈeɪsən"}, "Node.js": "Node jay ess",
    "VS Code": {"ipa": "vˈi ˈɛs kˈoʊd"}, "C++": "C plus plus",
    "C#": "C sharp", "MP4": "em pee four", "HTML5": "H T M L five",
    "APIs": {"ipa": "ˈeɪ pˈi ˈaɪz"}, "FFmpeg": {"ipa": "ˈɛf ˈɛf ˈɛm pˈɛɡ"},
})
RISK = re.compile(r"(?<!\w)(?:--?[\w-]+|\S*[./+#@:]\w+\S*|\w*\d[\w.%-]*|[A-Z]{2,}\w*|[A-Za-z]+[A-Z]\w*)")


def dictionary(base):
    path = Path(base) / "pronunciation.json"
    rules = DEFAULTS.copy()
    if path.exists():
        extra = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(extra, dict):
            raise ValueError("pronunciation.json must be an object")
        for name, val in extra.items():
            if not name.strip():
                raise ValueError("Empty pronunciation key")
            if val is None:
                rules.pop(name, None)
            elif isinstance(val, str) and val.strip():
                rules[name] = val
            elif isinstance(val, dict) and isinstance(val.get("ipa"), str) and val["ipa"].strip():
                rules[name] = val
            else:
                raise ValueError("Use spoken text, an ipa object or null for " + name)
    return rules


def plan(beat, rules):
    say = beat["say"]
    for field in ("say", "spoken", "ipa"):
        if field in beat and (not isinstance(beat[field], str) or not beat[field].strip()):
            raise ValueError(f"Expected nonempty text for {field}")
    if "ipa" in beat and "spoken" in beat:
        raise ValueError("Choose either spoken or ipa for this line")
    if "ipa" in beat:
        return [{"ipa": beat["ipa"]}], [], []
    line = beat.get("spoken", say)
    parts, used, inspect = [], [], []
    pattern = "|".join(map(re.escape, sorted(rules, key=len, reverse=True)))
    matches = re.finditer(r"(?<!\w)(?:" + pattern + r")(?!\w)", line) if pattern else []
    pos = 0
    for m in matches:
        fragment = line[pos:m.start()]
        parts.extend([fragment, rules[m.group()]])
        inspect.extend(RISK.findall(fragment))
        used.append(m.group())
        pos = m.end()
    parts.append(line[pos:])
    inspect.extend(RISK.findall(line[pos:]))
    return parts, used, inspect


def synthesis(parts, phonemizer):
    if all(isinstance(p, str) for p in parts):
        return "".join(parts), None
    ipa = []
    for p in parts:
        if isinstance(p, dict):
            ipa.append(p["ipa"])
        elif re.search(r"\w", p):
            ipa.append(phonemizer.to_ipa(p.strip()))
    return None, " ".join(ipa)
