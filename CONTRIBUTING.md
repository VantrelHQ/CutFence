# Contributing to CutFence

A good first issue is a small example where the tool and a human editor disagree. A minimal fixture is often as useful as a patch.

## Reproduce the problem

1. Run `cutfence --version`, `python --version` and `ffmpeg -version`. Record your OS and the FFmpeg version line.
2. Start from [the generated clips](examples/demo.py) or a short clip you can share. A solid color and a moving rectangle are usually enough.
3. Include the command, expected frame range and observed JSON. Frame 0 is the first frame. The interval [34, 37) contains 34, 35 and 36.
4. Remove private names, paths and footage. Reports contain images. For sensitive problems see [security reporting](SECURITY.md).

## Work on a change

Follow [the setup guide](docs/guide.md) and activate your environment. From the repository root run

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
python -m cutfence demo
```

For changes to the optional MCP integration, install a regular wheel with the mcp extra and follow [the round-trip check](integrations/TOOLS.md). For packaging changes, build the wheel and run the installed command outside your checkout.

### Where to start

| Change | Source | Check |
| --- | --- | --- |
| Frame comparison | [CLI](cutfence/__main__.py) | [CLI fixtures](tests/test_cli.py) |
| Required edits | [Plan reader](cutfence/plan.py) | [Contract tests](tests/test_plan.py) |
| Black frames, freezes, caption bounds | [Scanner](cutfence/scan.py) | [Scan tests](tests/test_scan.py) |
| Report interaction | [Panel](cutfence/panel.html) | Try the mouse, keyboard and a phone-size viewport |
| First-run demo | [Demo](cutfence/demo.py) | [Demo tests](tests/test_demo.py) |

### Before opening a pull request

Add a failing example for a bug, then demonstrate the fix with the same thresholds. Test a clean control. Keep the 0/1/2 exit code contract and document schema changes. Mention platforms you could not verify. Keep changes focused and use the [pull request checklist](.github/PULL_REQUEST_TEMPLATE.md).

Discuss behavior with respect for the person reporting it. Separate renderer differences from CutFence defects and credit the people who supplied the reproducer.
