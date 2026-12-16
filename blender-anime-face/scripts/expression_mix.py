"""Stateless 21-input expression mixer. Python 3.9+."""
import argparse
import json
import math
from pathlib import Path

KEYS = "s h u d f b l r a o e c t lh rh ls rs gx gr gy gd".split()
SPEECH = [
    (1, .58, .04, .08, 0), (6, .12, .38, .05, 0), (10, 0, 0, .32, .16),
    (14, .49, 0, .02, 0), (19, 0, 0, 0, .77), (24, .32, .21, .04, 0),
    (29, .06, .55, 0, 0), (33, .12, 0, .42, 0), (38, .55, .05, .08, 0),
    (45, 0, 0, 0, .85), (49, .58, .04, .08, 0)
]


def speech(frame):
    frame = 1 + (frame - 1) % 48
    for (a, *pa), (b, *pb) in zip(SPEECH, SPEECH[1:]):
        if a <= frame < b:
            t = (1-math.cos(math.pi*(frame-a)/(b-a))) / 2
            return dict(s=.118, t=.055, **{k: x+(y-x)*t for k, x, y in zip("aoec", pa, pb)})
    raise ValueError("invalid frame")


def mix(raw):
    if not isinstance(raw, dict) or set(raw).difference(KEYS):
        raise ValueError("expected object with known channel names")
    if any(type(k) not in (float, int) or not 0 <= k <= 1 for k in raw.values()):
        raise ValueError("channel values must be numbers in [0,1]")
    v = dict.fromkeys(KEYS, 0.0)
    v.update(raw)

    def group(names):
        scale = max(1, sum(v[k] for k in names))
        return [v[k]/scale for k in names]

    smile, joy, surprise, sad, focus = group("shudf")
    a, o, e, seal = group("aoec")
    free = max(0.0, 1-sum(v[k] for k in "aoec"))
    out = {
        "Smile": smile*free, "Laugh": joy*free,
        "Pout": (sad+.54*focus)*free, "MouthA": a,
        "MouthO": o+surprise*free, "MouthE": e, "Seal": seal+.46*focus*free,
        "BrowSmile": smile+joy, "BrowHigh": surprise+(1-surprise)*v["t"],
        "BrowSad": sad, "BrowFocus": focus,
    }
    for side in "LR":
        low = side.lower()
        blink = max(v["b"], v[low])
        z = blink+(1-blink)*joy
        out["Blink."+side] = blink
        out["Arc."+side] = 4*z*(1-z)
        for name, amount in zip(["Squint", "Joy", "Wide", "Worry", "Focus"],
                                [smile, joy, surprise, sad, focus]):
            out[name+"."+side] = amount*(1-blink)
        out["Arch."+side] = v[low+"h"]*(1-v["t"])
        out["Corner."+side] = v[low+"s"]
    for name, x, y in [("Left", "gx", "gr"), ("Right", "gr", "gx"),
                       ("Up", "gy", "gd"), ("Down", "gd", "gy")]:
        out["Gaze"+name] = max(0.0, v[x]-v[y])
    return {k: min(1.0, max(0.0, v)) for k, v in out.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("json_file", nargs="?", type=Path)
    p.add_argument("--demo", action="store_true")
    p.add_argument("--speech", type=int, metavar="FRAME")
    args = p.parse_args()
    if sum([args.demo, args.speech is not None, bool(args.json_file)]) != 1:
        p.error("choose --demo, --speech FRAME or one input file")
    try:
        if args.demo:
            result = {k: mix(x) for k, x in {
                "rest": {}, "wink": {"l": 1, "s": .84}, "speech": speech(1),
                "down": {"gd": .97, "b": .326, "c": .19}, "half": {"b": .5},
                "laugh_blink": {"b": 1, "h": 1}
            }.items()}
        elif args.speech is not None:
            result = mix(speech(args.speech))
        else:
            result = mix(json.loads(args.json_file.read_text(encoding="utf-8-sig")))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
