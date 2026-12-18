"""Scenario Engine: turn a JSON description into a what-if table and TMDL measures.

Usage: python3 make_scenario.py scenario.json new-output-directory
Every scenario must state its cost as well as its benefit, so "cost" is required.
"""
import json
import re
import sys
from pathlib import Path

NAME = re.compile(r"^[A-Za-z][\w %-]{0,60}$")


def build(spec):
    name, unit = spec["name"], spec.get("unit", "")
    low, high, step, default = (spec["lever"][k] for k in ("from", "to", "step", "default"))
    if not NAME.match(name) or not NAME.match(spec["lever"]["name"]):
        raise ValueError("Use letters, digits, spaces, % or - in names")
    if step <= 0 or not low <= default <= high or (high - low) / step > 500:
        raise ValueError("Lever needs from <= default <= to, a positive step and at most 500 values")
    for key in ("benefit", "cost"):
        if "{lever}" not in spec[key]["dax"]:
            raise ValueError(f"{key}.dax must use {{lever}}, otherwise the slicer changes nothing")
    table, column = f"{name} lever", spec["lever"]["name"]
    ref = f"'{table}'[{column}]"
    body = lambda dax: f"VAR __lever = [{name} selected] RETURN " + " ".join(dax.replace("{lever}", "__lever").split())
    fmt = spec.get("format", "#,0")
    measures = [
        (f"{name} selected", f"SELECTEDVALUE ( {ref}, {default} )", "General Number"),
        (f"{name} benefit", body(spec["benefit"]["dax"]), fmt),
        (f"{name} cost", body(spec["cost"]["dax"]), fmt),
        (f"{name} net", f"[{name} benefit] - [{name} cost]", fmt),
        (f"{name} best lever", f"MINX ( TOPN ( 1, ALL ( {ref} ), [{name} net], DESC, {ref}, ASC ), {ref} )", "General Number"),
        (f"{name} headline", f'"At " & [{name} selected] & "{unit}, {spec["benefit"]["label"]} is " & FORMAT ( [{name} benefit], "{fmt}", "en-US" ) & " and {spec["cost"]["label"]} is " & FORMAT ( [{name} cost], "{fmt}", "en-US" ) & ". Best net result at " & [{name} best lever] & "{unit}."', None),
    ]
    out = [f"table '{table}'", ""]
    for m, dax, f in measures:
        out += [f"\tmeasure '{m}' = {dax}"] + ([f"\t\tformatString: {f}"] if f and f != "General Number" else []) + [""]
    out += [f"\tcolumn '{column}'", "\t\tdataType: double", "\t\tsummarizeBy: none", f"\t\tsourceColumn: [Value]", "",
            f"\tpartition '{table}' = calculated", "\t\tmode: import", f"\t\tsource = GENERATESERIES ( {low}, {high}, {step} )", ""]
    return table, {m: d for m, d, _ in measures}, "\n".join(out)


def main(source, target):
    spec = json.loads(Path(source).read_text(encoding="utf-8"))
    table, measures, tmdl = build(spec)
    target = Path(target)
    target.mkdir(parents=True)
    (target / f"{table}.tmdl").write_text(tmdl, encoding="utf-8")
    print(f"Wrote {table}.tmdl with {len(measures)} measures. Copy it to definition/tables, add 'ref table' to model.tmdl,")
    print("bind a single-select slicer to the lever, and check every assumption with the business owner.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(*sys.argv[1:])
    except (OSError, KeyError, ValueError) as e:
        sys.exit(f"FAIL | {e!r}")
