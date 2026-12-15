#!/usr/bin/env python3
"""Local bridge for a trusted SPF v0.2-P library. Standard library only.

The ZIP and its source files stay on the user's machine. Inspect never executes
archive code. Build requires explicit trust and runs in a new output directory.
"""
import argparse
import hashlib
import json
import re
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
MAX_UNPACKED = 250 * 1024 * 1024


def inspect_archive(path, expected_sha=None):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if expected_sha and digest.lower() != expected_sha.lower():
        raise ValueError("Archive SHA-256 does not match")
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        if sum(i.file_size for i in infos) > MAX_UNPACKED:
            raise ValueError("Archive exceeds unpacked size limit")
        names = set()
        for i in infos:
            p = PurePosixPath(i.filename)
            if (p.is_absolute() or ".." in p.parts or "\\" in i.filename
                    or any(":" in part for part in p.parts)
                    or stat.S_ISLNK(i.external_attr >> 16)
                    or i.filename in names):
                raise ValueError("Unsafe archive member: " + i.filename)
            names.add(i.filename)
        if z.testzip() is not None:
            raise ValueError("Archive CRC check failed")
        roots = [n[:-len("build.py")] for n in names
                 if n.endswith("/build.py") or n == "build.py"]
        if len(roots) != 1:
            raise ValueError("Expected one SPF compiler root")
        root = roots[0]
        themes = json.loads(z.read(root + "themes/themes.json"))
        if not themes or any(not SAFE_ID.fullmatch(k) for k in themes):
            raise ValueError("Invalid theme IDs")
        books = {}
        for n in sorted(names):
            if n.startswith(root + "books/") and n.endswith(".json"):
                b = json.loads(z.read(n))
                bid = b.get("id", "")
                if not SAFE_ID.fullmatch(bid) or bid in books:
                    raise ValueError("Invalid or duplicate publication ID")
                if n != root + "books/" + bid + ".json":
                    raise ValueError("Unexpected publication path")
                if not isinstance(b.get("pages"), list):
                    raise ValueError("Missing pages: " + bid)
                books[bid] = {"title": b.get("title", ""), "pages": len(b["pages"])}
        if not books:
            raise ValueError("No publications found")
        return {"sha256": digest, "root": root, "books": books,
                "themes": list(themes), "members": len(infos)}


def load_manuscript(path):
    """Read an authored native SPF manuscript without modifying the source."""
    if path.stat().st_size > 15 * 1024 * 1024:
        raise ValueError("Manuscript exceeds 15 MiB")
    raw = path.read_bytes()
    book = json.loads(raw)
    if not isinstance(book, dict) or not isinstance(book.get("id"), str) or not SAFE_ID.fullmatch(book["id"]):
        raise ValueError("Manuscript requires a safe publication ID")
    for k in ("title", "subtitle", "edition", "rules", "party", "duration"):
        if not isinstance(book.get(k), str):
            raise ValueError("Missing or invalid publication field: " + k)
    pages = book.get("pages")
    if not isinstance(pages, list) or not 1 <= len(pages) <= 500:
        raise ValueError("Manuscript requires 1–500 pages")
    ids = set()
    for p in pages:
        if not isinstance(p, dict) or not isinstance(p.get("id"), str) or not SAFE_ID.fullmatch(p["id"]) or p["id"] in ids:
            raise ValueError("Unsafe or duplicate page ID")
        ids.add(p["id"])
        if not all(isinstance(p.get(k), str) for k in ("title", "kicker")):
            raise ValueError("Missing page title or kicker")
    assets = {book.get("cover_asset") or "cover"}
    allowed = {"text", "lead", "heading", "callout", "readaloud", "check", "letter", "list", "image", "table", "contents", "index", "xref", "tracker", "stat"}
    def strings(v):
        return isinstance(v, list) and all(isinstance(x, str) for x in v)
    def matrix(v, width):
        return isinstance(v, list) and all(strings(r) and len(r) == width for r in v)
    for p in pages:
        if p.get("layout") == "single" and isinstance(p.get("blocks"), list) and not p.get("columns"):
            groups = [p["blocks"]]
        elif p.get("layout") == "columns" and isinstance(p.get("columns"), list) and len(p["columns"]) == 2 and not p.get("blocks"):
            groups = p["columns"]
        else:
            raise ValueError("Unsupported page layout: " + p["id"])
        for group in groups:
            if not isinstance(group, list):
                raise ValueError("Invalid block group")
            for b in group:
                if not isinstance(b, dict) or b.get("type") not in allowed:
                    raise ValueError("Unsupported block on " + p["id"])
                t = b["type"]
                required = {"text": ["text"], "lead": ["text"], "heading": ["text"], "callout": ["label", "text"], "readaloud": ["label", "text"], "check": ["label", "text"], "letter": ["label", "text"], "image": ["asset", "caption"], "xref": ["text", "target"], "tracker": ["label", "text"], "stat": ["name", "subtitle", "other"]}.get(t, [])
                if not all(isinstance(b.get(k), str) for k in required):
                    raise ValueError("Invalid " + t + " text fields on " + p["id"])
                if t == "image":
                    assets.add(b["asset"])
                if t == "xref" and b["target"] not in ids:
                    raise ValueError("Unresolved cross-reference: " + b["target"])
                if t == "index" and (not matrix(b.get("entries"), 2) or any(r[1] not in ids for r in b["entries"])):
                    raise ValueError("Invalid index references")
                if t == "table" and (not strings(b.get("headers")) or not b["headers"] or not matrix(b.get("rows"), len(b["headers"]))):
                    raise ValueError("Inconsistent table")
                if t == "list" and not strings(b.get("items")):
                    raise ValueError("Invalid list")
                if t == "tracker" and not strings(b.get("stages")):
                    raise ValueError("Invalid tracker")
                if t == "stat" and (not matrix(b.get("details"), 2) or not matrix(b.get("abilities"), 4) or len(b["abilities"]) != 6 or any(not matrix(b.get(k, []), 2) for k in ("traits", "actions", "bonus_actions", "reactions", "legendary_actions"))):
                    raise ValueError("Invalid creature statistics")
    if any(not isinstance(name, str) or not SAFE_ID.fullmatch(name) for name in assets):
        raise ValueError("Unsafe or empty artwork reference")
    approvals = book.get("approved_player_exports", [])
    if not strings(approvals) or any(x not in ids for x in approvals):
        raise ValueError("Invalid approved handout references")
    # The original compiler's separate handout renderer uses full-book navigation.
    # Never generate its separate handout from newly edited content until audited.
    book["approved_player_exports"] = []
    book["cover_asset"] = book.get("cover_asset") or "cover"
    return book, assets, hashlib.sha256(raw).hexdigest(), approvals


