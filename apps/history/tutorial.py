"""Halaman Poker Rules: data statis dan view-nya (tanpa database).

Isi mengikuti PRD v1.1: bagian 9 (ranking dan tie-breaker) dan bagian 18.1
(format kartu {"rank": "A", "suit": "SPADES", "display": "A♠"}).
Nomor `rank` kategori sama dengan nilai evaluator (High Card = 1 ... Straight Flush = 9).
"""

_SYMBOLS = {"SPADES": "♠", "HEARTS": "♥", "DIAMONDS": "♦", "CLUBS": "♣"}


def _c(rank, suit):
    return {"rank": rank, "suit": suit, "display": f"{rank}{_SYMBOLS[suit]}"}


S, H, D, C = "SPADES", "HEARTS", "DIAMONDS", "CLUBS"

STAGES = [
    {"name": "Pre-Flop", "community": 0,
     "text": "You and the CPU each receive two cards. The CPU's cards stay face down."},
    {"name": "Flop", "community": 3,
     "text": "Three community cards are revealed."},
    {"name": "Turn", "community": 4,
     "text": "A fourth community card is revealed."},
    {"name": "River", "community": 5,
     "text": "The fifth and last community card is revealed."},
    {"name": "Showdown", "community": 5,
     "text": "The CPU's cards are revealed and the winner is decided."},
]

BASICS = [
    "You play one-on-one against the CPU with a standard 52-card deck.",
    "Each side has two private cards. Five community cards are shared.",
    "Your hand is the best five cards out of the seven available to you.",
    "The game moves forward only with the Continue button, until Showdown.",
]

CATEGORIES = [
    {
        "rank": 1, "name": "High Card",
        "description": "No other combination. The highest card counts first.",
        "tiebreak": "Compare all five cards from highest to lowest.",
        "cards": [_c("A", S), _c("J", D), _c("8", C), _c("5", H), _c("3", S)],
    },
    {
        "rank": 2, "name": "One Pair",
        "description": "Two cards of the same rank.",
        "tiebreak": "Compare the pair, then the three kickers from highest to lowest.",
        "cards": [_c("K", S), _c("K", D), _c("9", C), _c("6", H), _c("2", S)],
    },
    {
        "rank": 3, "name": "Two Pair",
        "description": "Two different pairs.",
        "tiebreak": "Compare the higher pair, then the lower pair, then the kicker.",
        "cards": [_c("Q", S), _c("Q", H), _c("7", D), _c("7", C), _c("3", S)],
    },
    {
        "rank": 4, "name": "Three of a Kind",
        "description": "Three cards of the same rank.",
        "tiebreak": "Compare the triplet, then the two kickers.",
        "cards": [_c("9", S), _c("9", H), _c("9", D), _c("K", C), _c("4", S)],
    },
    {
        "rank": 5, "name": "Straight",
        "description": "Five cards in sequence. Suits can be mixed.",
        "tiebreak": "Compare the highest card of the straight.",
        "cards": [_c("5", C), _c("6", D), _c("7", S), _c("8", H), _c("9", C)],
    },
    {
        "rank": 6, "name": "Flush",
        "description": "Five cards of the same suit, not in sequence.",
        "tiebreak": "Compare the five cards from highest to lowest.",
        "cards": [_c("A", H), _c("J", H), _c("8", H), _c("6", H), _c("3", H)],
    },
    {
        "rank": 7, "name": "Full House",
        "description": "Three of a Kind plus One Pair.",
        "tiebreak": "Compare the triplet, then the pair.",
        "cards": [_c("10", S), _c("10", H), _c("10", D), _c("4", C), _c("4", S)],
    },
    {
        "rank": 8, "name": "Four of a Kind",
        "description": "Four cards of the same rank.",
        "tiebreak": "Compare the four of a kind, then the kicker.",
        "cards": [_c("8", S), _c("8", H), _c("8", D), _c("8", C), _c("K", S)],
    },
    {
        "rank": 9, "name": "Straight Flush",
        "description": "Five cards in sequence, all of the same suit.",
        "tiebreak": "Compare the highest card of the straight flush.",
        "cards": [_c("5", S), _c("6", S), _c("7", S), _c("8", S), _c("9", S)],
    },
]

# Aturan khusus dari PRD bagian 9: Ace-low straight dan Royal Flush.
ACE_LOW_CARDS = [_c("A", S), _c("2", H), _c("3", D), _c("4", C), _c("5", S)]
ROYAL_FLUSH_CARDS = [_c("10", S), _c("J", S), _c("Q", S), _c("K", S), _c("A", S)]


def tutorial_view(request):
    """Poker Rules: dasar permainan, tahap ronde, sembilan hand ranking.

    Halaman statis tanpa login (PRD: Visitor boleh melihat Poker Rules).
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
