"""Export the CAD designs as compact meshes for the 3D viewer on the home page.

    uv run --python 3.12 --with build123d==0.13.0 tools/export_web.py [classic vortex geyser ...]

Writes docs/models/<design>.json (parts, colours, sizes) and <design>.bin
(int16 positions and uint32 triangle indices).
"""
import json
import runpy
import sys
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAD = ROOT / "cad"
OUT = ROOT / "docs" / "models"
TOLERANCE, ANGLE = 0.06, 0.15    # mm, radians
PALETTE = ["orange", "mediumseagreen", "hotpink", "gold", "lightslategray", "coral"]

sys.path[:0] = [str(Path(__file__).resolve().parent), str(CAD)]
import caad  # noqa: E402
from build123d import BuildPart  # noqa: E402


def mesh(shape):
    """Triangles with vertices merged at the export resolution."""
    vertices, triangles = shape.tessellate(TOLERANCE, ANGLE)
    lookup, points, remap = {}, [], []
    for v in vertices:
        key = (round(v.X, 2), round(v.Y, 2), round(v.Z, 2))
        if key not in lookup:
            lookup[key] = len(points)
            points.append(key)
        remap.append(lookup[key])
    faces = [tuple(remap[i] for i in t) for t in triangles]
    return points, [t for t in faces if len(set(t)) == 3]


def export(name):
    space = runpy.run_path(str(CAD / "designs" / f"{name}.py"))
    parts = {k: v for k, v in space.items()
             if isinstance(v, BuildPart) and v.part is not None and v.part.volume > 0}
    blob, entries = bytearray(), []
    for i, (key, builder) in enumerate(parts.items()):
        points, faces = mesh(builder.part)
        low = [min(p[a] for p in points) for a in range(3)]
        high = [max(p[a] for p in points) for a in range(3)]
        scale = [(high[a] - low[a]) / 65534 or 1 for a in range(3)]
        pos = array("h", (round((p[a] - low[a]) / scale[a]) - 32767 for p in points for a in range(3)))
        idx = array("I", (v for t in faces for v in t))
        while len(blob) % 4:
            blob.append(0)
        entry = {"name": key, "color": caad.COLORS.get(id(builder), PALETTE[i % len(PALETTE)]),
                 "vertices": len(points), "triangles": len(faces), "min": low, "scale": scale,
                 "positions": len(blob)}
        blob += pos.tobytes()
        while len(blob) % 4:
            blob.append(0)
        entry["indices"] = len(blob)
        blob += idx.tobytes()
        entries.append(entry)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.bin").write_bytes(blob)
    (OUT / f"{name}.json").write_text(json.dumps({"parts": entries}, separators=(",", ":")) + "\n",
                                      encoding="utf-8", newline="\n")
    print(f"{name}: {len(entries)} parts, {sum(e['triangles'] for e in entries)} triangles, {len(blob)/1e6:.2f} MB")


for design in sys.argv[1:] or ["classic", "vortex", "geyser"]:
    export(design)
