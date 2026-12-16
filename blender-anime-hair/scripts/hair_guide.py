"""Flag depth reversals and kinks between paired hair guides. Python 3.9+."""
import argparse
import json
import math
from pathlib import Path

DEMO = {
    "outer": [[0, -3, 4], [0, -2, 3], [0, 0.4, 2], [0, -1.2, 1]],
    "inner": [[0, 0, 4], [0, 0, 3], [0, 0, 2], [0, 0, 1]],
    "outward": [0, -1, 0], "clearance": 0.5, "turn_deg": 45
}


def finite(x):
    return type(x) in (int, float) and math.isfinite(x)


def vector(v):
    if not isinstance(v, list) or len(v) != 3 or not all(map(finite, v)):
        raise ValueError("each sample must be an XYZ vector")
    return v


def delta(a, b):
    return [x-y for x, y in zip(a, b)]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def unit(a):
    n = math.hypot(*a)
    if n < 1e-10 or not math.isfinite(n):
        raise ValueError("repeated points or zero direction")
    return [x/n for x in a]


def audit(data):
    if not isinstance(data, dict):
        raise ValueError("expected JSON object")
    a, b, d = (data[k] for k in ("outer", "inner", "outward"))
    if not all(isinstance(v, list) for v in (a, b, d)) or len(a) != len(b) or len(a) < 3:
        raise ValueError("expected equal-length guides with at least three points")
    c, t = data["clearance"], data["turn_deg"]
    if not finite(c) or c < 0 or not finite(t) or not 0 < t <= 180:
        raise ValueError("check clearance and turn_deg")
    if len(d) == 3 and all(map(finite, d)):
        d = [d] * len(a)
    if len(d) != len(a):
        raise ValueError("expected one direction or one per station")
    depths = [dot(delta(vector(p), vector(q)), unit(vector(n))) for p, q, n in zip(a, b, d)]
    turns = []
    for name, pts in [("outer", a), ("inner", b)]:
        dirs = [unit(delta(q, p)) for p, q in zip(pts, pts[1:])]
        for i, (s, r) in enumerate(zip(dirs, dirs[1:]), 1):
            degrees = math.degrees(math.acos(max(-1, min(1, dot(s, r)))))
            if degrees > t:
                turns.append([name, i, round(degrees, 4)])
    return {"depths": depths, "reversed": [i for i, x in enumerate(depths) if x < 0],
            "too_close": [i for i, x in enumerate(depths) if x < c], "turns": turns}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("json_file", nargs="?", type=Path)
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    if args.demo == bool(args.json_file):
        p.error("choose --demo or one input file")
    try:
        data = DEMO if args.demo else json.loads(args.json_file.read_text(encoding="utf-8-sig"))
        print(json.dumps(audit(data), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
