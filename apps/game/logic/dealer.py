"""Dealer Texas Hold'em: membagi hole cards dan community cards.

Dealer hanya mengurus kartu. Tidak ada taruhan, chip, atau saldo.
"""

from __future__ import annotations

import random
from enum import Enum
from typing import List, Optional, Tuple

from .deck import Card, Deck


class DealError(Exception):
    """Dilempar saat urutan pembagian kartu tidak valid."""


class Stage(str, Enum):
    WAITING = "waiting"  # belum ada kartu dibagikan
    PREFLOP = "preflop"  # hole cards sudah dibagikan
    FLOP = "flop"
    TURN = "turn"
    RIVER = "river"


class Dealer:
    MIN_PLAYERS = 2
    MAX_PLAYERS = 10

    def __init__(
        self,
        num_players: int,
        deck: Optional[Deck] = None,
        rng: Optional[random.Random] = None,
        shuffle: bool = True,
    ) -> None:
        if not self.MIN_PLAYERS <= num_players <= self.MAX_PLAYERS:
            raise ValueError(
                f"Jumlah pemain harus {self.MIN_PLAYERS}-{self.MAX_PLAYERS}."
            )
        self.num_players = num_players
        self.deck = deck if deck is not None else Deck(rng=rng)
        if shuffle:
            self.deck.shuffle()
        self._hole_cards: List[Tuple[Card, Card]] = []
        self._community: List[Card] = []
        self._stage = Stage.WAITING

    @property
    def stage(self) -> Stage:
        return self._stage

    @property
    def hole_cards(self) -> Tuple[Tuple[Card, Card], ...]:
        """Hole cards per pemain, indeks 0..num_players-1."""
        return tuple(self._hole_cards)

    @property
    def community_cards(self) -> Tuple[Card, ...]:
        return tuple(self._community)

    def deal_hole_cards(self) -> Tuple[Tuple[Card, Card], ...]:
        """Bagikan 2 kartu per pemain, bergiliran satu-satu seperti di meja."""
        self._require(Stage.WAITING, "hole cards")
        first = self.deck.draw(self.num_players)
        second = self.deck.draw(self.num_players)
        self._hole_cards = list(zip(first, second))
        self._stage = Stage.PREFLOP
        return self.hole_cards

    def deal_flop(self) -> Tuple[Card, ...]:
        self._require(Stage.PREFLOP, "flop")
        self._community.extend(self.deck.draw(3))
        self._stage = Stage.FLOP
        return self.community_cards

    def deal_turn(self) -> Tuple[Card, ...]:
        self._require(Stage.FLOP, "turn")
        self._community.extend(self.deck.draw(1))
        self._stage = Stage.TURN
        return self.community_cards

    def deal_river(self) -> Tuple[Card, ...]:
        self._require(Stage.TURN, "river")
        self._community.extend(self.deck.draw(1))
        self._stage = Stage.RIVER
        return self.community_cards

    def deal_all(self) -> None:
        """Bagikan semua kartu sampai river (berguna untuk simulasi/test)."""
        self.deal_hole_cards()
        self.deal_flop()
        self.deal_turn()
        self.deal_river()

    def _require(self, expected: Stage, what: str) -> None:
        if self._stage is not expected:
            raise DealError(
                f"Tidak bisa membagikan {what} pada stage '{self._stage.value}' "
                f"(harus '{expected.value}')."
            )
