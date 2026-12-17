"""Check reference records and local image signatures. Contents need visual review."""
import argparse
import hashlib
import json
from pathlib import Path

THREE = ("front", "side", "back")
SLOTS = {
    "face": ("source", "neutral"),
    "body": THREE,
    "wear": THREE + ("parts_front", "parts_back", "interfaces"),
    "hair": THREE + ("layers",),
    "gear": THREE + ("mount",),
    "hands": ("palm", "back"),
}
CHECKS = ("natural_open", "level_gaze", "relaxed_brows", "closed_lips",
          "relaxed_corners", "balanced_expression", "head_upright", "identity")


def example():
    version = dict(face="F1", body="B1", wear="W2", hair="H1", gear="G1", hands="P1")
    views = {}
    for group, names in SLOTS.items():
        views[group] = {"rev": version[group]}
        views[group].update({k: group+".png#"+k for k in names})
    views["face"].update(state="expressive", target="face.png#source",
                         checks=dict.fromkeys(CHECKS, False))
    views["wear"]["face_rev"] = version["face"]
    return dict(versions=version, views=views, alternatives={},
                provenance={"face.source": "original", "face.neutral": "derived",
                            "wear.back": "inferred"})


def signature(root, name, cache):
    path = Path(name)
    if path.is_absolute() or path.drive or path.root or ".." in path.parts:
        raise ValueError("image paths must stay under the manifest directory")
    path = (root / path).resolve()
    if root not in path.parents:
        raise ValueError("image path escapes the manifest directory")
    if path not in cache:
        if not path.is_file():
            return None
        with path.open("rb") as stream:
            header = stream.read(16)
            if not (header.startswith((b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")) or
                    (header[:4] == b"RIFF" and header[8:12] == b"WEBP")):
                return None
            digest = hashlib.sha256(header)
            for block in iter(lambda: stream.read(65536), b""):
                digest.update(block)
            cache[path] = digest.hexdigest()
    return cache[path]


def mapping(obj):
    if not isinstance(obj, dict):
        raise ValueError("expected JSON object")
    return obj


def audit(data, root):
    versions = mapping(mapping(data).get("versions"))
    views = mapping(data.get("views"))
    alternatives = mapping(data.get("alternatives", {}))
    provenance = mapping(data.get("provenance", {}))
    expected, inferred, unclassified = set(), [], []
    issues, keys, cache = [], {}, {}

    def problem(key, reason):
        issues.append({"slot": key, "reason": reason})

    def same(a, b):
        return (a in keys and b in keys and keys[a][0] == keys[b][0] and
                (not keys[a][1] or not keys[b][1] or keys[a][1] == keys[b][1]))

    for group, fields in SLOTS.items():
        if group == "gear" and "gear" in versions and versions[group] is None:
            continue
        row = mapping(views.get(group, {}))
        rev = versions.get(group)
        if not isinstance(rev, str) or not rev.strip() or row.get("rev") != rev:
            problem(group+".rev", "version_missing_or_stale")
        if group == "face":
            if row.get("state") == "expressive":
                fields = fields + ("target",)
            elif row.get("state") != "neutral":
                problem("face.state", "source_expression_unknown")
            checked = mapping(row.get("checks", {}))
            for check in CHECKS:
                if checked.get(check) is not True:
                    problem("face."+check, "neutral_unverified")
        if group == "wear" and row.get("face_rev") != versions.get("face"):
            problem("wear.face_rev", "neutral_version_mismatch")
        for field in fields:
            key = group+"."+field
            expected.add(key)
            ref = row.get(field)
            if not isinstance(ref, str) or not ref.strip():
                problem(key, "missing")
                continue
            if key not in provenance:
                unclassified.append(key)
            elif provenance[key] == "inferred":
                inferred.append(key)
            elif provenance[key] == "mesh":
                problem(key, "mesh_reused_as_design")
            elif provenance[key] not in ("original", "derived"):
                problem(key, "invalid_provenance")
            file, sep, panel = ref.partition("#")
            if not file.strip() or (sep and not panel.strip()):
                problem(key, "invalid_reference")
                continue
            # The demo uses fictitious filenames and never reads project files.
            sig = signature(root, file.strip(), cache) if root is not None else file.strip()
            if not sig:
                problem(key, "unavailable_image")
                continue
            keys[key] = (sig, panel.strip().casefold())
            for old in fields[:fields.index(field)]:
                if group != "face" and same(key, group+"."+old):
                    problem(key, "repeated_panel")
                    break
            if group == "wear" and field in THREE and any(same(key, "body."+x) for x in THREE):
                problem(key, "body_reused_as_dressed")

    for key in sorted(provenance.keys() - expected):
        problem(key, "unknown_provenance_slot")

    if views.get("face", {}).get("state") == "expressive":
        for slot in ("face.neutral", "wear.front", "wear.side", "wear.back"):
            if any(same(slot, "face."+name) for name in ("source", "target")):
                problem(slot, "expression_reused_as_neutral")
    return {"ready_for_review": not issues and not alternatives, "issues": issues,
            "inferred_slots": inferred, "unclassified_slots": unclassified,
            "alternatives": alternatives, "visual_review_required": True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", nargs="?", type=Path)
    p.add_argument("--example", action="store_true")
    p.add_argument("--demo", action="store_true")
    opt = p.parse_args()
    if sum((bool(opt.manifest), opt.example, opt.demo)) != 1:
        p.error("choose --demo, --example, or a JSON file")
    try:
        if opt.example:
            out = example()
        elif opt.demo:
            record = example()
            for key in THREE:
                del record["views"]["wear"][key]
            record["views"]["face"]["neutral"] = "face.png#source"
            out = audit(record, None)
            out["demo_only"] = True
        else:
            record = json.loads(opt.manifest.read_text(encoding="utf-8-sig"))
            out = audit(record, opt.manifest.resolve().parent)
        print(json.dumps(out, ensure_ascii=False, indent=2))
    except (ValueError, OSError, RuntimeError) as error:
        p.error(str(error))


if __name__ == "__main__":
    main()
