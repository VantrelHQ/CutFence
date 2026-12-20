# CutFence · Visual regression testing for video edits

**Change the title. Catch the three-frame glitch.** CutFence checks that an edit happened where you asked and flags unexpected changes elsewhere. Compare aligned renders locally or in CI.

[**Try the interactive demo →**](https://vantrelhq.github.io/CutFence/) · [Run locally](#run-the-demo) · [Guide](docs/guide.md) · [GitHub Actions & MCP](integrations/TOOLS.md) · [MIT](LICENSE)

[![Drag the divider across Saturn to reveal the unintended pink box.](docs/assets/review.gif)](https://vantrelhq.github.io/CutFence/)

The underline appears for all 48 required frames. A pink box also flashes over Saturn for **125 ms** (frames 34–36). CutFence flags the box and accepts the underline. [Inspect JSON](showcase/result.json) or [download the offline report](https://github.com/VantrelHQ/CutFence/releases/download/v0.4.0/CutFence-review.html).

## Run the demo

You need Python 3.10+ and FFmpeg 6+ with `ffprobe` on your PATH. In an activated virtual environment, install the [v0.4.0 release](https://github.com/VantrelHQ/CutFence/releases/tag/v0.4.0) and run

```sh
python -m pip install https://github.com/VantrelHQ/CutFence/releases/download/v0.4.0/cutfence-0.4.0-py3-none-any.whl
cutfence demo
```

Open the file URL printed by the command. The demo creates two temporary lossless renders from the bundled clip, checks the expected mistake and keeps just the reports. **The demo exits 0 when it catches the planted mistake.** The report itself correctly says `fail`. No account, model key or media download is required after installation.

## Check your own work

```sh
cutfence before.mkv after.mkv --allow "24:48@0,210,480,60" --html review.html --json result.json
```

Only the 480 × 60 rectangle at (0, 210) may change on frames 24 through 47. The rest of the picture stays under review, even during those frames. For reliable comparisons, start with lossless exports at the same resolution, frame rate and duration.

| What you want to check | How to do it |
| --- | --- |
| Did the editor actually change the title? | [Require a change](docs/guide.md) with a minimum area and frame count. |
| Did a render freeze, go black or put captions outside the safe area? | [Scan one clip](integrations/TOOLS.md) and optionally provide caption boxes. |
| Can a coding agent verify its own render? | Use the [Codex skill](skills/cutfence/SKILL.md) or [read-only MCP tools](integrations/TOOLS.md). |
| Can I use a different renderer? | Try the [Cinetic and HyperFrames examples](integrations/README.md) or any aligned pair of local renders. |
| How was Saturn made? | [Rebuild the procedural animation](showcase/README.md). |

### For a render pipeline

| Exit | Meaning | Next step |
| --- | --- | --- |
| 0 | All enabled checks passed | Continue the job. |
| 1 | Unexpected pixels, missing edit or scan finding | Inspect the report. |
| 2 | Invalid input, timing mismatch or tool failure | Fix the inputs before judging the edit. |

Pixels can prove that a title changed. They cannot tell you whether it was spelled correctly. CutFence checks the first video stream and leaves audio, meaning and artistic judgment to the reviewer. HTML reports embed images, so keep private footage and its reports together.

## Help improve CutFence

A particularly useful contribution is a tiny render that fools the checker. A caption with a soft shadow, a deliberate freeze or a variable-rate clip makes a good test. [See how to reproduce a case](CONTRIBUTING.md) without sharing client footage.

[CLI guide](docs/guide.md) · [Release notes](CHANGELOG.md) · [Security](SECURITY.md) · [Media provenance](docs/assets/README.md)
