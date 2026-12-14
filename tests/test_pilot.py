import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

from rsi.common import SPLITS, config, digest, read, save
from rsi.data import disjoint, split
from rsi.evaluate import metrics, paired
from rsi.loop import run
from rsi.policy import key, loss, margin, sample, update, vote
from rsi.report import report
from rsi.verify import correct, parse, preference


class Data(unittest.TestCase):
    def setUp(self):
        self.c = config("configs/smoke.yaml")

    def test_repeat_and_independence(self):
        self.assertEqual(
            split(self.c, "test"),
            split(dict(self.c, sizes=dict(self.c["sizes"], train=55)), "test"),
        )
        self.assertNotEqual(
            split(self.c, "train"), split(dict(self.c, data_seed=1001), "train")
        )

    def test_disjoint(self):
        parts = {k: split(self.c, k) for k in SPLITS}
        disjoint(parts)
        self.assertFalse(set(map(key, parts["challenge"])) & set(map(key, parts["train"])))
        with self.assertRaises(ValueError):
            disjoint({"first": parts["train"], "second": parts["train"]})

    def test_exact_dataset_on_fixture_seed(self):
        c = dict(self.c, task="exact")
        parts = {k: split(c, k) for k in SPLITS}
        disjoint(parts)
        for name, rows in parts.items():
            for r in rows:
                a, b = r["a"], r["b"]
                y = {
                    "sum": a + b,
                    "difference": a - b,
                    "ratio": Fraction(a, b),
                    "product": a * b,
                    "affine_fraction": Fraction(a * 3 - b, 7),
                }[r["family"]]
                self.assertEqual(parse(r["answer"]), y)
                self.assertEqual(name == "challenge", r["family"] == "affine_fraction")

    def test_bad_config(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "config.yaml"
            for bad in ({"k": 1}, {"seeds": [1, 1]}, {"steps": 0}, {"lr": -1}, {"x": False}):
                save(f, self.c | bad)
                with self.assertRaises(ValueError):
                    config(f)

    def test_no_silent_fallback(self):
        with self.assertRaisesRegex(ValueError, "No LLM"):
            run(config("configs/main.yaml"), "unused")


class Scoring(unittest.TestCase):
    def test_fraction(self):
        self.assertTrue(correct("-1/4", "-0.25"))
        self.assertTrue(correct("+0.50", "1/2"))
        self.assertFalse(correct("0.33333333", "1/3"))

    def test_reject_malformed(self):
        for s in (
            "3\n",
            " 2",
            "1/0",
            "1e99",
            "９",
            "9" * 100000,
            "0/00",
            "-",
            "NaN",
            "1+1",
            "2 or 3",
            None,
            "3.141592653",
            "__import__('os')",
            "1/-5",
            "2.",
        ):
            self.assertIsNone(parse(s), s)

    def test_direction_and_ties(self):
        self.assertEqual(preference(["bad", "4", "1/2", "0.5"], "0.5")[0], ("1/2", "4"))
        for pool in (["0.5", "1/2"], ["bad", "1/2"], ["0", "4"]):
            self.assertIsNone(preference(pool, "0.5")[0])
        self.assertIsNone(vote(["2", "2", "3", "3"])[0])
        self.assertEqual(vote(["2", "2", "3", "4"])[0], ("2", "3"))

    def test_gradient(self):
        ref = [0.2, 0.1]
        w = [0.8, 0.05]
        z = margin(w, ref, 0, 1, 0.5)
        eps = 1e-6
        numerical = (loss(z + 0.5 * eps) - loss(z - 0.5 * eps)) / (2 * eps)
        old = w.copy()
        update(w, ref, 0, 1, 0.5, 0.9)
        self.assertAlmostEqual(w[0], old[0] - 0.9 * numerical)
        self.assertLess(loss(margin(w, ref, 0, 1, 0.5)), loss(z))

    def test_missing_predictions_count(self):
        rows = [dict(id=i, answer="1", difficulty="easy") for i in range(2)]
        m = metrics(rows, [dict(id=0, prediction="1")])
        self.assertEqual((m["accuracy"], m["validity"], m["missing"]), (0.5, 0.5, 1))

    def test_intervals(self):
        a = [[dict(id=0, correct=True)]]
        b = [[dict(id=0, correct=False)]]
        self.assertEqual(paired(a, b, 50), [1, 1, 1])
        with self.assertRaises(ValueError):
            paired(a, [[dict(id=1, correct=False)]], 50)


class Integration(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.out = Path(d.name)
        self.c = config("configs/smoke.yaml")
        self.d = self.out / "11"
        run(self.c, self.out)

    def test_round_two_uses_updated_weights(self):
        base = read(self.d / "B0.json")["payload"]
        first = read(self.d / "B3.1.json")["payload"]["policy"]
        self.assertNotEqual(base, first)
        second = read(self.d / "B3.2.json")
        self.assertEqual(second["lineage"]["generator"], digest(first))
        pools = [x["pool"] for x in second["payload"]["log"]]
        self.assertEqual(pools, sample(first, split(self.c, "train"), 11, 2, 4))
        self.assertNotEqual(pools, sample(base, split(self.c, "train"), 11, 2, 4))
        ctrl = read(self.d / "B4.2.json")
        self.assertEqual(ctrl["lineage"]["generator"], digest(base))
        self.assertEqual(ctrl["lineage"]["parent"], digest(first))
        self.assertEqual(second["lineage"]["reference"], digest(base))
        self.assertEqual(read(self.d / "B5.2.json")["lineage"]["pools"], digest(pools))
        for arm in (second, ctrl):
            self.assertEqual(arm["payload"]["steps"], 24)
            self.assertEqual(arm["payload"]["diagnostics"]["slots"], 480)

    def test_resume_missing_round(self):
        f = self.d / "B3.2.json"
        expected = f.read_bytes()
        f.unlink()
        run(self.c, self.out)
        self.assertEqual(expected, f.read_bytes())
        with patch("rsi.loop.train", side_effect=AssertionError("retrained")):
            run(self.c, self.out)

    def test_corrupt_checkpoint(self):
        f = self.d / "B3.1.json"
        doc = read(f)
        doc["payload"]["policy"] = {}
        save(f, doc)
        with self.assertRaisesRegex(ValueError, "lineage"):
            run(self.c, self.out)

    def test_mismatched_config(self):
        with self.assertRaises(ValueError):
            run(dict(self.c, steps=30), self.out)

    def test_seal_report_and_tamper_check(self):
        self.assertFalse((self.out / "test.json").exists())
        self.assertFalse((self.out / "challenge.json").exists())
        with self.assertRaises(FileNotFoundError):
            report(self.out)
        run(self.c, self.out, True)
        summary = report(self.out)
        self.assertIn("B3.2-B4.2", summary["test"])
        self.assertIn("B5.2", (self.out / "results.md").read_text())
        ElementTree.parse(self.out / "curves.svg")
        save(self.d / "test.json", {})
        with self.assertRaisesRegex(ValueError, "Predictions"):
            report(self.out)


if __name__ == "__main__":
    unittest.main()
