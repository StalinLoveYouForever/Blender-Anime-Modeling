"""独立发链试算器。以米、秒和 Z 轴向上的世界坐标输入。只用标准库。"""
import json
import math
import sys
from pathlib import Path


def number(x):
    if type(x) not in (float, int) or not math.isfinite(x):
        raise ValueError("需要有限数")
    return float(x)


def vec(x):
    if not isinstance(x, list) or len(x) != 3:
        raise ValueError("坐标需要三个分量")
    return tuple(map(number, x))


def add(a, b):
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def sub(a, b):
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])


def mul(a, k):
    return (a[0]*k, a[1]*k, a[2]*k)


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def length(v):
    return math.sqrt(dot(v, v))


def unit(v):
    return mul(v, 1 / max(1e-10, length(v)))


def mix(a, b, t):
    return add(a, mul(sub(b, a), t))


def capsule(x):
    r = number(x["r"])
    if r <= 0:
        raise ValueError("胶囊半径必须为正")
    return vec(x["a"]), vec(x["b"]), r


def closest(x, a, b):
    d = sub(b, a)
    return add(a, mul(d, max(0., min(1., dot(d, sub(x, a)) / max(1e-15, dot(d, d))))))


def clearance(x, hits, floor, pad):
    return min([x[2] - floor - pad] +
               [length(sub(x, closest(x, a, b))) - r - pad for a, b, r in hits])


def project(x, hits, floor, pad):
    for a, b, r in hits:
        c = closest(x, a, b)
        v = sub(x, c)
        if length(v) < r+pad:
            normal = unit(v) if length(v) > 1e-10 else (0., 1., 0.)
            x = add(c, mul(normal, r+pad))
    return x[0], x[1], max(floor+pad, x[2])


def parse(data, field):
    fps = number(data.get("fps", 24))
    substeps = data.get("substeps", 5)
    pad = number(data.get("radius", .003))
    floor = number(data.get("floor", 0))
    frames = data["frames"]
    if not 1 <= fps <= 240 or type(substeps) != int or not 1 <= substeps <= 40 or pad < 0:
        raise ValueError("帧率、子步或厚度越界")
    if not isinstance(frames, list) or not frames:
        raise ValueError("至少需要一帧")
    poses = [[vec(v) for v in f[field]] for f in frames]
    contacts = [[capsule(x) for x in f.get("capsules", [])] for f in frames]
    if any(len(p) != len(poses[0]) for p in poses) or any(len(h) != len(contacts[0]) for h in contacts):
        raise ValueError("跨帧的点数与胶囊数量必须一致")
    return 1/(fps*substeps), substeps, pad, floor, poses, contacts


def interpolate(items, f, t):
    return [mix(a, b, t) for a, b in zip(items[max(0, f-1)], items[f])]


def colliders(items, f, t):
    return [(mix(a, c, t), mix(b, d, t), r+(s-r)*t)
            for (a, b, r), (c, d, s) in zip(items[max(0, f-1)], items[f])]


def cli():
    if len(sys.argv) != 2:
        raise SystemExit("传入 --demo、--example 或输入 JSON 路径")
    arg = sys.argv[1]
    try:
        src = demo() if arg in ("--demo", "--example") else json.loads(Path(arg).read_text("utf-8-sig"))
        result = src if arg == "--example" else solve(src)
        print(json.dumps(result, allow_nan=False, separators=(",", ":")))
    except (ValueError, KeyError, IndexError, TypeError, OSError, ArithmeticError) as exc:
        raise SystemExit("输入或数值错误 " + str(exc))


def demo():
    frames = []
    for f in range(42):
        x = .13*(1-math.cos(math.pi*min(1., f/15.)))*.5
        frames.append({"points":[[x, 0, .63], [x, .045, .455], [x, .1, .280], [x, .115, .102]],
                       "capsules":[{"a":[x,-.05,.29],"b":[x,-.04,.54],"r":.073}]})
    return {"fps":24, "radius":.014, "floor":0., "frames":frames}


def solve(data):
    dt, steps, pad, floor, goals, coll = parse(data, "points")
    n = len(goals[0])
    if n < 2:
        raise ValueError("至少需要一个根点和一个发梢")
    p = goals[0][:]
    rest = [length(sub(b, a)) for a, b in zip(p, p[1:])]
    if min(rest) < 1e-6:
        raise ValueError("发链出现零长段")
    vel = [(0., 0., 0.)]*n
    damping = math.exp(-number(data.get("drag", 12.))*dt)
    stiffness = number(data.get("spring", 150.))
    cone = math.radians(number(data.get("cone_degrees", 32.)))
    if not 0 < cone < math.pi*.5 or not 0 < damping <= 1 or not 0 <= stiffness*dt*dt < 1:
        raise ValueError("角度、阻尼或回弹系数无效")
    out = []
    for f, dst in enumerate(goals):
        for j in range(steps):
            t = (j+1)/steps
            guides = interpolate(goals, f, t)
            hits = colliders(coll, f, t)
            old = p[:]
            p[0] = guides[0]
            for i in range(1, n):
                k = stiffness*(1.-.42*(i-1)/max(1, n-2))
                force = add((0.,0.,-9.81), mul(sub(guides[i], p[i]), k))
                p[i] = add(p[i], add(mul(vel[i], damping), mul(force, dt*dt)))
            for _ in range(5):
                for i in range(1, n):
                    ref = unit(sub(guides[i], guides[i-1]))
                    direction = unit(sub(p[i], p[i-1]))
                    cosine = dot(direction, ref)
                    if cosine < math.cos(cone):
                        tangent = unit(sub(direction, mul(ref, cosine)))
                        direction = unit(add(mul(ref,math.cos(cone)), mul(tangent,math.sin(cone))))
                    p[i] = project(add(p[i-1], mul(direction,rest[i-1])), hits, floor, pad)
                p[0] = guides[0]
            vel = [sub(a,b) for a,b in zip(p,old)]
        out.append({"points":p[:], "root_error":length(sub(p[0],dst[0])),
                    "tip_offset":length(sub(p[-1],dst[-1])),
                    "min_gap":min(clearance(x, hits, floor, pad) for x in p),
                    "max_length_error":max(abs(length(sub(b,a))-r) for a,b,r in zip(p,p[1:],rest))})
    return {"units":"m","frames":out}


if __name__ == "__main__":
    cli()

