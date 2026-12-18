from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from yi_jing.domain.data import (
    ADVANCING_BRANCH,
    BRANCH_BREAK,
    BRANCHES,
    BRANCH_CLASH,
    BRANCH_COMBINE,
    BRANCH_ELEMENT,
    BRANCH_HARM,
    ELEMENT_ABSOLUTE_BRANCH,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    ELEMENT_TOMB_BRANCH,
    KING_WEN,
    NAJIA_BRANCHES,
    NAJIA_STEMS,
    PALACE_ELEMENT,
    PALACE_MAP,
    RETREATING_BRANCH,
    SEASONAL_STATE_RULES,
    SELF_PUNISHMENT_BRANCHES,
    SIX_RELATIONS_ORDER,
    SIX_GODS_BY_STEM,
    SIX_GODS_ORDER,
    THREE_HARMONY_GROUPS,
    THREE_PUNISHMENT_GROUPS,
    stem_branch_indices,
)
from yi_jing.domain.models import (
    AnalyzedLine,
    BranchLineRef,
    BranchPairRelation,
    Hexagram,
    HexagramBranchRelations,
    HexagramMetadata,
    HiddenSpirit,
    LineTimeStatus,
    MovingLineRelation,
    SixLineRow,
    StructuralAnalysis,
    StructuralHexagram,
    ThreeHarmonyResult,
    TrigramElementRelation,
)


@dataclass(frozen=True, slots=True)
class DayClashPolicy:
    """Strategy for classifying a static line clashed by the day branch."""

    classify: bool = True
    strong_seasonal_states: tuple[str, ...] = ("Vượng", "Tướng")
    day_support_counts: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.classify, bool) or not isinstance(self.day_support_counts, bool):
            raise ValueError("classify và day_support_counts phải là true/false")
        states = self.strong_seasonal_states
        if not isinstance(states, (tuple, list)) or any(
            state not in SEASONAL_STATE_RULES.values() for state in states
        ):
            raise ValueError("Danh sách trạng thái vượng suy không hợp lệ")
        object.__setattr__(self, "strong_seasonal_states", tuple(states))


DAY_CLASH_POLICIES = {
    "strength": DayClashPolicy(),
    "seasonal-only": DayClashPolicy(day_support_counts=False),
    "clash-only": DayClashPolicy(classify=False),
}


@dataclass(frozen=True, slots=True)
class BranchRelationPolicy:
    """School-dependent switches for whole-hexagram branch relations."""

    include_changed_pairs: bool = False
    count_hidden_moving: bool = True

    def __post_init__(self) -> None:
        if not isinstance(self.include_changed_pairs, bool):
            raise ValueError("include_changed_pairs phải là true/false")
        if not isinstance(self.count_hidden_moving, bool):
            raise ValueError("count_hidden_moving phải là true/false")


def resolve_day_clash_policy(policy: str | DayClashPolicy) -> DayClashPolicy:
    if isinstance(policy, DayClashPolicy):
        return policy
    try:
        return DAY_CLASH_POLICIES[policy]
    except (KeyError, TypeError) as exc:
        choices = ", ".join(DAY_CLASH_POLICIES)
        raise ValueError(f"day_clash_policy phải là một trong: {choices}") from exc


def resolve_branch_relation_policy(
    policy: BranchRelationPolicy | None,
) -> BranchRelationPolicy:
    if policy is None:
        return BranchRelationPolicy()
    if not isinstance(policy, BranchRelationPolicy):
        raise ValueError("branch_relation_policy phải là BranchRelationPolicy")
    return policy


def palace_world_to_shiying(rank: int) -> tuple[int, int]:
    try:
        return {
            1: (6, 3),
            2: (1, 4),
            3: (2, 5),
            4: (3, 6),
            5: (4, 1),
            6: (5, 2),
            7: (4, 1),
            8: (3, 6),
        }[rank]
    except KeyError as exc:
        raise ValueError("Cấp cung phải nằm trong khoảng 1..8") from exc


