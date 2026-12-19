# Changelog

## 0.4.0

- Run `cutfence demo` to reproduce a three-frame regression offline with a packaged Saturn clip. `cutfence --version` reports the installed version.
- Drag directly on the frame to compare renders. The keyboard slider remains available.
- Add an installation guide, recorded walkthrough, submission forms and smoke checks for wheel contents.
- Keep existing comparison and scan schemas and exit codes unchanged.

## 0.3.0 — local release candidate

- Inspect peak and range starts in a self-contained split view.
- Scan black frames, exact holds and supplied caption rectangles.
- Add an optional local read-only MCP server, a Codex skill and a Linux composite action.
- Reproduce the Saturn showcase with an original procedural renderer and a controlled regression.

## 0.2.0 — local release candidate

- Require pixel changes over a minimum number of frames with a checked JSON plan.
- Detect unchanged submissions, mismatched geometry and unmet edits. Show observed counts in HTML and JSON.
- Include independent Cinetic Studio and HyperFrames fixtures using one shared plan. Existing --allow comparisons retain schema 1.

## 0.1.0 — local release candidate

- Compare decoded frames against repeatable time and rectangle allowances.
- Reject incompatible video dimensions, rates, frame counts and relative timestamps.
- Print schema 1 JSON and generate a self-contained HTML report with a timeline and peak thumbnails.
- Include a synthetic caption change and a three-frame visual regression fixture.
