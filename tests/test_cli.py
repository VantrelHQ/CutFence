import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from examples.demo import generate, render

ROOT = Path(__file__).resolve().parents[1]
ALLOW = "24:48@0,210,480,60"


class Comparison(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        generate(cls.root)

    def cli(self, name, *args, code=0):
        dest = self.root / "result.json"
        dest.unlink(missing_ok=True)
        p = subprocess.run(
            [
                sys.executable,
                "-m",
                "cutfence",
                str(self.root / "base.mkv"),
                str(self.root / (name + ".mkv")),
                "--json",
                str(dest),
                *args,
            ],
            check=False,
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(p.returncode, code, p.stderr + p.stdout)
        if code == 2:
            self.assertFalse(dest.exists())
            return
        return json.loads(dest.read_text(encoding="utf8"))

    def test_identical(self):
        self.assertEqual(self.cli("base")["changed_frames"], 0)

    def test_edit(self):
        self.assertEqual(self.cli("clean", "--allow", ALLOW)["ignored_frames"], 24)

    def test_spatial_leak(self):
        page = self.root / "out.html"
        r = self.cli("bug", "--allow", ALLOW, "--html", str(page), code=1)
        self.assertEqual(r["ranges"], [[34, 37]])
        self.assertEqual(r["peak_pixels"], 96 * 56)
        self.assertIn("data:image/png;base64,", page.read_text(encoding="utf8"))

    def test_boundaries(self):
        self.assertEqual(
            self.cli("clean", "--allow", "25:47", code=1)["ranges"],
            [[24, 25], [47, 48]],
        )

    def test_union(self):
        self.cli("bug", "--allow", ALLOW, "--allow", "34:37@308,60,96,56")

    def test_bad_mask(self):
        self.cli("clean", "--allow", "1:3@470,10,20,20", code=2)

    def test_bad_time(self):
        self.cli("clean", "--allow", "20:19", code=2)

    def test_missing(self):
        self.cli("missing", code=2)

    def test_rate(self):
        render(self.root / "other.mkv", False, False, 30)
        self.cli("other", code=2)

    def test_tolerance(self):
        self.cli("bug", "--allow", ALLOW, "--max-pixels", "5376")

    def test_collision(self):
        self.cli("base", "--html", str(self.root / "base.mkv"), code=2)

    def test_bad_threshold(self):
        self.cli("base", "--threshold", "-1", code=2)

    def test_exact_rgb_boundary(self):
        self.cli("bug", "--threshold", "255")
        self.cli("bug", "--threshold", "230", code=1)

    def test_timebase_mismatch(self):
        # Keep endpoints and frame count, shift one timestamp by 10 ms.
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(self.root / "base.mkv"),
                "-vf",
                "settb=1/1000,setpts=PTS+10*eq(N\\,30)",
                "-enc_time_base",
                "1:1000",
                "-fps_mode",
                "passthrough",
                "-c:v",
                "ffv1",
                str(self.root / "shift.mkv"),
            ],
            check=True,
        )
        self.cli("shift", code=2)

    def test_report_collision(self):
        self.cli("base", "--html", str(self.root / "result.json"), code=2)

    def test_case_of_unreadable_input(self):
        (self.root / "empty.mkv").write_bytes(b"")
        self.cli("empty", code=2)
