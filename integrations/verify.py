"""Check three controlled outcomes using an installed CutFence CLI."""

import json
import subprocess
import sys
from pathlib import Path


def verify(root):
    plan = Path(__file__).with_name("plan.json")
    results = {}
    for name, file, expected in [
        ("clean", "clean", 0),
        ("missing", "base", 1),
        ("bug", "bug", 1),
    ]:
        cmd = [
            sys.executable,
            "-m",
            "cutfence",
            str(root / "base.mp4"),
            str(root / (file + ".mp4")),
            "--plan",
            str(plan),
            "--html",
            str(root / (name + ".html")),
            "--json",
            str(root / (name + ".json")),
        ]
        p = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if p.returncode != expected:
            raise RuntimeError(name + " failed verification: " + p.stdout + p.stderr)
        data = json.loads(p.stdout)
        ranges = [[20, 23]] if name == "bug" else []
        missing = ["flight-label"] if name == "missing" else []
        if (
            data["ranges"] != ranges
            or data["missing_edits"] != missing
            or data["edits"][0]["observed_frames"] != (0 if missing else 24)
        ):
            raise RuntimeError(f"Unexpected {name} report: {data}")
        results[name] = p.returncode
        print(name, data["verdict"], "flagged", ranges, "missing", missing)
    (root / "result.json").write_text(json.dumps(results), encoding="utf8")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
