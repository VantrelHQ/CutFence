# CutFence development

Use Python 3.10 or newer and FFmpeg 6+. Run python -m unittest discover -s tests -v.
Reproduce a reported bug with synthetic media first. Protect the exit code contract (0 pass, 1 regression, 2 invalid comparison). Keep intervals half-open. Avoid broadening tolerances to satisfy tests.
Do not include user media, local paths or private review reports in commits. Use examples/demo.py to refresh synthetic examples.
For a release, build a wheel and run the installed CLI outside the checkout. Record checks actually run and outstanding platform coverage.
