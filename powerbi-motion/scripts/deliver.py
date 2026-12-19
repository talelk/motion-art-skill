"""Build, check and package a company report in one command: ZIP, browser preview and video in <folder>/delivery.

Each step stops the delivery when it fails, and files already delivered are replaced only after every step has passed.
With --no-film the older video is removed, because it would show another version.
Needs Node.js, Chrome, playwright-core (PLAYWRIGHT_FROM) and ffmpeg. Use --no-film while the report still changes.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import check_design  # noqa: E402

HERE = Path(__file__).resolve().parent


def run(step, *command, cwd=None):
    """Run one step, print its notes and its last line. Stops the delivery with the whole output when it fails."""
    began = time.monotonic()
    done = subprocess.run([str(c) for c in command], cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=os.environ | {"POWERBI_MOTION": str(HERE.parent), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    if done.returncode:
        sys.exit(f"FAIL | {step}\n{done.stdout}{done.stderr}")
    lines = done.stdout.splitlines()
    print(f"ok | {step}, {time.monotonic() - began:.0f} s" + "".join(f"\n     {line}" for line in [*(n for n in lines[:-1] if n.startswith("NOTE") or "| LOOK" in n), *lines[-1:]]))
    return done.stdout


def pack(project, target):
    with ZipFile(target, "w", ZIP_DEFLATED) as z:
        for p in sorted(p for p in project.rglob("*") if p.is_file() and ".pbi" not in p.relative_to(project).parts):
            z.write(p, p.relative_to(project).as_posix())


def native_only(report):
    """Reason written in report.py as NATIVE_ONLY = "...", when the reader cannot have anything alive."""
    found = re.search(r"(?m)^NATIVE_ONLY\s*=\s*(['\"])(.{10,}?)\1", (report / "report.py").read_text(encoding="utf-8"))
    return found and found[2]


def gate(archive, reason=None):
    findings = check.check(archive)
    check.show([f for f in findings if f.level != "HINT"])
    if any(f.level == "STOP" for f in findings):
        sys.exit("FAIL | package checks")
    if still := [f.place for f in findings if f.words == check_design.STATIC]:
        if not reason:
            sys.exit(f"FAIL | static pages: {', '.join(still)}. Read references/concept.md and give each one something alive, or write in report.py why not: NATIVE_ONLY = \"reason\"")
        print(f"     static pages accepted, {reason}: {', '.join(still)}")


def film(report, python, fonts, target):
    run("film page", *python, "film", *fonts, cwd=report)
    run("video", "node", HERE / "make_video.cjs", report / "film.html", target)
    run("video decodes to its end", "ffmpeg", "-v", "error", "-xerror", "-i", target, "-f", "null", "-")


def deliver(report, fonts=None, video=True, states=12):
    """report: the folder of report.py. Returns the delivered files."""
    report = Path(report).resolve()
    if not (report / "report.py").is_file():
        sys.exit(f"FAIL | {report} has no report.py. Start one with new_report.py")
    python, fonts = (sys.executable, report / "report.py"), [Path(fonts).resolve()] if fonts else []
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        run("build", *python, cwd=report)
        projects = sorted(report.glob("*/*.pbip"))
        if len(projects) != 1:
            sys.exit(f"FAIL | expected one project beside report.py, found {[p.name for p in projects]}")
        name = projects[0].stem
        if (report / "tests").is_dir():
            run("tests of the report", sys.executable, "-m", "unittest", "discover", "-s", "tests", cwd=report)
        pack(projects[0].parent, out / f"{name}.zip")
        gate(out / f"{name}.zip", native_only(report))
        run("preview", *python, "preview", *fonts, cwd=report)
        run("every state looked at", "node", HERE / "check_preview.cjs", report / "preview.html", report / "captures", "--states", states)
        shutil.copy(report / "preview.html", out / f"{name}.html")
        if video:
            film(report, python, fonts, out / f"{name}.mp4")
        final = report / "delivery"
        final.mkdir(exist_ok=True)
        for kind in ("zip", "html", "mp4"):  # a video of an older build must not stay beside a new one
            (final / f"{name}.{kind}").unlink(missing_ok=True)
        return [Path(shutil.copy(p, final / p.name)) for p in sorted(out.iterdir())]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("report", type=Path, help="folder that new_report.py made")
    parser.add_argument("--fonts", type=Path, help="folder with the Selawik fonts, for a machine without Segoe UI")
    parser.add_argument("--states", type=int, default=12, help="states to look at on each page")
    parser.add_argument("--no-film", action="store_true")
    a = parser.parse_args()
    files = deliver(a.report, a.fonts, not a.no_film, a.states)
    print(*(f"{p.stat().st_size / 1e6:6.1f} MB  {p}" for p in files), sep="\n")
    print("Still to do by a person: look at the captures, then open the ZIP in Power BI Desktop and refresh.")
