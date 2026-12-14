"""Stage public HTTPS or local artwork, inspect, then register it for rendering."""
import argparse
import hashlib
import io
import ipaddress
import json
from pathlib import Path
import re
import shutil
import socket
import subprocess
import urllib.parse
import urllib.request
from xml.etree import ElementTree
from PIL import Image

LIMIT = 12 * 1024 * 1024


def public(url):
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or not p.hostname or p.username or p.password or p.port not in (443, None):
        raise ValueError("Use a public HTTPS URL without credentials")
    if any(not ipaddress.ip_address(a[4][0]).is_global
           for a in socket.getaddrinfo(p.hostname, 443)):
        raise ValueError("Only public hosts are supported")


class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        public(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(source):
    if source.startswith("https://"):
        public(source)
        with urllib.request.build_opener(Redirect).open(source, timeout=20) as r:
            data = r.read(LIMIT + 1)
    else:
        with Path(source).open("rb") as f:
            data = f.read(LIMIT + 1)
    if not data or len(data) > LIMIT:
        raise ValueError("Expected an image up to 12 MiB")
    return data


def convert(data, expected=None):
    if data.lstrip().startswith(b"<"):
        if re.search(br"<!DOCTYPE|<!ENTITY|@import|(?:href|src)\s*=|url\(\s*[^#]", data, re.I):
            raise ValueError("Use a self-contained SVG or a PNG export")
        root = ElementTree.fromstring(data)
        if root.tag.split("}")[-1] != "svg" or any(
            e.tag.split("}")[-1].lower() in ("script","image","foreignobject")
            for e in root.iter()
        ):
            raise ValueError("Expected static vector artwork")
        if expected:
            title = next((e.text for e in root if e.tag.endswith("}title")), None)
            if not title or title.casefold().strip() != expected.casefold().strip():
                raise ValueError(f"Icon title {title!r} does not match {expected!r}")
        if not shutil.which("rsvg-convert"):
            raise ValueError("For SVG install rsvg-convert or supply a PNG")
        data = subprocess.run(["rsvg-convert","-a","-w","1600","-h","1600"],
                              input=data, capture_output=True, timeout=20, check=True).stdout
    elif expected:
        raise ValueError("The icon service must return SVG")
    with Image.open(io.BytesIO(data), formats=["PNG","JPEG","WEBP"]) as src:
        if src.width * src.height > 24000000 or getattr(src, "is_animated", False):
            raise ValueError("Supply one static image below 24 megapixels")
        image = src.convert("RGBA")
    if not image.getbbox():
        raise ValueError("The artwork is fully transparent")
    return image


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_brand(base, cfg):
    if not cfg.get("brand"):
        return
    if not cfg.get("mark"):
        if cfg.get("brand_text_only") is True:
            return
        raise ValueError("Brand needs reviewed artwork via assets.py or explicit brand_text_only")
    note = base / "assets" / (cfg["mark"] + ".json")
    if not note.is_file():
        raise ValueError("Register this brand mark using assets.py")
    info = json.loads(note.read_text())
    if info["subject"] != cfg["brand"] or info["sha256"] != digest(base / "assets" / cfg["mark"]):
        raise ValueError("Brand name or artwork changed. Review and register it again.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("name", help="Filename stem in assets/")
    p.add_argument("--subject", required=True)
    p.add_argument("--source", help="Direct public HTTPS image or a local file")
    p.add_argument("--simple", help="Exact Simple Icons slug")
    p.add_argument("--origin", help="Public source page for a local file")
    p.add_argument("--terms", help="Source terms URL or usage note")
    p.add_argument("--use", choices=("mark", "asset"))
    args = p.parse_args()
    if not re.fullmatch("[A-Za-z0-9_-]+", args.name) or not args.subject.strip():
        p.error("Supply a subject and a simple asset stem")
    base = args.project.resolve()
    config = base / "studio.json"
    cfg = json.loads(config.read_text())
    folder = base / "build" / "candidates"
    folder.mkdir(parents=True, exist_ok=True)
    stage = folder / (args.name + ".png")
    meta = stage.with_suffix(".json")
    if not args.use:
        if bool(args.simple) == bool(args.source):
            p.error("Choose --source or --simple")
        if args.simple and not re.fullmatch("[a-z0-9]+", args.simple):
            p.error("Check the icon slug")
        source = (f"https://cdn.jsdelivr.net/npm/simple-icons@v16/icons/{args.simple}.svg"
                  if args.simple else args.source)
        data = fetch(source)
        image = convert(data, args.subject if args.simple else None)
        image.save(stage)
        sample = image.copy()
        sample.thumbnail((440, 440), Image.Resampling.LANCZOS)
        preview = Image.new("RGBA", (1024, 512), "#f3f3f3")
        preview.paste("#171717", (512, 0, 1024, 512))
        for x in (256, 768):
            preview.alpha_composite(sample, (x - sample.width//2, 256 - sample.height//2))
        preview.save(folder / (args.name + ".preview.png"))
        origin = args.origin or (source if source.startswith("https://") else Path(source).name)
        info = dict(subject=args.subject, origin=origin,
                    source=source if source.startswith("https://") else Path(source).name,
                    source_sha256=hashlib.sha256(data).hexdigest(), sha256=digest(stage),
                    width=image.width, height=image.height)
        meta.write_text(json.dumps(info, indent=2))
        print(folder / (args.name + ".preview.png"), image.size, "Review identity, variant, contrast, resolution and permitted use.")
        return
    if not args.terms or not args.terms.strip():
        p.error("Record the terms or permission with --terms")
    info = json.loads(meta.read_text())
    if info["subject"] != args.subject or info["sha256"] != digest(stage):
        p.error("Candidate name or file changed. Stage it again.")
    if args.use == "mark":
        if cfg.get("brand") and cfg["brand"] != args.subject:
            p.error("This is a different brand. Use --use asset for secondary artwork.")
        if max(info["width"], info["height"]) < 384:
            p.error("This mark is too small. Prefer the vector or a higher-resolution file.")
    dest = base / "assets" / stage.name
    note = dest.with_suffix(".png.json")
    if dest.exists() and (digest(dest) != info["sha256"] or not note.exists()):
        p.error("Use a new stem to preserve the existing asset")
    info.update(terms=args.terms, role=args.use)
    shutil.copyfile(stage, dest)
    note.write_text(json.dumps(info, indent=2))
    if args.use == "mark":
        cfg.update(brand=args.subject, mark=dest.name, brand_text_only=False)
        cfg.pop("monogram", None)
        config.write_text(json.dumps(cfg, indent=2))
    print(dest)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, ElementTree.ParseError, subprocess.SubprocessError) as exc:
        raise SystemExit(f"Artwork unavailable: {exc}. Try an official static PNG or local file.")
