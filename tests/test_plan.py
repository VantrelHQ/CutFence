import json
import tempfile
import unittest
from pathlib import Path

from examples.demo import generate
from tests import test_cli

ALLOW = test_cli.ALLOW


class PlanTests(unittest.TestCase):
    cli = test_cli.Comparison.cli

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        generate(cls.root)

    def setUp(self):
        self.plan = self.root / "plan.json"
        self.rule = {
            "name": "title",
            "window": ALLOW,
            "min_pixels": 10,
            "min_frames": 24,
        }
        self.data = {
            "version": 1,
            "width": 480,
            "height": 270,
            "frames": 72,
            "fps": "24",
            "edits": [self.rule],
        }

    def run_plan(self, name, *args, code=0):
        self.plan.write_text(json.dumps(self.data), encoding="utf8")
        return self.cli(name, "--plan", str(self.plan), *args, code=code)

    def test_unchanged_rejected(self):
        r = self.run_plan("base", code=1)
        self.assertEqual(r["changed_frames"], 0)
        self.assertEqual(r["missing_edits"], ["title"])

    def test_expected_change(self):
        r = self.run_plan("clean")
        self.assertEqual(r["edits"][0]["observed_frames"], 24)

    def test_leak(self):
        self.assertEqual(self.run_plan("bug", code=1)["ranges"], [[34, 37]])

    def test_timing(self):
        self.data["fps"] = "30"
        self.run_plan("base", code=2)

    def test_bad_field(self):
        self.rule["min_pixel"] = 1
        self.run_plan("base", code=2)

    def test_too_many_frames(self):
        self.rule["min_frames"] = 25
        self.run_plan("base", code=2)

    def test_bool(self):
        self.rule["min_pixels"] = True
        self.run_plan("clean", code=2)

    def test_overlap(self):
        self.data["edits"].append(
            dict(self.rule, name="other", window="24:48@0,209,480,60")
        )
        self.run_plan("clean", code=2)

    def test_no_override(self):
        self.run_plan("bug", "--allow", "0:72", code=2)

    def test_no_overwrite(self):
        self.run_plan("clean", "--html", str(self.plan), code=2)
        self.assertEqual(json.loads(self.plan.read_text()), self.data)
