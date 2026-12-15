"""Portable LorePress project preparation for the trusted local SPF compiler."""
import base64
import hashlib
import io
import json
import re
from pathlib import Path

MAX_PROJECT = 50 * 1024 * 1024
MAX_IMAGE = 6 * 1024 * 1024
MAX_PIXELS = 20_000_000
SAFE_THEME = re.compile(r"^[a-z0-9][a-z0-9-]*$")
IMAGE_URL = re.compile(r"data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/=]+)")


PALETTE_KEYS = ("paper", "ink", "accent", "panel", "gold", "dark")


def validated_palette(value):
    if value is None:
        return None
    if not isinstance(value, dict) or set(value) != set(PALETTE_KEYS):
        raise ValueError("Custom palette must define exactly six supported colors")
    if any(not isinstance(v, str) or not re.fullmatch(r"[0-9A-Fa-f]{6}", v) for v in value.values()):
        raise ValueError("Custom palette colors must be six hexadecimal digits")
    return {k: value[k].upper() for k in PALETTE_KEYS}


def apply_palette(theme_path, theme, palette):
    palette = validated_palette(palette)
    if palette is None:
        return
    theme_path = Path(theme_path)
    themes = json.loads(theme_path.read_text(encoding="utf-8"))
    if theme not in themes:
        raise ValueError("Unknown base theme")
    themes[theme].update(palette)
    theme_path.write_text(json.dumps(themes, ensure_ascii=False, indent=2), encoding="utf-8")


def read_project(path):
    path = Path(path)
    if path.stat().st_size > MAX_PROJECT:
        raise ValueError("Project exceeds 50 MiB")
    raw = path.read_bytes()
    value = json.loads(raw)
    if not isinstance(value, dict) or value.get("schema") != "lorepress.spf.project.v1":
        raise ValueError("Expected a portable LorePress SPF project")
    book, theme, assets = (value.get(k) for k in ("book", "theme", "assets"))
    if not isinstance(book, dict) or not isinstance(theme, str) or not SAFE_THEME.fullmatch(theme) or not isinstance(assets, dict):
        raise ValueError("Invalid project manuscript, theme or asset library")
    if len(assets) > 500 or any(not isinstance(v, str) for v in assets.values()):
        raise ValueError("Invalid asset library")
    return book, theme, assets, hashlib.sha256(raw).hexdigest(), validated_palette(value.get("palette"))


def raster_pair(value):
    from PIL import Image, ImageOps
    if not isinstance(value, str) or len(value) > 8_000_100:
        raise ValueError("Artwork data exceeds supported size")
    match = IMAGE_URL.fullmatch(value)
    if not match:
        raise ValueError("Artwork must be a PNG, JPEG or WebP data URL")
    data = base64.b64decode(match[2], validate=True)
    if len(data) > MAX_IMAGE:
        raise ValueError("Artwork exceeds 6 MiB")
    with Image.open(io.BytesIO(data)) as im:
        if im.format != match[1].upper() or im.width * im.height > MAX_PIXELS or getattr(im, "n_frames", 1) != 1:
            raise ValueError("Artwork format mismatch, animation or pixel limit exceeded")
        im = ImageOps.exif_transpose(im).convert("RGBA")
        w, h = im.size
        out = io.BytesIO()
        im.save(out, format="PNG")
        png = out.getvalue()
    encoded = base64.b64encode(png).decode("ascii")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
           f'<image width="{w}" height="{h}" xlink:href="data:image/png;base64,{encoded}"/></svg>').encode("utf-8")
    return png, svg, w, h


def stage_project(project, asset_dir, manuscript_path):
    """Write only referenced raster artwork; never execute supplied markup or filenames."""
    book, theme, assets, digest, palette = read_project(project)
    asset_dir = Path(asset_dir)
    asset_dir.mkdir(parents=True, exist_ok=True)
    aliases = {}
    total = 0
    def replace(name):
        nonlocal total
        if not isinstance(name, str):
            raise ValueError("Invalid artwork reference")
        if name not in assets:
            return name
        if name not in aliases:
            png, svg, w, h = raster_pair(assets[name])
            total += len(png) + len(svg)
            if total > 150 * 1024 * 1024:
                raise ValueError("Normalized artwork exceeds 150 MiB")
            alias = "lp-" + hashlib.sha256(png).hexdigest()
            for ext, data in (("png", png), ("svg", svg)):
                target = asset_dir / (alias + "." + ext)
                if target.exists() and target.read_bytes() != data:
                    raise ValueError("Artwork digest collision")
                target.write_bytes(data)
            aliases[name] = {"asset": alias, "width_px": w, "height_px": h}
        return aliases[name]["asset"]
    book["cover_asset"] = replace(book.get("cover_asset") or "cover")
    pages = book.get("pages")
    if not isinstance(pages, list):
        raise ValueError("Invalid page list")
    for page in pages:
        if not isinstance(page, dict):
            raise ValueError("Invalid page")
        groups = [page.get("blocks")] if page.get("layout") == "single" else page.get("columns")
        if not isinstance(groups, list) or any(not isinstance(g, list) for g in groups):
            raise ValueError("Invalid page block groups")
        for group in groups:
            for block in group:
                if not isinstance(block, dict):
                    raise ValueError("Invalid block")
                if block.get("type") == "image":
                    block["asset"] = replace(block.get("asset"))
    Path(manuscript_path).write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
    return {"project_sha256": digest, "project_theme": theme, "artwork_aliases": aliases, "custom_palette": palette}


def pdf_preflight(path, book):
    """Flag page-count, heading and physical text-boundary defects; not visual approval."""
    import fitz
    def norm(s):
        return " ".join(s.split()).casefold()
    expected = [book["title"]] + [p["title"] for p in book["pages"]]
    with fitz.open(path) as pdf:
        texts = [norm(p.get_text()) for p in pdf]
        headings = [{"title": s, "expected_page": i+1,
                     "found_on": [j+1 for j, text in enumerate(texts) if norm(s) in text]}
                    for i, s in enumerate(expected)]
        outside = []
        for i, p in enumerate(pdf):
            for word in p.get_text("words"):
                x0, y0, x1, y1 = word[:4]
                if x0 < -0.5 or y0 < -0.5 or x1 > p.rect.width+0.5 or y1 > p.rect.height+0.5:
                    outside.append({"page": i+1, "word": word[4]})
        issues = []
        if len(pdf) != len(expected):
            issues.append("Physical page count differs from manuscript + cover")
        if any(h["expected_page"] not in h["found_on"] for h in headings):
            issues.append("One or more page headings displaced or missing")
        if outside:
            issues.append("Text extends beyond physical page boundary")
        return {"expected_pages": len(expected), "actual_pages": len(pdf), "headings": headings,
                "outside_words": outside, "issues": issues, "status": "review-required" if issues else "structural-checks-passed"}
