"""Build an OBJ blockout from measured elliptical cross sections. Python 3.9+."""
import argparse
import json
import math
from pathlib import Path

DEMO = {"segments": 24, "rings": [[0.80, 0, 0, 0.16, 0.10],
                                 [0.97, 0, 0, 0.12, 0.085],
                                 [1.13, 0, -0.01, 0.15, 0.10]]}


def build(data):
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    n = data.get("segments", 24)
    rings = data.get("rings")
    if type(n) is not int or not 6 <= n <= 512:
        raise ValueError("segments must be an integer from 6 to 512")
    if not isinstance(rings, list) or not 2 <= len(rings) <= 2048:
        raise ValueError("provide 2 to 2048 rings")
    vertices, faces = [], []
    last = -math.inf
    for k, ring in enumerate(rings):
        if not isinstance(ring, list) or len(ring) != 5 or not all(
            type(x) in (int, float) and math.isfinite(x) for x in ring
        ):
            raise ValueError("ring must contain five finite numbers")
        z, cx, cy, rx, ry = ring
        if z <= last or min(rx, ry) <= 0:
            raise ValueError("increase z strictly and use positive radii")
        last = z
        for i in range(n):
            t = math.tau * i / n
            vertices.append((cx + rx * math.cos(t), cy + ry * math.sin(t), z))
            if k:
                a = (k - 1) * n + i + 1
                b = (k - 1) * n + (i + 1) % n + 1
                faces.append((a, b, b + n, a + n))
    faces.extend([tuple(range(n, 0, -1)), tuple(range(len(vertices)-n+1, len(vertices)+1))])
    return vertices, faces


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("json_file", nargs="?", type=Path)
    p.add_argument("--demo", action="store_true")
    p.add_argument("--obj", type=Path, help="create a new OBJ, no overwrite")
    args = p.parse_args()
    if args.demo == bool(args.json_file):
        p.error("choose --demo or one input file")
    try:
        data = DEMO if args.demo else json.loads(args.json_file.read_text(encoding="utf-8-sig"))
        verts, faces = build(data)
        if args.obj is not None:
            with args.obj.open("x", encoding="ascii") as f:
                f.write("# Z-up, front -Y, meters\no Blockout\n")
                for v in verts:
                    f.write("v " + " ".join(map(str, v)) + "\n")
                for face in faces:
                    f.write("f " + " ".join(map(str, face)) + "\n")
        print(json.dumps({"vertices": len(verts), "faces": len(faces),
                          "height_m": round(verts[-1][2] - verts[0][2], 8)}))
    except (OSError, ValueError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
