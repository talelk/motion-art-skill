"""Start a company report that builds at once. Usage: python3 new_report.py new-folder ReportName --title "Company, concept" --locale fr-FR"""
import argparse
import re
import shutil
import sys
from pathlib import Path

if __name__ == "__main__":
    if sys.version_info < (3, 12):  # noqa: UP036
        sys.exit("FAIL | the skill needs Python 3.12 or later")
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("folder", type=Path)
    a.add_argument("name")
    a.add_argument("--title", default="Company name, concept")
    a.add_argument("--locale", default="en-US")
    a = a.parse_args()
    if a.folder.exists():
        sys.exit(f"FAIL | {a.folder} exists")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{2,30}", a.name):
        sys.exit("FAIL | use 3 to 31 ASCII letters and digits for the name, so the paths stay safe on Windows")
    if not re.fullmatch(r"[a-z]{2}-[A-Z]{2}", a.locale):
        sys.exit("FAIL | write the locale like fr-FR")
    shutil.copytree(Path(__file__).resolve().parents[1] / "assets/starter", a.folder, ignore=shutil.ignore_patterns("__pycache__", "*.html", "StarterReport"))
    for file, swaps in (("report.py", {'"StarterReport"': repr(a.name), '"Company name, concept"': repr(a.title), '"en-US"': repr(a.locale)}), ("pages.py", {'"Company name"': repr(a.title.split(",")[0]), '"en-US"': repr(a.locale)})):
        text = (a.folder / file).read_text(encoding="utf-8")
        for old, new in swaps.items():
            text = text.replace(old, new)
        (a.folder / file).write_text(text, encoding="utf-8")
    print(f"Wrote {a.folder}. Next: three finished style frames in {a.folder / 'concepts'}, see references/concept.md, section 4, then python3 {a.folder / 'report.py'} preview. When it is ready: python3 {Path(__file__).resolve().parent / 'deliver.py'} {a.folder}")
