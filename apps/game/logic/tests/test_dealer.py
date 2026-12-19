import random
import unittest

from ..dealer import DealError, Dealer, Stage


class DealerTests(unittest.TestCase):
    def make(self, n=4, seed=7):
        return Dealer(n, rng=random.Random(seed))

    def test_full_deal_has_no_duplicates(self):
        for seed in range(50):
            dealer = self.make(n=10, seed=seed)
            dealer.deal_all()
            dealt = list(dealer.community_cards)
            for hand in dealer.hole_cards:
                dealt.extend(hand)
            self.assertEqual(len(dealt), 25)
            self.assertEqual(len(set(dealt)), 25)
            self.assertTrue(set(dealt).isdisjoint(dealer.deck.cards))
            self.assertEqual(len(dealer.deck) + len(dealt), 52)

    def test_counts_per_stage(self):
        dealer = self.make(n=3)
        hands = dealer.deal_hole_cards()
        self.assertEqual([len(h) for h in hands], [2, 2, 2])
        self.assertEqual(dealer.stage, Stage.PREFLOP)
        self.assertEqual(len(dealer.deal_flop()), 3)
        self.assertEqual(len(dealer.deal_turn()), 4)
        self.assertEqual(len(dealer.deal_river()), 5)
        self.assertEqual(dealer.stage, Stage.RIVER)

    def test_stage_order_enforced(self):
        dealer = self.make()
        with self.assertRaises(DealError):
            dealer.deal_flop()
        dealer.deal_hole_cards()
        with self.assertRaises(DealError):
            dealer.deal_hole_cards()
        with self.assertRaises(DealError):
            dealer.deal_river()

    def test_player_count_limits(self):
        for n in (0, 1, 11):
            with self.assertRaises(ValueError):
                Dealer(n)

    def test_same_seed_same_deal(self):
        a, b = self.make(seed=3), self.make(seed=3)
        a.deal_all()
        b.deal_all()
        self.assertEqual(a.hole_cards, b.hole_cards)
        self.assertEqual(a.community_cards, b.community_cards)
