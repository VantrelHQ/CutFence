"""Render synthetic baseline / caption / regression clips with a local renderer."""

import argparse
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path


def cinetic(root, mode, scripts):
    sys.path.insert(0, str(scripts.resolve()))
    import numpy as np
    import stage
    from PIL import Image, ImageDraw

    def scene(t, i):
        pic = Image.new("RGB", (640, 360), "#0d1832")
        d = ImageDraw.Draw(pic)
        d.text((36, 24), "TRAJECTORY   /   01", fill="#e3fcf4", size=16)
        for rx, ry in [(211, 76), (171, 58)]:
            d.ellipse(
                (320 - rx, 170 - ry, 320 + rx, 170 + ry), outline="#394a72", width=2
            )
        d.ellipse((276, 126, 364, 214), fill="#ffb751")
        a = stage.travel(t, 0, 2) * 2 * math.pi
        x, y = 320 + 211 * math.cos(a), 170 + 76 * math.sin(a)
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill="#67f2c4")
        d.text(
            (36, 285),
            "BOOST" if mode != "base" and 12 <= i < 36 else "COAST",
            fill="#67f2c4",
            size=28,
        )
        if mode == "bug" and 20 <= i < 23:
            d.rectangle((512, 80, 543, 111), fill="#ff4d73")
        return np.array(pic)

    stage.render(
        scene, str(root / (mode + ".mp4")), 2, width=640, height=360, fps=24, crf=0
    )


def hyperframes(root, mode, cli):
    page = root / mode
    page.mkdir()
    template = Path(__file__).with_name("orbit.html").read_text(encoding="utf8")
    (page / "index.html").write_text(
        template.replace('version="BASE"', f'version="{mode.upper()}"'), encoding="utf8"
    )
    subprocess.run(
        [
            cli,
            "render",
            str(page),
            "--output",
            str(root / (mode + ".mp4")),
            "--fps",
            "24",
            "--crf",
            "0",
            "--workers",
            "1",
            "--no-browser-gpu",
        ],
        check=True,
        env={**os.environ, "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1"},
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("engine", choices=["cinetic", "hyperframes"])
    p.add_argument("out", type=Path)
    p.add_argument("--scripts", type=Path)
    p.add_argument("--cli", default="hyperframes")
    a = p.parse_args()
    root = a.out.resolve()
    root.mkdir(parents=True, exist_ok=False)
    for mode in ("base", "clean", "bug"):
        if a.engine == "cinetic":
            if not a.scripts:
                p.error("Supply --scripts pointing to cinetic-studio/scripts")
            cinetic(root, mode, a.scripts)
        else:
            cli = shutil.which(a.cli)
            if not cli:
                p.error("HyperFrames CLI unavailable")
            hyperframes(root, mode, cli)
