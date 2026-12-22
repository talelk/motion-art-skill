"""Build, check and package a company report in one command: ZIP, browser preview and video in <folder>/delivery.

Each step stops the delivery when it fails, and files already delivered are replaced only after every step has passed.
Two steps ask for work that no script can judge: three finished style frames in <folder>/concepts before the build, and review.md,
an independent review of the captures, before the film. A picture of the starter also stops the delivery. --draft skips all three.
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
import contact_sheet  # noqa: E402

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


def gate(archive, reason=None, draft=False):
    findings = check.check(archive)
    check.show([f for f in findings if f.level != "HINT"])
    if any(f.level == "STOP" for f in findings):
        sys.exit("FAIL | package checks")
    if not draft and (left := [f.place for f in findings if f.words == check_design.STARTER]):
        sys.exit(f"FAIL | pictures of the starter: {', '.join(left)}. Draw the pages of your idea (see references/concept.md), or run with --draft")
    if still := [f.place for f in findings if f.words == check_design.STATIC]:
        if not reason:
            sys.exit(f"FAIL | static pages: {', '.join(still)}. Read references/concept.md and give each one something alive, or write in report.py why not: NATIVE_ONLY = \"reason\"")
        print(f"     static pages accepted, {reason}: {', '.join(still)}")


FRAMES, FRAME_WIDTH = (".png", ".jpg"), 1200
MADE = {"captures", "delivery", "concepts", "tests", "stills", "out", "__pycache__", "node_modules"}  # folders that do not change the look, or that a tool writes
LOOKS = {".py", ".json", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".ts", ".js", ".less", ".css", ".html", ".ttf", ".otf"}
WRITTEN = {"preview.html", "film.html", "tour.json", "review-sheet.png"}
REVIEW_STEPS = """The sheet is an overview: do not judge class on it. Give a reviewer who has not seen the code (a fresh subagent) the captures
     of every page at full size, mixed with the first pages of the top three of assets/gallery and those of assets/refused, without saying which are which.
     Ask to rank them by finish, and for each: what does it say, what is weakest, which common template does it resemble.
     A reviewer who puts a refused page beside the top three does not see what the user sees: its verdict does not count.
     Write the answers in review.md beside report.py, ending with one line: Verdict: ship, or Verdict: redraw. The user has the last word.
     See references/concept.md, section 8."""


def framed(report):
    """Three finished style frames, as concept.md asks. A small sketch cannot show whether an idea has class."""
    from PIL import Image
    found = [p for p in (report / "concepts").glob("*") if p.suffix.lower() in FRAMES and Image.open(p).width >= FRAME_WIDTH]
    if len(found) < 3:
        sys.exit(f"FAIL | {len(found)} style frames in {report / 'concepts'}, 3 needed: PNG or JPG, {FRAME_WIDTH} px wide or more. Finish them and let the user choose before the build (see references/concept.md, section 4), or run with --draft")
    print(f"ok | {len(found)} style frames in concepts/")


def sources(report):
    """Files that change the look: a review older than one of them did not see the pages that ship."""
    skip = MADE | {p.parent.name for p in report.glob("*/*.pbip")}
    return [p for p in report.rglob("*") if p.is_file() and p.suffix.lower() in LOOKS and p.name not in WRITTEN and not skip & set(p.relative_to(report).parts[:-1])]


def reviewed(report, captures):
    """review.md, newer than the sheet it read, itself newer than every source. Otherwise a new sheet to review."""
    sheet_path, review = report / "review-sheet.png", report / "review.md"
    seen = sheet_path.stat().st_mtime if sheet_path.is_file() else 0
    newer = sorted(p.name for p in sources(report) if p.stat().st_mtime > seen)

    def again(why):
        sheet_path.unlink(missing_ok=True)
        contact_sheet.sheet(sheet_path, [captures], width=400, gallery=True)
        sys.exit(f"FAIL | {why}. Wrote {sheet_path}.\n     {REVIEW_STEPS}")

    if not review.is_file():
        again("no review.md")
    if newer:
        again(f"the sheet that was reviewed is older than {', '.join(newer[:4])}: review the new pages")
    if review.stat().st_mtime < seen:
        again("review.md was written before the sheet it should judge")
    verdict = [v.lower() for v in re.findall(r"(?im)^\W*verdict\W*(ship|redraw)\b", review.read_text(encoding="utf-8"))]
    if verdict[-1:] != ["ship"]:
        again(f"review.md ends with {'Verdict: ' + verdict[-1] if verdict else 'no verdict'}. Redraw the weakest page, preview it, and ask for a new review")
    print("ok | review.md: ship, on the sheet of these pages")


def film(report, python, fonts, target):
    run("film page", *python, "film", *fonts, cwd=report)
    run("video", "node", HERE / "make_video.cjs", report / "film.html", target)
    run("video decodes to its end", "ffmpeg", "-v", "error", "-xerror", "-i", target, "-f", "null", "-")


def deliver(report, fonts=None, video=True, states=12, draft=False):
    """report: the folder of report.py. Returns the delivered files."""
    report = Path(report).resolve()
    if not (report / "report.py").is_file():
        sys.exit(f"FAIL | {report} has no report.py. Start one with new_report.py")
    if not draft:
        framed(report)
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
        gate(out / f"{name}.zip", native_only(report), draft)
        run("preview", *python, "preview", *fonts, cwd=report)
        for old in (report / "captures").glob("[0-9]*-*.png"):  # another number of states gives other names, and an old page would reach the review
            old.unlink()
        run("every state looked at", "node", HERE / "check_preview.cjs", report / "preview.html", report / "captures", "--states", states)
        shutil.copy(report / "preview.html", out / f"{name}.html")
        if not draft:
            reviewed(report, report / "captures")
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
    parser.add_argument("--draft", action="store_true", help="skip the style frames, the starter check and the review: for a draft, never for a client")
    a = parser.parse_args()
    files = deliver(a.report, a.fonts, not a.no_film, a.states, a.draft)
    print(*(f"{p.stat().st_size / 1e6:6.1f} MB  {p}" for p in files), sep="\n")
    if a.draft:
        print("DRAFT | not reviewed: do not send it to a client")
    print("Still to do by a person: say whether the pages are beautiful, then open the ZIP in Power BI Desktop and refresh.")
