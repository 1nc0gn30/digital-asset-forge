"""
verify_ui.py
Automated Headless Playwright Verification Harness for Digital Asset Forge v2.7.0
Triple-Viewport Responsiveness, Zero Console Errors, Zero Horizontal Overflow,
and 100% Open-Access Verification.
"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

SHOT_DIR = Path(os.environ.get("SHOT_DIR", os.path.join(tempfile.gettempdir(), "digital_asset_forge_shots")))
SHOT_DIR.mkdir(parents=True, exist_ok=True)

PORT = int(os.environ.get("PORT", "8118"))
BASE_URL = f"http://127.0.0.1:{PORT}"


def _find_browser():
    for cand in (
        os.environ.get("CHROME_PATH"),
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ):
        if cand and os.path.exists(cand):
            return cand
    return None


def verify():
    viewports = [
        {"name": "home_mobile.jpg", "width": 390, "height": 844, "device": "Mobile"},
        {"name": "home_tablet.jpg", "width": 820, "height": 1180, "device": "Tablet"},
        {"name": "home_desktop.jpg", "width": 1440, "height": 900, "device": "Desktop"},
    ]
    results = {"viewports": [], "openAccessPass": False, "consoleErrors": []}
    exe = _find_browser()
    launch_kwargs = {"headless": True, "args": ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]}
    if exe:
        launch_kwargs["executable_path"] = exe

    with sync_playwright() as p:
        browser = p.chromium.launch(**launch_kwargs)
        for vp in viewports:
            page = browser.new_page(viewport={"width": vp["width"], "height": vp["height"]})
            console_errors = []
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: console_errors.append(str(err)))
            page.goto(BASE_URL, wait_until="load", timeout=15000)
            time.sleep(0.8)
            overflow = page.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            shot_path = SHOT_DIR / vp["name"]
            page.screenshot(path=str(shot_path), full_page=False, type="jpeg", quality=85)
            passed = len(console_errors) == 0 and overflow <= 1
            results["viewports"].append({"device": vp["device"], "overflow": overflow, "passed": passed})
            for err in console_errors:
                results["consoleErrors"].append(f"[{vp['device']}] {err}")
            page.close()

        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(BASE_URL, wait_until="load", timeout=15000)
        time.sleep(0.5)
        badge = page.locator("#licenseBadge").inner_text().strip()
        results["openAccessPass"] = "OPEN ACCESS" in badge.upper()
        page.close()
        browser.close()

    print(json.dumps(results, indent=2))
    if all(v["passed"] for v in results["viewports"]) and results["openAccessPass"]:
        sys.exit(0)
    sys.exit(1)


if __name__ == "__main__":
    verify()
