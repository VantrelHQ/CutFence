import json
import unittest
from argparse import Namespace
from contextlib import nullcontext
from fractions import Fraction
from io import BytesIO
from unittest.mock import patch

import numpy as np

from cutfence import __main__ as cli


class ReportPortability(unittest.TestCase):
    def test_numpy_integer_pixel_counts(self):
        opts = Namespace(
            base="before",
            candidate="after",
            plan=None,
            allow=[],
            threshold=0,
            max_pixels=0,
            html=True,
        )
        streams = [nullcontext(BytesIO(data)) for data in (bytes(3), bytes([1, 0, 0]))]
        count = np.count_nonzero
        with (
            patch.object(
                cli, "inspect", return_value=(1, 1, Fraction(24), [Fraction(0)])
            ),
            patch.object(cli, "decode", side_effect=streams),
            patch.object(np, "count_nonzero", side_effect=lambda a: np.int64(count(a))),
        ):
            result, images = cli.compare(opts)
        self.assertEqual(json.loads(json.dumps(result))["peak_pixels"], 1)
        self.assertIn("data:image/png", cli.report(result, images))
