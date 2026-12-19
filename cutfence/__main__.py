"""Compare aligned SDR renders. Frame intervals are half-open."""

import argparse
import base64
import contextlib
import io
import itertools
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
from PIL import Image

from .plan import observe, parse_plan


def inspect(path):
    if not path.is_file():
        raise ValueError(f"Missing file: {path.name}")
    args = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,time_base,avg_frame_rate:frame=best_effort_timestamp",
        "-of",
        "json",
        str(path),
    ]
    meta = json.loads(subprocess.check_output(args))
    if not meta.get("streams") or not meta.get("frames"):
        raise ValueError("No readable video frames")
    v = meta["streams"][0]
    pts = [int(f["best_effort_timestamp"]) for f in meta["frames"]]
    if any(a >= b for a, b in itertools.pairwise(pts)):
        raise ValueError("Non-monotonic timestamps")
    unit = Fraction(v["time_base"])
    return (
        v["width"],
        v["height"],
        Fraction(v["avg_frame_rate"]),
        [(p - pts[0]) * unit for p in pts],
    )


@contextlib.contextmanager
def decode(path):
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-nostdin",
        "-noautorotate",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-fps_mode",
        "passthrough",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    proc = subprocess.Popen(args, stdout=subprocess.PIPE)
    try:
        yield proc.stdout
        if proc.stdout.read(1) or proc.wait() != 0:
            raise ValueError("Unexpected decoder output or failed decode")
    finally:
        proc.stdout.close()
        if proc.poll() is None:
            proc.kill()
        proc.wait()


def window(raw, w, h, count):
    times, sep, box = raw.partition("@")
    start, end = map(int, times.split(":"))
    x, y, bw, bh = map(int, box.split(",")) if sep else (0, 0, w, h)
    if not (
        0 <= start < end <= count and 0 <= x < x + bw <= w and 0 <= y < y + bh <= h
    ):
        raise ValueError("Invalid or out-of-bounds --allow: " + raw)
    return start, end, x, y, bw, bh


def load_frame(stream, h, w):
    data = stream.read(h * w * 3)
    if len(data) != h * w * 3:
        raise ValueError("Truncated video")
    return np.frombuffer(data, dtype=np.uint8).reshape(h, w, 3)


def thumbnail(arr):
    pic = Image.fromarray(arr)
    pic.thumbnail((640, 460))
    buf = io.BytesIO()
    pic.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def compare(a):
    w, h, rate, pts = inspect(a.base)
    w2, h2, rate2, pts2 = inspect(a.candidate)
    n = len(pts)
    if (w, h, rate, n) != (w2, h2, rate2, len(pts2)):
        raise ValueError("Different dimensions, average frame rates or frame counts")
    if any(abs(x - y) > Fraction(1, 1000) for x, y in zip(pts, pts2)):
        raise ValueError("Frame timestamps differ by more than 1 ms")
    rules = []
    if a.plan:
        masks, rules = parse_plan(a.plan, w, h, n, rate, window)
        a.allow = [rule["window"] for rule in rules]
    else:
        masks = [window(x, w, h, n) for x in a.allow]
    ranges = []
    peak = changed = ignored = 0
    worst = None
    pictures = []
    samples = []
    focus = masks[0][0] if masks else n // 2
    with decode(a.base) as left, decode(a.candidate) as right:
        for i in range(n):
            before = load_frame(left, h, w)
            after = load_frame(right, h, w)
            # Subtract after casting to avoid unsigned wraparound.
            diff = np.zeros((h, w), dtype=bool)
            for k in range(3):
                delta = np.subtract(before[:, :, k], after[:, :, k], dtype=np.int16)
                diff |= np.abs(delta) > a.threshold
            observe(rules, masks, i, diff)
            total = np.count_nonzero(diff)
            for start, end, x, y, bw, bh in masks:
                if start <= i < end:
                    diff[y : y + bh, x : x + bw] = False
            leaks = int(np.count_nonzero(diff))
            ignored += int(leaks < total)
            new_range = leaks > a.max_pixels and (not ranges or ranges[-1][1] != i)
            capture = new_range and len(samples) < 8
            if a.html and (capture or i == focus and not pictures or leaks > peak):
                heat = after // 5
                heat[diff] = [255, 65, 99]
                shot = {
                    "frame": i,
                    "seconds": round(float(pts[i]), 4),
                    "pixels": leaks,
                    "images": [thumbnail(v) for v in (before, after, heat)],
                }
                if capture:
                    samples.append(shot)
                if leaks > peak or not pictures:
                    pictures = [shot]
            if leaks > peak:
                peak, worst = leaks, i
            if leaks > a.max_pixels:
                changed += 1
                if ranges and ranges[-1][1] == i:
                    ranges[-1][1] += 1
                else:
                    ranges.append([i, i + 1])
    missing = [
        rule["name"] for rule in rules if rule["observed_frames"] < rule["min_frames"]
    ]
    return {
        "schema": 2 if rules else 1,
        **({"edits": rules, "missing_edits": missing} if rules else {}),
        "verdict": "fail" if changed or missing else "pass",
        "width": w,
        "height": h,
        "fps": str(rate),
        "frames": n,
        "threshold": a.threshold,
        "max_pixels": a.max_pixels,
        "allow": a.allow,
        "ignored_frames": ignored,
        "changed_frames": changed,
        "ranges": ranges,
        "peak_pixels": peak,
        "peak_frame": worst,
        "peak_seconds": round(float(pts[worst]), 6) if worst is not None else None,
    }, pictures + samples


