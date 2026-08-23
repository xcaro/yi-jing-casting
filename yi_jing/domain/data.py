"""Immutable domain views of the canonical Yi Jing reference tables."""

from types import MappingProxyType

from yi_jing.domain import reference_data as source


def _mapping(name):
    return MappingProxyType(dict(getattr(source, name)))


ADVANCING_BRANCH = _mapping("ADVANCING_BRANCH")
BRANCH_CLASH = _mapping("BRANCH_CLASH")
BRANCH_COMBINE = _mapping("BRANCH_COMBINE")
BRANCH_ELEMENT = _mapping("BRANCH_ELEMENT")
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

BRANCHES = tuple(source.BRANCHES)
SIX_GODS_ORDER = tuple(source.SIX_GODS_ORDER)
STEMS = tuple(source.STEMS)
