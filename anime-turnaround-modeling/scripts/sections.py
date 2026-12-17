"""Preview horizontal head sections or a changing strand cross-section as Wavefront OBJ."""
import argparse
import json
import math
from pathlib import Path

# Synthetic practice data, in one consistent unit. X right, Y back, Z up.
DEMO = {
    "head": [
        [0, -.06, .06, -.65, -.53, 0],
        [.08, -.35, .35, -.76, -.19, 0],
        [.22, -.58, .58, -.80, .17, 0],
        [.45, -.79, .79, -.87, .54, 0],
        [.69, -.92, .92, -.91, .84, 0],
        [.88, -.95, .95, -.92, 1.01, 0],
        [1.10, -.97, .97, -.90, 1.10, 0],
        [1.36, -.98, .98, -.89, 1.12, 0],
        [1.59, -.93, .93, -.86, 1.08, 0],
        [1.83, -.82, .82, -.75, .99, 0],
        [2.04, -.63, .63, -.53, .82, 0],
        [2.18, -.39, .39, -.29, .58, 0],
        [2.25, -.14, .14, .01, .30, 0],
        [2.26, -.04, .04, .11, .20, 0],
    ],
    "lock": [
        [0, 0, 2.4, .15, .10, 0],
        [.14, .18, 2.35, .28, .18, 6],
        [.27, .28, 2.20, .37, .23, 11],
        [.31, .33, 1.98, .45, .26, 19],
        [.29, .32, 1.78, .46, .27, 25],
        [.20, .26, 1.56, .45, .22, 32],
        [.07, .13, 1.34, .41, .21, 28],
        [-.04, -.02, 1.10, .36, .19, 16],
        [-.06, -.10, .89, .31, .16, 4],
        [.00, -.12, .66, .26, .12, -10],
        [.14, -.08, .45, .21, .09, -16],
        [.32, .00, .38, .14, .07, -23],
        [.45, .10, .39, .07, .04, -27],
        [.57, .16, .46, .008, .005, -29],
    ],
}


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(v, factor):
    return tuple(x * factor for x in v)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    p, q, r = b
    return y*r - z*q, z*p - x*r, x*q - y*p


def unit(v):
    n = math.hypot(*v)
    if n < 1e-10:
        raise ValueError("Coincident points or a reversed tangent. Check path order.")
    return mul(v, 1 / n)


def sections(kind, rows, steps):
    if kind not in DEMO or not isinstance(rows, list) or len(rows) < 2:
        raise ValueError("Expected kind head/lock and at least two rows.")
    keys = []
    for i, r in enumerate(rows, 1):
        if not isinstance(r, list) or len(r) != 6 or not all(
                type(x) in (int, float) and math.isfinite(x) and abs(x) <= 1e9 for x in r):
            raise ValueError(f"Row {i} needs six finite numbers of reasonable size.")
        if kind == "head":
            z, left, right, front, back, roll = r
            if keys and z <= keys[-1][2]:
                raise ValueError(f"Head row {i}: heights must increase.")
            r = [(left+right)/2, (front+back)/2, z, right-left, back-front, roll]
        if min(r[3:5]) <= 0:
            raise ValueError(f"Row {i}: check edge order or use positive diameters.")
        keys.append(r)
    return [[x + (y - x) * (j / steps) for x, y in zip(a, b)]
            for a, b in zip(keys, keys[1:]) for j in range(steps)] + keys[-1:]


def mesh(kind, rows, steps, sides):
    if not 1 <= steps <= 256 or not 3 <= sides <= 1024:
        raise ValueError("Preview resolution: steps 1..256, sides 3..1024.")
    if isinstance(rows, list) and ((len(rows)-1)*steps+1)*sides > 500000:
        raise ValueError("Reduce steps or sides for this preview.")
    rings = sections(kind, rows, steps)
    tangents = [(0, 0, 1)] * len(rings)
    if kind == "lock":
        edges = [unit(add(b[:3], mul(a[:3], -1))) for a, b in zip(rings, rings[1:])]
        tangents = [edges[0]] + [unit(add(a, b)) for a, b in zip(edges, edges[1:])] + [edges[-1]]
    u = (1, 0, 0) if abs(tangents[0][0]) < .95 else (0, 1, 0)
    vertices, faces = [], []
    for i, (row, t) in enumerate(zip(rings, tangents)):
        if i:
            # Minimal rotation from the previous tangent, before applying absolute roll.
            axis = cross(tangents[i-1], t)
            denom = 1 + dot(tangents[i-1], t)
            if denom < 1e-8:
                raise ValueError("Path doubles back. Add a turn between adjacent rings.")
            turn = cross(axis, u)
            u = add(add(u, turn), mul(cross(axis, turn), 1 / denom))
        u = unit(add(u, mul(t, -dot(u, t))))
        v = cross(t, u)
        tilt = math.radians(row[5])
        a = add(mul(u, math.cos(tilt)), mul(v, math.sin(tilt)))
        b = cross(t, a)
        for j in range(sides):
            angle = math.tau * j / sides
            q = add(mul(a, row[3] * math.cos(angle) / 2),
                    mul(b, row[4] * math.sin(angle) / 2))
            vertices.append(add(row[:3], q))
            if i:
                p = (i-1) * sides
                first, second = p+j, p+(j+1) % sides
                faces.append((first, second, second+sides, first+sides))
    faces.extend([tuple(reversed(range(sides))), tuple(range(len(vertices)-sides, len(vertices)))])
    return vertices, faces


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, nargs="?")
    p.add_argument("--demo", choices=tuple(DEMO))
    p.add_argument("--steps", type=int, default=2)
    p.add_argument("--sides", type=int, default=32)
    out = p.add_mutually_exclusive_group()
    out.add_argument("--sample", type=Path, help="Write editable input JSON.")
    out.add_argument("--obj", type=Path, help="Write an OBJ preview.")
    args = p.parse_args()
    if bool(args.input) == bool(args.demo):
        p.error("Choose an input JSON or --demo head/lock.")
    try:
        if args.input:
            spec = json.loads(args.input.read_text(encoding="utf-8-sig"))
        else:
            spec = {"kind": args.demo, "rows": DEMO[args.demo]}
        if not isinstance(spec, dict):
            raise ValueError("Expected a JSON object with kind and rows.")
        kind, rows = spec.get("kind"), spec.get("rows")
        vertices, faces = mesh(kind, rows, args.steps, args.sides)
        if args.sample:
            if args.sample.suffix.lower() != ".json":
                raise ValueError("Use .json for samples.")
            with args.sample.open("x", encoding="utf-8") as f:
                json.dump(spec, f, indent=2)
        if args.obj:
            if args.obj.suffix.lower() != ".obj":
                raise ValueError("Use .obj for mesh output.")
            with args.obj.open("x", encoding="ascii", newline="\n") as f:
                f.write(f"o {kind}\n")
                for point in vertices:
                    f.write("v " + " ".join(format(x, ".12g") for x in point) + "\n")
                for face in faces:
                    f.write("f " + " ".join(str(x+1) for x in face) + "\n")
        print(json.dumps(dict(kind=kind, rings=len(vertices)//args.sides,
                              vertices=len(vertices), faces=len(faces))))
    except (ValueError, OSError, OverflowError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
