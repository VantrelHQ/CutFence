"""Inject a controlled underline and a separate regression in lossless copies."""

import subprocess
import sys
from pathlib import Path

out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
filters = (
    "[0:v]format=rgb24,split=2[a][b];[a]format=gbrp[ref];"
    "[b]drawbox=x=80:y=478:w=220:h=4:color=0xe8c98c:t=fill:enable='between(n,188,269)',"
    "drawbox=x=768:y=224:w=160:h=120:color=0xff4a66:t=5:enable='between(n,207,209)',format=gbrp[edit]"
)
args = ["ffmpeg", "-v", "error", "-n", "-i", sys.argv[1], "-filter_complex", filters]
for label, name in [("[ref]", "base.mkv"), ("[edit]", "change.mkv")]:
    args += ["-map", label, "-c:v", "ffv1", "-threads", "2", str(out / name)]
subprocess.run(args, check=True)
