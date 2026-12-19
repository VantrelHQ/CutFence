"""Entry point for the composite action. All input paths are workspace-relative."""

import json
import os
import subprocess
import sys
from pathlib import Path


def main():
    root = Path(os.environ["GITHUB_WORKSPACE"]).resolve()
    out = Path(sys.argv[1]).resolve()

    def path(key):
        value = os.environ.get("CF_" + key, "")
        if not value:
            return None
        name = Path(value)
        full = (root / name).resolve(strict=True)
        if name.anchor or not full.is_relative_to(root) or not full.is_file():
            raise ValueError("Invalid input " + key)
        return str(full)

    candidate, base, plan, captions = map(
        path, ("CANDIDATE", "REFERENCE", "PLAN", "CAPTIONS")
    )
    if not candidate or (plan and not base) or (captions and base):
        raise ValueError("Supply a candidate and choose a single mode")
    report = out / "result.json"
    page = out / "review.html"
    cmd = [sys.executable, "-I", "-m", "cutfence"]
    if base:
        cmd.extend([base, candidate, "--html", str(page)])
        if plan:
            cmd.extend(["--plan", plan])
    else:
        cmd.extend(["scan", candidate])
        if captions:
            cmd.extend(["--captions", captions])
    run = subprocess.run([*cmd, "--json", str(report)], check=False)
    if run.returncode not in (0, 1) or not report.is_file():
        return 2
    data = json.loads(report.read_text(encoding="utf8"))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf8") as f:
        print("verdict=" + data["verdict"], file=f)
        print("report=" + str(report), file=f)
        if base:
            print("html=" + str(page), file=f)
    return run.returncode


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        print(f"Invalid action configuration: {error}", file=sys.stderr)
        sys.exit(2)
