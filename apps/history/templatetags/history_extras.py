"""Filter kecil untuk menampilkan kartu dan hasil di template riwayat/tutorial.

Format kartu yang didukung:
  - kontrak API: {"rank": "A", "suit": "S", "code": "AS"}  (S/H/D/C)
  - PRD 18.1   : {"rank": "A", "suit": "SPADES", "display": "A♠"}
  - engine     : {"rank": 14,  "suit": "spades"}
"""
from django import template

register = template.Library()

_FACE_RANKS = {1: "A", 11: "J", 12: "Q", 13: "K", 14: "A"}
_RANK_NAMES = {"A": "As", "K": "Raja", "Q": "Ratu", "J": "Ksatria"}
_SUITS = {
    "s": ("♠", "Sekop", "black"),
    "h": ("♥", "Hati", "red"),
    "d": ("♦", "Wajik", "red"),
    "c": ("♣", "Keriting", "black"),
    "spades": ("♠", "Sekop", "black"),
    "spade": ("♠", "Sekop", "black"),
    "hearts": ("♥", "Hati", "red"),
    "heart": ("♥", "Hati", "red"),
    "diamonds": ("♦", "Wajik", "red"),
    "diamond": ("♦", "Wajik", "red"),
    "clubs": ("♣", "Keriting", "black"),
    "club": ("♣", "Keriting", "black"),
}
_UNKNOWN_SUIT = ("?", "Tidak diketahui", "black")
# (label, css class). Nilai `outcome` dari services.py: win / lose / tie.
_OUTCOMES = {
    "win": ("Kamu Menang", "win"),
    "player_win": ("Kamu Menang", "win"),
    "lose": ("CPU Menang", "lose"),
    "cpu_win": ("CPU Menang", "lose"),
    "tie": ("Seri", "draw"),
    "draw": ("Seri", "draw"),
}
_UNKNOWN_OUTCOME = ("-", "none")


def _suit(value):
    return _SUITS.get(str(value).strip().lower(), _UNKNOWN_SUIT)


@register.filter
def rank_label(value):
    """14 / "14" / "A" -> A, 13 -> K, 12 -> Q, 11 -> J, selain itu angkanya."""
    if isinstance(value, str):
        text = value.strip().upper()
        if text in _RANK_NAMES:
            return text
        if not text.isdigit():
            return "?"
        value = int(text)
    try:
        number = int(value)
    except (TypeError, ValueError):
        return "?"
    return _FACE_RANKS.get(number, str(number))


@register.filter
def rank_name(value):
    """Untuk aria-label: A -> As, K -> Raja, 10 -> 10."""
    label = rank_label(value)
    return _RANK_NAMES.get(label, label)


@register.filter
def suit_symbol(value):
    return _suit(value)[0]


@register.filter
def suit_name(value):
    return _suit(value)[1]


@register.filter
def suit_color(value):
    """'red' untuk hearts/diamonds, 'black' untuk spades/clubs."""
    return _suit(value)[2]


@register.filter
def outcome_label(value):
    """win/lose/tie -> Kamu Menang / CPU Menang / Seri."""
    return _OUTCOMES.get(str(value).strip().lower(), _UNKNOWN_OUTCOME)[0]


@register.filter
def outcome_class(value):
    """Nama kelas CSS: win / lose / draw."""
    return _OUTCOMES.get(str(value).strip().lower(), _UNKNOWN_OUTCOME)[1]

