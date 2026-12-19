# Saturn • a procedural review fixture

[Demo report](review.html) · [Measured JSON](result.json) · [Static preview](preview.png)

The quick demo uses a **72-frame excerpt at 24 fps**. It finds the three-frame flash at 34–36. The steps below regenerate the **full 270-frame shot at 30 fps** with a separate edit plan. The timecodes differ intentionally.

This silent nine-second shot uses a sphere, a tilted annular plane, directional light, analytic intersections for shadows, procedural bands, a star field and an animated orthographic camera. It is an illustration, not an astronomical simulation. The renderer supersamples at 2560 × 1440 and emits 1280 × 720 at 30 fps. It uses Cinetic Studio 3 timing helpers. No stock footage, font files or model keys are bundled.

Install CutFence and Numba in a compatible Python environment with Pillow and NumPy. Install FFmpeg with libx264, and provide Cinetic Studio's scripts directory. The type treatment uses Georgia and Consolas locally when available, with DejaVu fallbacks. Different fonts and FFmpeg builds can affect pixels. Render the source once for both sides.

```sh
python -m pip install . numba
python showcase/saturn.py ../cinetic/skills/cinetic-studio/scripts Saturn.mp4
python showcase/prepare.py Saturn.mp4 render-out/saturn
cutfence scan Saturn.mp4
cutfence render-out/saturn/base.mkv render-out/saturn/change.mkv --plan showcase/plan.json --html review.html
```

Use new paths. Allow about 250 MB for the lossless intermediate files. A clean delivery should pass the single-video check. The comparison intentionally returns 1. It authorizes a gold underline for 82 frames and catches a pink outline on frames 207–209. Open review.html, drag the split, then switch to Difference to isolate the unexpected region. The original film stays untouched.
