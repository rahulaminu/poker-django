"""Penentuan pemenang / draw pada showdown."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Hashable, Mapping, Sequence, Tuple

from .deck import Card
from .evaluator import HandRank, evaluate_best


@dataclass(frozen=True)
class GameResult:
    """Hasil showdown.

    ``winners``: satu id jika ada pemenang tunggal, beberapa id jika seri.
    ``is_draw``: True jika lebih dari satu pemenang (pot dibagi).
    ``hand_ranks``: HandRank setiap pemain.
    """

    winners: Tuple[Hashable, ...]
    is_draw: bool
    hand_ranks: Mapping[Hashable, HandRank]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "winners": list(self.winners),
            "is_draw": self.is_draw,
            "hands": {str(pid): r.to_dict() for pid, r in self.hand_ranks.items()},
        }


def compare_hands(a: HandRank, b: HandRank) -> int:
    """1 jika a menang, -1 jika b menang, 0 jika seri."""
    return (a > b) - (a < b)


def determine_winners(
    hole_cards: Mapping[Hashable, Sequence[Card]],
    community_cards: Sequence[Card],
) -> GameResult:
    """Tentukan pemenang saat showdown (2 hole cards + 5 community cards)."""
    if not hole_cards:
        raise ValueError("Minimal harus ada satu pemain.")
    if len(community_cards) != 5:
        raise ValueError("Showdown membutuhkan tepat 5 community cards.")
    for pid, cards in hole_cards.items():
        if len(cards) != 2:
            raise ValueError(f"Pemain {pid!r} harus punya tepat 2 hole cards.")

    all_cards = list(community_cards)
    for cards in hole_cards.values():
        all_cards.extend(cards)
    if len(set(all_cards)) != len(all_cards):
        raise ValueError("Kartu duplikat terdeteksi antar pemain/board.")

    ranks = {
        pid: evaluate_best((*cards, *community_cards))
        for pid, cards in hole_cards.items()
    }
    best = max(ranks.values())
    winners = tuple(pid for pid, r in ranks.items() if r == best)
    return GameResult(winners=winners, is_draw=len(winners) > 1, hand_ranks=ranks)
