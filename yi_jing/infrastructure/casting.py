from __future__ import annotations

import secrets
from dataclasses import dataclass
from typing import Protocol

from yi_jing.domain.models import Hexagram, LineValue


class CoinSource(Protocol):
    def flip(self) -> bool: ...


class SecretsCoinSource:
    def flip(self) -> bool:
        return bool(secrets.randbelow(2))


@dataclass(frozen=True, slots=True)
class CastLineResult:
    value: LineValue
    coins: tuple[bool, bool, bool]


class CoinCaster:
    def __init__(self, source: CoinSource | None = None) -> None:
        self.source = source or SecretsCoinSource()

    def cast_line(self) -> CastLineResult:
        coins = tuple(self.source.flip() for _ in range(3))
        return CastLineResult(LineValue(6 + sum(coins)), coins)  # type: ignore[arg-type]

    def cast(self) -> tuple[Hexagram, tuple[CastLineResult, ...]]:
        results = tuple(self.cast_line() for _ in range(6))
        return Hexagram.from_values(result.value for result in results), results
