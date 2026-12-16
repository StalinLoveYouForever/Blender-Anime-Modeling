"""List surface islands without changing the mesh. Accept JSON or a Blender mesh object."""
import argparse
import json
import math
from pathlib import Path
import sys


def example():
    # A folded surface, a separate triangle, and one vertex with no face.
    return dict(vertices=[[0, 0, 0], [1, 0, 0], [1, 0, 2], [0, 0, 2],
                          [0, -1, -.5], [.25, -1, -.5], [.18, -1, 0], [1, 1, 1]],
                faces=[[0, 1, 2], [0, 2, 3], [4, 5, 6]])


def inspect_surface(data):
    if not isinstance(data, dict):
        raise ValueError("expected vertices and faces")
    vertices, faces = data.get("vertices"), data.get("faces")
    if not isinstance(vertices, list) or not vertices or not isinstance(faces, list):
        raise ValueError("expected vertices and faces")
    for p in vertices:
        if not isinstance(p, (list, tuple)) or len(p) != 3 or not all(
                type(t) in (int, float) and math.isfinite(t) for t in p):
            raise ValueError("expected finite XYZ")
    count = len(vertices)
    parents = list(range(count))
    used = set()

    def root(i):
        while i != parents[i]:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    for face in faces:
        if not isinstance(face, (list, tuple)) or len(face) < 3 or not all(
                type(i) is int and 0 <= i < count for i in face) or len(set(face)) != len(face):
            raise ValueError("expected distinct vertex indices per face")
        used.update(face)
        pivot = root(face[0])
        for i in face[1:]:
            parents[root(i)] = pivot
    groups = {}
    for i, p in enumerate(vertices):
        if i not in used:
            continue
        g = groups.setdefault(root(i), dict(seed=i, vertices=0, faces=0, low=list(p), high=list(p)))
        g["vertices"] += 1
        for j in range(3):
            g["low"][j] = min(g["low"][j], p[j])
            g["high"][j] = max(g["high"][j], p[j])
    for face in faces:
        groups[root(face[0])]["faces"] += 1
    return dict(vertices=count, faces=len(faces), unused_vertices=count-len(used),
                islands=sorted(groups.values(), key=lambda g: (-g["vertices"], g["seed"])))


def from_blender(name, evaluated):
    import bpy
    obj = bpy.context.scene.objects.get(name)
    if obj is None or obj.type != "MESH" or obj.mode != "OBJECT":
        raise ValueError("choose a mesh in Object Mode")
    if evaluated:
        obj = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    matrix = obj.matrix_world.copy()
    mesh = obj.to_mesh() if evaluated else obj.data
    try:
        return dict(vertices=[list(matrix @ v.co) for v in mesh.vertices],
                    faces=[list(p.vertices) for p in mesh.polygons])
    finally:
        if evaluated:
            obj.to_mesh_clear()


def main(args):
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("file", type=Path, nargs="?")
    choice.add_argument("--demo", action="store_true")
    choice.add_argument("--example", action="store_true")
    choice.add_argument("--object", help="read one object from the open Blender scene")
    parser.add_argument("--evaluated", action="store_true", help="include modifiers on --object")
    opt = parser.parse_args(args)
    if opt.evaluated and not opt.object:
        parser.error("--evaluated requires --object")
    try:
        if opt.file is not None:
            data = json.loads(opt.file.read_text(encoding="utf-8-sig"))
        elif opt.object is not None:
            data = from_blender(opt.object, opt.evaluated)
        else:
            data = example()
        result = data if opt.example else inspect_surface(data)
    except (ValueError, OverflowError, OSError, ImportError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
