"""Filter kecil untuk menampilkan kartu dan hasil di template riwayat/tutorial.

Format kartu yang didukung (keduanya, karena kontrak final belum dikunci):
  - PRD 18.1 : {"rank": "A", "suit": "SPADES", "display": "A♠"}
  - engine   : {"rank": 14,  "suit": "spades"}
"""
from django import template

register = template.Library()

_FACE_RANKS = {1: "A", 11: "J", 12: "Q", 13: "K", 14: "A"}
_RANK_NAMES = {"A": "Ace", "K": "King", "Q": "Queen", "J": "Jack"}
_SUITS = {
    "spades": ("♠", "Spades", "black"),
    "hearts": ("♥", "Hearts", "red"),
    "diamonds": ("♦", "Diamonds", "red"),
    "clubs": ("♣", "Clubs", "black"),
}
_UNKNOWN_SUIT = ("?", "Unknown", "black")
# (label, css class). Nilai `outcome` dari services.py: win / lose / tie.
_OUTCOMES = {
    "win": ("Player Win", "win"),
    "player_win": ("Player Win", "win"),
    "lose": ("CPU Win", "lose"),
    "cpu_win": ("CPU Win", "lose"),
    "tie": ("Draw", "draw"),
    "draw": ("Draw", "draw"),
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
    """Untuk aria-label: A -> Ace, K -> King, 10 -> 10."""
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
    """win/lose/tie -> Player Win / CPU Win / Draw (PRD bagian 7 dan 8.6)."""
    return _OUTCOMES.get(str(value).strip().lower(), _UNKNOWN_OUTCOME)[0]


@register.filter
def outcome_class(value):
    """Nama kelas CSS: win / lose / draw."""
    return _OUTCOMES.get(str(value).strip().lower(), _UNKNOWN_OUTCOME)[1]
