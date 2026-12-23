"""Independent constraint checks on a synthetic teaching example. No file inventory or release service."""
import json
import unittest
from copy import deepcopy
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BINDINGS = ("item", "version", "metadata", "recipient", "purpose", "entity", "restrictions")


def instant(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("offset required")
    return parsed


def consistent_proposal(row, approval, evaluated_at, inventory):
    """Cross-check the stipulated complete, single-authority history in this example only."""
    if not approval or not inventory or row.get("approval") != approval.get("id"):
        return False
    if approval.get("decision") != "approved" or inventory.get("kind") != "derivative":
        return False
    if inventory.get("review") != "contents and metadata reviewed":
        return False
    if inventory.get("identity") != row.get("version") or inventory.get("id") != row.get("item"):
        return False
    if any(not isinstance(row.get(k), str) or not row[k].strip() or row[k] != approval.get(k) for k in BINDINGS):
        return False
    # Check the saved-copy review record, not just agreement between two proposal fields.
    if inventory.get("metadata_snapshot") != row.get("metadata") or inventory.get("entity") != row.get("entity"):
        return False
    if not all(isinstance(approval.get(k), str) and approval[k].strip() for k in ("owner", "authority", "review")) or "revoked_at" not in approval:
        return False
    try:
        now = instant(evaluated_at)
        revoked = approval["revoked_at"]
        return (instant(inventory["reviewed_at"]) == instant(approval["reviewed_at"])
                <= instant(approval["from"]) <= now < instant(approval["until"])
                and (revoked is None or now < instant(revoked)))
    except (TypeError, KeyError, ValueError, AttributeError):
        return False


class ManifestFixture(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/manifest.json").read_text())
        self.row, self.changed = self.data["manifest"]
        self.approval, = self.data["approvals"]
        self.item = self.data["inventory"][1]
        self.now = self.data["as_of"]

    def test_register_links_and_private_originals(self):
        d = self.data
        self.assertIs(d["fictional"], True)
        records = [r for group in ("inventory", "evidence", "claims", "requests", "approvals", "manifest") for r in d[group]]
        self.assertEqual(len(records), len({r["id"] for r in records}))
        index = {r["id"]: r for r in records}
        for item in d["inventory"]:
            if item["parent"]:
                self.assertEqual(index[item["parent"]]["kind"], "original")
        for e in d["evidence"]:
            self.assertEqual(e["origin"], index[e["item"]]["origin"])
        for c in d["claims"]:
            for ref in c["evidence"] + c["contrary"]:
                self.assertTrue(index[ref]["locator"])
        for r in d["requests"] + d["manifest"]:
            self.assertTrue(index[r["claim"]]["claim"])
        for r in d["manifest"]:
            self.assertEqual(index[r["item"]]["kind"], "derivative")
            if r["approval"]:
                self.assertEqual(index[r["approval"]]["item"], r["item"])
        self.assertEqual(22 * 100 / 25, 88)

    def test_two_actual_manifest_dispositions(self):
        d = self.data
        for row in d["manifest"]:
            approval = next((a for a in d["approvals"] if a["id"] == row["approval"]), None)
            item = next(i for i in d["inventory"] if i["id"] == row["item"])
            expected = "proposed for owner handoff" if consistent_proposal(row, approval, self.now, item) else "withheld"
            self.assertEqual(row["disposition"], expected)

    def test_each_binding_change_or_unknown_withholds(self):
        for field in BINDINGS:
            for value in (None, "", "unmatched"):
                with self.subTest(field=field, value=value):
                    row = {**self.row, field: value}
                    self.assertFalse(consistent_proposal(row, self.approval, self.now, self.item))

    def test_revoked_expired_and_not_yet_effective(self):
        a = self.approval
        for now in (a["until"], "2033-04-10T08:59:59Z", "2033-04-10", "invalid"):
            self.assertFalse(consistent_proposal(self.row, a, now, self.item))
        self.assertTrue(consistent_proposal(self.row, a, a["from"], self.item))
        self.assertFalse(consistent_proposal(self.row, {**a, "revoked_at": self.now}, self.now, self.item))
        self.assertFalse(consistent_proposal(self.row, {**a, "decision": "denied"}, self.now, self.item))

    def test_unknown_approval_or_partial_review_withholds(self):
        for field in ("revoked_at", "authority", "owner", "review", "reviewed_at"):
            a = deepcopy(self.approval)
            del a[field]
            self.assertFalse(consistent_proposal(self.row, a, self.now, self.item))
        self.assertFalse(consistent_proposal(self.row, None, self.now, self.item))
        for item in ({**self.item, "kind": "original"}, {**self.item, "review": "visible paragraph only"}):
            self.assertFalse(consistent_proposal(self.row, self.approval, self.now, item))
