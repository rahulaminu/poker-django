"""Model sesi game.

Satu ``GameSession`` adalah satu permainan Player vs CPU milik satu User.
Field mengikuti ``docs/database-erd.md`` (keputusan bersama tim): hasil
disimpan langsung di sesi, tidak ada tabel ``GameResult`` terpisah.

Kartu CPU, urutan deck, dan kartu burn adalah data internal server. Field
tersebut tidak pernah dimasukkan ke response API sebelum Showdown.
"""

from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models


class GameSession(models.Model):
    """Satu sesi Texas Hold'em heads-up antara User dan CPU."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        COMPLETED = "completed", "Completed"

    class Stage(models.TextChoices):
        PRE_FLOP = "pre_flop", "Pre-Flop"
        FLOP = "flop", "Flop"
        TURN = "turn", "Turn"
        RIVER = "river", "River"
        SHOWDOWN = "showdown", "Showdown"

    class Winner(models.TextChoices):
        PLAYER = "player", "Player"
        CPU = "cpu", "CPU"
        DRAW = "draw", "Draw"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="game_sessions",
    )

    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.ACTIVE,
        db_index=True,
    )
    stage = models.CharField(
        max_length=16,
        choices=Stage.choices,
        default=Stage.PRE_FLOP,
    )

    # Hole cards (server-side untuk CPU).
    player_cards = models.JSONField(default=list, blank=True)
    cpu_cards = models.JSONField(default=list, blank=True)

    # Board dan sisa deck.
    community_cards = models.JSONField(default=list, blank=True)
    deck_order = models.JSONField(default=list, blank=True)
    next_card_index = models.PositiveSmallIntegerField(default=0)
    burned_cards = models.JSONField(default=list, blank=True)

    # Hasil Showdown (null sampai sesi selesai).
    winner = models.CharField(
        max_length=16,
        choices=Winner.choices,
        null=True,
        blank=True,
    )
    player_hand_category = models.CharField(max_length=64, null=True, blank=True)
    cpu_hand_category = models.CharField(max_length=64, null=True, blank=True)
    player_best_five = models.JSONField(null=True, blank=True)
    cpu_best_five = models.JSONField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "created_at"], name="games_user_created_idx"),
            models.Index(fields=["user", "status"], name="games_user_status_idx"),
        ]

    def __str__(self) -> str:
        return f"GameSession {self.pk} ({self.user}) - {self.stage}"

    @property
    def is_finished(self) -> bool:
        return self.status == self.Status.COMPLETED

    # --- Alias sesuai PRD individual (Akbar) ---------------------------------
    # Kontrak tim memakai `winner`/`burned_cards`; PRD memakai `outcome`/
    # `burn_cards`. Alias ini hanya untuk konsumsi internal, bukan field DB.

    @property
    def outcome(self) -> str | None:
        """Hasil dengan format PRD: PLAYER_WIN / CPU_WIN / DRAW.

        Setter diperlukan karena history service Hafiz menganotasi queryset
        dengan alias ``outcome`` (Django memanggil ``setattr`` pada instance).
        """
        if hasattr(self, "_outcome_override"):
            return self._outcome_override
        if self.winner == self.Winner.PLAYER:
            return "PLAYER_WIN"
        if self.winner == self.Winner.CPU:
            return "CPU_WIN"
        if self.winner == self.Winner.DRAW:
            return "DRAW"
        return None

    @outcome.setter
    def outcome(self, value: str | None) -> None:
        self._outcome_override = value

    @property
    def burn_cards(self) -> list:
        return self.burned_cards
