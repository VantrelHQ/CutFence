import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ScanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.video = cls.root / "short.mkv"
        frames = b"".join(
            bytes([v]) * 120 * 90 * 3 for v in [35, 60, 0, 0, 70, 70, 70, 70, 90]
        )
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "rawvideo",
                "-s",
                "120x90",
                "-r",
                "24",
                "-pix_fmt",
                "rgb24",
                "-i",
                "pipe:0",
                "-c:v",
                "ffv1",
                str(cls.video),
            ],
            check=True,
            input=frames,
        )

    def scan(self, *args, code=1):
        p = subprocess.run(
            [sys.executable, "-m", "cutfence", "scan", str(self.video), *args],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(p.returncode, code, p.stderr)
        if code != 2:
            return json.loads(p.stdout)

    def test_runs(self):
        r = self.scan("--freeze-frames", "4")
        self.assertEqual(r["black"], [[2, 4]])
        self.assertEqual(r["frozen"], [[4, 8]])

    def test_longer(self):
        self.scan("--freeze-frames", "5", "--black-frames", "3", code=0)

    def test_invalid(self):
        self.scan("--freeze-frames", "1", code=2)

    def test_reports(self):
        path = self.root / "result.json"
        r = self.scan("--json", str(path))
        self.assertEqual(r, json.loads(path.read_text()))

    def test_protect(self):
        self.scan("--json", str(self.video), code=2)

    def test_caption(self):
        boxes = self.root / "boxes.json"
        boxes.write_text(
            json.dumps(
                [
                    {"start": 0, "end": 2, "box": [12, 9, 96, 72]},
                    {"start": 2, "end": 5, "box": [1, 3, 111, 85]},
                ]
            )
        )
        r = self.scan("--captions", str(boxes), "--margin", "10", "--black-frames", "3")
        self.assertEqual(r["unsafe_captions"], [1])

    def test_malformed(self):
        bad = self.root / "invalid.json"
        bad.write_text('[{"box":[1,2,-1,50],"start":1,"end":2}]')
        self.scan("--captions", str(bad), code=2)

    def test_mcp_scope(self):
        from cutfence.server import inside

        self.assertEqual(inside(self.root, "short.mkv"), self.video.resolve())
        for path in ["../short.mkv", str(self.video.resolve()), "ghost.mp4"]:
            with self.assertRaises(ValueError):
                inside(self.root, path)
