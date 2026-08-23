from __future__ import annotations

from yi_jing.domain.models import AnalyzedLine, CalendarContext, Hexagram, Reading
from yi_jing.domain.rules import (
    BranchRelationPolicy,
    DayClashPolicy,
    analyze_line_status,
    analyze_hexagram_branch_relations,
    build_structural_analysis,
    build_hidden_spirits,
    build_rows,
    classify_moving_line_relation,
    metadata_for,
    resolve_day_clash_policy,
    void_branches,
)


class ReadingBuilder:
    """Build a complete, presentation-independent Six-Line reading."""

    def build(
        self,
        hexagram: Hexagram,
        calendar: CalendarContext,
        policy: str | DayClashPolicy = "strength",
        *,
        branch_policy: BranchRelationPolicy | None = None,
    ) -> Reading:
        resolved = resolve_day_clash_policy(policy)
        primary_metadata = metadata_for(hexagram)
        changed = hexagram.transformed()
        changed_metadata = metadata_for(changed)

        primary_rows = build_rows(
            hexagram, calendar.day.stem, primary_metadata.palace_element
        )
        analyzed_rows = tuple(
            AnalyzedLine(
                row,
                analyze_line_status(
                    row,
                    calendar.day.stem,
                    calendar.day.branch,
                    calendar.month.branch,
                    policy=resolved,
                ),
            )
            for row in primary_rows
        )
        changed_rows = build_rows(
            changed, calendar.day.stem, primary_metadata.palace_element
        )
        empty = frozenset(void_branches(calendar.day.stem, calendar.day.branch))
        relations = tuple(
            classify_moving_line_relation(primary, changed_row, calendar.month.branch, empty)
            for primary, changed_row in zip(primary_rows, changed_rows)
            if primary.is_moving
        )
        branch_relations = analyze_hexagram_branch_relations(
            analyzed_rows, changed_rows, policy=branch_policy
        )
        missing_relations, hidden_spirits = build_hidden_spirits(
            analyzed_rows,
            primary_metadata,
            calendar.day.stem,
            calendar.day.branch,
            calendar.month.branch,
        )
        policy_name = policy if isinstance(policy, str) else "custom"
        return Reading(
            primary=hexagram,
            changed=changed,
            primary_metadata=primary_metadata,
            changed_metadata=changed_metadata,
            calendar=calendar,
            primary_rows=analyzed_rows,
            changed_rows=changed_rows,
            moving_relations=relations,
            branch_relations=branch_relations,
            missing_relations=missing_relations,
            hidden_spirits=hidden_spirits,
            structural_analysis=build_structural_analysis(hexagram),
            day_clash_policy=policy_name,
        )
