import unittest

from yi_jing.domain.models import SixLineRow
from yi_jing.domain.reference_data import (
    BRANCH_CLASH,
    BRANCH_COMBINE,
    BRANCH_ELEMENT,
    BRANCH_INDEX,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    SEASONAL_STATE_RULES,
)
from yi_jing.domain.rules import (
    DayClashPolicy,
    analyze_line_status,
    element_relation,
    influence_relation,
    resolve_day_clash_policy,
    seasonal_state,
    void_branches,
)


def line(branch, *, moving=False):
    return SixLineRow(
        position=1,
        value=9 if moving else 7,
        branch=branch,
        stem="Giáp" if BRANCH_INDEX[branch] % 2 == 0 else "Ất",
        element=BRANCH_ELEMENT[branch],
        six_relation="",
        role="",
        god="",
    )


class BranchRuleTests(unittest.TestCase):
    def test_six_clash_pairs_are_complete_and_symmetric(self):
        expected = {
            frozenset(("Tý", "Ngọ")), frozenset(("Sửu", "Mùi")),
            frozenset(("Dần", "Thân")), frozenset(("Mão", "Dậu")),
            frozenset(("Thìn", "Tuất")), frozenset(("Tỵ", "Hợi")),
        }
        actual = {frozenset((branch, opposite)) for branch, opposite in BRANCH_CLASH.items()}
        self.assertEqual(actual, expected)
        self.assertTrue(all(BRANCH_CLASH[value] == key for key, value in BRANCH_CLASH.items()))

    def test_six_combine_pairs_are_complete_and_symmetric(self):
        expected = {
            frozenset(("Tý", "Sửu")), frozenset(("Dần", "Hợi")),
            frozenset(("Mão", "Tuất")), frozenset(("Thìn", "Dậu")),
            frozenset(("Tỵ", "Thân")), frozenset(("Ngọ", "Mùi")),
        }
        actual = {frozenset((branch, partner)) for branch, partner in BRANCH_COMBINE.items()}
        self.assertEqual(actual, expected)
        self.assertTrue(all(BRANCH_COMBINE[value] == key for key, value in BRANCH_COMBINE.items()))


class SeasonalStateTests(unittest.TestCase):
    def test_rule_table_is_explicit(self):
        self.assertEqual(SEASONAL_STATE_RULES, {
            "same": "Vượng",
            "source_generates_line": "Tướng",
            "line_generates_source": "Hưu",
            "line_controls_source": "Tù",
            "source_controls_line": "Tử",
        })

    def test_all_five_states_for_each_month_element(self):
        representative_branch = {
            "Mộc": "Dần", "Hỏa": "Tỵ", "Thổ": "Thìn", "Kim": "Thân", "Thủy": "Tý",
        }
        for month_element, month_branch in representative_branch.items():
            expected = {
                month_element: "Vượng",
                ELEMENT_GENERATES[month_element]: "Tướng",
                next(element for element, generated in ELEMENT_GENERATES.items() if generated == month_element): "Hưu",
                next(element for element, controlled in ELEMENT_CONTROLS.items() if controlled == month_element): "Tù",
                ELEMENT_CONTROLS[month_element]: "Tử",
            }
            for line_element, state in expected.items():
                with self.subTest(month=month_element, line=line_element):
                    self.assertEqual(seasonal_state(month_branch, line_element), state)

    def test_element_relations_cover_all_five_relationships(self):
        self.assertEqual(element_relation("Mộc", "Mộc"), "same")
        self.assertEqual(element_relation("Mộc", "Hỏa"), "source_generates_line")
        self.assertEqual(element_relation("Mộc", "Thủy"), "line_generates_source")
        self.assertEqual(element_relation("Mộc", "Thổ"), "source_controls_line")
        self.assertEqual(element_relation("Mộc", "Kim"), "line_controls_source")


