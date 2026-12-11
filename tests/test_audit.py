import json
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from run import audit


def row(key="A", events=1, trials=2):
    return {"stratum": key, "events": events, "trials": trials}


def example(name):
    return json.loads((ROOT / "examples" / (name + ".json")).read_bytes())


class RateAudit(unittest.TestCase):
    def test_reversal(self):
        out = audit(example("support-routing"))
        self.assertEqual(out["pooled"]["change"], "-27/50")
        self.assertEqual(out["common"]["within_change"], "1/10")
        self.assertTrue(out["common"]["reversal"])

    def test_constant_composition(self):
        c = audit(example("clinic-followup"))["common"]
        self.assertEqual(c["mix_change"], "0")
        self.assertEqual(c["within_change"], "1/10")

    def test_missing_stratum(self):
        out = audit(example("intake-change"))
        self.assertEqual(out["coverage"], {"before": "3/5", "after": "3/7"})
        self.assertEqual(out["only_after"], ["referral"])
        self.assertEqual(out["common"]["within_change"], "1/10")

    def test_no_overlap(self):
        out = audit({"before": [row()], "after": [row("B")]})
        self.assertIsNone(out["common"])
        self.assertEqual(out["coverage"]["before"], "0")

    def test_reject_invalid_counts_and_labels(self):
        for bad in [
            row(events=True),
            row(events=3),
            row(trials=0),
            row(" "),
            row(events=1.5),
            row(trials=10**12 + 1),
            dict(row(), tag="x"),
        ]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                audit({"before": [bad], "after": [row()]})
        with self.assertRaises(ValueError):
            audit({"before": [row(), row()], "after": [row()]})

    def test_decomposition_and_symmetry(self):
        rng = random.Random(102)
        for _ in range(100):

            def period():
                rows = []
                for key in "ABCD":
                    n = rng.randint(1, 500)
                    rows.append(row(key, rng.randint(0, n), n))
                return rows

            a, b = period(), period()
            c = audit({"before": a, "after": b})["common"]
            reverse = audit({"before": b, "after": a})["common"]
            self.assertEqual(c["residual"], "0")
            self.assertEqual(
                Fraction(c["within_change"]), -Fraction(reverse["within_change"])
            )
            self.assertEqual(
                sum(Fraction(s["mix_contribution"]) for s in c["strata"]),
                Fraction(c["mix_change"]),
            )

    def test_cli_bytes_and_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "input.json"

            def invoke(content):
                source.write_bytes(content)
                return subprocess.run(
                    [sys.executable, ROOT / "scripts/run.py", source],
                    capture_output=True,
                    check=False,
                )

            data = (ROOT / "examples/support-routing.json").read_bytes()
            a, b = invoke(data), invoke(data)
            self.assertEqual(a.returncode, 0)
            self.assertEqual(a.stdout, b.stdout)
            for malformed in [b'{"before":[],"before":[]}', b"\xff", b"x" * 1048577]:
                failed = invoke(malformed)
                self.assertEqual(failed.returncode, 2)
                self.assertIn("error", json.loads(failed.stderr))
                self.assertFalse(failed.stdout)
