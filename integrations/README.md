# Test a renderer with CutFence

These are optional, local adapters for two open-source renderers. They use independent implementations of one synthetic animation and share a single [plan](plan.json). Compare versions rendered by the **same** engine. Installing CutFence alone never installs or launches either renderer.

Start at the repository root in an environment with `python -m pip install .`, Pillow 10.1+ and FFmpeg 6+ on PATH. Use a fresh output directory for each run. The scripts generate silent MP4 files and do not require a model API. Downloading dependencies may need network access.

## Cinetic Studio 3.0.0

Obtain [Cinetic](https://github.com/Leonxlnx/cinetic/tree/v3.0.0/skills/cinetic-studio) and set the scripts argument to the directory containing stage.py. The Python adapter calls stage.travel and stage.render. Only point it at trusted code.

```sh
python integrations/render.py cinetic render-out/cinetic --scripts ../cinetic/skills/cinetic-studio/scripts
python integrations/verify.py render-out/cinetic
```

## HyperFrames 0.10.46

Install the [HyperFrames CLI](https://github.com/heygen-com/hyperframes) with Node 22.19+ in a separate tools directory. Run `npm install --prefix ../hf-tools --no-audit --no-fund hyperframes@0.10.46` from the checkout. The renderer may cache a browser at first use. The adapter requests that telemetry be disabled for its child process.

```sh
python integrations/render.py hyperframes render-out/hyperframes --cli ../hf-tools/node_modules/.bin/hyperframes
python integrations/verify.py render-out/hyperframes
```

On Windows use the executable ending in `.cmd`. The template is [orbit.html](orbit.html). Its timeline is seekable and the renderer uses one software capture worker. Keep the fixture on a trusted local machine.

## Expected results

| Comparison | Expected exit | What happened |
| --- | --- | --- |
| base → clean | 0 | COAST became BOOST on frames 12 through 35 |
| base → base | 1 | No revised label appeared |
| base → bug | 1 | A second element flashed outside the label on frames 20 through 22 |

The verification script exits 0 when all three outcomes are correct. It writes one HTML and JSON report per case plus result.json. The two intentional rejections are assertions about the checker. Reports can include embedded frames.

## Plan format

Plan version 1 requires the exact dimensions, frame count and rational frame rate (string such as "30000/1001"). Each edit needs a unique name, a window in the same format as --allow, a positive min_pixels and a positive min_frames. A qualifying frame has at least min_pixels pixels over the RGB threshold inside the window. Qualifying frames need not be consecutive. The encoder may spread small pixel differences beyond text, so the example includes padding. No pixels outside the windows are permitted by default.

Overlapping windows are rejected when they intersect in both space and time. Unknown keys and duplicate keys are errors. Keep the plan and tolerances under separate review. A region can still contain an incorrect replacement that meets the pixel count.

Tested locally on Windows with Python 3.10, Cinetic Studio 3.0.0 and HyperFrames CLI 0.10.46. No upstream endorsement or integration by either maintainer is implied.
