#!/usr/bin/env python3
"""
High-DPI Figure Renderer (HTML/CSS/SVG -> PNG or Vector PDF)

Zero-dependency browser auto-discovery:
  1. Microsoft Edge / Google Chrome / Chromium headless (built-in on Windows/macOS/Linux)
  2. Playwright Chromium fallback (if installed)
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def find_browser() -> str | None:
    candidates = [
        os.environ.get("SCI_BROWSER_PATH", ""),
        shutil.which("msedge"),
        shutil.which("chrome"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def render_with_browser(
    browser: str,
    html_path: Path,
    out_path: Path,
    width: int,
    height: int,
    scale: float,
    fmt: str,
) -> None:
    url = html_path.resolve().as_uri()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sci_render_") as tmpdir:
        base_cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--user-data-dir={tmpdir}",
            f"--force-device-scale-factor={scale}",
            f"--window-size={width},{height}",
        ]
        if fmt == "pdf":
            cmd = base_cmd + [
                "--no-pdf-header-footer",
                f"--print-to-pdf={out_path.resolve()}",
                url,
            ]
        else:
            cmd = base_cmd + [
                f"--screenshot={out_path.resolve()}",
                url,
            ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if not out_path.exists() or out_path.stat().st_size == 0:
            # Retry once with legacy --headless flag for older Chromium builds
            cmd_legacy = [c.replace("--headless=new", "--headless") for c in cmd]
            proc2 = subprocess.run(cmd_legacy, capture_output=True, text=True, timeout=60)
            if not out_path.exists() or out_path.stat().st_size == 0:
                raise RuntimeError(
                    f"Headless browser render failed.\nSTDERR 1: {proc.stderr}\nSTDERR 2: {proc2.stderr}"
                )


def render_with_playwright(
    html_path: Path, out_path: Path, width: int, height: int, scale: float, fmt: str
) -> None:
    from playwright.sync_api import sync_playwright  # type: ignore

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
        page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        if fmt == "pdf":
            page.pdf(path=str(out_path.resolve()), width=f"{width}px", height=f"{height}px", print_background=True)
        else:
            page.screenshot(path=str(out_path.resolve()), full_page=False)
        browser.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Render HTML/CSS/SVG scientific diagram to high-DPI PNG or PDF.")
    parser.add_argument("input_html", help="Path to source HTML blueprint file.")
    parser.add_argument("--out", "-o", required=True, help="Output PNG or PDF file path.")
    parser.add_argument("--width", type=int, default=1600, help="Viewport width in CSS px (default: 1600).")
    parser.add_argument("--height", type=int, default=900, help="Viewport height in CSS px (default: 900).")
    parser.add_argument("--scale", type=float, default=2.0, help="Device scale factor (default: 2.0 for 300DPI feel).")
    parser.add_argument("--format", choices=["png", "pdf"], default=None, help="Output format (auto-detected from --out).")
    args = parser.parse_args()

    html_path = Path(args.input_html)
    if not html_path.is_file():
        print(f"Error: input file not found: {html_path}", file=sys.stderr)
        return 1

    out_path = Path(args.out)
    fmt = args.format or ("pdf" if out_path.suffix.lower() == ".pdf" else "png")

    browser = find_browser()
    if browser:
        render_with_browser(browser, html_path, out_path, args.width, args.height, args.scale, fmt)
    else:
        try:
            render_with_playwright(html_path, out_path, args.width, args.height, args.scale, fmt)
        except ImportError:
            print(
                "Error: Neither Chrome/Edge nor Playwright was found. Set SCI_BROWSER_PATH or install playwright.",
                file=sys.stderr,
            )
            return 2

    print(f"Rendered [{fmt.upper()}]: {out_path.resolve()} ({out_path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
