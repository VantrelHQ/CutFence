"""Reproduce a controlled visual regression without downloading any media."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

PLAN = {
    "version": 1,
    "width": 640,
    "height": 360,
    "frames": 72,
    "fps": "24",
    "edits": [
        {
            "name": "title-underline",
            "window": "12:60@34,234,120,12",
            "min_pixels": 200,
            "min_frames": 48,
        }
    ],
}


def clips(folder):
    base, revised = folder / "base.mkv", folder / "revised.mkv"
    filters = (
        "[0:v]format=rgb24,split=2[a][b];[a]format=gbrp[ref];"
        "[b]drawbox=x=40:y=238:w=110:h=3:color=0x75edbf:t=fill:enable='between(n,12,59)',"
        "drawbox=x=378:y=112:w=96:h=76:color=0xff4a66:t=4:enable='between(n,34,36)',format=gbrp[edit]"
    )
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-n",
        "-i",
        str(Path(__file__).with_name("orbit.mp4")),
        "-filter_complex",
        filters,
    ]
    for label, path in [("[ref]", base), ("[edit]", revised)]:
        args.extend(["-map", label, "-c:v", "ffv1", "-threads", "2", str(path)])
    subprocess.run(args, check=True)
    return base, revised


def demo(compare, report):
    parser = argparse.ArgumentParser(prog="cutfence demo", description=__doc__)
    parser.add_argument(
        "--out", type=Path, help="New directory for the HTML and JSON reports"
    )
    args = parser.parse_args(sys.argv[2:])
    try:
        if args.out and args.out.exists():
            parser.error("Output already exists. Select a new directory.")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            base, revised = clips(folder)
            plan = folder / "plan.json"
            plan.write_text(json.dumps(PLAN), encoding="utf-8")
            opts = argparse.Namespace(
                base=base,
                candidate=revised,
                plan=plan,
                html=True,
                allow=[],
                threshold=0,
                max_pixels=0,
            )
            result, pictures = compare(opts)
            if (
                result["ranges"] != [[34, 37]]
                or result["missing_edits"]
                or result["edits"][0]["observed_frames"] != 48
            ):
                raise ValueError(
                    "Unexpected comparison result. Check FFmpeg and the bundled fixture."
                )
            if args.out:
                dest = args.out
                dest.mkdir(parents=True)
            else:
                dest = Path("cutfence-demo")
                if dest.exists():
                    dest = Path(tempfile.mkdtemp(prefix="cutfence-demo-", dir="."))
                else:
                    dest.mkdir()
            (dest / "review.html").write_text(
                report(result, pictures), encoding="utf-8"
            )
            (dest / "result.json").write_text(
                json.dumps(result, indent=2) + "\n", encoding="utf-8"
            )
        print(
            "Demo passed. Approved underline: 48 frames. Unexpected box: frames 34-36."
        )
        print("Open", (dest / "review.html").resolve().as_uri())
        return 0
    except (
        OSError,
        ValueError,
        KeyError,
        ZeroDivisionError,
        subprocess.SubprocessError,
    ) as error:
        print("cutfence demo:", error, file=sys.stderr)
        return 2
