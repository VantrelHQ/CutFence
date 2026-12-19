"""Procedural Saturn study. Python, numpy, numba, Pillow, FFmpeg and Cinetic Studio 3.
Run: python saturn.py PATH_TO_CINETIC_SCRIPTS OUT.mp4 [--proof]
"""

import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from numba import get_num_threads, njit, prange, set_num_threads
from PIL import Image, ImageDraw, ImageFont

W, H = 2560, 1440


@njit
def ring(r, bands):
    if r < 1.17 or r > 2.31:
        return 0.0
    a = bands[int(r * 10000)]
    if r < 1.51:
        return 0.22 * a
    if r < 1.945:
        return 0.86 * a
    if r < 2.025:
        return 0.065 * a
    if r < 2.255:
        return (0.11 if 2.19 < r < 2.205 else 0.66) * a
    return 0.43 * a if 2.29 < r < 2.299 else 0.0


@njit(parallel=True, fastmath=True)
def shade(bg, bands, atmo, rad, cx, cy, angle, tilt, time):
    frame = np.empty((H, W, 3), np.uint8)
    co, si = math.cos(angle), math.sin(angle)
    c, s = math.cos(tilt), math.sin(tilt)
    lx, ly, lz = -0.884, -0.42, 0.206
    for j in prange(H):
        for i in range(W):
            u, v = (i * 0.5 - cx) / rad, (j * 0.5 - cy) / rad
            x, y = u * co - v * si, u * si + v * co
            rr = x * x + y * y
            bx = (i // 2 + int(9 * time)) % bg.shape[1]
            red, green, blue = (
                float(bg[j // 2, bx, 0]),
                float(bg[j // 2, bx, 1]),
                float(bg[j // 2, bx, 2]),
            )
            z = -100.0
            if rr < 1:
                z = math.sqrt(1 - rr)
                latitude = y * c + z * s
                lon = math.atan2(x, z) + time * 0.14
                flow = 0.003 * math.sin(17 * latitude + lon * 6) + 0.0015 * math.sin(
                    120 * latitude - 3 * lon
                )
                f = atmo[int((latitude + 1.02 + flow) * 6000)]
                dot = lx * x + ly * y + lz * z
                light = max(0.0, dot + 0.06) ** 0.64
                d = -latitude / (ly * c + lz * s)
                if d > 0:
                    reach = math.sqrt(
                        (x + d * lx) ** 2 + (y + d * ly) ** 2 + (z + d * lz) ** 2
                    )
                    light *= 1 - 0.88 * min(1.0, ring(reach, bands))
                rim = math.exp(-z * 8) * max(0.0, dot + 0.3)
                sky = (1 - z) ** 3
                red = 5 + sky * 9 + (213 + f * 62) * light + rim * 82
                green = 10 + sky * 18 + (161 + f * 76) * light + rim * 119
                blue = (
                    22
                    + sky * 23
                    + (105 + f * 86 + latitude**4 * 65) * light
                    + rim * 198
                )
            else:
                glow = math.exp(-min(40.0, (rr - 1) * 21)) * max(
                    0.0, x * lx + y * ly + 0.2
                )
                red += glow * 57
                green += glow * 77
                blue += glow * 112
            rz = -y * c / s
            r = math.sqrt(x * x + (y / s) ** 2)
            if rz > z and 1.17 < r < 2.31:
                a = min(0.99, ring(r, bands))
                along = x * lx + y * ly + rz * lz
                shadow = (r * r - along * along) if along < 0 else 2.0
                intensity = (0.09 + 0.91 * max(0.0, min(1.0, (shadow - 0.94) * 9))) * (
                    1.07 - 0.14 * x
                )
                red = red * (1 - a) + a * (11 + 206 * intensity)
                green = green * (1 - a) + a * (15 + 173 * intensity)
                blue = blue * (1 - a) + a * (24 + 136 * intensity)
            edge = (
                1
                - 0.23 * ((i * 0.5 - 640) / 710) ** 2
                - 0.15 * ((j * 0.5 - 360) / 400) ** 2
            )
            frame[j, i, 0] = min(255, red * edge)
            frame[j, i, 1] = min(255, green * edge)
            frame[j, i, 2] = min(255, blue * edge)
    return frame


def textures():
    rng = np.random.default_rng(2026)
    size = 26000
    axis = np.arange(size)

    def noise(n):
        return np.interp(axis, np.linspace(0, size, n), rng.standard_normal(n))

    bands = np.clip(
        0.87
        + 0.09 * noise(36)
        + 0.1 * noise(230)
        + 0.12 * noise(860)
        + 0.07 * noise(2500),
        0.28,
        1.3,
    )
    atmo = 0.28 * noise(48) + 0.17 * noise(127) + 0.08 * noise(380) + 0.04 * noise(1120)
    y, x = np.mgrid[:720, :1400]
    sky = rng.normal(0, 0.8, (720, 1400))
    for scale, amp in [(14, 1.4), (50, 0.7), (130, 0.4)]:
        sky += (
            np.asarray(
                Image.fromarray(rng.normal(size=(scale, scale * 2)).astype("f")).resize(
                    (1400, 720), Image.Resampling.BICUBIC
                )
            )
            * amp
        )
    mist = np.exp(-(((y + 0.47 * x - 681) / 135) ** 2)) * (sky + 4)
    bg = np.stack(
        [6 + sky * 0.6 + mist, 12 + sky + mist * 1.5, 26 + sky + mist * 2.7], axis=2
    )
    for _ in range(3100):
        i, j = rng.integers(6, 1394), rng.integers(6, 714)
        strength = 12 + rng.random() ** 7 * 202
        patch = np.arange(-5, 6) ** 2
        dist = patch[:, None] + patch[None, :]
        falloff = np.exp(-dist / (0.3 + 0.7 * strength / 220)) + 0.09 * np.exp(
            -dist / 9
        )
        bg[j - 5 : j + 6, i - 5 : i + 6] += (
            falloff[:, :, None] * strength * np.array([0.88, 0.96, 1.0])
        )
    return np.clip(bg, 0, 255).astype("uint8"), bands, atmo


def lettering(draw, word, font, x, y, gap, color):
    for char in word:
        draw.text((x, y), char, font=font, fill=color, anchor="ls")
        x += font.getlength(char) + gap


def main():
    sys.path.insert(0, str(Path(sys.argv[1]).resolve()))
    from stage import arrive, travel

    set_num_threads(min(3, get_num_threads()))
    data = textures()

    def font(names, size):
        for name in names:
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                pass
        raise RuntimeError("Install DejaVu fonts")

    big = font(["georgia.ttf", "DejaVuSerif.ttf"], 78)
    small = font(["consola.ttf", "DejaVuSansMono.ttf"], 15)
    target = Path(sys.argv[2])
    proof = "--proof" in sys.argv
    if not proof:
        proc = subprocess.Popen(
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
                "1280x720",
                "-r",
                "30",
                "-i",
                "-",
                "-c:v",
                "libx264",
                "-threads",
                "3",
                "-preset",
                "veryfast",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(target),
            ],
            stdin=subprocess.PIPE,
        )
    for i in [0, 60, 120, 190, 268] if proof else range(270):
        t = i / 30
        p = travel(t, -1, 7, 1.65)
        rad = 187 + 481 * (1 - p) + 14 * math.cos(t * 0.32)
        sky = np.asarray(
            Image.fromarray(data[0]).transform(
                (1400, 720),
                Image.Transform.AFFINE,
                (1, 0, 9 * t - int(9 * t), 0, 1, 0),
                Image.Resampling.BILINEAR,
            )
        )
        pic = Image.fromarray(
            shade(
                sky,
                *data[1:],
                rad,
                918 - 423 * (1 - p),
                322 + 243 * (1 - p),
                0.78 - 0.48 * p - 0.008 * t,
                0.13 + 0.24 * p + 0.009 * t,
                t,
            )
        ).resize((1280, 720), Image.Resampling.LANCZOS)
        layer = Image.new("RGBA", pic.size)
        draw = ImageDraw.Draw(layer)
        fade = travel(t, 3.8, 5.1)
        if fade:
            a = int(245 * fade)
            lettering(
                draw, "VI   /   THE RINGED WORLD", small, 78, 286, 2, (124, 224, 225, a)
            )
            draw.line(
                (78, 310, 78 + int(380 * arrive(t, 3.8, 6.6)), 310),
                fill=(160, 209, 221, int(a * 0.5)),
            )
            for k, ch in enumerate("SATURN"):
                q = travel(t, 4.0 + k * 0.105, 5.35 + k * 0.105)
                draw.text(
                    (74 + k * 69, int(403 + 27 * (1 - q))),
                    ch,
                    font=big,
                    anchor="ls",
                    fill=(255, 242, 217, int(252 * q)),
                )
            lettering(
                draw,
                "C U T F E N C E    /    O R B I T A L   S T U D Y",
                small,
                78,
                459,
                0,
                (188, 202, 223, int(215 * travel(t, 5.35, 6.4))),
            )
        pic.paste(layer, mask=layer.getchannel("A"))
        if proof:
            pic.resize((512, 288)).save(target.parent / f"f{i}.png")
        else:
            proc.stdin.write(pic.tobytes())
    if not proof:
        proc.stdin.close()
        sys.exit(proc.wait())


if __name__ == "__main__":
    main()
