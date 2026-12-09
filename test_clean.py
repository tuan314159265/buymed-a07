import csv
import json
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RATES = {"VND": 1, "USD": 24700}


def independent_clean(orders_path: Path):
    """Independent pure-Python reference implementation of Task 1 rules."""
    with orders_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    seen_ids = set()
    clean_rows = []
    excluded_rows = []

    for row_num, r in enumerate(rows, start=2):
        order_id = r["order_id"]
        if order_id in seen_ids:
            excluded_rows.append((row_num, order_id, "DUPLICATE"))
            continue
        seen_ids.add(order_id)

        if r["status"] != "COMPLETED":
            excluded_rows.append((row_num, order_id, "STATUS"))
            continue

        raw_amount = r["amount"].strip()
        if raw_amount == "" or raw_amount == "NA":
            excluded_rows.append((row_num, order_id, "MISSING_AMOUNT"))
            continue

        try:
            amount = int(raw_amount)
        except ValueError:
            excluded_rows.append((row_num, order_id, "MISSING_AMOUNT"))
            continue

        if amount < 0:
            excluded_rows.append((row_num, order_id, "NEGATIVE_AMOUNT"))
            continue

        currency = r["currency"]
        if currency not in RATES:
            excluded_rows.append((row_num, order_id, "CURRENCY"))
            continue

        clean_rows.append((order_id, r["customer_id"], amount * RATES[currency]))

    return len(rows), clean_rows, excluded_rows


class TestTask1Outputs(unittest.TestCase):
    def test_clean_excluded_and_summary_match_independent_rules(self):
        total_rows, exp_clean, exp_excluded = independent_clean(ROOT / "orders.csv")

        with (ROOT / "clean.csv").open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            self.assertEqual(reader.fieldnames, ["order_id", "customer_id", "revenue_vnd"])
            actual_clean = [
                (r["order_id"], r["customer_id"], int(r["revenue_vnd"]))
                for r in reader
            ]

        with (ROOT / "excluded.csv").open(encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            self.assertEqual(reader.fieldnames, ["row", "order_id", "reason"])
            actual_excluded = [
                (int(r["row"]), r["order_id"], r["reason"])
                for r in reader
            ]

        summary = json.loads((ROOT / "summary.json").read_text(encoding="utf-8"))

        # Row conservation
        self.assertEqual(total_rows, 50)
        self.assertEqual(len(actual_clean), 20)
        self.assertEqual(len(actual_excluded), 30)
        self.assertEqual(len(actual_clean) + len(actual_excluded), total_rows)

        # Exact row-by-row match (order-independent set/dict checks too)
        self.assertEqual(set(actual_clean), set(exp_clean))
        self.assertEqual(set(actual_excluded), set(exp_excluded))

        # Key edge cases required by Task 1
        excluded_map = {(row, oid): reason for row, oid, reason in actual_excluded}
        self.assertEqual(excluded_map[(25, "O012")], "MISSING_AMOUNT")
        self.assertEqual(excluded_map[(42, "O012")], "DUPLICATE")
        self.assertEqual(excluded_map[(32, "O006")], "DUPLICATE")
        self.assertEqual(excluded_map[(34, "O030")], "DUPLICATE")
        self.assertEqual(excluded_map[(39, "O024")], "CURRENCY")
        self.assertEqual(excluded_map[(46, "O018")], "NEGATIVE_AMOUNT")

        clean_map = {oid: (cid, rev) for oid, cid, rev in actual_clean}
        self.assertEqual(clean_map["O030"], ("C03", 0))
        self.assertEqual(clean_map["O006"], ("C07", 27 * 24700))

        # Summary consistency
        exp_by_customer = defaultdict(int)
        for _, cid, rev in exp_clean:
            exp_by_customer[cid] += rev

        self.assertEqual(summary["valid_orders"], 20)
        self.assertEqual(summary["revenue_vnd"], 8_956_900)
        self.assertEqual(summary["revenue_by_customer"], dict(sorted(exp_by_customer.items())))
        self.assertEqual(sum(summary["revenue_by_customer"].values()), summary["revenue_vnd"])


if __name__ == "__main__":
    unittest.main()
