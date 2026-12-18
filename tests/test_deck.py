"""The Flight Deck visual must show the same numbers as the DAX measures it sits next to."""
import json
import shutil
import subprocess
import unittest

from test_functions import FUNCTIONS, ROOT, Engine, tables  # adds sample/ to the path

import build


@unittest.skipUnless(shutil.which("node") and (ROOT / "visuals/node_modules/esbuild").exists(), "run npm install in visuals first")
class FlightDeck(unittest.TestCase):
    def test_matches_the_model(self):
        run = Engine(FUNCTIONS, {k: v[0] for ms in build.MEASURES.values() for k, v in ms.items()}, tables()).run
        roles = ["Inbound", "Departure", *build.DECK_ROLES]
        rows = [[c[0], c[1], *(run(f"[{m}]", {("Connections", "Inbound"): {c[0]}, ("Connections", "Departure"): {c[1]}}) for m in build.DECK_ROLES.values())] for c in build.CONNECTIONS]
        out = json.loads(subprocess.run(["node", ROOT / "tests/deck.cjs"], input=json.dumps({"roles": roles, "rows": rows}), capture_output=True, text=True, check=True).stdout)
        self.assertEqual((out["seats"], out["empty"], out["none"]), (302, "string", "string"))
        self.assertEqual(len(out["departures"]), len(build.DEPARTURES))
        for d in out["departures"]:
            self.assertEqual(d["best"], run("[Lowest-cost hold]", {("Departures", "Departure"): {d["name"]}}))
            for o in d["outcomes"]:
                at = {("Departures", "Departure"): {d["name"]}, ("Hold", "Minutes"): {o["hold"]}}
                for key, name in (("cost", "Disruption cost"), ("missed", "Missed at hold"), ("delayed", "Passengers delayed"), ("rebooking", "Rebooking cost"), ("holding", "Holding cost")):
                    self.assertEqual(o[key], run(f"[{name}]", at) or 0, (d["name"], o["hold"], name))


if __name__ == "__main__":
    unittest.main()
