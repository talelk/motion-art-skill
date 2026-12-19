"""Land mask of a Fibonacci sphere, from Natural Earth 1:110m (public domain). Run once: python3 sample/keyrus/mask.py ne_110m_land.geojson"""
import base64, json, math, sys
from pathlib import Path
N, polys = 14000, []
for f in json.loads(Path(sys.argv[1]).read_text())["features"]:
    g = f["geometry"]
    for p in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
        r = [c[:2] for c in p[0]]; xs, ys = zip(*r); polys.append((r, min(xs), max(xs), min(ys), max(ys)))  # noqa: E702


def inside(x, y, r):
    ok, j = False, len(r) - 1
    for i in range(len(r)):
        if (r[i][1] > y) != (r[j][1] > y) and x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]:
            ok = not ok
        j = i
    return ok


bits = bytearray(N // 8)
for i in range(N):
    lat, lon = math.degrees(math.asin(1 - 2 * (i + .5) / N)), (i * 137.50776405003785 + 180) % 360 - 180
    if lat > -60 and any(a <= lon <= b and c <= lat <= d and inside(lon, lat, r) for r, a, b, c, d in polys):
        bits[i >> 3] |= 1 << (i & 7)
(Path(__file__).parent / "visual/src/land.ts").write_text(f"// Land on a Fibonacci sphere of {N} points, written by mask.py. Natural Earth 1:110m, public domain.\nexport const POINTS = {N};\nexport const LAND = '{base64.b64encode(bytes(bits)).decode()}';\n")
print(sum(bin(b).count("1") for b in bits), "land points")
