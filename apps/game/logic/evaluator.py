"""Evaluasi tangan poker: 5 kartu terbaik dari 5-7 kartu.

Hand dinilai sebagai ``HandRank(category, tiebreakers)``. Dua HandRank dapat
dibandingkan langsung (``<``, ``>``, ``==``). Royal Flush diperlakukan sebagai
Straight Flush dengan high card Ace.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from enum import IntEnum
from itertools import combinations
from typing import Any, Dict, Iterable, Iterator, Optional, Sequence, Tuple

from .deck import Card, Rank


class HandCategory(IntEnum):
    HIGH_CARD = 1
    ONE_PAIR = 2
    TWO_PAIR = 3
    THREE_OF_A_KIND = 4
    STRAIGHT = 5
    FLUSH = 6
    FULL_HOUSE = 7
    FOUR_OF_A_KIND = 8
    STRAIGHT_FLUSH = 9

    @property
    def label(self) -> str:
        return self.name.replace("_", " ").title().replace(" Of A ", " of a ")


@dataclass(frozen=True, order=True)
class HandRank:
    """Nilai sebuah tangan. Hanya ``category`` dan ``tiebreakers`` yang
    menentukan perbandingan; ``best_five`` hanya informasi."""

    category: HandCategory
    tiebreakers: Tuple[int, ...]
    best_five: Tuple[Card, ...] = field(default=(), compare=False)

    @property
    def is_royal_flush(self) -> bool:
        return self.category is HandCategory.STRAIGHT_FLUSH and self.tiebreakers == (
            int(Rank.ACE),
        )

    @property
    def name(self) -> str:
        return "Royal Flush" if self.is_royal_flush else self.category.label

    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": int(self.category),
            "name": self.name,
            "tiebreakers": list(self.tiebreakers),
            "best_five": [c.to_dict() for c in self.best_five],
        }


def _straight_high(ranks_desc: Sequence[int]) -> Optional[int]:
    """Kembalikan rank tertinggi straight, atau None.

    ``ranks_desc``: 5 rank berbeda, terurut menurun. Ace bisa tinggi
    (10-J-Q-K-A) atau rendah (A-2-3-4-5, high card = 5). Tidak ada wrap-around.
    """
    if ranks_desc[0] - ranks_desc[4] == 4:
        return ranks_desc[0]
    if tuple(ranks_desc) == (14, 5, 4, 3, 2):
        return 5
    return None


def evaluate_five(cards: Iterable[Card]) -> HandRank:
    """Evaluasi tepat 5 kartu."""
    hand = tuple(cards)
    if len(hand) != 5:
        raise ValueError(f"evaluate_five butuh 5 kartu, diterima {len(hand)}.")
    if len(set(hand)) != 5:
        raise ValueError("Kartu duplikat terdeteksi.")

    counts = Counter(int(c.rank) for c in hand)
    # Urut berdasarkan (jumlah, rank) menurun -> langsung jadi urutan tie-breaker
    groups = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    pattern = tuple(n for _, n in groups)
    ordered = tuple(r for r, _ in groups)
    is_flush = len({c.suit for c in hand}) == 1
    straight_high = _straight_high(ordered) if pattern == (1, 1, 1, 1, 1) else None

    if straight_high is not None and is_flush:
        category, tb = HandCategory.STRAIGHT_FLUSH, (straight_high,)
    elif pattern == (4, 1):
        category, tb = HandCategory.FOUR_OF_A_KIND, ordered
    elif pattern == (3, 2):
        category, tb = HandCategory.FULL_HOUSE, ordered
    elif is_flush:
        category, tb = HandCategory.FLUSH, ordered
    elif straight_high is not None:
        category, tb = HandCategory.STRAIGHT, (straight_high,)
    elif pattern == (3, 1, 1):
        category, tb = HandCategory.THREE_OF_A_KIND, ordered
    elif pattern == (2, 2, 1):
        category, tb = HandCategory.TWO_PAIR, ordered
    elif pattern == (2, 1, 1, 1):
        category, tb = HandCategory.ONE_PAIR, ordered
    else:
        category, tb = HandCategory.HIGH_CARD, ordered

    shown = sorted(
        hand,
        key=lambda c: (counts[int(c.rank)], int(c.rank), c.suit.value),
        reverse=True,
    )
    if straight_high == 5:  # wheel: A-2-3-4-5 -> tampilkan 5-4-3-2-A
        shown = shown[1:] + shown[:1]
    return HandRank(category, tb, tuple(shown))


def iter_five_card_combinations(cards: Iterable[Card]) -> Iterator[Tuple[Card, ...]]:
    """Semua kombinasi 5 kartu (7 kartu -> 21 kombinasi)."""
    return combinations(tuple(cards), 5)


def evaluate_best(cards: Iterable[Card]) -> HandRank:
    """Cari 5 kartu terbaik dari 5-7 kartu (hole + community)."""
    pool = tuple(cards)
    if not 5 <= len(pool) <= 7:
        raise ValueError(f"Butuh 5-7 kartu, diterima {len(pool)}.")
    if len(set(pool)) != len(pool):
        raise ValueError("Kartu duplikat terdeteksi.")
    return max(evaluate_five(combo) for combo in iter_five_card_combinations(pool))
