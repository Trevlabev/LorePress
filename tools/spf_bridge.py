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


def build(archive, info, book, theme, output, trust):
    if not trust:
        raise ValueError("Build executes the archive's Python compiler. Use --trust-compiler only for reviewed code.")
    if book not in info["books"] or theme not in info["themes"]:
        raise ValueError("Unknown book or theme; run inspect")
    output = output.resolve()
    if output.exists():
        raise ValueError("Output directory already exists; choose a new directory")
    with tempfile.TemporaryDirectory(prefix="lorepress-spf-") as tmp:
        tmp = Path(tmp)
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        root = tmp / info["root"]
        stem = book + "--" + theme
        expected = [root / "word" / (stem + ".docx"), root / "pdf" / (stem + ".pdf"), root / "html" / (stem + ".html")]
        for p in expected:
            p.parent.mkdir(exist_ok=True)
            p.unlink(missing_ok=True)
        for ext in ("pdf", "html"):
            (root / ext / (stem + "-handout." + ext)).unlink(missing_ok=True)
        subprocess.run([sys.executable, str(root / "build.py"), "--book", str(root / "books" / (book + ".json")), "--theme", theme], cwd=root, check=True, timeout=180)
        if not all(p.is_file() and p.stat().st_size for p in expected):
            raise ValueError("Compiler failed to generate all three primary outputs")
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
        (output / "build-receipt.json").write_text(json.dumps({"archive_sha256": info["sha256"], "book": book, "theme": theme, "status": "development proof; visual and print review required"}, indent=2), encoding="utf-8")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256", help="Expected SHA-256 checksum")
    parser.add_argument("--book")
    parser.add_argument("--theme")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--trust-compiler", action="store_true")
    args = parser.parse_args()
    try:
        info = inspect_archive(args.archive, args.sha256)
        if args.book or args.theme or args.output:
            if not all((args.book, args.theme, args.output)):
                raise ValueError("Build requires --book, --theme and --output")
            print(build(args.archive, info, args.book, args.theme, args.output, args.trust_compiler))
        else:
            print(json.dumps(info, indent=2))
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
        parser.exit(1, "Error: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
