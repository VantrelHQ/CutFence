---
name: cutfence
description: Check local video renders for unintended edits, missing changes, black frames, frozen frames or unsafe caption bounds. Use for video regression review and delivery QA.
---

# CutFence review

Use trusted local clips. Keep reports containing private frames local. Confirm the baseline and requested changes before setting any allowances. Prefer the installed CutFence CLI or the read-only compare_renders and scan_render tools when available.

For a synthetic check of the installation run `cutfence demo`. Its deliberately failing report makes the demo command succeed. Keep the demo separate from user footage.

1. For a single delivery, run `cutfence scan clip.mp4`. Add `--captions boxes.json --margin 5` only with actual caption layout data. A null caption result means skipped. Exact holds and fades may be intentional.
2. For aligned revisions use `cutfence base.mp4 revised.mp4 --plan plan.json --html review.html`. Use a fresh report path. Plan version 1 includes width, height, frames, fps as a string and edits. Each edit has name, window such as 12:36@0,256,256,104, min_pixels and min_frames. Never derive allowed regions from the failing diff.
3. Read the exit code. Zero means within the requested checks, one means findings, two means invalid comparison. Report half-open intervals as inclusive frame numbers by subtracting one from each end. Inspect the peak and both sides of each affected range. A required visual change does not establish text accuracy.
4. Keep thresholds fixed until a clean control demonstrates codec noise. If geometry or timing differs, request equivalent renders. Never publish or replace the baseline as a side effect of review.