def metadata_for(hexagram: Hexagram) -> HexagramMetadata:
    info = PALACE_MAP[hexagram.bits]
    shi, ying = palace_world_to_shiying(info["rank"])
    return HexagramMetadata(
        bits=hexagram.bits,
        name_vi=info["name_vi"],
        name_han=info["name_han"],
        king_wen=KING_WEN[info["name_han"]],
        upper=info["upper"],
        lower=info["lower"],
        palace=info["palace"],
        palace_element=PALACE_ELEMENT[info["palace"]],
        rank=info["rank"],
        rank_name=info["rank_name"],
        shi=shi,
        ying=ying,
    )


def trigram_element_relation(
    source_trigram: str, target_trigram: str
) -> TrigramElementRelation:
    source_element = PALACE_ELEMENT[source_trigram]
    target_element = PALACE_ELEMENT[target_trigram]
    relation = element_relation(source_element, target_element).replace("line", "target")
    labels = {
        "same": "Đồng hành",
        "source_generates_target": f"{source_trigram} sinh {target_trigram}",
        "target_generates_source": f"{target_trigram} sinh {source_trigram}",
        "source_controls_target": f"{source_trigram} khắc {target_trigram}",
        "target_controls_source": f"{target_trigram} khắc {source_trigram}",
    }
    return TrigramElementRelation(
        source_trigram=source_trigram,
        target_trigram=target_trigram,
        source_element=source_element,
        target_element=target_element,
        relation=relation,
        label=labels[relation],
    )


def _normalized_hexagram(values) -> Hexagram:
    return Hexagram.from_values(7 if value else 8 for value in values)


def _structural_hexagram(
    kind: str,
    hexagram: Hexagram,
    *,
    changed_position: int | None = None,
) -> StructuralHexagram:
    metadata = metadata_for(hexagram)
    return StructuralHexagram(
        kind=kind,
        hexagram=hexagram,
        metadata=metadata,
        lower_to_upper=trigram_element_relation(metadata.lower, metadata.upper),
        upper_to_lower=trigram_element_relation(metadata.upper, metadata.lower),
        changed_position=changed_position,
    )


def build_structural_analysis(hexagram: Hexagram) -> StructuralAnalysis:
    """Build polarity-only primary, mutual, reversed and opposite structures."""

    polarities = tuple(line.is_yang for line in hexagram.lines)
    normalized = _normalized_hexagram(polarities)
    mutual = _normalized_hexagram(
        (
            polarities[1],
            polarities[2],
            polarities[3],
            polarities[2],
            polarities[3],
            polarities[4],
        )
    )
    reversed_hexagram = _normalized_hexagram(reversed(polarities))
    opposite = _normalized_hexagram(not polarity for polarity in polarities)
    single_line_changes = []
    for position in hexagram.moving_positions:
        changed_polarities = list(polarities)
        changed_polarities[position - 1] = not changed_polarities[position - 1]
        single_line_changes.append(
            _structural_hexagram(
                "single-line",
                _normalized_hexagram(changed_polarities),
                changed_position=position,
            )
        )
    return StructuralAnalysis(
        primary=_structural_hexagram("primary", normalized),
        mutual=_structural_hexagram("mutual", mutual),
        reversed=_structural_hexagram("reversed", reversed_hexagram),
        opposite=_structural_hexagram("opposite", opposite),
        single_line_changes=tuple(single_line_changes),
    )


def six_relations(palace_element: str, line_element: str) -> str:
    if line_element == palace_element:
        return "Huynh đệ"
    if ELEMENT_GENERATES[palace_element] == line_element:
        return "Tử tôn"
    if ELEMENT_GENERATES[line_element] == palace_element:
        return "Phụ mẫu"
    if ELEMENT_CONTROLS[palace_element] == line_element:
        return "Thê tài"
    if ELEMENT_CONTROLS[line_element] == palace_element:
        return "Quan quỷ"
    raise RuntimeError("Không xác định được Lục thân")


def six_gods(day_stem: str) -> tuple[str, ...]:
    start = SIX_GODS_ORDER.index(SIX_GODS_BY_STEM[day_stem])
    return tuple(SIX_GODS_ORDER[(start + index) % 6] for index in range(6))


def void_branches(day_stem: str, day_branch: str) -> tuple[str, str]:
    stem_index, branch_index = stem_branch_indices(day_stem, day_branch)
    start = (branch_index - stem_index) % 12
    return BRANCHES[(start + 10) % 12], BRANCHES[(start + 11) % 12]


