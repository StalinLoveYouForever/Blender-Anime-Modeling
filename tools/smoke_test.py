"""Run the eight self-contained examples. No Blender, network or user assets."""
import json
import math
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = {
    "model": ["loft"],
    "hands": ["fit_palm"],
    "hair": ["hair_guide", "spring_chain"],
    "motion": ["pose_audit", "cloth_proxy"],
    "face": ["expression_mix", "seam_check"],
}


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def verify(name, result):
    # Some examples deliberately contain an error that the tool should find.
    if name == "loft":
        check(result["vertices"] == 72 and result["faces"] == 50, name)
    elif name == "fit_palm":
        check(math.isclose(result["fitted"]["length"], 57.6 * .968), name)
        check(math.isclose(result["fitted"]["root_projection"], 11.8 * .968), name)
    elif name == "hair_guide":
        check(result["reversed"] == [2] and result["turns"], name)
    elif name == "spring_chain":
        check(all(r["root_error"] < 1e-8 for r in result["frames"]), name)
        check(len(result["frames"]) == 42, name)
    elif name == "pose_audit":
        check(not result["ok"], name)
        check({x["reason"] for x in result["issues"]} ==
              {"hover", "drift", "penetration", "hits"}, name)
    elif name == "cloth_proxy":
        check(len(result["frames"]) == 31, name)
        check(all(r["pin_error"] == 0 and r["min_gap"] >= -1e-8
                  for r in result["frames"]), name)
    elif name == "expression_mix":
        check(result["wink"]["Blink.L"] == 1, name)
        check(result["speech"]["Blink.L"] == result["speech"]["Blink.R"] == 0, name)
    elif name == "seam_check":
        check(len(result["limits_exceeded"]) == 4, name)
    else:
        raise ValueError(name)


def main():
    count = 0
    for key, examples in EXAMPLES.items():
        folder = ROOT / ("blender-anime-" + key)
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        check(text.startswith("---\nname: " + folder.name + "\n"), folder.name)
        check((folder / "agents/openai.yaml").is_file(), folder.name)
        for ref in [folder / "SKILL.md", *(folder / "references").glob("*.md")]:
            for dest in re.findall(r"\]\(([^)]+)\)", ref.read_text(encoding="utf-8")):
                target = (ref.parent / dest).resolve()
                check(folder in target.parents and target.is_file(), dest)
        for name in examples:
            data = subprocess.check_output(
                [sys.executable, "-I", "-B", "-S", "-X", "utf8",
                 "scripts/" + name + ".py", "--demo"],
                cwd=folder, timeout=60)
            verify(name, json.loads(data))
            count += 1
            print("OK", folder.name, name)
    print("PASS", len(EXAMPLES), "skills,", count, "examples")


if __name__ == "__main__":
    main()
