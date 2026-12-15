#!/usr/bin/env python3
"""Local portable-project and HTTP compiler regression using an external SPF ZIP."""
import argparse
import base64
import hashlib
import io
import json
import re
import sys
import tempfile
import threading
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

# In the repository this test lives at tests/publish_regression.py.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from PIL import Image
from project_assets import raster_pair, validated_palette
from spf_bridge import inspect_archive, build
from local_studio import make_server


def assert_http_error(url, headers, data, status):
    request = urllib.request.Request(url, headers=headers, data=data)
    try:
        urllib.request.urlopen(request, timeout=20)
    except urllib.error.HTTPError as exc:
        assert exc.code == status, (exc.code, status)
    else:
        raise AssertionError("Unexpected HTTP success")


def run(archive):
    archive = Path(archive).resolve()
    info = inspect_archive(archive)
    with zipfile.ZipFile(archive) as z:
        book = json.loads(z.read(info["root"] + "books/bestiary.json"))
    art = io.BytesIO()
    Image.new("RGB", (1200, 650), "#37545c").save(art, "PNG")
    url = "data:image/png;base64," + base64.b64encode(art.getvalue()).decode("ascii")
    book["cover_asset"] = "Regression cover with spaces"
    book["pages"][0]["blocks"].append({"type": "text", "text": "LorePress portable publication regression marker."})
    palette = {"paper": "F4F0E3", "ink": "1D3037", "accent": "21666B", "panel": "E2EBE8", "gold": "AD833D", "dark": "123D42"}
    assert validated_palette(palette) == palette
    for invalid in ({"ink": "000000"}, {**palette, "ink": "red"}, {**palette, "unknown": "FFFFFF"}, {**palette, "ink": 1}):
        try:
            validated_palette(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid palette accepted")
    project = {"schema": "lorepress.spf.project.v1", "book": book, "theme": "gothic-archive", "assets": {"Regression cover with spaces": url}, "palette": palette}
    raw = json.dumps(project).encode()
    with tempfile.TemporaryDirectory(prefix="lorepress-test-") as td:
        td = Path(td)
        file = td / "specimen.lorepress"
        file.write_bytes(raw)
        out = td / "proof"
        build(archive, info, None, None, out, True, project=file)
        receipt = json.loads((out / "build-receipt.json").read_text(encoding="utf-8"))
        assert file.read_bytes() == raw
        assert receipt["project_sha256"] == hashlib.sha256(raw).hexdigest()
        assert receipt["custom_palette"] == palette
        assert receipt["pdf_preflight"]["status"] == "structural-checks-passed"
        assert receipt["pdf_preflight"]["actual_pages"] == len(book["pages"]) + 1
        asset = receipt["artwork_aliases"]["Regression cover with spaces"]["asset"]
        with zipfile.ZipFile(next((out / "word").glob("*.docx"))) as z:
            assert any(n.startswith("word/media/") and hashlib.sha256(z.read(n)).hexdigest() == asset[3:] for n in z.namelist())
            assert b"LorePress portable publication regression marker." in z.read("word/document.xml")
            colors = (z.read("word/styles.xml") + z.read("word/document.xml")).decode()
            assert palette["accent"] in colors and palette["ink"] in colors
        html = next((out / "html").glob("*.html")).read_text(encoding="utf-8")
        assert asset in html and palette["accent"].lower() in html.lower()
        import fitz
        with fitz.open(next((out / "pdf").glob("*.pdf"))) as pdf:
            assert any(span["color"] == int(palette["accent"], 16) for page in pdf for block in page.get_text("dict")["blocks"] if "lines" in block for line in block["lines"] for span in line["spans"])
        for invalid in ("https://example.test/a.png", "data:image/svg+xml;base64,AAAA", "data:image/png;base64,AAAA", url.replace("image/png", "image/jpeg")):
            try:
                raster_pair(invalid)
            except (OSError, ValueError):
                pass
            else:
                raise AssertionError("Invalid image accepted")
        root = td / "site"
        root.mkdir()
        (root / "index.html").write_text("<!doctype html><html><head></head><body>Test</body></html>", encoding="utf-8")
        with make_server(root, archive, info) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                origin = server.origin
                endpoint = origin + "/api/publish"
                with urllib.request.urlopen(origin, timeout=10) as response:
                    token = re.search(r'name="lorepress-local-token" content="([^"]+)"', response.read().decode())[1]
                headers = {"Content-Type": "application/json", "Origin": origin, "X-LorePress-Token": token}
                assert_http_error(endpoint, {**headers, "Origin": "https://example.test"}, raw, 403)
                assert_http_error(endpoint, {**headers, "X-LorePress-Token": "wrong"}, raw, 403)
                assert_http_error(endpoint, {**headers, "Content-Type": "text/plain"}, raw, 415)
                assert_http_error(endpoint, headers, b"{}", 422)
                assert_http_error(endpoint, headers, json.dumps({**project, "palette": {"ink": "red"}}).encode(), 422)
                assert_http_error(origin + "/specimen.lorepress", {}, None, 404)
                request = urllib.request.Request(endpoint, headers=headers, data=raw)
                with urllib.request.urlopen(request, timeout=240) as response:
                    assert response.headers["X-LorePress-Preflight"] == "structural-checks-passed"
                    assert response.headers.get_content_type() == "application/zip"
                    payload = response.read()
                with zipfile.ZipFile(io.BytesIO(payload)) as z:
                    assert z.testzip() is None
                    assert all(any(n.endswith(ext) for n in z.namelist()) for ext in (".docx", ".pdf", ".html"))
                    http_receipt = json.loads(z.read("build-receipt.json"))
                    assert http_receipt["project_sha256"] == hashlib.sha256(raw).hexdigest()
                    assert http_receipt["custom_palette"] == palette
            finally:
                server.shutdown()
                thread.join(timeout=3)
    print("PASS: portable art, three outputs, provenance, image rejection, HTTP authorization and ZIP delivery")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--trust-compiler", action="store_true")
    args = parser.parse_args()
    if not args.trust_compiler:
        parser.error("This test executes the reviewed external SPF compiler; explicit trust is required")
    run(args.archive)
