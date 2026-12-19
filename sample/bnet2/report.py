"""The fibre of Bahrain, version 2: light inside glass, at night. Editable PBIP, in Arabic, no custom visual. Run: python3 sample/bnet2/report.py

Figures and business measures are those of sample/bnet, read by import: nothing is copied. Only the drawings are new.
One theme: the light is the data. On a white page a lit window and a pulse in glass would both disappear.
Names in the model are in English, what the reader sees is in Arabic with Latin digits.
"""
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent / "bnet"
sys.path[:0] = [str(HERE.parent), str(V1)]
sys.path.append(str(HERE))
import build as base  # noqa: E402

_spec = importlib.util.spec_from_file_location("bnet_v1", V1 / "report.py")
v1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v1)  # gives the tables, the measures, the published checks and the visible numbers
import kit  # noqa: E402

kit.dress(HERE, "en-US")  # before the modules that read the colours
import generator  # noqa: E402
import glass  # noqa: E402
import screens  # noqa: E402

NAME = "BnetFibreV2"
TABLES = {**{t: v for t, v in v1.TABLES.items() if t in screens.FROM_V1}, **screens.TABLES}
MEASURES = {**{t: ms for t, ms in v1.MEASURES.items() if t != "Desk"}, "Desk": {**{k: (v, None) for k, v in {**screens.CARDS, **screens.COLORS}.items()}, "Desk style": (glass.style(screens.CSS), None)}}
MEASURES["Rates"] = {**MEASURES["Rates"], **screens.splice.MEASURES}
MODEL = generator.Model(TABLES, MEASURES, v1.RELATIONSHIPS, base.VISIBLE_NUMBERS, checks=base.CHECKS)
RELATIONSHIPS = MODEL.RELATIONSHIPS


def right_to_left(folder):
    """The page navigator has no right-to-left setting. Storing the pages in reverse puts the first one on the right. The report still opens on it."""
    file = folder / f"{NAME}.Report/definition/pages/pages.json"
    book = json.loads(file.read_text(encoding="utf-8"))
    book["pageOrder"].reverse()
    file.write_text(json.dumps(book, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    MODEL.build(HERE.parent / NAME, screens.pages, "en-US", data=("cyan", "amber", "violet", "mint", "subtle", "coral"))
    right_to_left(HERE.parent / NAME)
