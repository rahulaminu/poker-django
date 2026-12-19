"""State machine tahap game dan konversi kartu engine <-> JSON kontrak.

Engine Adit (``apps/game/logic``) memakai notasi ``As``, ``Td``, dst.
Kontrak API tim memakai objek ``{\"rank\": \"A\", \"suit\": \"S\", \"code\": \"AS\"}``.
Semua konversi dilakukan di sini agar service tidak mengulang logika.
"""

from __future__ import annotations

from typing import Any, Iterable, Sequence

from apps.game.logic import Card

# Urutan dan jumlah kartu board sesuai aturan bersama.
STAGES: tuple[str, ...] = ("pre_flop", "flop", "turn", "river", "showdown")

NEXT_STAGE: dict[str, str | None] = {
    "pre_flop": "flop",
    "flop": "turn",
    "turn": "river",
    "river": "showdown",
    "showdown": None,
}

COMMUNITY_COUNT: dict[str, int] = {
    "pre_flop": 0,
    "flop": 3,
    "turn": 4,
    "river": 5,
    "showdown": 5,
}

# Jumlah kartu yang dibakar sebelum membuka tahap berikutnya.
BURN_COUNT: dict[str, int] = {
    "flop": 1,
    "turn": 1,
    "river": 1,
    "showdown": 0,
}

STAGE_LABELS: dict[str, str] = {
    "pre_flop": "Pra-Flop",
    "flop": "Flop",
    "turn": "Turn",
    "river": "River",
    "showdown": "Pertunjukan",
}

# Nama kategori engine (Inggris) -> nama tampilan Bahasa Indonesia.
HAND_NAMES: dict[str, str] = {
    "High Card": "Kartu Tinggi",
    "One Pair": "Satu Pasangan",
    "Two Pair": "Dua Pasangan",
    "Three of a Kind": "Tiga Serupa",
    "Straight": "Lurus",
    "Flush": "Siraman",
    "Full House": "Rumah Penuh",
    "Four of a Kind": "Empat Serupa",
    "Straight Flush": "Lurus Siraman",
    "Royal Flush": "Siraman Kerajaan",
}


def hand_name(name: str) -> str:
    """Terjemahkan nama kombinasi untuk tampilan client."""
    return HAND_NAMES.get(name, name)


def next_stage(stage: str) -> str | None:
    """Tahap setelah ``stage``, atau ``None`` bila sudah Showdown."""
    return NEXT_STAGE.get(stage)


def validate_transition(current: str, target: str) -> None:
    """Pastikan transisi ``current -> target`` diperbolehkan."""
    if current not in NEXT_STAGE:
        raise ValueError(f"Stage tidak dikenal: {current!r}")
    if NEXT_STAGE[current] != target:
        raise ValueError(
            f"Transisi {current!r} -> {target!r} tidak valid. "
            f"Tahap berikutnya harus {NEXT_STAGE[current]!r}."
        )


def is_valid_stage(stage: Any) -> bool:
    return isinstance(stage, str) and stage in STAGES


# --- Konversi kartu -----------------------------------------------------------

_RANK_TO_CONTRACT = {"T": "10"}
_RANK_FROM_CONTRACT = {"10": "T"}


def card_to_dict(card: Card) -> dict[str, str]:
    """Ubah ``Card`` engine menjadi objek kartu pada data contract."""
    rank = _RANK_TO_CONTRACT.get(card.rank.symbol, card.rank.symbol)
    suit = card.suit.value.upper()
    return {"rank": rank, "suit": suit, "code": f"{rank}{suit}"}


def card_from_dict(data: Any) -> Card:
    """Ubah objek kartu kontrak (atau kode singkat) menjadi ``Card`` engine."""
    if isinstance(data, Card):
        return data
    if isinstance(data, dict):
        code = data.get("code")
        if code:
            return Card.from_str(str(code))
        rank = _RANK_FROM_CONTRACT.get(str(data.get("rank", "")), str(data.get("rank", "")))
        return Card.from_str(f"{rank}{data.get('suit', '')}")
    if isinstance(data, (list, tuple)) and len(data) == 2:
        return Card.from_str(f"{data[0]}{data[1]}")
    return Card.from_str(str(data))


def cards_to_dicts(cards: Iterable[Card]) -> list[dict[str, str]]:
    return [card_to_dict(card) for card in cards]


def cards_from_dicts(data: Iterable[Any]) -> list[Card]:
    return [card_from_dict(item) for item in data]


def take_cards(
    deck_order: Sequence[dict[str, str]],
    next_card_index: int,
    count: int,
) -> tuple[list[dict[str, str]], int]:
    """Ambil ``count`` kartu dari deck tersimpan.

    Deck disimpan sebagai list kartu yang belum terpakai; ``next_card_index``
    menunjukkan posisi kartu berikutnya. Mengembalikan kartu yang diambil dan
    indeks baru. Tidak mengubah argumen apa pun (penting untuk atomicitas).
    """
    if count < 0:
        raise ValueError("Jumlah kartu tidak boleh negatif.")
    end = next_card_index + count
    if end > len(deck_order):
        raise ValueError("Deck sesi tidak memiliki cukup kartu.")
    return list(deck_order[next_card_index:end]), end
