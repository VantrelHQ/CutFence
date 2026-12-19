# Review a single export

Run `cutfence scan delivery.mp4 --json findings.json`. A finding exits 1. A bad input exits 2. Zero means the enabled checks found no issues.

- Black runs default to 2 or more consecutive frames with at least 99% of pixels at or below 12 in all decoded RGB channels. Set --black-frames and --black-level to adjust.
- A freeze is at least 12 identical consecutive non-black frames, including the first frame. Adjust --freeze-frames for deliberate holds. Noise or a changing overlay can conceal a freeze.
- Caption checks need actual timed layout boxes from the editor, one rectangle per cue or layout change. A missing sidecar yields null. No OCR is performed. Run `cutfence scan delivery.mp4 --captions boxes.json --margin 5`. The margin is an integer percentage on each edge. This checks stored pixel bounds, without accounting for rotation or a platform's interface. Unsafe indexes are zero-based. The end frame is exclusive.

Example boxes.json for a 1280 × 720 video

```json
[{"start":10,"end":48,"box":[100,560,1080,80]}]
```

# Local tools for Codex

Install the optional Python SDK in a virtual environment using `python -m pip install ".[mcp]"`. From that environment, register the server with `codex mcp add cutfence -- /absolute/path/to/cutfence-mcp --root /absolute/path/to/trusted-media`. Use the actual installed executable, including .exe on Windows. Set a dedicated root containing trusted local files. The server accepts relative paths to videos and JSON under this directory. The two tools return JSON without writing reports. Path checks are not a sandbox for FFmpeg. Use plain local renders and exclude untrusted files, playlists and credentials.

- scan_render takes video and optional captions.
- compare_renders takes reference, candidate and optional plan.

Generate the README fixtures and run `python integrations/smoke_mcp.py demo-out` with the installed wheel and SDK. The smoke test expects a rejected parent path. Copy the skills/cutfence directory into your Codex skills directory for review guidance. Use `codex mcp remove cutfence` to remove the registration.

# GitHub Actions

The included composite action targets Linux runners with Bash, Python 3.10+, venv, FFmpeg 6+ and ffprobe. Use a reviewed copy at .github/actions/cutfence or pin an external checkout by commit after publication. Run on trusted renders. The action installs from the action directory into a temporary virtual environment. Never run untrusted pull request code with elevated credentials.

```yaml
- name: Review rendered edits
  id: review
  uses: ./.github/actions/cutfence
  with:
    reference: renders/base.mp4
    candidate: renders/revised.mp4
    plan: review/plan.json
```

In this repository itself use `uses: ./`. For scan mode omit reference and plan and optionally supply captions. All input paths are relative to the workspace. Outputs are verdict, report and, in comparison mode, html. Reports remain local to the runner. Findings fail the step. Use a subsequent step with if: always() for private inspection. The action does not publish artifacts. The Python entry point was exercised locally. Hosted runner behavior remains to be verified.
