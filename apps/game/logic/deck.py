"""Representasi kartu dan deck standar 52 kartu.

Modul ini murni Python (tanpa Django) sehingga dapat diuji dan dipakai ulang.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum, IntEnum
from typing import Dict, Iterable, List, Optional, Tuple


class DeckError(Exception):
    """Error dasar untuk operasi deck."""


class DeckEmptyError(DeckError):
    """Dilempar saat meminta kartu lebih banyak dari sisa deck."""


class Suit(str, Enum):
    CLUBS = "c"
    DIAMONDS = "d"
    HEARTS = "h"
    SPADES = "s"


class Rank(IntEnum):
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14

    @property
    def symbol(self) -> str:
        return _RANK_TO_SYMBOL[int(self)]


_RANK_TO_SYMBOL: Dict[int, str] = {
    2: "2",
    3: "3",
    4: "4",
    5: "5",
    6: "6",
    7: "7",
    8: "8",
    9: "9",
    10: "T",
    11: "J",
    12: "Q",
    13: "K",
    14: "A",
}
_SYMBOL_TO_RANK: Dict[str, Rank] = {s: Rank(r) for r, s in _RANK_TO_SYMBOL.items()}


@dataclass(frozen=True)
class Card:
    """Satu kartu (immutable, hashable). Contoh: ``Card.from_str("As")``."""

    rank: Rank
    suit: Suit

    def __post_init__(self) -> None:
        # Izinkan Card(14, "s") selain Card(Rank.ACE, Suit.SPADES).
        object.__setattr__(self, "rank", Rank(self.rank))
        object.__setattr__(self, "suit", Suit(self.suit))

    def __str__(self) -> str:
        return f"{self.rank.symbol}{self.suit.value}"

    def __repr__(self) -> str:
        return f"Card('{self}')"

    @classmethod
    def from_str(cls, text: str) -> "Card":
        """Parse notasi singkat: ``"As"``, ``"Td"``, ``"10h"``, ``"2c"``."""
        text = text.strip()
        if len(text) < 2:
            raise ValueError(f"Notasi kartu tidak valid: {text!r}")
        rank_part, suit_part = text[:-1].upper(), text[-1].lower()
        if rank_part == "10":
            rank_part = "T"
        if rank_part not in _SYMBOL_TO_RANK:
            raise ValueError(f"Rank tidak valid: {text!r}")
        try:
            suit = Suit(suit_part)
        except ValueError:
            raise ValueError(f"Suit tidak valid: {text!r}") from None
        return cls(_SYMBOL_TO_RANK[rank_part], suit)

    def to_dict(self) -> Dict[str, str]:
        """Format data contract untuk JSON: ``{"rank": "A", "suit": "s"}``."""
        return {"rank": self.rank.symbol, "suit": self.suit.value}

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> "Card":
        return cls.from_str(f"{data['rank']}{data['suit']}")


class Deck:
    """Deck standar 52 kartu unik.

    ``rng`` default memakai ``random.SystemRandom`` (acak berbasis OS).
    Untuk test yang deterministik, kirim ``random.Random(seed)``.
    ``cards`` opsional untuk membuat deck dengan urutan tertentu (untuk test).
    """

    SIZE = 52

    def __init__(
        self,
        rng: Optional[random.Random] = None,
        cards: Optional[Iterable[Card]] = None,
    ) -> None:
        self._rng = rng if rng is not None else random.SystemRandom()
        if cards is None:
            self._cards: List[Card] = [Card(r, s) for s in Suit for r in Rank]
        else:
            self._cards = list(cards)
            if len(set(self._cards)) != len(self._cards):
                raise DeckError("Deck tidak boleh berisi kartu duplikat.")

    def shuffle(self) -> None:
        self._rng.shuffle(self._cards)

    def draw(self, count: int = 1) -> List[Card]:
        """Ambil ``count`` kartu dari atas deck (kartu dihapus dari deck)."""
        if count < 0:
            raise ValueError("count tidak boleh negatif.")
        if count > len(self._cards):
            raise DeckEmptyError(
                f"Diminta {count} kartu, sisa deck hanya {len(self._cards)}."
            )
        drawn = self._cards[:count]
        del self._cards[:count]
        return drawn

    @property
    def cards(self) -> Tuple[Card, ...]:
        return tuple(self._cards)

    def __len__(self) -> int:
        return len(self._cards)

    def __iter__(self):
        return iter(tuple(self._cards))
