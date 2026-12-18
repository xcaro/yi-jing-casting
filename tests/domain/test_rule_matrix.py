import unittest

from yi_jing.domain.reference_data import (
    BRANCHES,
    BRANCH_CLASH,
    BRANCH_COMBINE,
    BRANCH_ELEMENT,
    STEMS,
)
from yi_jing.domain.models import SixLineRow
from yi_jing.domain.rules import analyze_line_status, void_branches


class CompleteTimeRuleMatrixTests(unittest.TestCase):
    def test_all_60_days_12_months_and_12_line_branches(self):
        days = [(STEMS[index % 10], BRANCHES[index % 12]) for index in range(60)]
        for day_stem, day_branch in days:
            self.assertEqual(len(set(void_branches(day_stem, day_branch))), 2)
            for month_branch in BRANCHES:
                for index, branch in enumerate(BRANCHES):
                    row = SixLineRow(
                        position=1,
                        value=7,
                        branch=branch,
                        stem="Giáp" if index % 2 == 0 else "Ất",
                        element=BRANCH_ELEMENT[branch],
                        six_relation="",
                        role="",
                        god="",
                    )
                    strength = analyze_line_status(
                        row, day_stem, day_branch, month_branch, policy="strength"
                    )
                    clash_only = analyze_line_status(
                        row, day_stem, day_branch, month_branch, policy="clash-only"
                    )
                    self.assertEqual(strength.month_break, BRANCH_CLASH[month_branch] == branch)
                    self.assertEqual(strength.day_clash, BRANCH_CLASH[day_branch] == branch)
                    self.assertEqual(strength.month_combine, BRANCH_COMBINE[month_branch] == branch)
                    self.assertEqual(strength.day_combine, BRANCH_COMBINE[day_branch] == branch)
                    self.assertEqual(strength.empty, branch in void_branches(day_stem, day_branch))
                    self.assertFalse(clash_only.hidden_moving)
                    self.assertFalse(clash_only.day_break)
                    if strength.day_clash:
                        self.assertNotEqual(strength.hidden_moving, strength.day_break)
                    else:
                        self.assertFalse(strength.hidden_moving)
                        self.assertFalse(strength.day_break)

    def test_moving_lines_are_never_reclassified_for_all_policies(self):
        for policy in ("strength", "seasonal-only", "clash-only"):
            row = SixLineRow(1, 9, "Ngọ", "Giáp", "Hỏa", "", "", "")
            status = analyze_line_status(row, "Giáp", "Tý", "Thân", policy=policy)
            with self.subTest(policy=policy):
                self.assertTrue(status.day_clash)
                self.assertFalse(status.hidden_moving)
                self.assertFalse(status.day_break)


if __name__ == "__main__":
    unittest.main()
