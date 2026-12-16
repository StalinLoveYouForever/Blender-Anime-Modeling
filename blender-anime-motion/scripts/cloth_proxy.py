"""布片代理试算。输入世界坐标，单位米，Z 轴向上。输出各帧顶点和碰撞残差。"""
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
    if not isinstance(data, dict):
        raise ValueError("输入必须是一个 JSON 对象")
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


def span_metrics(rows):
    # The ratio is invariant under translation, rotation, and uniform scaling.
    ratios = []
    folds = []
    for i, row in enumerate(rows):
        edges = [sub(y, x) for x, y in zip(row, row[1:])]
        extent = sum(length(e) for e in edges)
        span = sub(row[-1], row[0])
        ratios.append(length(span)/extent if extent > 1e-10 else 0.)
        if length(span) > 1e-10 and any(dot(e, span) < -1e-4*length(e)*length(span) for e in edges):
            folds.append(i)
    return {"span_ratio": ratios, "reverse_rows": folds}


def check_sheet(data):
    if not isinstance(data, dict) or not isinstance(data.get("frames"), list) or not data["frames"]:
        raise ValueError("需要开放布片的逐帧网格")
    if data.get("wrap", False) is not False:
        raise ValueError("闭合环没有自由侧边，请先截取连续的开放区段")
    rows, cols = 0, 0
    result = []
    for f, snapshot in enumerate(data["frames"], 1):
        if not isinstance(snapshot, dict) or not isinstance(snapshot.get("grid"), list):
            raise ValueError("每一帧都需要二维 grid")
        grid = snapshot["grid"]
        if not grid or any(not isinstance(r, list) for r in grid):
            raise ValueError("必须提供二维 grid")
        if f == 1:
            rows, cols = len(grid), len(grid[0])
        if rows < 2 or cols < 2 or len(grid) != rows or any(len(r) != cols for r in grid):
            raise ValueError("布片至少两行两列，所有帧必须同拓扑")
        result.append(dict(frame=f, **span_metrics([[vec(x) for x in row] for row in grid])))
    value, frame, row = min((r, x["frame"], j) for x in result for j, r in enumerate(x["span_ratio"]))
    return {"minimum": {"ratio":value, "frame":frame, "row":row}, "frames":result}


def fold_example():
    top = [[0,0,1],[1,0,1],[2,0,1],[3,0,1]]
    return {"frames":[{"grid":[top,[[x,0,0] for x in order]]}
                      for order in ((0,1,2,3),(0,1,2,1),(0,1,2,3))]}


def cli():
    audit = len(sys.argv) == 3 and sys.argv[1] == "--audit"
    if not audit and len(sys.argv) != 2:
        raise SystemExit("传入 --demo、--example 或输入 JSON 路径。已有开放布片的轨迹可前置 --audit。")
    arg = sys.argv[-1]
    try:
        sample = fold_example if audit else demo
        src = sample() if arg in ("--demo", "--example") else json.loads(Path(arg).read_text("utf-8-sig"))
        result = src if arg == "--example" else (check_sheet(src) if audit else solve(src))
        print(json.dumps(result, allow_nan=False, separators=(",", ":")))
    except (ValueError, KeyError, IndexError, TypeError, OSError, ArithmeticError) as exc:
        raise SystemExit("输入或数值错误 " + str(exc))


def demo():
    grid = [[[(i-2)*.055,.022*j,.56-.058*j] for i in range(5)] for j in range(9)]
    frames = []
    for f in range(31):
        t = min(1., f/20.)
        h = .56-.23*(.5-.5*math.cos(math.pi*t))
        frames.append({"pins":[[(i-2)*.055,0.,h] for i in range(5)],
                       "capsules":[{"a":[-.16,-.01,.144],"b":[.16,-.01,.144],"r":.09}]})
    return {"fps":24,"substeps":5,"radius":.005,"grid":grid,"frames":frames}


def solve(data):
    dt, steps, pad, floor, pins, coll = parse(data, "pins")
    grid = data["grid"]
    rows, cols = len(grid), len(pins[0])
    wrap = data.get("wrap", False)
    if not isinstance(wrap,bool) or rows < 2 or cols < (5 if wrap else 2) or any(len(r)!=cols for r in grid):
        raise ValueError("矩形网格首行与固定点数量不符，或网格太小")
    points = [vec(x) for row in grid for x in row]
    edges = []
    for r in range(rows):
        for c in range(cols):
            for dr,dc,w in [(1,0,.98),(0,1,.98),(1,1,.62),(1,-1,.62),(2,0,.24),(0,2,.24)]:
                if r+dr >= rows or (not wrap and not 0<=c+dc<cols):
                    continue
                a = r*cols+c
                b = (r+dr)*cols+(c+dc)%cols
                d = length(sub(points[a],points[b]))
                if d<1e-7:
                    raise ValueError("静止网格出现零长边")
                edges.append((a,b,d,w))
    damping = math.exp(-number(data.get("drag",12.))*dt)
    if not 0 < damping <= 1:
        raise ValueError("阻尼异常")
    velocities = [(0.,0.,0.)]*len(points)
    force = (0.,0.,-9.81*dt*dt)
    out = []
    for f, anchors in enumerate(pins):
        for j in range(steps):
            t = (j+1)/steps
            top = interpolate(pins,f,t)
            hit = colliders(coll,f,t)
            old = points[:]
            points[:cols] = top
            for i in range(cols,len(points)):
                points[i] = add(points[i],add(mul(velocities[i],damping),force))
            for iteration in range(6):
                scan = edges if iteration%2==0 else reversed(edges)
                for a,b,d,w in scan:
                    mass = int(a>=cols)+int(b>=cols)
                    if mass==0:
                        continue
                    v = sub(points[b],points[a])
                    move = mul(v,(1.-d/max(1.e-9,length(v)))*w/mass)
                    if a>=cols:
                        points[a]=add(points[a],move)
                    if b>=cols:
                        points[b]=sub(points[b],move)
                for i in range(cols,len(points)):
                    points[i]=project(points[i],hit,floor,pad)
                points[:cols]=top
            velocities = [sub(x,y) for x,y in zip(points,old)]
        current = [points[i:i+cols] for i in range(0,len(points),cols)]
        out.append({"grid":current,
                    **({} if wrap else span_metrics(current)),
                    "min_gap":min(clearance(x,hit,floor,pad) for x in points),
                    "pin_error":max(length(sub(anchors[i],points[i])) for i in range(cols)),
                    "max_strain":max(abs(length(sub(points[a],points[b]))/d-1.) for a,b,d,w in edges if w>.9)})
    return {"units":"m","wrap":wrap,"frames":out}


if __name__ == "__main__":
    cli()

