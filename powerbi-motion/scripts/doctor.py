"""Say which tools this machine has for the skill, and what each missing one stops. Always exits 0.

Usage: python3 scripts/doctor.py
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

# The generator uses syntax and library calls from Python 3.12.
PYTHON = (3, 12)


def found(command):
    try:
        done = subprocess.run(command, capture_output=True, text=True, timeout=10)
        return done.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def chrome():
    if os.environ.get("CHROME"):
        return Path(os.environ["CHROME"]).exists()
    names = ("google-chrome", "google-chrome-stable", "chrome", "chromium", "chromium-browser")
    places = ("/Applications/Google Chrome.app", r"C:/Program Files/Google/Chrome/Application/chrome.exe")
    return any(shutil.which(n) for n in names) or any(Path(p).exists() for p in places)


def playwright():
    # Resolve it as scripts/browser.cjs does: from PLAYWRIGHT_FROM, else the current folder.
    home = os.environ.get("PLAYWRIGHT_FROM") or os.getcwd()
    code = "require('node:module').createRequire(require('node:path').resolve(process.argv[1], 'x.js')).resolve('playwright-core')"
    return found(["node", "-e", code, home])


def pillow():
    try:
        import PIL  # noqa: F401
        return True
    except ImportError:
        return False


def segoe():
    return found(["sh", "-c", "fc-list | grep -qi 'segoe ui'"]) or Path("C:/Windows/Fonts/segoeui.ttf").exists()


def main():
    rows = [
        ("Python 3.12+", sys.version_info >= PYTHON, "nothing runs"),
        ("Node.js", bool(shutil.which("node")), "no browser check of the preview, no video"),
        ("playwright-core in PLAYWRIGHT_FROM", playwright(), "no browser check of the preview, no video: npm install playwright-core in a folder, export PLAYWRIGHT_FROM=<folder>"),
        ("Chrome (or CHROME=<file>)", chrome(), "no browser check of the preview, no video"),
        ("ffmpeg", bool(shutil.which("ffmpeg")), "no video: deliver.py with --no-film"),
        ("Pillow", pillow(), "no photographs, no colours taken from an image"),
        ("Segoe UI", segoe(), "text widths are guessed: pass --fonts <folder> with Selawik (github.com/microsoft/Selawik)"),
    ]
    for name, ok, cost in rows:
        print(f"{'ok  ' if ok else 'MISS'} {name}" + ("" if ok else f": {cost}"))


if __name__ == "__main__":
    main()
