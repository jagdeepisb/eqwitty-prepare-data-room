import unittest
from tools.decision_check import eligible


class Disclosure(unittest.TestCase):
    def test_replacements_and_limits(self):
        a, b = ("A", None, "a"*64), ("B", "A", "b"*64)
        def check(rows, current="B", approved="B", date=True, recipient="buyer", reviewed=True):
            return eligible(rows, current, recipient, "review", (approved, approved.lower()*64, "buyer", "review"),
                            in_date=date, redactions_checked=reviewed)
        self.assertTrue(check([a, b]))
        self.assertFalse(check([a, b], "A", "A"))
        self.assertFalse(check([a, b], approved="A"))
        self.assertFalse(check([a, b], date=False))
        self.assertFalse(check([a, b], recipient="other"))
        self.assertFalse(check([a, b], reviewed=None))
        for rows in [[a, b, b], [b], [("A", "B", "a"*64), b], [a, ("B", "A", "c"*64)]]:
            self.assertFalse(check(rows))
