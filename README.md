![CutFence — Video regression testing. Change the caption. Catch what else moved.](docs/assets/cover.png)

**CutFence checks that a video edit happened where you asked, and shows what changed everywhere else.** Run it locally or in CI. It compares aligned renders, returns JSON and builds an offline HTML report with a draggable split view.

[Quickstart](docs/guide.md) · [Download the interactive report](https://github.com/HesmII/CutFence/releases/download/v0.4.0/CutFence-review.html) · [GitHub Actions and MCP](integrations/TOOLS.md) · [Contributing](CONTRIBUTING.md) · [MIT](LICENSE)

## See it catch a three-frame mistake

An editor adds a mint underline to the title. A pink outline also flashes over Saturn for 125 milliseconds. Both changes happen at the same time. CutFence accepts the underline and flags frames **34–36**.

![Recorded CutFence report. The divider slides across Saturn. Difference view isolates the unwanted outline.](docs/assets/review.gif)

Open [showcase/review.html](showcase/review.html) from a local checkout to drag the divider yourself. GitHub displays the HTML source. The [JSON result](showcase/result.json) contains the same finding without embedded frames.

## Run the demo

You need Python 3.10+ and FFmpeg 6+ with `ffprobe` on your PATH. In an activated virtual environment, install the [v0.4.0 release](https://github.com/HesmII/CutFence/releases/tag/v0.4.0) and run

```sh
python -m pip install https://github.com/HesmII/CutFence/releases/download/v0.4.0/cutfence-0.4.0-py3-none-any.whl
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