def element_relation(source_element: str, line_element: str) -> str:
    if source_element == line_element:
        return "same"
    if ELEMENT_GENERATES[source_element] == line_element:
        return "source_generates_line"
    if ELEMENT_GENERATES[line_element] == source_element:
        return "line_generates_source"
    if ELEMENT_CONTROLS[source_element] == line_element:
        return "source_controls_line"
    if ELEMENT_CONTROLS[line_element] == source_element:
        return "line_controls_source"
    raise RuntimeError("Không xác định được quan hệ ngũ hành")


def seasonal_state(month_branch: str, line_element: str) -> str:
    relation = element_relation(BRANCH_ELEMENT[month_branch], line_element)
    return SEASONAL_STATE_RULES[relation]


def influence_relation(line_branch: str, influence_branch: str) -> str:
    if line_branch == influence_branch:
        return "lam"
    return {
        "same": "dong_hanh",
        "source_generates_line": "sinh",
        "line_generates_source": "sinh_xuat",
        "source_controls_line": "bi_khac",
        "line_controls_source": "khac",
    }[element_relation(BRANCH_ELEMENT[influence_branch], BRANCH_ELEMENT[line_branch])]


def _relation_label(relation: str, influence: str) -> str:
    labels = {
        "month": {
            "lam": "Lâm Nguyệt kiến",
            "dong_hanh": "Đồng hành Nguyệt",
            "sinh": "Nguyệt sinh",
            "bi_khac": "Nguyệt khắc",
            "sinh_xuat": "Sinh Nguyệt",
            "khac": "Khắc Nguyệt",
        },
        "day": {
            "lam": "Lâm Nhật thần",
            "dong_hanh": "Đồng hành Nhật",
            "sinh": "Nhật sinh",
            "bi_khac": "Nhật khắc",
            "sinh_xuat": "Sinh Nhật",
            "khac": "Khắc Nhật",
        },
    }
    return labels[influence][relation]


def analyze_line_status(
    row: SixLineRow,
    day_stem: str,
    day_branch: str,
    month_branch: str,
    *,
    policy: str | DayClashPolicy = "strength",
) -> LineTimeStatus:
    resolved = resolve_day_clash_policy(policy)
    branch = row.branch
    month_relation = influence_relation(branch, month_branch)
    day_relation = influence_relation(branch, day_branch)
    state = seasonal_state(month_branch, row.element)
    empty = branch in void_branches(day_stem, day_branch)
    month_break = BRANCH_CLASH[month_branch] == branch
    day_clash = BRANCH_CLASH[day_branch] == branch
    month_combine = BRANCH_COMBINE[month_branch] == branch
    day_combine = BRANCH_COMBINE[day_branch] == branch

    hidden_moving = False
    day_break = False
    if day_clash and not row.is_moving and resolved.classify:
        day_supported = day_relation in ("sinh", "dong_hanh")
        strong = state in resolved.strong_seasonal_states
        hidden_moving = strong or (resolved.day_support_counts and day_supported)
        day_break = not hidden_moving

    labels = [
        _relation_label(month_relation, "month"),
        _relation_label(day_relation, "day"),
        state,
    ]
    if month_combine:
        labels.append("Nguyệt hợp")
    if day_combine:
        labels.append("Nhật hợp")
    if month_break:
        labels.append("Nguyệt phá")
    if day_clash:
        labels.append("Nhật xung")
    if hidden_moving:
        labels.append("Ám động")
    if day_break:
        labels.append("Nhật phá")
    if empty:
        labels.append("Tuần không")
    if empty and (day_clash or month_break):
        labels.append("Xung không")
    if empty and (day_combine or month_combine):
        labels.append("Hợp không")

    return LineTimeStatus(
        seasonal_state=state,
        month_relation=month_relation,
        day_relation=day_relation,
        month_combine=month_combine,
        day_combine=day_combine,
        empty=empty,
        month_break=month_break,
        day_clash=day_clash,
        hidden_moving=hidden_moving,
        day_break=day_break,
        clash_empty=empty and (day_clash or month_break),
        combine_empty=empty and (day_combine or month_combine),
        labels=tuple(labels),
    )


