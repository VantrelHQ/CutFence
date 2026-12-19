"""One-pass checks on a video and optional timed caption rectangles."""

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np

from .plan import unique


def caption_issues(path, width, height, count, margin):
    if path is None:
        return None
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, list) or not data:
        raise ValueError("Provide a non-empty caption array")
    mx, my = math.ceil(width * margin / 100), math.ceil(height * margin / 100)
    issues = []
    for i, cue in enumerate(data):
        if not isinstance(cue, dict) or set(cue) != {"start", "end", "box"}:
            raise ValueError(f"Bad caption {i}")
        box = cue["box"]
        if (
            not isinstance(box, list)
            or len(box) != 4
            or not all(type(v) is int for v in [*box, cue["start"], cue["end"]])
        ):
            raise ValueError("Expected integer bounds")
        x, y, w, h = box
        if w <= 0 or h <= 0 or not 0 <= cue["start"] < cue["end"] <= count:
            raise ValueError("Invalid caption size or timing")
        if x < mx or y < my or x + w > width - mx or y + h > height - my:
            issues.append(i)
    return issues


def scan(a):
    from .__main__ import decode, inspect, load_frame

    w, h, fps, pts = inspect(a.video)
    n = len(pts)
    unsafe = caption_issues(a.captions, w, h, n, a.margin)
    black, frozen = [], []
    dark = still = None
    previous = None
    with decode(a.video) as stream:
        for i in range(n):
            frame = load_frame(stream, h, w)
            is_dark = (
                np.count_nonzero(frame.max(axis=2) <= a.black_level) * 100 >= 99 * w * h
            )
            if is_dark:
                if dark is None:
                    dark = i
            elif dark is not None:
                if i - dark >= a.black_frames:
                    black.append([dark, i])
                dark = None
            same = (
                not is_dark and previous is not None and np.array_equal(previous, frame)
            )
            if same:
                if still is None:
                    still = i - 1
            elif still is not None:
                if i - still >= a.freeze_frames:
                    frozen.append([still, i])
                still = None
            previous = None if is_dark else frame
    if dark is not None and n - dark >= a.black_frames:
        black.append([dark, n])
    if still is not None and n - still >= a.freeze_frames:
        frozen.append([still, n])
    return {
        "schema": 1,
        "kind": "scan",
        "frames": n,
        "fps": str(fps),
        "width": w,
        "height": h,
        "black": black,
        "frozen": frozen,
        "unsafe_captions": unsafe,
        "settings": {
            "black_level": a.black_level,
            "black_frames": a.black_frames,
            "freeze_frames": a.freeze_frames,
            "margin": a.margin,
        },
        "verdict": "fail" if black or frozen or unsafe else "pass",
    }


def main():
    p = argparse.ArgumentParser(prog="cutfence scan", description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--captions", type=Path)
    p.add_argument("--margin", type=int, default=5)
    p.add_argument("--black-level", type=int, default=12)
    p.add_argument("--black-frames", type=int, default=2)
    p.add_argument("--freeze-frames", type=int, default=12)
    p.add_argument("--json", type=Path)
    a = p.parse_args(sys.argv[2:])
    if (
        not 0 <= a.margin < 50
        or not 0 <= a.black_level < 255
        or a.black_frames < 1
        or a.freeze_frames < 2
    ):
        p.error("Invalid scan thresholds")
    try:
        a.video = a.video.resolve()
        if (
            a.json
            and a.json.exists()
            and any(a.json.samefile(p) for p in (a.video, a.captions) if p)
        ):
            raise ValueError("Refusing to overwrite an input")
        r = scan(a)
        if a.json:
            a.json.write_text(json.dumps(r, indent=2) + "\n", encoding="utf8")
        print(json.dumps(r))
        return int(r["verdict"] == "fail")
    except (
        OSError,
        ValueError,
        KeyError,
        ZeroDivisionError,
        subprocess.SubprocessError,
    ) as e:
        print("cutfence scan:", e, file=sys.stderr)
        return 2