def build(archive, info, book, theme, output, trust, manuscript=None, project=None):
    if not trust:
        raise ValueError("Build executes the archive's Python compiler. Use --trust-compiler only for reviewed code.")
    if project is not None:
        from project_assets import read_project
        _, project_theme, _, _, _ = read_project(project)
        theme = theme or project_theme
    authored = load_manuscript(manuscript) if manuscript is not None else None
    if authored:
        book = authored[0]["id"]
    if (not authored and project is None and book not in info["books"]) or theme not in info["themes"]:
        raise ValueError("Unknown book or theme; run inspect")
    output = output.resolve()
    if output.exists():
        raise ValueError("Output directory already exists; choose a new directory")
    with tempfile.TemporaryDirectory(prefix="lorepress-spf-") as tmp:
        tmp = Path(tmp)
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        root = tmp / info["root"]
        project_receipt = None
        if project is not None:
            from project_assets import stage_project, apply_palette
            staged = tmp / "project-manuscript.json"
            project_receipt = stage_project(project, root / "assets" / theme, staged)
            apply_palette(root / "themes" / "themes.json", theme, project_receipt["custom_palette"])
            authored = load_manuscript(staged)
            book = authored[0]["id"]
        source = root / "books" / (book + ".json")
        if authored:
            missing = [name for name in authored[1] if not all((root / "assets" / theme / (name + ext)).is_file() for ext in (".png", ".svg"))]
            if missing:
                raise ValueError("Missing compiler artwork: " + ", ".join(sorted(missing)))
            source = root / "books" / ("lorepress-authored-" + book + ".json")
            source.write_text(json.dumps(authored[0], ensure_ascii=False), encoding="utf-8")
        stem = book + "--" + theme
        expected = [root / "word" / (stem + ".docx"), root / "pdf" / (stem + ".pdf"), root / "html" / (stem + ".html")]
        for p in expected:
            p.parent.mkdir(exist_ok=True)
            p.unlink(missing_ok=True)
        for ext in ("pdf", "html"):
            (root / ext / (stem + "-handout." + ext)).unlink(missing_ok=True)
        subprocess.run([sys.executable, str(root / "build.py"), "--book", str(source), "--theme", theme], cwd=root, check=True, timeout=180)
        if not all(p.is_file() and p.stat().st_size for p in expected):
            raise ValueError("Compiler failed to generate all three primary outputs")
        preflight = None
        if project is not None:
            from project_assets import pdf_preflight
            preflight = pdf_preflight(expected[1], authored[0])
        import shutil
        output.mkdir(parents=True, exist_ok=False)
        for p in expected:
            (output / p.parent.name).mkdir(exist_ok=True)
            shutil.copy2(p, output / p.parent.name / p.name)
        for ext in ("pdf", "html"):
            p = root / ext / (stem + "-handout." + ext)
            if p.is_file():
                shutil.copy2(p, output / ext / p.name)
        shutil.copytree(root / "assets" / theme, output / "assets" / theme)
        receipt = {"archive_sha256": info["sha256"], "book": book, "theme": theme, "manuscript_sha256": authored[2] if authored else None, "separate_handouts_withheld": authored[3] if authored else [], "status": "development proof; visual and print review required"}
        if project_receipt is not None:
            receipt.update(project_receipt)
            receipt["pdf_preflight"] = preflight
            receipt["manuscript_hash_note"] = "Hash of staged native JSON with normalized artwork references"
        (output / "build-receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        if preflight and preflight["issues"]:
            print("PDF preflight: review required; consult build-receipt.json", file=sys.stderr)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256", help="Expected SHA-256 checksum")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--book")
    source.add_argument("--manuscript", type=Path, help="Edited native SPF JSON, using bundled theme artwork")
    source.add_argument("--project", type=Path, help="Portable LorePress project including raster artwork; requires Pillow and PyMuPDF")
    parser.add_argument("--theme")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--trust-compiler", action="store_true")
    args = parser.parse_args()
    try:
        info = inspect_archive(args.archive, args.sha256)
        if args.book or args.manuscript or args.project or args.theme or args.output:
            if not (args.book or args.manuscript or args.project) or not args.output or (not args.project and not args.theme):
                raise ValueError("Build requires --book, --manuscript or --project and --output; theme required except for portable project")
            print(build(args.archive, info, args.book, args.theme, args.output, args.trust_compiler, args.manuscript, args.project))
        else:
            print(json.dumps(info, indent=2))
    except (ValueError, OSError, KeyError, TypeError, ImportError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        parser.exit(1, "Error: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
