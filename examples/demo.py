"""Generate three tiny lossless clips. Only FFmpeg and Pillow are required."""

import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def render(path, edit, glitch, fps=24):
    frames = bytearray()
    for i in range(72):
        pic = Image.new("RGB", (480, 270), "#101a34")
        d = ImageDraw.Draw(pic)
        for x in range(0, 480, 24):
            d.line((x, 0, x, 270), "#162445")
        d.text((24, 20), "ORBIT   /   01", fill="#b9c9e8", size=15)
        d.rounded_rectangle((24, 198, 455, 202), 2, fill="#314366")
        x = 32 + int(410 * i / 71)
        d.ellipse((x - 16, 106, x + 16, 138), fill="#87f3c6")
        d.rectangle((24, 198, x, 202), fill="#87f3c6")
        revised = edit and 24 <= i < 48
        d.text(
            (24, 218), "APPROACH" if revised else "IN TRANSIT", fill="#ffffff", size=21
        )
        if glitch and 34 <= i < 37:
            d.rectangle((308, 60, 403, 115), fill="#fa596d")
        frames.extend(pic.tobytes())
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "480x270",
            "-r",
            str(fps),
            "-i",
            "pipe:0",
            "-c:v",
            "ffv1",
            str(path),
        ],
        input=frames,
        check=True,
    )


def generate(root):
    root.mkdir(exist_ok=True, parents=True)
    for name in ("base", "clean", "bug"):
        render(root / (name + ".mkv"), name != "base", name == "bug")


if __name__ == "__main__":
    generate(Path(sys.argv[1] if len(sys.argv) > 1 else "demo-out"))
