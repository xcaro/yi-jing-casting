from __future__ import annotations

from math import comb

from yi_jing.domain.models import (
    CastingStatistics,
    LineValue,
    LineValueProbability,
    MovingLineCountProbability,
    RationalProbability,
)


def casting_statistics() -> CastingStatistics:
    """Return the exact probability model for six independent three-coin lines."""

    line_weights = (1, 3, 3, 1)
    line_values = tuple(
        LineValueProbability(value, RationalProbability(weight, 8))
        for value, weight in zip(LineValue, line_weights)
    )
    moving_counts = tuple(
        MovingLineCountProbability(
            count,
            RationalProbability(comb(6, count) * 3 ** (6 - count), 4**6),
        )
        for count in range(7)
    )
    no_moving = RationalProbability(3**6, 4**6)
    return CastingStatistics(
        line_values=line_values,
        moving_line=RationalProbability(1, 4),
        moving_line_counts=moving_counts,
        no_moving_lines=no_moving,
        at_least_one_moving_line=RationalProbability(
            no_moving.denominator - no_moving.numerator,
            no_moving.denominator,
        ),
        primary_hexagram=RationalProbability(1, 64),
    )
