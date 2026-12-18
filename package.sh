#!/bin/sh
# Test, then write every deliverable to build/. Run "npm install" in visuals/ once first.
set -eu
cd "$(dirname "$0")"
python3 -B sample/build.py
python3 -B -m unittest discover -s tests
node tests/deneb.cjs
mkdir -p build
for e in OpsSample OpsSampleDark; do
  rm -f "build/$e.zip"
  (cd "sample/$e" && zip -qr "../../build/$e.zip" .)
  python3 -B powerbi-motion/scripts/check_pbip.py "build/$e.zip"
done
rm -f build/powerbi-motion.zip
zip -qr build/powerbi-motion.zip powerbi-motion -x '*__pycache__*'
(cd visuals && node build.cjs > ../build/visuals.log 2>&1) || { cat build/visuals.log; exit 1; }
ls -l build
