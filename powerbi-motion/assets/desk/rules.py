"""The one definition of each mistake and limit. The generator uses it before writing, the checkers use it on a finished package.

A rule returns findings. Printing and exit codes belong to the command that called it.
"""
import re
from typing import NamedTuple

TEXT_LIMIT = 32767  # longest text Power BI keeps from a measure, so the longest picture
PICTURE_GOAL = 28000  # leaves room for longer names and one more mark
PAGE_VISUALS = 14  # each visual sends its own query
UDF_LEVEL = 1702  # DAX user-defined functions need at least this model compatibility level
STRING = re.compile(r'"(?:[^"]|"")*"')
MEASURE = re.compile(r"(?m)^\tmeasure\s+('(?:[^']|'')+'|\S+)\s*=(.*(?:\n\t{3,}.*|\n\s*$)*)")


class Finding(NamedTuple):
    """STOP: Power BI refuses or shows something false. LOOK: a person must judge. HINT: works, could be better."""
    level: str
    place: str
    words: str


def show(findings):
    """Print the findings, the worst first. Returns the exit code: 1 when one of them is a STOP."""
    for f in sorted(findings, key=lambda f: ("STOP", "LOOK", "HINT").index(f.level)):
        print(f"{f.level} | {f.place} | {f.words}")
    return int(any(f.level == "STOP" for f in findings))


def bare_ampersand(text):
    """Text near an & that breaks an SVG picture, or None. Looks only at strings that hold markup."""
    for s in STRING.findall(text):
        if re.search(r"</?[a-z]", s) and (m := re.search(r"&(?!#?\w+;).{0,12}", s)):
            return m[0]
    return None


def dax_problems(dax):
    """Mistakes in one DAX expression that a preview does not show."""
    code, out = STRING.sub('""', dax), []
    bare = sorted({t for t in re.findall(r"(?<![\w'\"\]])([^\W\d]\w*)\[", code) if not t.isascii()})
    if bare:
        out.append(f"accented table names without quotes {bare}, quote them or rename them in ASCII")
    if re.search(r"CALCULATE \((?:[^()]|\([^()]*\))*?\w+\[[^\]]+\] = \[[^\]@]+\]", dax):
        out.append("a measure is used as a filter value, put it in a VAR first")
    if near := bare_ampersand(dax):
        out.append(f"bare & in SVG text, write &amp; near {near!r}")
    return out


def dax_hints(dax):
    """Expressions that work and could be faster or clearer. Candidates only: a trace from Power BI Desktop measures time."""
    code = STRING.sub('""', dax)
    out = [why for pattern, why in HINTS if re.search(pattern, code, re.I)]
    refs = re.findall(r"(?<![\w'\]])\[([^\]@]+)\]", code)
    return out + [f"evaluates [{r}] {refs.count(r)} times, store it in a variable" for r in sorted({r for r in refs if refs.count(r) >= 3 and not r.startswith("UI ")})]


HINTS = [
    (r"\bFILTER\s*\(\s*(?:'[^']+'|[A-Za-z_]\w*)\s*,", "filters a whole table, filter the column instead where possible"),
    (r"(?<![\w.])(?:SUMX|AVERAGEX|MAXX|MINX)\s*\([^()]*\b(?:SUMX|AVERAGEX|MAXX|MINX)\s*\(", "nests iterators"),
    (r"\bIFERROR\s*\(|\bISERROR\s*\(", "error trapping slows evaluation, test the input instead"),
    (r"(?<!/)/(?!/)\s*(?:\[|SUM|COUNT)", "divides with /, DIVIDE handles zero"),
    (r"\bEARLIER\s*\(", "uses EARLIER, a variable is clearer and safer"),
]


def measures(tmdl):
    """(line number, name, DAX) of every measure in one TMDL text, over several lines too."""
    for m in MEASURE.finditer(tmdl):
        yield tmdl.count("\n", 0, m.start()) + 1, m[1].strip("'").replace("''", "'"), m[2]


def tmdl_problems(tmdl):
    """(line number, words) for the mistakes that Power BI shows only when it opens or refreshes the model."""
    out = []
    for number, text in enumerate(tmdl.splitlines(), 1):
        if text.lstrip().startswith("{") and re.search(r"\\u[0-9a-fA-F]{4}", text):
            out.append((number, "holds a \\u code. Power Query shows it as it is, write the letter itself"))
        name = re.match(r"\s*(?:measure|column|table|partition) '(.*)", text)
        if name and not re.match(r"(?:[^']|'')*'\s*(?:=|$)", name[1]):
            out.append((number, "has a single apostrophe inside a name, double it"))
        if not re.match(r"\s*measure\s", text) and (near := bare_ampersand(text)):
            out.append((number, f"bare & in SVG text, write &amp; near {near!r}"))
    return sorted(out + [(number, p) for number, _, dax in measures(tmdl) for p in dax_problems(dax)])