class PerLineStatusTests(unittest.TestCase):
    def test_void_month_break_and_void_clash_are_attached_to_line(self):
        # Giáp Tý has Tuất/Hợi void; Thìn month clashes Tuất.
        result = analyze_line_status(line("Tuất"), "Giáp", "Tý", "Thìn")
        self.assertEqual(frozenset(void_branches("Giáp", "Tý")), frozenset(("Tuất", "Hợi")))
        self.assertTrue(result.empty)
        self.assertTrue(result.month_break)
        self.assertTrue(result.clash_empty)
        self.assertIn("Tuần không", result.labels)
        self.assertIn("Nguyệt phá", result.labels)

    def test_void_line_combined_by_day_is_hop_khong(self):
        # Bính Dần has Tuất/Hợi void; Dần combines Hợi.
        result = analyze_line_status(line("Hợi"), "Bính", "Dần", "Tý")
        self.assertTrue(result.empty)
        self.assertTrue(result.day_combine)
        self.assertTrue(result.combine_empty)

    def test_month_and_day_relationships(self):
        self.assertEqual(influence_relation("Dần", "Dần"), "lam")
        self.assertEqual(influence_relation("Tỵ", "Dần"), "sinh")
        self.assertEqual(influence_relation("Tý", "Dần"), "sinh_xuat")
        self.assertEqual(influence_relation("Thìn", "Dần"), "bi_khac")
        self.assertEqual(influence_relation("Thân", "Dần"), "khac")
        self.assertEqual(influence_relation("Mão", "Dần"), "dong_hanh")

    def test_strong_static_day_clash_is_hidden_moving_not_day_break(self):
        result = analyze_line_status(line("Ngọ"), "Giáp", "Tý", "Tỵ")
        self.assertEqual(result.seasonal_state, "Vượng")
        self.assertTrue(result.day_clash)
        self.assertTrue(result.hidden_moving)
        self.assertFalse(result.day_break)

    def test_weak_static_day_clash_is_day_break_not_hidden_moving(self):
        result = analyze_line_status(line("Ngọ"), "Giáp", "Tý", "Thân")
        self.assertEqual(result.seasonal_state, "Tù")
        self.assertTrue(result.day_clash)
        self.assertFalse(result.hidden_moving)
        self.assertTrue(result.day_break)

    def test_day_support_is_configurable(self):
        # Mùi is Tử in Dần month, but the opposing Sửu day has the same element.
        supported = analyze_line_status(line("Mùi"), "Ất", "Sửu", "Dần", policy="strength")
        seasonal_only = analyze_line_status(
            line("Mùi"), "Ất", "Sửu", "Dần", policy="seasonal-only"
        )
        self.assertTrue(supported.hidden_moving)
        self.assertTrue(seasonal_only.day_break)

    def test_clash_only_policy_does_not_infer_hidden_moving_or_day_break(self):
        result = analyze_line_status(line("Ngọ"), "Giáp", "Tý", "Tỵ", policy="clash-only")
        self.assertTrue(result.day_clash)
        self.assertFalse(result.hidden_moving)
        self.assertFalse(result.day_break)

    def test_moving_line_is_not_reclassified_as_hidden_moving_or_day_break(self):
        result = analyze_line_status(line("Ngọ", moving=True), "Giáp", "Tý", "Thân")
        self.assertTrue(result.day_clash)
        self.assertFalse(result.hidden_moving)
        self.assertFalse(result.day_break)

    def test_custom_policy_is_accepted_and_invalid_name_is_rejected(self):
        custom = DayClashPolicy(strong_seasonal_states=("Vượng",))
        self.assertIs(resolve_day_clash_policy(custom), custom)
        with self.assertRaisesRegex(ValueError, "day_clash_policy"):
            resolve_day_clash_policy("unknown")

    def test_custom_policy_rejects_ambiguous_options(self):
        for options in (
            {"classify": "false"}, {"day_support_counts": 1},
            {"strong_seasonal_states": "Vượng"},
            {"strong_seasonal_states": ("Unknown",)},
        ):
            with self.subTest(options=options), self.assertRaises(ValueError):
                DayClashPolicy(**options)

    def test_line_element_must_match_its_branch(self):
        with self.assertRaisesRegex(ValueError, "ngũ hành"):
            SixLineRow(1, 7, "Tý", "Giáp", "Hỏa", "", "", "")
        with self.assertRaisesRegex(ValueError, "Can Chi"):
            SixLineRow(1, 7, "Sửu", "Giáp", "Thổ", "", "", "")

if __name__ == "__main__":
    unittest.main()