def report(r, images):
    template = Path(__file__).with_name("panel.html").read_text(encoding="utf8")
    unique = {shot["frame"]: shot for shot in images}
    data = json.dumps(
        {"report": r, "shots": list(unique.values())}, allow_nan=False
    ).replace("<", r"\u003c")
    return template.replace("__DATA__", data)


def main():
    from . import __version__

    if sys.argv[1:2] == ["demo"]:
        from .demo import demo

        return demo(compare, report)
    if sys.argv[1:2] == ["scan"]:
        from .scan import main as scan_main

        return scan_main()
    p = argparse.ArgumentParser(
        prog="cutfence",
        description="Find unexpected changes between two aligned video renders.",
        epilog="Try cutfence demo for an offline example or cutfence scan --help for a single render.",
    )
    p.add_argument("--version", action="version", version=f"CutFence {__version__}")
    for name in ("base", "candidate"):
        p.add_argument(name, type=Path)
    p.add_argument(
        "--allow",
        action="append",
        default=[],
        metavar="START:END[@X,Y,W,H]",
        help="Allow an edit in this half-open interval. Repeat for more regions.",
    )
    p.add_argument(
        "--plan", type=Path, help="Require named changes from a JSON contract"
    )
    p.add_argument(
        "--threshold",
        type=int,
        default=0,
        help="Ignore channel deltas up to this value (0–255, default 0).",
    )
    p.add_argument(
        "--max-pixels",
        type=int,
        default=0,
        help="Tolerated changed pixels per frame outside allowed regions (default 0).",
    )
    for name in ("json", "html"):
        p.add_argument("--" + name, type=Path)
    a = p.parse_args()
    if a.plan and a.allow:
        p.error("--plan and --allow are mutually exclusive")
    if not 0 <= a.threshold <= 255 or a.max_pixels < 0:
        p.error("Invalid tolerances")
    try:
        a.base, a.candidate = a.base.resolve(), a.candidate.resolve()
        reserved = [a.base, a.candidate]
        if a.plan:
            reserved.append(a.plan.resolve())
        for out in (a.json, a.html):
            if out:
                if any(
                    out.resolve() == x
                    or (out.exists() and x.exists() and out.samefile(x))
                    for x in reserved
                ):
                    raise ValueError(
                        "Output paths must be distinct from inputs and each other"
                    )
                reserved.append(out.resolve())
        result, images = compare(a)
        if a.html:
            a.html.write_text(report(result, images), encoding="utf8")
        if a.json:
            a.json.write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")
        print(json.dumps(result))
        return int(result["verdict"] == "fail")
    except (
        ValueError,
        OSError,
        KeyError,
        ZeroDivisionError,
        subprocess.SubprocessError,
    ) as e:
        print("cutfence:", e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
