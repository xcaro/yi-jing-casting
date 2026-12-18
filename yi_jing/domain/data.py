"""Immutable domain views of the canonical Yi Jing reference tables."""

from types import MappingProxyType

from yi_jing.domain import reference_data as source


def _mapping(name):
    return MappingProxyType(dict(getattr(source, name)))


ADVANCING_BRANCH = _mapping("ADVANCING_BRANCH")
BRANCH_CLASH = _mapping("BRANCH_CLASH")
BRANCH_COMBINE = _mapping("BRANCH_COMBINE")
BRANCH_BREAK = _mapping("BRANCH_BREAK")
BRANCH_ELEMENT = _mapping("BRANCH_ELEMENT")
BRANCH_HARM = _mapping("BRANCH_HARM")
BRANCH_INDEX = _mapping("BRANCH_INDEX")
ELEMENT_ABSOLUTE_BRANCH = _mapping("ELEMENT_ABSOLUTE_BRANCH")
ELEMENT_CONTROLS = _mapping("ELEMENT_CONTROLS")
ELEMENT_GENERATES = _mapping("ELEMENT_GENERATES")
ELEMENT_TOMB_BRANCH = _mapping("ELEMENT_TOMB_BRANCH")
KING_WEN = _mapping("KING_WEN")
NAJIA_BRANCHES = MappingProxyType(
    {name: tuple(branches) for name, branches in source.NAJIA_BRANCHES.items()}
)
NAJIA_STEMS = _mapping("NAJIA_STEMS")
PALACE_ELEMENT = _mapping("PALACE_ELEMENT")
PALACE_MAP = MappingProxyType(
    {bits: MappingProxyType(dict(info)) for bits, info in source.PALACE_MAP.items()}
)
RETREATING_BRANCH = _mapping("RETREATING_BRANCH")
SEASONAL_STATE_RULES = _mapping("SEASONAL_STATE_RULES")
SIX_GODS_BY_STEM = _mapping("SIX_GODS_BY_STEM")
BRANCH_PAIR_RELATION_DEFINITIONS = _mapping("BRANCH_PAIR_RELATION_DEFINITIONS")
THREE_HARMONY_FORMATION_DEFINITIONS = _mapping("THREE_HARMONY_FORMATION_DEFINITIONS")
THREE_HARMONY_GROUPS = MappingProxyType(
    {element: tuple(branches) for element, branches in source.THREE_HARMONY_GROUPS.items()}
)

BRANCHES = tuple(source.BRANCHES)
SELF_PUNISHMENT_BRANCHES = frozenset(source.SELF_PUNISHMENT_BRANCHES)
SIX_RELATIONS_ORDER = tuple(source.SIX_RELATIONS_ORDER)
SIX_GODS_ORDER = tuple(source.SIX_GODS_ORDER)
STEMS = tuple(source.STEMS)
THREE_PUNISHMENT_GROUPS = tuple(
    frozenset(group) for group in source.THREE_PUNISHMENT_GROUPS
)


def stem_branch_indices(stem: str, branch: str) -> tuple[int, int]:
    """The 60-day cycle pairs stems and branches of the same polarity."""
    if stem not in STEMS:
        raise ValueError(f"Thiên can không hợp lệ: {stem}")
    if branch not in BRANCHES:
        raise ValueError(f"Địa chi không hợp lệ: {branch}")
    stem_index, branch_index = STEMS.index(stem), BRANCH_INDEX[branch]
    if stem_index % 2 != branch_index % 2:
        raise ValueError(f"Cặp Can Chi không có trong vòng lục thập hoa giáp: {stem} {branch}")
    return stem_index, branch_index
