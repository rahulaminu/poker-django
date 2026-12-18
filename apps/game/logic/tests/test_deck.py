import random
import unittest

from ..deck import Card, Deck, DeckEmptyError, DeckError, Rank, Suit


class CardTests(unittest.TestCase):
    def test_from_str_and_str_roundtrip(self):
        for text in ("As", "Td", "2c", "Kh", "Qs", "Jd"):
            self.assertEqual(str(Card.from_str(text)), text)

    def test_from_str_accepts_10_and_case(self):
        self.assertEqual(Card.from_str("10h"), Card(Rank.TEN, Suit.HEARTS))
        self.assertEqual(Card.from_str("aS"), Card(Rank.ACE, Suit.SPADES))

    def test_invalid_notation(self):
        for bad in ("", "A", "Xs", "Ax", "1s"):
            with self.assertRaises(ValueError):
                Card.from_str(bad)

    def test_dict_roundtrip(self):
        card = Card.from_str("Td")
        self.assertEqual(card.to_dict(), {"rank": "T", "suit": "d"})
        self.assertEqual(Card.from_dict(card.to_dict()), card)

    def test_coerces_raw_values(self):
        self.assertEqual(Card(14, "s"), Card(Rank.ACE, Suit.SPADES))

    def test_hashable_and_equal(self):
        self.assertEqual(len({Card.from_str("As"), Card.from_str("As")}), 1)


class DeckTests(unittest.TestCase):
    def test_has_52_unique_cards(self):
        deck = Deck()
        self.assertEqual(len(deck), 52)
        self.assertEqual(len(set(deck.cards)), 52)

    def test_covers_all_rank_suit_combinations(self):
        expected = {Card(r, s) for r in Rank for s in Suit}
        self.assertEqual(set(Deck().cards), expected)

    def test_shuffle_keeps_cards_unique_and_changes_order(self):
        deck = Deck(rng=random.Random(1))
        before = deck.cards
        deck.shuffle()
        self.assertEqual(set(deck.cards), set(before))
        self.assertEqual(len(deck), 52)
        self.assertNotEqual(deck.cards, before)

    def test_shuffle_is_deterministic_with_seed(self):
        a, b = Deck(rng=random.Random(42)), Deck(rng=random.Random(42))
        a.shuffle()
        b.shuffle()
        self.assertEqual(a.cards, b.cards)

    def test_draw_removes_cards(self):
        deck = Deck()
        drawn = deck.draw(5)
        self.assertEqual(len(drawn), 5)
        self.assertEqual(len(deck), 47)
        self.assertTrue(set(drawn).isdisjoint(deck.cards))

    def test_draw_all_then_empty(self):
        deck = Deck()
        deck.draw(52)
        with self.assertRaises(DeckEmptyError):
            deck.draw(1)

    def test_draw_negative(self):
        with self.assertRaises(ValueError):
            Deck().draw(-1)

    def test_custom_cards_reject_duplicates(self):
        with self.assertRaises(DeckError):
            Deck(cards=[Card.from_str("As"), Card.from_str("As")])
