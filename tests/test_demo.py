import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DemoTests(unittest.TestCase):
    def invoke(self, cwd, *args):
        return subprocess.run(
            [sys.executable, "-m", "cutfence", "demo", "--out", str(cwd), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_demo_detects_expected_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "my review"
            result = self.invoke(out)
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = json.loads((out / "result.json").read_text())
            self.assertEqual(summary["verdict"], "fail")
            self.assertEqual(summary["ranges"], [[34, 37]])
            self.assertEqual(summary["missing_edits"], [])
            self.assertEqual(summary["edits"][0]["observed_frames"], 48)
            self.assertIn(
                "data:image/png", (out / "review.html").read_text(encoding="utf-8")
            )
            self.assertEqual(
                sorted(p.name for p in out.iterdir()), ["result.json", "review.html"]
            )

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "review.html").write_text("keep")
            result = self.invoke(out)
            self.assertEqual(result.returncode, 2)
            self.assertIn("already exists", result.stderr)
            self.assertEqual((out / "review.html").read_text(), "keep")

    def test_version(self):
        result = subprocess.run(
            [sys.executable, "-m", "cutfence", "--version"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertRegex(result.stdout, r"CutFence \d+\.\d+\.\d+")
