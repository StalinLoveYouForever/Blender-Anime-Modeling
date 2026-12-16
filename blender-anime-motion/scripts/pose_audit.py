"""Check per-frame signed gap, confirmed hits and support drift. Python 3.9+."""
import argparse
import json
import math
from pathlib import Path

DEMO = {
    "start": 1, "end": 4, "max_penetration": 0.4,
    "windows": [{"start": 1, "end": 3, "max_gap": 1.0, "max_drift": 0.8}],
    "samples": [
        {"frame": 1, "gap": 0.2, "hits": 0, "xy": [0, 0]},
        {"frame": 2, "gap": 3.2, "hits": 0, "xy": [0.1, 0]},
        {"frame": 3, "gap": -0.8, "hits": 1, "xy": [2, 0]},
        {"frame": 4, "gap": 30, "hits": 0, "xy": [6, 1]},
    ],
}


def number(v, positive=False):
    if type(v) not in (int, float) or not math.isfinite(v) or (positive and v < 0):
        raise ValueError("invalid measurement or tolerance")
    return v


def span(d):
    a, b = d["start"], d["end"]
    if type(a) is not int or type(b) is not int or not 0 <= b - a < 1_000_000:
        raise ValueError("invalid start or end")
    return a, b


def audit(data):
    a, b = span(data)
    tolerance = number(data["max_penetration"], True)
    if not isinstance(data["windows"], list) or not isinstance(data["samples"], list):
        raise ValueError("expected arrays of windows and samples")
    rows, issues = {}, []

    def flag(f, reason, value=None):
        issues.append({"frame": f, "reason": reason, "value": value})

    for record in data["samples"]:
        f, gap, hits = record["frame"], number(record["gap"]), record["hits"]
        if type(f) is not int or type(hits) is not int or hits < 0:
            raise ValueError("integer frame and nonnegative hits required")
        if not a <= f <= b:
            flag(f, "out_of_range")
            continue
        if f in rows:
            flag(f, "duplicate")
            continue
        rows[f] = record
        if hits:
            flag(f, "hits", hits)
        if gap < -tolerance:
            flag(f, "penetration", -gap)
    for f in range(a, b+1):
        if f not in rows:
            flag(f, "missing")

    for w in data["windows"]:
        l, r = span(w)
        if not a <= l <= r <= b:
            raise ValueError("window outside frame range")
        limit = number(w["max_gap"], True)
        drift = number(w["max_drift"], True) if "max_drift" in w else None
        anchor = None
        for f in range(l, r+1):
            if f not in rows:
                continue
            if rows[f]["gap"] > limit:
                flag(f, "hover", rows[f]["gap"])
            if drift is None:
                continue
            xy = rows[f]["xy"]
            if not isinstance(xy, list) or len(xy) != 2:
                raise ValueError("expected xy pair")
            pt = list(map(number, xy))
            if anchor is None:
                anchor = pt
            distance = math.dist(pt, anchor)
            if distance > drift:
                flag(f, "drift", distance)
    return {"ok": not issues, "frames": len(rows), "issues": sorted(issues, key=lambda x: x["frame"])}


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
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
