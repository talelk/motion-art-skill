"""Every offline check of a PBIP project in one command. Give it the ZIP you deliver: the checks then run on a clean extraction.

STOP blocks the delivery. LOOK needs a person. HINT is a possible improvement. A pass does not show that Power BI Desktop opens the project.
"""
import argparse
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "assets/desk")]
import check_design  # noqa: E402
import check_layout  # noqa: E402
import check_pbip  # noqa: E402
import check_text  # noqa: E402
import profile_model  # noqa: E402
from rules import Finding, show  # noqa: E402


def check_folder(folder, reports):
    """Findings of every check that reads an extracted project. reports: paths of the report folders inside it."""
    found = [f for r in reports if (folder / r / "definition/pages").is_dir() for f in check_layout.inspect(folder / r)[0]]
    found += check_text.inspect(folder)[1] + check_design.inspect(folder)
    return found + [Finding("HINT", place, words) for place, words in profile_model.static(folder)[1]]


def check(target):
    """Returns the findings. A broken package gives one STOP, because the other checks could not be trusted."""
    target = Path(target)
    try:
        _, reports = check_pbip.check(target)
        if target.is_dir():
            return check_folder(target, reports)
        with tempfile.TemporaryDirectory() as tmp, ZipFile(target) as archive:
            archive.extractall(tmp)  # check_pbip has refused absolute, parent and link entries
            return check_folder(Path(tmp), reports)
    except check_pbip.ERRORS as exc:
        return [Finding("STOP", target.name, str(exc))]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("project", type=Path, help="ZIP, or folder that holds the .pbip file")
    parser.add_argument("--hints", action="store_true", help="list the hints instead of counting them")
    a = parser.parse_args()
    findings = check(a.project)
    code = show([f for f in findings if a.hints or f.level != "HINT"])
    print(" | ".join(f"{sum(f.level == k for f in findings)} {k}" for k in ("STOP", "LOOK", "HINT")))
    sys.exit(code)
