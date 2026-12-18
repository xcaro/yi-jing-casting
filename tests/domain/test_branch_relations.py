import unittest
from datetime import datetime, timedelta, timezone

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.data import (
    BRANCH_BREAK,
    BRANCH_HARM,
    SELF_PUNISHMENT_BRANCHES,
    THREE_HARMONY_GROUPS,
    THREE_PUNISHMENT_GROUPS,
)
from yi_jing.domain.models import BranchLineRef, Hexagram
from yi_jing.domain.rules import BranchRelationPolicy, classify_branch_pair
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider

REFERENCE_TIME = datetime(
    2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7))
)


def line(position, branch, *, source="primary", moving=False):
    return BranchLineRef(source, position, branch, moving=moving)


class BranchReferenceTableTests(unittest.TestCase):
    def test_harm_and_break_tables_are_complete_symmetric_pairings(self):
        expected_harm = {
            frozenset(pair)
            for pair in (
                ("Tý", "Mùi"), ("Sửu", "Ngọ"), ("Dần", "Tỵ"),
                ("Mão", "Thìn"), ("Thân", "Hợi"), ("Dậu", "Tuất"),
            )
        }
        expected_break = {
            frozenset(pair)
            for pair in (
                ("Tý", "Dậu"), ("Sửu", "Thìn"), ("Dần", "Hợi"),
                ("Mão", "Ngọ"), ("Tỵ", "Thân"), ("Mùi", "Tuất"),
            )
        }
        for table, expected in ((BRANCH_HARM, expected_harm), (BRANCH_BREAK, expected_break)):
            actual = {frozenset((branch, paired)) for branch, paired in table.items()}
            self.assertEqual(actual, expected)
            self.assertTrue(all(table[paired] == branch for branch, paired in table.items()))

    def test_punishment_and_three_harmony_tables_are_canonical(self):
        self.assertEqual(
            set(THREE_PUNISHMENT_GROUPS),
            {
                frozenset(("Dần", "Tỵ", "Thân")),
                frozenset(("Sửu", "Tuất", "Mùi")),
                frozenset(("Tý", "Mão")),
            },
        )
        self.assertEqual(SELF_PUNISHMENT_BRANCHES, {"Thìn", "Ngọ", "Dậu", "Hợi"})
        self.assertEqual(
            dict(THREE_HARMONY_GROUPS),
            {
                "Thủy": ("Thân", "Tý", "Thìn"),
                "Kim": ("Tỵ", "Dậu", "Sửu"),
                "Hỏa": ("Dần", "Ngọ", "Tuất"),
                "Mộc": ("Hợi", "Mão", "Mùi"),
            },
        )


class BranchPairClassificationTests(unittest.TestCase):
    def test_a_pair_can_carry_every_applicable_relation(self):
        combine_break = classify_branch_pair(line(1, "Dần"), line(2, "Hợi"))
        self.assertEqual(combine_break.labels, ("Lục hợp", "Tương phá"))
        self.assertTrue(combine_break.six_combine)
        self.assertTrue(combine_break.branch_break)

        punishment_harm = classify_branch_pair(line(1, "Dần"), line(2, "Tỵ"))
        self.assertEqual(punishment_harm.labels, ("Tam hình", "Tương hại"))
        self.assertTrue(punishment_harm.three_punishment)
        self.assertTrue(punishment_harm.harm)

    def test_self_punishment_needs_two_distinct_positions(self):
        relation = classify_branch_pair(line(1, "Ngọ"), line(4, "Ngọ"))
        self.assertEqual(relation.labels, ("Tự hình",))
        self.assertTrue(relation.self_punishment)
        self.assertIsNone(
            classify_branch_pair(
                line(1, "Ngọ", moving=True),
                line(1, "Ngọ", source="changed", moving=True),
            )
        )

    def test_unrelated_branches_return_none(self):
        self.assertIsNone(classify_branch_pair(line(1, "Tý"), line(2, "Dần")))

    def test_policy_switches_require_booleans(self):
        with self.assertRaisesRegex(ValueError, "true/false"):
            BranchRelationPolicy(include_changed_pairs="false")


class WholeHexagramBranchRelationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calendar = SwissEphemerisCalendarProvider().for_timestamp(REFERENCE_TIME)
        cls.builder = ReadingBuilder()

    def reading(self, values, **kwargs):
        return self.builder.build(Hexagram.from_values(values), self.calendar, **kwargs)

    def test_primary_moving_and_same_position_changed_scopes_are_recorded(self):
        reading = self.reading((6, 6, 6, 6, 6, 6))
        relations = reading.branch_relations
        self.assertTrue(relations.primary_pairs)
        self.assertTrue(relations.moving_pairs)
        self.assertTrue(relations.primary_changed_pairs)
        self.assertTrue(
            all(pair.first.source == "primary" for pair in relations.primary_pairs)
        )
        self.assertTrue(
            all(
                pair.first.position == pair.second.position
                and pair.second.source == "changed"
                for pair in relations.primary_changed_pairs
            )
        )

    def test_changed_pair_scan_is_explicit_policy(self):
        default = self.reading((6, 6, 6, 6, 6, 6)).branch_relations
        enabled = self.reading(
            (6, 6, 6, 6, 6, 6),
            branch_policy=BranchRelationPolicy(include_changed_pairs=True),
        ).branch_relations
        self.assertFalse(default.changed_pairs_evaluated)
        self.assertEqual(default.changed_pairs, ())
        self.assertTrue(enabled.changed_pairs_evaluated)
        self.assertTrue(enabled.changed_pairs)

    def test_harmony_policy_does_not_erase_hidden_movement(self):
        values = (6, 6, 7, 8, 6, 7)
        for count_hidden in (True, False):
            with self.subTest(count_hidden=count_hidden):
                reading = self.reading(
                    values,
                    branch_policy=BranchRelationPolicy(count_hidden_moving=count_hidden),
                )
                relations = reading.branch_relations
                fire = next(
                    group for group in relations.three_harmonies
                    if group.element == "Hỏa" and group.scope == "primary"
                )
                self.assertTrue(reading.primary_rows[3].status.hidden_moving)
                self.assertTrue(next(ref for ref in fire.members if ref.position == 4).hidden_moving)
                self.assertEqual(fire.formed, count_hidden)
                self.assertEqual(relations.count_hidden_moving, count_hidden)

    def test_three_harmony_distinguishes_formed_incomplete_and_inactive(self):
        all_moving = self.reading((6, 6, 6, 6, 6, 6)).branch_relations
        formed = next(
            result
            for result in all_moving.three_harmonies
            if result.scope == "primary" and result.element == "Kim"
        )
        self.assertTrue(formed.complete)
        self.assertTrue(formed.formed)
        self.assertEqual(formed.formation_rule, "three-primary-moving")

        missing = self.reading((6, 6, 6, 6, 6, 7)).branch_relations
        partial = next(
            result
            for result in missing.three_harmonies
            if result.scope == "primary" and result.element == "Hỏa"
        )
        self.assertFalse(partial.complete)
        self.assertFalse(partial.formed)
        self.assertEqual(partial.missing_branches, ("Ngọ",))
        self.assertEqual(partial.formation_rule, "missing-one-branch")

        inactive = self.reading((6, 6, 6, 8, 6, 8)).branch_relations
        complete_but_inactive = next(
            result
            for result in inactive.three_harmonies
            if result.scope == "primary" and result.element == "Kim"
        )
        self.assertTrue(complete_but_inactive.complete)
        self.assertFalse(complete_but_inactive.formed)
        self.assertEqual(
            complete_but_inactive.formation_rule, "insufficient-active-lines"
        )

        duplicate_active_branch = self.reading((6, 6, 8, 7, 7, 6)).branch_relations
        duplicate = next(
            result
            for result in duplicate_active_branch.three_harmonies
            if result.scope == "primary" and result.element == "Mộc"
        )
        self.assertTrue(duplicate.complete)
        self.assertFalse(duplicate.formed)
        self.assertEqual(duplicate.formation_rule, "insufficient-active-lines")

    def test_inner_and_outer_transformation_formations(self):
        inner = self.reading((6, 7, 9, 6, 6, 6)).branch_relations
        outer = self.reading((6, 6, 6, 6, 7, 9)).branch_relations
        self.assertTrue(
            any(
                result.scope == "inner-transformation" and result.formed
                for result in inner.three_harmonies
            )
        )
        self.assertTrue(
            any(
                result.scope == "outer-transformation" and result.formed
                for result in outer.three_harmonies
            )
        )

    def test_harmony_order_and_members_when_both_trigrams_transform(self):
        relations = self.reading(
            (6, 7, 9, 6, 7, 9),
            branch_policy=BranchRelationPolicy(include_changed_pairs=True, count_hidden_moving=False),
        ).branch_relations
        self.assertEqual(
            [(group.scope, group.element) for group in relations.three_harmonies],
            [("primary", "Kim"), ("primary", "Mộc"),
             ("inner-transformation", "Kim"), ("outer-transformation", "Mộc")],
        )
        inner = relations.three_harmonies[2]
        self.assertEqual(inner.present_branches, ("Tỵ", "Dậu", "Sửu"))
        self.assertEqual(
            [(ref.source, ref.position, ref.branch) for ref in inner.members],
            [("primary", 1, "Sửu"), ("primary", 3, "Dậu"),
             ("changed", 1, "Tỵ"), ("changed", 3, "Sửu")],
        )
        self.assertEqual(
            [(p.first.position, p.second.position, p.labels) for p in relations.changed_pairs],
            [(1, 4, ("Lục xung",)), (2, 5, ("Lục xung",)), (3, 6, ("Lục xung", "Tam hình"))],
        )

    def test_known_six_combine_and_six_clash_hexagrams(self):
        six_combine = {11, 12, 16, 22, 24, 47, 56, 60}
        six_clash = {1, 2, 25, 29, 30, 34, 51, 52, 57, 58}
        actual_combine = set()
        actual_clash = set()
        for bits in range(64):
            values = tuple(7 if bits & (1 << index) else 8 for index in range(6))
            reading = self.reading(values)
            if reading.branch_relations.six_combine_hexagram:
                actual_combine.add(reading.primary_metadata.king_wen)
            if reading.branch_relations.six_clash_hexagram:
                actual_clash.add(reading.primary_metadata.king_wen)
        self.assertEqual(actual_combine, six_combine)
        self.assertEqual(actual_clash, six_clash)


if __name__ == "__main__":
    unittest.main()
