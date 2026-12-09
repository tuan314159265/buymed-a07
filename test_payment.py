import json
import subprocess
import sys
import unittest
from pathlib import Path

import starter as v1
import v2

ROOT = Path(__file__).resolve().parent


def run_cli(script_name: str, args=None, stdin_text=None):
    cmd = [sys.executable, str(ROOT / script_name)]
    if args:
        cmd.extend(args)
    proc = subprocess.run(
        cmd,
        input=stdin_text,
        text=True,
        capture_output=True,
        check=True,
    )
    return json.loads(proc.stdout)


class TestPaymentV1(unittest.TestCase):
    def test_sample_v1_file_and_stdin(self):
        expected = [
            {
                "id": "S1",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 30000,
                "total": 30000,
            },
            {
                "id": "S2",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 30000,
                "total": 30001,
            },
            {
                "id": "S3",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 30000,
                "total": 569999,
            },
        ]
        self.assertEqual(run_cli("starter.py", ["sample_v1.json"]), expected)
        stdin_text = (ROOT / "sample_v1.json").read_text(encoding="utf-8")
        self.assertEqual(run_cli("starter.py", stdin_text=stdin_text), expected)

    def test_thresholds_rounding_and_cap(self):
        cases = [
            (0, 0, 0, 0, 0),
            (1, 30000, 0, 30000, 30001),
            (539_999, 30000, 0, 30000, 569_999),
            (540_000, 30000, 0, 30000, 570_000),
            (540_001, 30000, 54_000, 30000, 516_001),
            (540_009, 30000, 54_000, 30000, 516_009),
            (540_010, 30000, 54_001, 30000, 516_009),
            (1_000_000, 30000, 100_000, 30000, 930_000),
            (1_000_001, 30000, 100_000, 30000, 930_001),
            (1_109_999, 30000, 100_000, 30000, 1_039_999),
            # Free shipping evaluated on pre-discount subtotal (1_110_000 >= 1_110_000),
            # even though after discount subtotal is 1_010_000 < 1_110_000.
            (1_110_000, 30000, 100_000, 0, 1_010_000),
            (1_500_000, 30000, 100_000, 0, 1_400_000),
            (1_000_000_000, 1_000_000_000, 100_000, 0, 999_900_000),
        ]
        for idx, (sub, ship, exp_disc, exp_ship, exp_total) in enumerate(cases):
            res = v1.solve({"id": f"T{idx}", "subtotal": sub, "shipping": ship})
            self.assertEqual(
                res,
                {
                    "id": f"T{idx}",
                    "automatic_discount": exp_disc,
                    "voucher_discount": 0,
                    "shipping": exp_ship,
                    "total": exp_total,
                },
            )

    def test_invalid_inputs_and_extra_fields_batch(self):
        batch = [
            {"id": "B1", "subtotal": True, "shipping": 30000},
            {"id": "B2", "subtotal": False, "shipping": 30000},
            {"id": "B3", "subtotal": "600000", "shipping": 30000},
            {"id": "B4", "subtotal": 600000.0, "shipping": 30000},
            {"id": "B5", "subtotal": None, "shipping": 30000},
            {"id": "B6", "subtotal": -1, "shipping": 30000},
            {"id": "B7", "subtotal": 1_000_000_001, "shipping": 30000},
            {"id": "B8", "subtotal": 600000, "shipping": "0"},
            {"id": "B9", "subtotal": 600000, "shipping": -1},
            {"id": "B10", "subtotal": 600000},
            {"id": "B11", "shipping": 30000},
            "not-a-dict",
            {"id": "OK", "subtotal": 600000, "shipping": 25000, "extra": "ignored"},
        ]
        out = run_cli("starter.py", stdin_text=json.dumps(batch))
        self.assertEqual(len(out), len(batch))
        for item in out[:-2]:
            self.assertEqual(set(item.keys()), {"id", "error"})
            self.assertEqual(item["error"], "INVALID_INPUT")
        self.assertEqual(out[-2], {"id": None, "error": "INVALID_INPUT"})
        self.assertEqual(
            out[-1],
            {
                "id": "OK",
                "automatic_discount": 60000,
                "voucher_discount": 0,
                "shipping": 25000,
                "total": 565000,
            },
        )