def build_rows(
    hexagram: Hexagram, day_stem: str, reference_palace_element: str
) -> tuple[SixLineRow, ...]:
    metadata = metadata_for(hexagram)
    gods = six_gods(day_stem)
    lower_branches = NAJIA_BRANCHES[metadata.lower][:3]
    upper_branches = NAJIA_BRANCHES[metadata.upper][3:]
    lower_stem, _ = NAJIA_STEMS[metadata.lower]
    _, upper_stem = NAJIA_STEMS[metadata.upper]
    branches = lower_branches + upper_branches
    stems = [lower_stem] * 3 + [upper_stem] * 3

    rows = []
    for line, branch, stem, god in zip(hexagram.lines, branches, stems, gods):
        element = BRANCH_ELEMENT[branch]
        role = (
            "Thế"
            if metadata.shi == line.position
            else "Ứng"
            if metadata.ying == line.position
            else ""
        )
        rows.append(
            SixLineRow(
                position=line.position,
                value=line.value,
                branch=branch,
                stem=stem,
                element=element,
                six_relation=six_relations(reference_palace_element, element),
                role=role,
                god=god,
            )
        )
    return tuple(rows)


def classify_branch_pair(
    first: BranchLineRef,
    second: BranchLineRef,
) -> BranchPairRelation | None:
    """Return every direct branch relation shared by two line occurrences."""

    flags = {
        "six_combine": BRANCH_COMBINE[first.branch] == second.branch,
        "six_clash": BRANCH_CLASH[first.branch] == second.branch,
        "three_punishment": (
            first.branch != second.branch
            and any(
                {first.branch, second.branch}.issubset(group)
                for group in THREE_PUNISHMENT_GROUPS
            )
        ),
        "self_punishment": (
            first.branch == second.branch
            and first.branch in SELF_PUNISHMENT_BRANCHES
            and first.position != second.position
        ),
        "harm": BRANCH_HARM[first.branch] == second.branch,
        "branch_break": BRANCH_BREAK[first.branch] == second.branch,
    }
    labels = tuple(
        label
        for flag, label in (
            ("six_combine", "Lục hợp"),
            ("six_clash", "Lục xung"),
            ("three_punishment", "Tam hình"),
            ("self_punishment", "Tự hình"),
            ("harm", "Tương hại"),
            ("branch_break", "Tương phá"),
        )
        if flags[flag]
    )
    if not labels:
        return None
    return BranchPairRelation(first=first, second=second, labels=labels, **flags)


def _relations_for_pairs(
    pairs,
) -> tuple[BranchPairRelation, ...]:
    return tuple(
        relation
        for first, second in pairs
        if (relation := classify_branch_pair(first, second)) is not None
    )


def _three_harmony_results(
    primary_refs: tuple[BranchLineRef, ...],
    changed_refs: tuple[BranchLineRef, ...],
    *,
    count_hidden_moving: bool,
) -> tuple[ThreeHarmonyResult, ...]:
    results: list[ThreeHarmonyResult] = []
    for element, branches in THREE_HARMONY_GROUPS.items():
        branch_set = set(branches)
        members = tuple(ref for ref in primary_refs if ref.branch in branch_set)
        present = tuple(
            branch
            for branch in branches
            if any(ref.branch == branch for ref in members)
        )
        missing = tuple(branch for branch in branches if branch not in present)
        if len(present) >= 2:
            active_branches = {
                ref.branch for ref in members
                if (ref.active if count_hidden_moving else ref.moving)
            }
            if not missing and len(active_branches) >= 2:
                rule = (
                    "three-primary-moving"
                    if len(active_branches) >= 3
                    else "two-primary-moving-one-static"
                )
                formed = True
            elif missing:
                rule = "missing-one-branch"
                formed = False
            else:
                rule = "insufficient-active-lines"
                formed = False
            results.append(
                ThreeHarmonyResult(
                    element=element,
                    branches=branches,
                    members=members,
                    present_branches=present,
                    missing_branches=missing,
                    scope="primary",
                    formed=formed,
                    formation_rule=rule,
                )
            )

    for positions, scope, rule in (
        ((1, 3), "inner-transformation", "inner-transformation"),
        ((4, 6), "outer-transformation", "outer-transformation"),
    ):
        if not all(primary_refs[position - 1].moving for position in positions):
            continue
        candidates = tuple(
            ref
            for ref in (*primary_refs, *changed_refs)
            if ref.position in positions
        )
        for element, branches in THREE_HARMONY_GROUPS.items():
            branch_set = set(branches)
            members = tuple(ref for ref in candidates if ref.branch in branch_set)
            present = tuple(
                branch for branch in branches if any(ref.branch == branch for ref in members)
            )
            if set(present) == branch_set:
                results.append(
                    ThreeHarmonyResult(
                        element=element,
                        branches=branches,
                        members=members,
                        present_branches=present,
                        missing_branches=(),
                        scope=scope,
                        formed=True,
                        formation_rule=rule,
                    )
                )
    return tuple(results)


