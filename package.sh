#!/bin/sh
# Test, then write every deliverable to build/. Run "npm install" in visuals/ once first.
set -eu
cd "$(dirname "$0")"
mkdir -p build
(cd visuals && node build.cjs > ../build/visuals.log 2>&1) || { cat build/visuals.log; exit 1; }
python3 -B sample/build.py --deck
python3 -B sample/nouvelair/report.py
python3 -B sample/warda/report.py
python3 -B sample/smart/report.py
python3 -B sample/mg/report.py
python3 -B sample/bt/report.py
python3 -B sample/taqa/report.py
python3 -B sample/cockpit/report.py
python3 -B sample/keyrus/report.py
python3 -B sample/bnet/report.py
for k in bt2 smart2 mg2 warda2 bnet2 keyrus2 nouvelair2 connections2 ops2 flightdeck2 ram; do python3 -B "sample/$k/report.py"; done
python3 -B -m unittest discover -s tests
node tests/deneb.cjs
for e in OpsSample OpsSampleDark FlightDeck ConnectionsDesk NouvelairDesk WardaDesk SmartDesk MagasinGeneral BanqueTunisie TaqaMorocco TaqaCockpit KeyrusDesk BnetFibre \
  BanqueTunisieV2 SmartDeskV2 MagasinGeneralV2 WardaDeskV2 BnetFibreV2 KeyrusDeskV2 NouvelairDeskV2 ConnectionsDeskV2 OpsSampleV2 FlightDeckV2 RoyalAirMaroc2037; do
  rm -f "build/$e.zip"
  (cd "sample/$e" && zip -qr "../../build/$e.zip" .)
  python3 -B powerbi-motion/scripts/check.py "build/$e.zip"
done
rm -f build/powerbi-motion.zip
zip -qr build/powerbi-motion.zip powerbi-motion -x '*__pycache__*' '*/evals/results/*'
ls -l build
