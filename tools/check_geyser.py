"""Check the Geyser CAD model: solids, overlaps, print size and air volumes.

    uv run --python 3.12 --with build123d==0.13.0 tools/check_geyser.py
"""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "cad")]
from build123d import Align, Box, BuildPart, Pos  # noqa: E402

PETG = 1.27    # g per cm3
BED = 256


def volume(shape):
    if shape is None:
        return 0.0
    return shape.volume if hasattr(shape, "volume") else sum(s.volume for s in shape)


s = runpy.run_path(str(ROOT / "cad" / "designs" / "geyser.py"))
parts = {k: v.part for k, v in s.items() if isinstance(v, BuildPart)}
ok = True
for name, p in parts.items():
    size, n = p.bounding_box().size, len(p.solids())
    good = p.is_valid and n == 1 and max(size.X, size.Y, size.Z) <= BED
    ok &= good
    print(f"{name:16} {size.X:6.1f} x {size.Y:6.1f} x {size.Z:6.1f} mm  {n} solid  {volume(p)/1e3:7.1f} cm3  {'ok' if good else 'PROBLEM'}")

names = list(parts)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        v = volume(parts[a] & parts[b])
        if v > 1:
            ok = False
            print(f"OVERLAP {a} / {b}: {v:.0f} mm3")

print(f"plastic if solid: {(volume(parts['body']) + volume(parts['cover'])) / 1e6 * PETG:.2f} kg")

# Air behind the woofer: the inside, minus everything in it, minus the two pockets
void = s["inside_part"]
below = Pos(0, s["radius"], 0) * Box(400, 400, s["flange_z"], align=(Align.CENTER, Align.CENTER, Align.MIN))
w, _, y1 = s["chamber_w"] / 2, s["fr_plane"], s["chamber_back"]
z0, h = s["floor_t"], s["bay_h"]
low = (Align.CENTER, Align.MIN, Align.MIN)
chamber = Pos(0, 0, z0) * Box(2 * w, y1, h, align=low)
bay = Pos(0, s["bay_y"], z0) * Box(s["bay_w"], 200, h, align=low)
front = (chamber & void) - parts["body"]
print(f"full-range chamber: {volume(front - parts['fullrange_dummy']) / 1e6:.2f} litres")
gross = (void & below) - parts["body"] - chamber - bay
bass = gross - parts["woofer_dummy"]
print(f"woofer air: {volume(bass) / 1e6:.2f} litres net ({volume(gross) / 1e6:.2f} without the woofer)")
print(f"outside: {2 * s['radius']:.0f} x {2 * s['radius']:.0f} x {s['height']:.1f} mm")
sys.exit(0 if ok else 1)