def analyze_hexagram_branch_relations(
    primary_lines: tuple[AnalyzedLine, ...],
    changed_rows: tuple[SixLineRow, ...],
    *,
    policy: BranchRelationPolicy | None = None,
) -> HexagramBranchRelations:
    resolved = resolve_branch_relation_policy(policy)
    primary_refs = tuple(
        BranchLineRef(
            source="primary",
            position=line.row.position,
            branch=line.row.branch,
            moving=line.row.is_moving,
            hidden_moving=line.status.hidden_moving,
        )
        for line in primary_lines
    )
    changed_refs = tuple(
        BranchLineRef(
            source="changed",
            position=row.position,
            branch=row.branch,
            moving=primary_lines[row.position - 1].row.is_moving,
        )
        for row in changed_rows
    )

    primary_pairs = _relations_for_pairs(combinations(primary_refs, 2))
    primary_changed_pairs = _relations_for_pairs(
        (primary_refs[index], changed_refs[index])
        for index in range(6)
        if primary_refs[index].moving
    )
    changed_pairs = (
        _relations_for_pairs(combinations(changed_refs, 2))
        if resolved.include_changed_pairs
        else ()
    )
    corresponding = tuple(
        (primary_refs[index], primary_refs[index + 3]) for index in range(3)
    )
    return HexagramBranchRelations(
        primary_pairs=primary_pairs,
        primary_changed_pairs=primary_changed_pairs,
        changed_pairs=changed_pairs,
        three_harmonies=_three_harmony_results(
            primary_refs, changed_refs, count_hidden_moving=resolved.count_hidden_moving
        ),
        six_combine_hexagram=all(
            BRANCH_COMBINE[first.branch] == second.branch
            for first, second in corresponding
        ),
        six_clash_hexagram=all(
            BRANCH_CLASH[first.branch] == second.branch
            for first, second in corresponding
        ),
        changed_pairs_evaluated=resolved.include_changed_pairs,
        count_hidden_moving=resolved.count_hidden_moving,
    )


def build_hidden_spirits(
    primary_lines: tuple[AnalyzedLine, ...],
    primary_metadata: HexagramMetadata,
    day_stem: str,
    day_branch: str,
    month_branch: str,
) -> tuple[tuple[str, ...], tuple[HiddenSpirit, ...]]:
    """Borrow absent Six Relations from the pure hexagram of the palace."""

    present = {line.row.six_relation for line in primary_lines}
    missing = tuple(relation for relation in SIX_RELATIONS_ORDER if relation not in present)
    if not missing:
        return (), ()

    pure_bits = next(
        bits
        for bits, info in PALACE_MAP.items()
        if info["palace"] == primary_metadata.palace and info["rank"] == 1
    )
    pure_values = tuple(7 if pure_bits & (1 << index) else 8 for index in range(6))
    pure_rows = build_rows(
        Hexagram.from_values(pure_values), day_stem, primary_metadata.palace_element
    )
    relation_labels = {
        "source_generates_line": ("flying_generates_hidden", "Phi sinh Phục"),
        "line_generates_source": ("hidden_generates_flying", "Phục sinh Phi"),
        "source_controls_line": ("flying_controls_hidden", "Phi khắc Phục"),
        "line_controls_source": ("hidden_controls_flying", "Phục khắc Phi"),
    }
    spirits = []
    for missing_relation in missing:
        source_row = next(row for row in pure_rows if row.six_relation == missing_relation)
        hidden_row = SixLineRow(
            position=source_row.position,
            value=source_row.value,
            branch=source_row.branch,
            stem=source_row.stem,
            element=source_row.element,
            six_relation=source_row.six_relation,
            role="",
            god=source_row.god,
        )
        flying_line = primary_lines[hidden_row.position - 1]
        elemental = element_relation(flying_line.row.element, hidden_row.element)
        try:
            relation, label = relation_labels[elemental]
        except KeyError as exc:
            raise RuntimeError("Phi thần và Phục thần không thể đồng hành") from exc
        spirits.append(
            HiddenSpirit(
                hidden_row=hidden_row,
                hidden_status=analyze_line_status(
                    hidden_row,
                    day_stem,
                    day_branch,
                    month_branch,
                    policy="clash-only",
                ),
                flying_line=flying_line,
                relation=relation,
                relation_label=label,
            )
        )
    return missing, tuple(spirits)


