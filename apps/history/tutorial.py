"""Halaman Aturan Poker: data statis dan view-nya (tanpa database).

Isi mengikuti PRD v1.1: bagian 9 (ranking dan tie-breaker) dan bagian 18.1
(format kartu {"rank": "A", "suit": "SPADES", "display": "A♠"}).
Nomor `rank` kategori sama dengan nilai evaluator (Kartu Tinggi = 1 ... Lurus Siraman = 9).
"""

_SYMBOLS = {"SPADES": "♠", "HEARTS": "♥", "DIAMONDS": "♦", "CLUBS": "♣"}


def _c(rank, suit):
    return {"rank": rank, "suit": suit, "display": f"{rank}{_SYMBOLS[suit]}"}


S, H, D, C = "SPADES", "HEARTS", "DIAMONDS", "CLUBS"

STAGES = [
    {"name": "Pra-Flop", "community": 0,
     "text": "Kamu dan CPU masing-masing menerima dua kartu. Kartu CPU tetap tertutup."},
    {"name": "Flop", "community": 3,
     "text": "Tiga kartu bersama dibuka."},
    {"name": "Turn", "community": 4,
     "text": "Kartu bersama keempat dibuka."},
    {"name": "River", "community": 5,
     "text": "Kartu bersama kelima dan terakhir dibuka."},
    {"name": "Pertunjukan", "community": 5,
     "text": "Kartu CPU dibuka dan pemenang ditentukan."},
]

BASICS = [
    "Kamu bermain satu lawan satu melawan CPU memakai dek standar 52 kartu.",
    "Tiap pihak punya dua kartu pribadi. Lima kartu bersama dipakai bersama.",
    "Kombinasimu adalah lima kartu terbaik dari tujuh kartu yang tersedia.",
    "Permainan maju hanya lewat tombol Lanjut, sampai Pertunjukan.",
]

CATEGORIES = [
    {
        "rank": 1, "name": "Kartu Tinggi",
        "description": "Tanpa kombinasi lain. Kartu tertinggi yang dihitung pertama.",
        "tiebreak": "Bandingkan kelima kartu dari tertinggi ke terendah.",
        "cards": [_c("A", S), _c("J", D), _c("8", C), _c("5", H), _c("3", S)],
    },
    {
        "rank": 2, "name": "Satu Pasangan",
        "description": "Dua kartu dengan rank yang sama.",
        "tiebreak": "Bandingkan pasangan, lalu tiga kartu pembanding dari tertinggi ke terendah.",
        "cards": [_c("K", S), _c("K", D), _c("9", C), _c("6", H), _c("2", S)],
    },
    {
        "rank": 3, "name": "Dua Pasangan",
        "description": "Dua pasang rank yang berbeda.",
        "tiebreak": "Bandingkan pasangan tertinggi, lalu pasangan kedua, lalu kartu pembanding.",
        "cards": [_c("Q", S), _c("Q", H), _c("7", D), _c("7", C), _c("3", S)],
    },
    {
        "rank": 4, "name": "Tiga Serupa",
        "description": "Tiga kartu dengan rank yang sama.",
        "tiebreak": "Bandingkan triplet, lalu dua kartu pembanding.",
        "cards": [_c("9", S), _c("9", H), _c("9", D), _c("K", C), _c("4", S)],
    },
    {
        "rank": 5, "name": "Lurus",
        "description": "Lima rank berurutan. Suit boleh berbeda.",
        "tiebreak": "Bandingkan kartu tertinggi pada lurus.",
        "cards": [_c("5", C), _c("6", D), _c("7", S), _c("8", H), _c("9", C)],
    },
    {
        "rank": 6, "name": "Siraman",
        "description": "Lima kartu dengan suit yang sama, tidak harus berurutan.",
        "tiebreak": "Bandingkan kelima kartu dari tertinggi ke terendah.",
        "cards": [_c("A", H), _c("J", H), _c("8", H), _c("6", H), _c("3", H)],
    },
    {
        "rank": 7, "name": "Rumah Penuh",
        "description": "Tiga Serupa ditambah Satu Pasangan.",
        "tiebreak": "Bandingkan triplet, lalu pasangan.",
        "cards": [_c("10", S), _c("10", H), _c("10", D), _c("4", C), _c("4", S)],
    },
    {
        "rank": 8, "name": "Empat Serupa",
        "description": "Empat kartu dengan rank yang sama.",
        "tiebreak": "Bandingkan empat kartu serupa, lalu kartu pembanding.",
        "cards": [_c("8", S), _c("8", H), _c("8", D), _c("8", C), _c("K", S)],
    },
    {
        "rank": 9, "name": "Lurus Siraman",
        "description": "Lima rank berurutan dengan suit yang sama.",
        "tiebreak": "Bandingkan kartu tertinggi pada lurus siraman.",
        "cards": [_c("5", S), _c("6", S), _c("7", S), _c("8", S), _c("9", S)],
    },
]

# Aturan khusus dari PRD bagian 9: lurus rendah As dan Siraman Kerajaan.
ACE_LOW_CARDS = [_c("A", S), _c("2", H), _c("3", D), _c("4", C), _c("5", S)]
ROYAL_FLUSH_CARDS = [_c("10", S), _c("J", S), _c("Q", S), _c("K", S), _c("A", S)]


def tutorial_view(request):
    """Aturan Poker: dasar permainan, tahap ronde, sembilan kombinasi kartu.

    Halaman statis tanpa login (PRD: pengunjung boleh melihat Aturan Poker).
    """
    from django.shortcuts import render

    context = {
        "basics": BASICS,
        "stages": STAGES,
        "categories": CATEGORIES,
        "ace_low_cards": ACE_LOW_CARDS,
        "royal_flush_cards": ROYAL_FLUSH_CARDS,
    }
    return render(request, "history/tutorial.html", context)
