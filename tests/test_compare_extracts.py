import copy
import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path

from tools.compare_extracts import MAX_AMOUNT, MAX_BYTES, SCOPE_FIELDS, compare

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples/credit-comparison.json"
TOOL = ROOT / "tools/compare_extracts.py"


def fixture():
    return json.loads(FIXTURE.read_bytes())


def command(payload):
    return subprocess.run([sys.executable, str(TOOL)], input=payload, capture_output=True)


class ComparisonTests(unittest.TestCase):
    def test_published_example_reproduces(self):
        result = command(FIXTURE.read_bytes())
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual(report, compare(fixture()))
        for side in ("left", "right"):
            self.assertEqual(report[side]["full_extract_total"], 2000)
        self.assertEqual([r["difference"] for r in report["rows"]], [300, -300, 0, 0])
        self.assertEqual(report["counts"], dict(equal=2, different=2, left_only=0, right_only=0, unmeasured=0))
        self.assertEqual((report["matched_net_difference"], report["matched_absolute_difference"]), (0, 600))

    def test_correction_preserves_original_and_changes_only_affected_key(self):
        original = fixture()
        revised = copy.deepcopy(original)
        revised["right"]["rows"][1]["amount"] = 700
        old, new = compare(original), compare(revised)
        self.assertEqual(new["right"]["full_extract_total"], 1700)
        self.assertEqual((new["matched_net_difference"], new["matched_absolute_difference"]), (300, 300))
        self.assertEqual([a["key"] for a, b in zip(old["rows"], new["rows"]) if a != b], ["T2"])

    def test_different_scopes_block_arithmetic(self):
        for field in SCOPE_FIELDS:
            with self.subTest(field=field):
                sheet = fixture()
                sheet["left"]["scope"][field] += " amended"
                with self.assertRaises(ValueError):
                    compare(sheet)

    def test_key_order_and_source_locators_survive(self):
        sheet = fixture()
        sheet["left"]["rows"].reverse()
        sheet["right"]["rows"].pop()
        sheet["right"]["rows"].append({"key": "=label", "locator": "../literal", "amount": 0})
        result = compare(sheet)
        self.assertEqual([r["key"] for r in result["rows"]], ["=label", "T1", "T2", "T3", "T4"])
        self.assertIsNone(result["rows"][0]["left"])
        self.assertEqual(result["rows"][0]["right"]["locator"], "../literal")
        self.assertEqual(result["counts"]["right_only"], 1)
        self.assertEqual(result["counts"]["left_only"], 1)
        self.assertEqual(result["rows"][1]["left"], sheet["left"]["rows"][-1])

    def test_full_outer_comparison_against_small_exhaustive_reference(self):
        # Each of two independent keys can be absent, missing, negative, zero or positive on each side.
        absent = object()
        variants = (absent, None, -2, 0, 3)
        for states in itertools.product(variants, repeat=4):
            sheet = fixture()
            left, right = states[:2], states[2:]
            for name, values in (("left", left), ("right", right)):
                sheet[name]["rows"] = [{"key": str(i), "locator": f"{name}/{i}", "amount": amount}
                                       for i, amount in enumerate(values) if amount is not absent]
            out = compare(sheet)
            pairs = list(zip(left, right))
            diffs = [a - b for a, b in pairs if type(a) is int and type(b) is int]
            self.assertEqual(out["matched_net_difference"], sum(diffs) if diffs else None)
            self.assertEqual(out["matched_absolute_difference"], sum(abs(d) for d in diffs) if diffs else None)
            self.assertEqual(out["counts"], {
                "left_only": sum(a is not absent and b is absent for a, b in pairs),
                "right_only": sum(a is absent and b is not absent for a, b in pairs),
                "equal": diffs.count(0), "different": len(diffs) - diffs.count(0),
                "unmeasured": sum(a is not absent and b is not absent and (a is None or b is None)
                                  for a, b in pairs)})
            for name, values in (("left", left), ("right", right)):
                known = [v for v in values if type(v) is int]
                self.assertEqual(out[name]["observed_subtotal"], sum(known) if known else None)
                self.assertEqual(out[name]["full_extract_total"], sum(known) if known and None not in values else None)

    def test_invalid_row_amounts_and_duplicate_keys(self):
        for amount in (False, True, "1", 2.5, MAX_AMOUNT + 1, -MAX_AMOUNT - 1):
            sheet = fixture()
            sheet["left"]["rows"][0]["amount"] = amount
            with self.assertRaises(ValueError):
                compare(sheet)
        sheet = fixture()
        sheet["right"]["rows"].append(sheet["right"]["rows"][0])
        with self.assertRaises(ValueError):
            compare(sheet)
        sheet = fixture()
        for side, val in (("left", MAX_AMOUNT), ("right", -MAX_AMOUNT)):
            sheet[side]["rows"][0]["amount"] = val
        self.assertEqual(compare(sheet)["rows"][0]["difference"], 2 * MAX_AMOUNT)

    def test_cli_fails_without_echoing_input(self):
        base = FIXTURE.read_bytes()
        cases = [b'{}', b'\xff', b'[' * 1100 + b']' * 1100, b' ' * (MAX_BYTES + 1),
                 base.replace(b'"left":', b'"left": {}, "left":', 1),
                 base.replace(b'"locator":', b'"memo":"private-marker","locator":', 1)]
        for data in cases:
            result = command(data)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b'')
            self.assertNotIn(b"private-marker", result.stderr)
