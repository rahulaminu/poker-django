"""Service untuk membuat, mengambil, dan memajukan sesi game.

Backend adalah satu-satunya sumber kebenaran: deck, pembagian kartu, stage,
evaluasi, dan pemenang semuanya dihitung di sini memakai engine Adit.
"""

from __future__ import annotations

from datetime import datetime, timezone as dt_timezone
from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from django.utils import timezone

from apps.game.logic import Deck, evaluate_best, determine_winners
from apps.game.models import GameSession

from .stage_service import (
    BURN_COUNT,
    COMMUNITY_COUNT,
    NEXT_STAGE,
    STAGE_LABELS,
    cards_from_dicts,
    cards_to_dicts,
    hand_name,
    is_valid_stage,
    next_stage,
    take_cards,
    validate_transition,
)


# --- Error aplikasi -----------------------------------------------------------

class GameServiceError(Exception):
    """Error domain yang aman dikirim sebagai response JSON."""

    status = 500
    code = "INTERNAL_ERROR"
    default_message = "Terjadi kesalahan pada permainan."

    def __init__(self, message: str | None = None, details: dict | None = None):
        self.message = message or self.default_message
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        return {
            "error": {
                "code": self.code,
                "message": self.message,
                "details": self.details,
            }
        }


class GameValidationError(GameServiceError):
    status = 400
    code = "VALIDATION_ERROR"
    default_message = "Isi request atau expected_stage tidak valid."


class GameNotFoundError(GameServiceError):
    status = 404
    code = "GAME_NOT_FOUND"
    default_message = "Sesi permainan tidak ditemukan."


class StageConflictError(GameServiceError):
    status = 409
    code = "STAGE_CONFLICT"
    default_message = "Tahap telah berubah. Segarkan keadaan meja dan coba lagi."


class GameAlreadyCompletedError(GameServiceError):
    status = 409
    code = "GAME_ALREADY_COMPLETED"
    default_message = "Permainan ini sudah selesai."


class InvalidGameStageError(GameServiceError):
    """Alias PRD untuk transisi stage yang tidak diperbolehkan."""

    status = 409
    code = "INVALID_GAME_STAGE"
    default_message = "Permainan tidak dapat lanjut dari tahap ini."


# --- Query --------------------------------------------------------------------

def get_game_for_user(user, game_id) -> GameSession:
    """Ambil sesi milik ``user``. Sesi orang lain dianggap tidak ditemukan."""
    try:
        game = GameSession.objects.filter(pk=game_id, user=user).first()
    except (DjangoValidationError, ValueError, TypeError):
        game = None
    if game is None:
        raise GameNotFoundError()
    return game


# --- Creation -----------------------------------------------------------------

def create_game(user) -> GameSession:
    """Buat deck baru, bagikan dua hole card per pihak, dan mulai PRE_FLOP."""
    deck = Deck()
    deck.shuffle()

    # Bergiliran seperti di meja: Player, CPU, Player, CPU.
    first = deck.draw(2)
    second = deck.draw(2)
    player_cards = cards_to_dicts([first[0], second[0]])
    cpu_cards = cards_to_dicts([first[1], second[1]])

    return GameSession.objects.create(
        user=user,
        status=GameSession.Status.ACTIVE,
        stage=GameSession.Stage.PRE_FLOP,
        player_cards=player_cards,
        cpu_cards=cpu_cards,
        community_cards=[],
        deck_order=cards_to_dicts(deck.cards),
        next_card_index=0,
        burned_cards=[],
    )


# --- Advance ------------------------------------------------------------------

def advance_game(
    user,
    game_id,
    expected_stage: str | None = None,
    action: str | None = None,
) -> GameSession:
    """Majukan sesi tepat satu tahap secara atomic.

    ``expected_stage`` (kontrak tim) dipakai untuk mendeteksi tab usang dan
    request ganda. ``action`` (PRD) harus ``ADVANCE`` bila dikirim.
    """
    if action is not None and str(action).upper() != "ADVANCE":
        raise GameValidationError("Hanya aksi 'ADVANCE' yang didukung.")
    if expected_stage is not None and not is_valid_stage(expected_stage):
        raise GameValidationError(f"expected_stage tidak dikenal: {expected_stage!r}")

    with transaction.atomic():
        try:
            game = (
                GameSession.objects.select_for_update()
                .filter(pk=game_id, user=user)
                .first()
            )
        except (DjangoValidationError, ValueError, TypeError):
            game = None
        if game is None:
            raise GameNotFoundError()

        if game.is_finished or game.stage == GameSession.Stage.SHOWDOWN:
            raise GameAlreadyCompletedError()
        if expected_stage is not None and expected_stage != game.stage:
            raise StageConflictError(
                f"Tahap di server adalah {game.stage!r}, bukan {expected_stage!r}."
            )

        target = next_stage(game.stage)
        if target is None:
            raise InvalidGameStageError()
        try:
            validate_transition(game.stage, target)
        except ValueError as exc:
            raise InvalidGameStageError(str(exc)) from exc

        if target == GameSession.Stage.SHOWDOWN:
            _finish_showdown(game)
        else:
            burn_count = BURN_COUNT[target]
            if burn_count:
                burned, game.next_card_index = take_cards(
                    game.deck_order, game.next_card_index, burn_count
                )
                game.burned_cards = list(game.burned_cards) + burned

            new_cards = COMMUNITY_COUNT[target] - COMMUNITY_COUNT[game.stage]
            drawn, game.next_card_index = take_cards(
                game.deck_order, game.next_card_index, new_cards
            )
            game.community_cards = list(game.community_cards) + drawn
            game.stage = target

        game.save(
            update_fields=[
                "stage",
                "status",
                "community_cards",
                "burned_cards",
                "deck_order",
                "next_card_index",
                "winner",
                "player_hand_category",
                "cpu_hand_category",
                "player_best_five",
                "cpu_best_five",
                "completed_at",
                "updated_at",
            ]
        )
    return game


