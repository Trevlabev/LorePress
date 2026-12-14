#!/usr/bin/env python3
"""Real Chromium qualification harness; run locally, not via hosted CI.

Requires playwright: python -m pip install playwright
Install Chromium: python -m playwright install chromium
Or specify an existing Chromium executable with --browser.
"""
import argparse
import functools
import http.server
import json
import threading
import zipfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--browser", help="Path to existing Chromium executable")
    parser.add_argument("--spf", type=Path, help="Optional private SPF library ZIP; never uploaded")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = args.root.resolve()
    assert (root / "index.html").is_file()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = "http://127.0.0.1:" + str(server.server_address[1])
    results = []
    try:
        with sync_playwright() as pw:
            options = {"headless": True}
            if args.browser:
                options["executable_path"] = args.browser
            browser = pw.chromium.launch(**options)
            for label, width, height in (("desktop", 1440, 1000), ("tablet", 1024, 900), ("phone", 390, 844)):
                context = browser.new_context(viewport={"width": width, "height": height}, accept_downloads=True)
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("dialog", lambda dialog: dialog.accept())
                page.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin + "/") else route.abort())
                page.goto(origin + "/index.html", wait_until="load")
                expect(page.locator("#projectName")).to_have_text("The Atlas of Unwritten Things")
                if width <= 800:
                    page.get_by_role("button", name="Edit", exact=True).click()
                expect(page.locator("#pageTitle")).to_be_visible()
                page.locator("#pageTitle").fill("A revised editorial page")
                page.wait_for_function("JSON.parse(localStorage.getItem('lorepress.spf.v1')).book.pages[0].title === 'A revised editorial page'")
                page.locator("[data-block='4']").click()
                cell = page.locator("[data-array='rows'][data-row='0'][data-cell='0']")
                cell.fill("Revised region")
                page.locator("#addColumn").click()
                page.wait_for_function("JSON.parse(localStorage.getItem('lorepress.spf.v1')).book.pages[0].blocks[4].headers.length === 3")
                page.locator("#undo").click()
                page.wait_for_function("JSON.parse(localStorage.getItem('lorepress.spf.v1')).book.pages[0].blocks[4].headers.length === 2")
                page.get_by_role("button", name="Design", exact=True).click()
                page.locator("[data-theme='cosmic-codex']").click()
                page.wait_for_function("JSON.parse(localStorage.getItem('lorepress.spf.v1')).theme === 'cosmic-codex'")
                if width <= 800:
                    page.get_by_role("button", name="Preview", exact=True).click()
                expect(page.locator("#proof .sheet")).to_be_visible()
                page.locator("#view").select_option("spread")
                expect(page.locator("#proof .sheet")).to_have_count(2)
                page.locator("#view").select_option("page")
                if width > 800:
                    page.locator("#outline .page-row").nth(0).drag_to(page.locator("#outline .page-row").nth(1))
                    page.wait_for_function("JSON.parse(localStorage.getItem('lorepress.spf.v1')).book.pages[1].title === 'A revised editorial page'")
                with page.expect_download() as download:
                    page.locator("#save").click()
                saved = download.value
                project_path = args.output / (label + ".lorepress")
                saved.save_as(project_path)
                project = json.loads(project_path.read_text(encoding="utf-8"))
                assert project["schema"] == "lorepress.spf.project.v1"
                assert project["theme"] == "cosmic-codex"
                assert any(p["title"] == "A revised editorial page" for p in project["book"]["pages"])
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), label + " horizontal document overflow"
                page.screenshot(path=str(args.output / (label + ".png")), full_page=True)
                assert not errors, errors
                results.append({"viewport": label, "width": width, "height": height, "status": "passed"})
                if args.spf and label == "desktop":
                    with zipfile.ZipFile(args.spf) as z:
                        for name in sorted(z.namelist()):
                            if "/books/" not in name or not name.endswith(".json"):
                                continue
                            raw = z.read(name)
                            book = json.loads(raw)
                            page.locator("#import").set_input_files({"name": Path(name).name, "mimeType": "application/json", "buffer": raw})
                            expect(page.locator("#projectName")).to_have_text(book["title"])
                            expect(page.locator("#outline .page-row")).to_have_count(len(book["pages"]))
                            results.append({"publication": book["id"], "status": "imported"})
                    assert not errors, errors
                context.close()
            browser.close()
        (args.output / "browser-report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(json.dumps(results, indent=2))
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


if __name__ == "__main__":
    main()
