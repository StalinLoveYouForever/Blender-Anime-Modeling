"""Check paired guide depths, bends and optional outer ribbon twist. Python 3.9+."""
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


def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def section_turns(points, axes, limit):
    """Compare consistently directed width vectors after parallel transport."""
    if not isinstance(axes, list) or len(axes) != len(points):
        raise ValueError("expected one section_axis per outer station")
    if not finite(limit) or not 0 < limit <= 180:
        raise ValueError("twist_deg must lie in (0, 180]")
    edges = [unit(delta(q, p)) for p, q in zip(points, points[1:])]
    tangents = [edges[0]]
    for a, b in zip(edges, edges[1:]):
        if dot(a, b) < -1 + 1e-8:
            raise ValueError("section tangent undefined at a reversal")
        tangents.append(unit([x+y for x, y in zip(a, b)]))
    tangents.append(edges[-1])
    flagged = []
    for i, (t, axis) in enumerate(zip(tangents, axes)):
        # Project off the tangent. Reversing an axis is significant, not equivalent.
        axis = unit(vector(axis))
        width = unit(delta(axis, [dot(axis, t)*x for x in t]))
        if i:
            prev = tangents[i-1]
            den = 1 + dot(prev, t)
            if den < 1e-8:
                raise ValueError("ambiguous transport across opposite tangents")
            # Shortest rotation, using R = I + [k] + [k]^2 / (1 + cos).
            k = cross(prev, t)
            step = cross(k, last)
            twice = cross(k, step)
            moved = unit([x+y+z/den for x, y, z in zip(last, step, twice)])
            degrees = math.degrees(math.atan2(math.hypot(*cross(moved, width)),
                                              dot(moved, width)))
            if degrees > limit:
                flagged.append([i, round(degrees, 4)])
        last = width
    return flagged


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
    result = {"depths": depths, "reversed": [i for i, x in enumerate(depths) if x < 0],
              "too_close": [i for i, x in enumerate(depths) if x < c], "turns": turns}
    if "section_axis" in data or "twist_deg" in data:
        result["section_turns"] = section_turns(a, data.get("section_axis"),
                                                data.get("twist_deg"))
    return result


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