def classify_moving_line_relation(
    primary: SixLineRow,
    changed: SixLineRow,
    month_branch: str,
    empty_branches: frozenset[str] | set[str] | tuple[str, ...],
) -> MovingLineRelation:
    if not primary.is_moving:
        raise ValueError("Chỉ phân loại quan hệ biến hóa cho hào thực sự động")
    if primary.position != changed.position:
        raise ValueError("Hào chủ và hào biến phải ở cùng vị trí")
    if changed.value != primary.value.changed:
        raise ValueError("Giá trị hào biến phải theo quy tắc 6 → 7 hoặc 9 → 8")

    flags = {
        "hoi_dau_sinh": False,
        "hoi_dau_khac": False,
        "hoa_dong_hanh": False,
        "sinh_xuat": False,
        "khac_xuat": False,
        "hoa_tien": False,
        "hoa_thoai": False,
        "hoa_hop": False,
        "hoa_xung": False,
        "hoa_khong": False,
        "hoa_pha": False,
        "hoa_mo": False,
        "hoa_tuyet": False,
        "phuc_ngam": False,
        "phan_ngam": False,
    }
    labels: list[str] = []
    original_branch = primary.branch
    changed_branch = changed.branch

    def mark(flag: str, label: str) -> None:
        """Keep the boolean result and display label in lockstep."""
        flags[flag] = True
        labels.append(label)

    if changed.element == primary.element:
        mark("hoa_dong_hanh", "Hóa đồng hành")
    elif ELEMENT_GENERATES[changed.element] == primary.element:
        mark("hoi_dau_sinh", "Hồi đầu sinh")
    elif ELEMENT_CONTROLS[changed.element] == primary.element:
        mark("hoi_dau_khac", "Hồi đầu khắc")
    elif ELEMENT_GENERATES[primary.element] == changed.element:
        mark("sinh_xuat", "Sinh xuất (hóa tiết khí)")
    elif ELEMENT_CONTROLS[primary.element] == changed.element:
        mark("khac_xuat", "Khắc xuất")

    if ADVANCING_BRANCH.get(original_branch) == changed_branch:
        mark("hoa_tien", "Hóa tiến thần")
    if RETREATING_BRANCH.get(original_branch) == changed_branch:
        mark("hoa_thoai", "Hóa thoái thần")
    if BRANCH_COMBINE[original_branch] == changed_branch:
        mark("hoa_hop", "Hóa hợp")
    if BRANCH_CLASH[original_branch] == changed_branch:
        mark("hoa_xung", "Hóa xung")
        mark("phan_ngam", "Phản ngâm")
    if original_branch == changed_branch:
        mark("phuc_ngam", "Phục ngâm")
    if changed_branch in empty_branches:
        mark("hoa_khong", "Hóa không")
    if BRANCH_CLASH[month_branch] == changed_branch:
        mark("hoa_pha", "Hóa phá")
    if ELEMENT_TOMB_BRANCH[primary.element] == changed_branch:
        mark("hoa_mo", "Hóa mộ")
    if ELEMENT_ABSOLUTE_BRANCH[primary.element] == changed_branch:
        mark("hoa_tuyet", "Hóa tuyệt")

    return MovingLineRelation(
        position=primary.position,
        value=primary.value,
        from_branch=original_branch,
        to_branch=changed_branch,
        from_element=primary.element,
        to_element=changed.element,
        labels=tuple(labels),
        **flags,
    )
