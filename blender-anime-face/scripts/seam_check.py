"""Check registered boundary pairs sampled from evaluated meshes. Python 3.9+, stdlib."""
import argparse
import json
import math
from pathlib import Path

def vector(row):
    if not isinstance(row, list) or len(row) != 10:
        raise ValueError("Expect XYZ, normal XYZ, RGB, ink width")
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in row):
        raise ValueError("Expected finite numbers")
    if any(x < 0 or x > 255 for x in row[6:9]) or row[9] < 0:
        raise ValueError("Expected RGB 0..255 and nonnegative ink width")
    d = math.hypot(*row[3:6])
    if d < 1e-9:
        raise ValueError("Missing surface normal")
    return row[:3], [v/d for v in row[3:6]], row[6:9], row[9]

def audit(data):
    if not isinstance(data, dict) or data.get("unit") != "mm":
        raise ValueError("Expected unit mm")
    limits = data["limits"]
    names = ("gap_mm", "tilt_deg", "rgb_step", "ink_mm")
    if set(limits) != set(names) or any(type(v) not in (int, float) or
            not math.isfinite(v) or v < 0 for v in limits.values()):
        raise ValueError("Supply a nonnegative finite limit for each measurement")
    worst = {n: {"value": -1} for n in names}
    samples = data["samples"]
    if not isinstance(samples, list) or not samples:
        raise ValueError("Missing samples")
    count = None
    seen = set()
    for pose in samples:
        tag = pose["pose"]
        if not isinstance(tag, str) or not tag.strip() or tag in seen:
            raise ValueError("Use a unique name for each pose")
        seen.add(tag)
        a, b = pose["head"], pose["body"]
        if count is None:
            count = len(a)
        if len(a) != count or len(b) != count or count < 3:
            raise ValueError("Both loops must have the same correspondence in all poses")
        for i, (u, v) in enumerate(zip(a, b)):
            x, n, c, h = vector(u)
            y, m, d, k = vector(v)
            cos = sum(p*q for p, q in zip(n, m))
            results = (math.dist(x, y), math.degrees(math.acos(min(1, max(-1, cos)))),
                       max(abs(p-q) for p, q in zip(c, d)), max(h, k))
            for name, val in zip(names, results):
                if val > worst[name]["value"]:
                    worst[name] = {"value": val, "pose": tag, "pair": i}
    bad = [name for name in names if worst[name]["value"] > limits[name]]
    return dict(ok=not bad, limits_exceeded=bad, worst=worst, poses=len(samples), pairs=count)

def example():
    data = dict(unit="mm", limits=dict(gap_mm=.05, tilt_deg=1., rgb_step=2, ink_mm=.01), samples=[])
    for tag, pitch in [("rest", 0.), ("look_up", .33), ("nod", -.28)]:
        ring = []
        for i in range(8):
            t = i*math.pi/4
            a, b, c = math.sin(t), math.cos(t)*math.cos(pitch), math.cos(t)*math.sin(pitch)
            ring.append([24*a, 24*b, 1200+24*c, a, b, c, 240, 180, 168, 0])
        data["samples"].append(dict(pose=tag, head=ring, body=[v[:] for v in ring]))
    pt = data["samples"][1]["body"][3]
    pt[2] += 1.2
    pt[4] += .3
    pt[7] -= 13
    pt[9] = .25
    return data

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", nargs="?", type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--example", action="store_true")
    args = p.parse_args()
    if bool(args.file) == bool(args.example or args.demo):
        p.error("Choose --example, --demo or a JSON file")
    try:
        data = example() if not args.file else json.loads(args.file.read_text(encoding="utf-8-sig"))
        out = data if args.example else audit(data)
        print(json.dumps(out, ensure_ascii=False, indent=2, allow_nan=False))
    except (TypeError, ValueError, KeyError, OSError, OverflowError) as error:
        p.error(str(error))

if __name__ == "__main__":
    main()