def _finish_showdown(game: GameSession) -> None:
    """Evaluasi tangan, tentukan pemenang, dan simpan hasil ke sesi."""
    hole_cards = {
        "player": cards_from_dicts(game.player_cards),
        "cpu": cards_from_dicts(game.cpu_cards),
    }
    board = cards_from_dicts(game.community_cards)

    result = determine_winners(hole_cards, board)
    game.winner = (
        GameSession.Winner.DRAW if result.is_draw else result.winners[0]
    )

    player_hand = result.hand_ranks["player"]
    cpu_hand = result.hand_ranks["cpu"]
    game.player_hand_category = player_hand.name
    game.cpu_hand_category = cpu_hand.name
    game.player_best_five = cards_to_dicts(player_hand.best_five)
    game.cpu_best_five = cards_to_dicts(cpu_hand.best_five)

    game.stage = GameSession.Stage.SHOWDOWN
    game.status = GameSession.Status.COMPLETED
    game.completed_at = timezone.now()


# --- Serializer / response builder -------------------------------------------

def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if timezone.is_aware(value):
        value = value.astimezone(dt_timezone.utc)
    return value.isoformat().replace("+00:00", "Z")


def _hand_payload(hand, best_five_json: list) -> dict[str, Any]:
    return {
        "category": hand.category.name.lower(),
        "display_name": hand_name(hand.name),
        # Kontrak tim memakai daftar kode; PRD memakai objek kartu lengkap.
        "best_five_cards": [card["code"] for card in best_five_json],
        "best_five": best_five_json,
        "tiebreakers": list(hand.tiebreakers),
    }


def serialize_game(game: GameSession) -> dict[str, Any]:
    """Bangun response whitelist sesuai stage.

    Sebelum Showdown tidak ada ``cpu_cards``, ``deck_order``,
    ``burned_cards``/``burn_cards``, ``next_card_index``, maupun evaluasi.
    """
    finished = game.is_finished
    state: dict[str, Any] = {
        # Kontrak tim.
        "id": str(game.pk),
        "status": game.status,
        "stage": game.stage,
        "stage_label": STAGE_LABELS.get(game.stage, game.stage),
        "player_cards": game.player_cards,
        "community_cards": game.community_cards,
        "next_stage": NEXT_STAGE.get(game.stage),
        "result": None,
        "created_at": _iso(game.created_at),
        "updated_at": _iso(game.updated_at),
        # Alias PRD.
        "game_id": str(game.pk),
        "available_action": "ADVANCE" if not finished else None,
        "is_showdown": finished,
        "completed_at": _iso(game.completed_at),
    }

    if finished:
        state["cpu_cards"] = game.cpu_cards

        try:
            player_hand = evaluate_best(
                (*cards_from_dicts(game.player_cards), *cards_from_dicts(game.community_cards))
            )
            cpu_hand = evaluate_best(
                (*cards_from_dicts(game.cpu_cards), *cards_from_dicts(game.community_cards))
            )
            player_payload = _hand_payload(player_hand, game.player_best_five or [])
            cpu_payload = _hand_payload(cpu_hand, game.cpu_best_five or [])
        except (ValueError, KeyError, TypeError):
            # Field tersimpan tetap dipakai bila evaluasi ulang gagal.
            player_payload = {
                "display_name": hand_name(game.player_hand_category or ""),
                "best_five_cards": [
                    c["code"] for c in (game.player_best_five or [])
                ],
            }
            cpu_payload = {
                "display_name": hand_name(game.cpu_hand_category or ""),
                "best_five_cards": [c["code"] for c in (game.cpu_best_five or [])],
            }

        winner_labels = {
            GameSession.Winner.PLAYER: "Kamu menang!",
            GameSession.Winner.CPU: "CPU menang",
            GameSession.Winner.DRAW: "Hasil seri",
        }
        points = {
            GameSession.Winner.PLAYER: 3,
            GameSession.Winner.CPU: 0,
            GameSession.Winner.DRAW: 1,
        }
        state["result"] = {
            "winner": game.winner,
            "outcome": game.outcome,
            "winner_label": winner_labels.get(game.winner, ""),
            "points_earned": points.get(game.winner, 0),
            "player_hand": player_payload,
            "cpu_hand": cpu_payload,
            # Alias untuk frontend Fariz.
            "player_evaluation": player_payload,
            "cpu_evaluation": cpu_payload,
        }

    return state
