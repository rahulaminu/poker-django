"""JSON endpoints untuk sesi game.

Dua set path mengarah ke view yang sama:

* kontrak tim: ``/api/games/`` (dipakai frontend/history);
* alias PRD Akbar: ``/game/new/``, ``/game/<uuid>/``, ``/game/<uuid>/advance/``.

Response dibangun dari whitelist di ``services.game_service.serialize_game``.
"""

from __future__ import annotations

import json
import logging
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from .services import (
    GameServiceError,
    GameValidationError,
    advance_game,
    create_game,
    get_game_for_user,
    serialize_game,
)

logger = logging.getLogger(__name__)


def api_login_required(view):
    """Endpoint API mengembalikan 401 JSON, bukan redirect HTML."""

    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse(
                {
                    "error": {
                        "code": "AUTHENTICATION_REQUIRED",
                        "message": "Silakan masuk untuk melanjutkan.",
                        "details": {},
                    }
                },
                status=401,
            )
        return view(request, *args, **kwargs)

    return wrapped


def _error_response(exc: GameServiceError) -> JsonResponse:
    return JsonResponse(exc.to_dict(), status=exc.status)


def _unexpected_response(exc: Exception) -> JsonResponse:
    logger.exception("Unhandled game API error", exc_info=exc)
    return JsonResponse(
        {
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "Terjadi kesalahan server yang tidak terduga.",
                "details": {},
            }
        },
        status=500,
    )


def _read_json_body(request) -> dict:
    """Baca body JSON (atau form) menjadi dict; tolak tipe lain."""
    if not request.body:
        return {}
    if "json" in request.content_type:
        try:
            data = json.loads(request.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise GameValidationError("Isi request harus JSON yang valid.") from exc
    else:
        data = request.POST.dict()
    if not isinstance(data, dict):
        raise GameValidationError("Isi JSON harus berupa objek.")
    return data


@api_login_required
@require_POST
def new_game(request):
    """POST /api/games/ (alias: /game/new/) - buat sesi baru."""
    try:
        game = create_game(request.user)
        return JsonResponse({"data": serialize_game(game)}, status=201)
    except GameServiceError as exc:
        return _error_response(exc)
    except Exception as exc:  # pragma: no cover - jalur darurat
        return _unexpected_response(exc)


@login_required
def game_page(request):
    """Halaman meja poker: buat sesi baru dan kirim state awal ke template."""
    game = create_game(request.user)
    return render(
        request,
        "game/table.html",
        {
            "session_id": str(game.pk),
            "advance_url": reverse("game:api-game-advance", args=[game.pk]),
            "initial_state_json": json.dumps(serialize_game(game)),
            "dashboard_url": reverse("dashboard:home"),
        },
    )


@api_login_required
@require_GET
def game_detail(request, game_id):
    """GET /api/games/<uuid>/ (alias: /game/<uuid>/) - state aman."""
    try:
        game = get_game_for_user(request.user, game_id)
        return JsonResponse({"data": serialize_game(game)})
    except GameServiceError as exc:
        return _error_response(exc)
    except Exception as exc:  # pragma: no cover - jalur darurat
        return _unexpected_response(exc)


@api_login_required
@require_POST
def advance(request, game_id):
    """POST/advance - maju satu tahap.

    Body mendukung dua gaya:
        {\"expected_stage\": \"pre_flop\"}   (kontrak tim)
        {\"action\": \"ADVANCE\"}            (PRD Akbar)
    """
    try:
        payload = _read_json_body(request)

        session_id = payload.get("session_id")
        if session_id and str(session_id) != str(game_id):
            raise GameValidationError("session_id tidak cocok dengan URL.")

        game = advance_game(
            request.user,
            game_id,
            expected_stage=payload.get("expected_stage"),
            action=payload.get("action"),
        )
        return JsonResponse({"data": serialize_game(game)})
    except GameServiceError as exc:
        return _error_response(exc)
    except Exception as exc:  # pragma: no cover - jalur darurat
        return _unexpected_response(exc)
