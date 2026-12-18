"""Pair and three-harmony rules for ordered occurrences of earthly branches."""

from __future__ import annotations

from collections.abc import Iterable

from yi_jing.domain.data import (
    BRANCH_BREAK,
    BRANCH_CLASH,
    BRANCH_COMBINE,
    BRANCH_HARM,
    SELF_PUNISHMENT_BRANCHES,
    THREE_HARMONY_GROUPS,
    THREE_PUNISHMENT_GROUPS,
)
from yi_jing.domain.models import BranchLineRef, BranchPairRelation, ThreeHarmonyResult


def classify_branch_pair(
    first: BranchLineRef,
    second: BranchLineRef,
) -> BranchPairRelation | None:
    """Return every direct branch relation shared by two line occurrences."""

    left, right = first.branch, second.branch
    six_combine = BRANCH_COMBINE[left] == right
    six_clash = BRANCH_CLASH[left] == right
    three_punishment = left != right and any(
        left in group and right in group for group in THREE_PUNISHMENT_GROUPS
    )
    self_punishment = (
        left == right and left in SELF_PUNISHMENT_BRANCHES and first.position != second.position
    )
    harm = BRANCH_HARM[left] == right
    branch_break = BRANCH_BREAK[left] == right
    labels = tuple(
        label
        for applies, label in (
            (six_combine, "Lục hợp"),
            (six_clash, "Lục xung"),
            (three_punishment, "Tam hình"),
            (self_punishment, "Tự hình"),
            (harm, "Tương hại"),
            (branch_break, "Tương phá"),
        )
        if applies
    )
    if not labels:
        return None
    return BranchPairRelation(
        first=first,
        second=second,
        six_combine=six_combine,
        six_clash=six_clash,
        three_punishment=three_punishment,
        self_punishment=self_punishment,
        harm=harm,
        branch_break=branch_break,
        labels=labels,
    )


def relations_for_pairs(
    pairs: Iterable[tuple[BranchLineRef, BranchLineRef]],
) -> tuple[BranchPairRelation, ...]:
    return tuple(
        relation
        for first, second in pairs
        if (relation := classify_branch_pair(first, second)) is not None
    )


def _primary_formation(
    members: tuple[BranchLineRef, ...], *, count_hidden_moving: bool
) -> tuple[bool, str]:
    # Repeated occurrences of a branch activate it only once.
    active_branches = {
        ref.branch
        for ref in members
        if (ref.active if count_hidden_moving else ref.moving)
    }
    if len(active_branches) >= 3:
        return True, "three-primary-moving"
    if len(active_branches) == 2:
        return True, "two-primary-moving-one-static"
    return False, "insufficient-active-lines"


def _harmonies_in_scope(
    refs: tuple[BranchLineRef, ...],
    scope: str,
    *,
    count_hidden_moving: bool,
) -> Iterable[ThreeHarmonyResult]:
    present = {ref.branch for ref in refs}
    for element, branches in THREE_HARMONY_GROUPS.items():
        # The table determines branch order. Members retain line and source order.
        missing = tuple(branch for branch in branches if branch not in present)
        if len(missing) > 1 or (missing and scope != "primary"):
            continue
        members = tuple(ref for ref in refs if ref.branch in branches)
        if missing:
            formed, rule = False, "missing-one-branch"
        elif scope == "primary":
            formed, rule = _primary_formation(members, count_hidden_moving=count_hidden_moving)
        else:
            formed, rule = True, scope
        yield ThreeHarmonyResult(
            element=element,
            branches=branches,
            members=members,
            present_branches=tuple(branch for branch in branches if branch in present),
            missing_branches=missing,
            scope=scope,
            formed=formed,
            formation_rule=rule,
        )


def three_harmony_results(
    primary_refs: tuple[BranchLineRef, ...],
    changed_refs: tuple[BranchLineRef, ...],
    *,
    count_hidden_moving: bool,
) -> tuple[ThreeHarmonyResult, ...]:
    results = list(
        _harmonies_in_scope(primary_refs, "primary", count_hidden_moving=count_hidden_moving)
    )
    for positions, scope in (
        ((1, 3), "inner-transformation"),
        ((4, 6), "outer-transformation"),
    ):
        if not all(primary_refs[position - 1].moving for position in positions):
            continue
        candidates = tuple(
            ref for ref in (*primary_refs, *changed_refs) if ref.position in positions
        )
        results.extend(_harmonies_in_scope(candidates, scope, count_hidden_moving=False))
    return tuple(results)