class TestPaymentV2(unittest.TestCase):
    def test_sample_v2_file_and_stdin(self):
        expected = [
            {
                "id": "S1",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 30000,
                "total": 30000,
            },
            {
                "id": "S2",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 30000,
                "total": 30001,
            },
            {
                "id": "S3",
                "automatic_discount": 0,
                "voucher_discount": 0,
                "shipping": 30000,
                "total": 569999,
            },
        ]
        self.assertEqual(run_cli("v2.py", ["sample_v2.json"]), expected)
        stdin_text = (ROOT / "sample_v2.json").read_text(encoding="utf-8")
        self.assertEqual(run_cli("v2.py", stdin_text=stdin_text), expected)

    def test_eligible_discount_and_full_subtotal_shipping(self):
        cases = [
            # Discount uses eligible, not subtotal
            (1_000_000, 30_000, 540_000, 0, 30_000, 1_030_000),
            (1_000_000, 30_000, 540_001, 54_000, 30_000, 976_000),
            (2_000_000, 30_000, 1_500_000, 100_000, 0, 1_900_000),
            # Free shipping still depends on full subtotal >= 1_110_000 even when eligible=0
            (1_110_000, 30_000, 0, 0, 0, 1_110_000),
            (1_200_000, 30_000, 600_000, 60_000, 0, 1_140_000),
            # Subtotal below free-shipping threshold with eligible < subtotal
            (1_109_999, 30_000, 600_000, 60_000, 30_000, 1_079_999),
        ]
        for idx, (sub, ship, elig, exp_disc, exp_ship, exp_total) in enumerate(cases):
            res = v2.solve(
                {"id": f"V2_{idx}", "subtotal": sub, "shipping": ship, "eligible": elig}
            )
            self.assertEqual(
                res,
                {
                    "id": f"V2_{idx}",
                    "automatic_discount": exp_disc,
                    "voucher_discount": 0,
                    "shipping": exp_ship,
                    "total": exp_total,
                },
            )

    def test_invalid_eligible_and_mixed_batch(self):
        batch = [
            {"id": "E1", "subtotal": 500000, "shipping": 30000, "eligible": -1},
            {"id": "E2", "subtotal": 500000, "shipping": 30000, "eligible": 500001},
            {"id": "E3", "subtotal": 500000, "shipping": 30000},
            {"id": "E4", "subtotal": 500000, "shipping": 30000, "eligible": True},
            {"id": "E5", "subtotal": 500000, "shipping": 30000, "eligible": False},
            {"id": "E6", "subtotal": 500000, "shipping": 30000, "eligible": 100.0},
            {"id": "E7", "subtotal": 500000, "shipping": 30000, "eligible": "100"},
            {"id": "E8", "subtotal": 500000, "shipping": 30000, "eligible": None},
            {
                "id": "OK",
                "subtotal": 1_200_000,
                "shipping": 30_000,
                "eligible": 600_000,
                "extra": 123,
            },
        ]
        out = run_cli("v2.py", stdin_text=json.dumps(batch))
        self.assertEqual(len(out), len(batch))
        for item in out[:-1]:
            self.assertEqual(set(item.keys()), {"id", "error"})
            self.assertEqual(item["error"], "INVALID_INPUT")
        self.assertEqual(
            out[-1],
            {
                "id": "OK",
                "automatic_discount": 60_000,
                "voucher_discount": 0,
                "shipping": 0,
                "total": 1_140_000,
            },
        )

    def test_backward_compatibility_when_eligible_equals_subtotal(self):
        subtotals = [
            0,
            1,
            539_999,
            540_000,
            540_001,
            600_000,
            1_000_000,
            1_109_999,
            1_110_000,
            1_500_000,
            1_000_000_000,
        ]
        shippings = [0, 30_000, 1_000_000_000]
        for sub in subtotals:
            for ship in shippings:
                item_v1 = {"id": f"C_{sub}_{ship}", "subtotal": sub, "shipping": ship}
                item_v2 = {**item_v1, "eligible": sub}
                self.assertEqual(v2.solve(item_v2), v1.solve(item_v1))

        invalid_items = [
            {"id": "I1", "subtotal": -1, "shipping": 30000},
            {"id": "I2", "subtotal": 1_000_000_001, "shipping": 30000},
            {"id": "I3", "subtotal": True, "shipping": 30000},
            {"id": "I4", "subtotal": "500000", "shipping": 30000},
            {"id": "I5", "subtotal": 500000.5, "shipping": 30000},
            {"id": "I6", "subtotal": None, "shipping": 30000},
            {"id": "I7", "subtotal": 500000, "shipping": -5},
        ]
        for item_v1 in invalid_items:
            item_v2 = {**item_v1, "eligible": item_v1.get("subtotal")}
            self.assertEqual(v2.solve(item_v2), v1.solve(item_v1))


if __name__ == "__main__":
    unittest.main()
