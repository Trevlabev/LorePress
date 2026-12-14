#!/usr/bin/env python3
"""Launch LorePress on loopback with a trusted local SPF publishing endpoint."""
import argparse
import http.server
import json
import secrets
import shutil
import tempfile
from pathlib import Path

from project_assets import MAX_PROJECT
from spf_bridge import build, inspect_archive


def make_server(root, archive, info, port=0):
    root, archive = Path(root).resolve(), Path(archive).resolve()
    token = secrets.token_urlsafe(32)
    if not (root / "index.html").is_file():
        raise ValueError("Cannot locate LorePress index.html")

    class Handler(http.server.BaseHTTPRequestHandler):
        def trusted_host(self):
            return self.headers.get("Host") == self.server.authority

        def send_bytes(self, code, data, mime, disposition=None):
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            if disposition:
                self.send_header("Content-Disposition", disposition)
            self.end_headers()
            self.wfile.write(data)

        def error_json(self, code, message):
            self.send_bytes(code, json.dumps({"error": str(message)}).encode(), "application/json")

        def do_GET(self):
            if not self.trusted_host():
                return self.error_json(403, "Invalid local host")
            name = {"/": "index.html", "/index.html": "index.html", "/legacy.html": "legacy.html"}.get(self.path)
            if not name or not (root / name).is_file():
                return self.error_json(404, "Not found")
            text = (root / name).read_text(encoding="utf-8")
            if name == "index.html":
                text = text.replace("<head>", '<head><meta name="lorepress-local-token" content="' + token + '">', 1)
                text = text.replace("img-src data:; base-uri", "img-src data:; connect-src 'self'; base-uri", 1)
            self.send_bytes(200, text.encode("utf-8"), "text/html; charset=utf-8")

        def do_POST(self):
            if not self.trusted_host() or self.headers.get("Origin") != self.server.origin or not secrets.compare_digest(self.headers.get("X-LorePress-Token", ""), token):
                return self.error_json(403, "Local studio authorization failed")
            if self.path != "/api/publish":
                return self.error_json(404, "Not found")
            if self.headers.get_content_type() != "application/json" or self.headers.get("Transfer-Encoding"):
                return self.error_json(415, "Expected bounded JSON project")
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self.error_json(400, "Invalid content length")
            if not 0 < size <= MAX_PROJECT:
                return self.error_json(413, "Project exceeds the supported size")
            try:
                self.connection.settimeout(45)
                raw = self.rfile.read(size)
                if len(raw) != size:
                    raise ValueError("Incomplete request")
                with tempfile.TemporaryDirectory(prefix="lorepress-local-") as folder:
                    folder = Path(folder)
                    project = folder / "project.lorepress"
                    project.write_bytes(raw)
                    output = folder / "publication"
                    # Revalidate archive bytes against the launch-time digest before execution.
                    current = inspect_archive(archive, info["sha256"])
                    build(archive, current, None, None, output, True, project=project)
                    receipt = json.loads((output / "build-receipt.json").read_text(encoding="utf-8"))
                    package = Path(shutil.make_archive(str(folder / "publication"), "zip", output))
                    if package.stat().st_size > 200 * 1024 * 1024:
                        raise ValueError("Publication ZIP exceeds 200 MiB")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/zip")
                    self.send_header("X-LorePress-Preflight", receipt["pdf_preflight"]["status"])
                    self.send_header("Content-Disposition", 'attachment; filename="lorepress-publication.zip"')
                    self.send_header("Content-Length", str(package.stat().st_size))
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("X-Content-Type-Options", "nosniff")
                    self.end_headers()
                    with package.open("rb") as f:
                        shutil.copyfileobj(f, self.wfile)
            except (BrokenPipeError, ConnectionResetError):
                return
            except Exception as exc:
                self.error_json(422, str(exc))

        def do_OPTIONS(self):
            self.error_json(403, "Cross-origin access disabled")

    server = http.server.HTTPServer(("127.0.0.1", port), Handler)
    server.authority = "127.0.0.1:" + str(server.server_address[1])
    server.origin = "http://" + server.authority
    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--trust-compiler", action="store_true")
    args = parser.parse_args()
    if not args.trust_compiler:
        parser.error("Use --trust-compiler only for a reviewed original SPF archive; this executes Python locally")
    try:
        info = inspect_archive(args.archive, args.sha256)
        with make_server(args.root, args.archive, info, args.port) as server:
            print("Open " + server.origin + " in your browser. Ctrl+C stops the local studio.", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError) as exc:
        parser.exit(1, "Error: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
