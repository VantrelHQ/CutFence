# Asset provenance

The cover and demonstration use the project's own procedural [Saturn renderer](../../showcase/saturn.py). No downloaded imagery, font files, voices or audio tracks are bundled. The mark is an original vector drawing of two brackets and a cut line. The artwork and generated examples distributed in this repository share the project [MIT license](../../LICENSE).

The small [bundled clip](../../cutfence/orbit.mp4) comes from the silent render described in the [showcase guide](../../showcase/README.md). To regenerate it in a fresh checkout with a new output path, run

```sh
ffmpeg -ss 5.6 -i Saturn.mp4 -vf "fps=24,scale=640:360:flags=lanczos" -frames:v 72 -an -map_metadata -1 -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart orbit.mp4
```

The [animated walkthrough](review.gif) records the demo report in Chrome. It shows the comparison controls, not playback at the source frame rate. The [static screenshot](../../showcase/preview.png) is available if you prefer a still image. The overview cover illustrates the edit using an earlier camera angle. The [demo result](../../showcase/result.json) contains the exact measurements.
