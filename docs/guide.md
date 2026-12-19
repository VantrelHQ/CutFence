# CutFence field guide

[Overview](../README.md) · [Renderer examples](../integrations/README.md) · [Scan, MCP and CI](../integrations/TOOLS.md)

## Start from a checkout

Install Python 3.10 or later and FFmpeg 6 or later. Check both tools with `ffmpeg -version` and `ffprobe -version`. Extract the ZIP and open the directory containing pyproject.toml.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\cutfence.exe demo
```

### macOS or Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/cutfence demo
```

Below, activate the environment or substitute the full executable path. The demo uses a new folder named cutfence-demo or a unique sibling on repeat runs. Supply `--out new-folder` for a predictable destination. An existing explicit directory is refused.

## Choose a check

Run `cutfence scan clip.mp4` to look for black or repeated frames. For a strict comparison use `cutfence before.mkv after.mkv`. A planned edit gives you two choices.

### Permit a change

```sh
cutfence before.mkv after.mkv --allow "24:48@0,210,480,60" --html review.html
```

Frame numbers start at zero and the end is excluded. Count from the top left of the stored image. The four rectangle fields are x, y, width and height in pixels. Repeat --allow to combine regions. A bare interval such as `24:48` exempts the entire picture for those frames. An unchanged candidate passes an allowance.

### Require a change

Save this as plan.json for a 72-frame, 480 × 270 clip at 24 fps.

```json
{
  "version": 1,
  "width": 480,
  "height": 270,
  "frames": 72,
  "fps": "24",
  "edits": [
    {
      "name": "caption",
      "window": "24:48@0,210,480,60",
      "min_pixels": 10,
      "min_frames": 24
    }
  ]
}
```

Try it with the small generated [test clips](../examples/demo.py) from a checkout. Choose an unused directory.

```sh
python examples/demo.py demo-out
cutfence demo-out/base.mkv demo-out/clean.mkv --plan plan.json
cutfence demo-out/base.mkv demo-out/bug.mkv --plan plan.json --json result.json --html review.html
```

The first comparison passes. The second exits 1 with the unexpected range [34, 37). Comparing base to itself fails with a missing caption. A qualifying frame needs at least 10 changed pixels in the rectangle. All 24 requested frames must qualify here. In longer windows the qualifying frames need not be consecutive. Windows in a plan must be disjoint in time or space. Use --plan or --allow, never both.

## Interpret the evidence

- The RGB threshold defaults to 0. With `--threshold 8`, a pixel changes if at least one channel differs by more than 8. This applies both inside and outside required regions.
- The outside budget defaults to 0. With `--max-pixels 20`, a frame fails when more than 20 changed pixels remain outside the permitted area. Benchmark a clean re-render before relaxing thresholds.
- Schema 1 comparison output reports ranges, changed_frames and ignored_frames. A frame with a masked change and an unrelated mistake counts toward both. Peak ties select the first frame. Schema 2 adds edits and missing_edits for plans. Use verdict or the exit code to catch a missing edit even when changed_frames is zero.
- The HTML timeline covers the entire render. Drag directly over the image or use the keyboard slider. The gallery embeds reduced images for the peak and up to eight range starts. With no unexpected changes the preview uses the first edit start or the midpoint. Pixel measurements use full resolution.
- JSON output goes to stdout and optionally --json. Use new paths in existing directories. Comparison outputs can replace existing files. Check the current exit code before reading previous reports.

## When a comparison looks wrong

| Symptom | Check |
| --- | --- |
| Almost every pixel changes | Compare two unedited lossless renders. Fix fonts, seeds, renderer versions and color settings first. |
| A small halo surrounds text | Check the actual extent of the shadow or blur before deciding which rectangle to allow. |
| The comparison stops before the first frame | Match stored dimensions, average rate, frame count and relative presentation timestamps within 1 ms. |
| The demo cannot encode | Check FFV1 support in FFmpeg and that the installation includes ffprobe. |
| A freeze goes undetected | The scanner looks for identical non-black RGB frames. Noise and moving overlays break a run. |

Comparison uses RGB24 with autorotation disabled. It does not align cuts or evaluate alpha, HDR fidelity, aspect metadata or audio. Video frames stream through two decoders. Timestamp data and reported ranges grow with clip length. Only use trusted local media.
