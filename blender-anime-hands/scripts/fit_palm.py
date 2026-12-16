"""Measure two same-side palms and transform rest landmarks. Python 3.9+."""
import argparse
import json
import math
from pathlib import Path

DEMO = {
    "target": {"W": [0, 0, 0], "I": [-21, 51, 0], "M": [0, 53.6, 0],
               "P": [20, 46, 0], "T": [-23, 24.7, 2]},
    "donor": {"W": [0, 0, 0], "I": [-22, 55, 0], "M": [0, 57.6, 0],
              "P": [21, 48, 0], "T": [-20, 11.8, 2]},
    "scale": 0.968,
}


def sub(a, b):
    return [x-y for x, y in zip(a, b)]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def unit(v):
    n = math.hypot(*v)
    if n < 1e-10 or not math.isfinite(n):
        raise ValueError("degenerate palm landmarks")
    return [x/n for x in v]


def basis(hand):
    if not isinstance(hand, dict) or not set("WIMPT").issubset(hand):
        raise ValueError("expected W I M P T landmarks")
    for v in hand.values():
        if not isinstance(v, list) or len(v) != 3 or not all(
            type(x) in (int, float) and math.isfinite(x) for x in v
        ):
            raise ValueError("expected finite XYZ coordinates")
    long = sub(hand["M"], hand["W"])
    # Optional ring MCP. A missing R denotes a landmark already on the palm axis.
    if "R" in hand:
        center = [(a+b)/2 for a, b in zip(hand["M"], hand["R"])]
        long = sub(center, hand["W"])
    across = sub(hand["P"], hand["I"])
    e = unit(long)
    width = sub(across, [x * dot(e, across) for x in e])
    f = unit(width)
    g = [e[1]*f[2]-e[2]*f[1], e[2]*f[0]-e[0]*f[2], e[0]*f[1]-e[1]*f[0]]
    root = dot(sub(hand["T"], hand["W"]), e)
    length = dot(sub(hand["M"], hand["W"]), e)
    if not math.isfinite(length) or length <= 1e-10:
        raise ValueError("invalid projected palm length")
    return (e, f, unit(g)), {"length": length, "width": math.hypot(*width),
                             "root_projection": root, "root_fraction": root/length}


def fit(data):
    if not isinstance(data, dict):
        raise ValueError("expected object")
    src, dst, scale = data["donor"], data["target"], data["scale"]
    if type(scale) not in (int, float) or not math.isfinite(scale) or scale <= 0:
        raise ValueError("expected positive scale")
    if not isinstance(src, dict) or not isinstance(dst, dict):
        raise ValueError("expected hand dictionaries")
    if ("R" in src) != ("R" in dst):
        raise ValueError("supply R for both or neither hand")
    a, donor = basis(src)
    b, target = basis(dst)
    mapped = {}
    for name, p in src.items():
        c = [scale * dot(sub(p, src["W"]), axis) for axis in a]
        mapped[name] = [dst["W"][j] + dot(c, column) for j, column in enumerate(zip(*b))]
    return {"target": target, "donor": donor, "mapped": mapped, "fitted": basis(mapped)[1]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("json_file", nargs="?", type=Path)
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    if args.demo == bool(args.json_file):
        p.error("choose --demo or one input file")
    try:
        data = DEMO if args.demo else json.loads(args.json_file.read_text(encoding="utf-8-sig"))
        print(json.dumps(fit(data), indent=2, allow_nan=False))
    except (OSError, ValueError, KeyError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
