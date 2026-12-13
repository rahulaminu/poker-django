import random
import unittest

from ..dealer import Dealer
from ..evaluator import HandCategory as C
from ..winner import compare_hands, determine_winners
from ..evaluator import evaluate_five
from .helpers import cards


def run(players, board):
    return determine_winners({k: cards(v) for k, v in players.items()}, cards(board))


class WinnerTests(unittest.TestCase):
    def test_single_winner_by_category(self):
        r = run({"a": "As Ad", "b": "Ks Qd"}, "2c 7h 9d Jc 3s")
        self.assertEqual(r.winners, ("a",))
        self.assertFalse(r.is_draw)
        self.assertEqual(r.hand_ranks["a"].category, C.ONE_PAIR)
        self.assertEqual(r.hand_ranks["b"].category, C.HIGH_CARD)

    def test_kicker_decides_winner(self):
        r = run({"a": "As Kd", "b": "Ac Qd"}, "Ad 7h 9d 2c 3s")
        self.assertEqual(r.winners, ("a",))
        self.assertFalse(r.is_draw)

    def test_draw_when_board_plays(self):
        r = run({"a": "2s 3d", "b": "4c 5d"}, "Ts Js Qs Ks As")
        self.assertTrue(r.is_draw)
        self.assertEqual(set(r.winners), {"a", "b"})
        self.assertTrue(r.hand_ranks["a"].is_royal_flush)

    def test_draw_with_equal_hands_and_kickers(self):
        r = run({"a": "Ah 2d", "b": "Ac 3d"}, "Ad Kc Qs Jh 9c")
        self.assertTrue(r.is_draw)
        self.assertEqual(set(r.winners), {"a", "b"})

    def test_three_way_with_two_tied_winners(self):
        r = run(
            {"a": "Ah 2d", "b": "Ac 3d", "c": "Qh Qd"},
            "Ad Kc 9s 8h 4c",
        )
        # a & b: pair Ace + kicker K,9,8 ; c: pair Queen
        self.assertEqual(set(r.winners), {"a", "b"})
        self.assertTrue(r.is_draw)

    def test_wheel_loses_to_six_high_straight(self):
        r = run({"a": "As 2d", "b": "6d 2c"}, "3c 4h 5s Kd 9d")
        self.assertEqual(r.winners, ("b",))

    def test_flush_beats_straight(self):
        r = run({"a": "9s 8s", "b": "Th 9d"}, "7s 6s 2s Kd 5h")
        # a: flush spade (9 8 7 6 2)+ straight? 5-6-7-8-9 -> flush lebih tinggi
        self.assertEqual(r.winners, ("a",))
        self.assertEqual(r.hand_ranks["a"].category, C.FLUSH)

    def test_single_player_wins(self):
        r = run({"solo": "As Kd"}, "2c 7h 9d Jc 3s")
        self.assertEqual(r.winners, ("solo",))
        self.assertFalse(r.is_draw)

    def test_duplicate_cards_across_players_rejected(self):
        with self.assertRaises(ValueError):
            run({"a": "As Kd", "b": "As Qd"}, "2c 7h 9d Jc 3s")
        with self.assertRaises(ValueError):
            run({"a": "As Kd", "b": "Qs Jd"}, "As 7h 9d Jc 3s")

    def test_input_validation(self):
        with self.assertRaises(ValueError):
            determine_winners({}, cards("2c 7h 9d Jc 3s"))
        with self.assertRaises(ValueError):
            run({"a": "As Kd"}, "2c 7h 9d")
        with self.assertRaises(ValueError):
            run({"a": "As"}, "2c 7h 9d Jc 3s")

    def test_compare_hands(self):
        hi = evaluate_five(cards("As Ad 9c 5h 2s"))
        lo = evaluate_five(cards("Ks Kd 9c 5h 2s"))
        self.assertEqual(compare_hands(hi, lo), 1)
        self.assertEqual(compare_hands(lo, hi), -1)
        self.assertEqual(compare_hands(hi, hi), 0)

    def test_to_dict(self):
        data = run({"a": "As Ad", "b": "Ks Qd"}, "2c 7h 9d Jc 3s").to_dict()
        self.assertEqual(data["winners"], ["a"])
        self.assertFalse(data["is_draw"])
        self.assertIn("a", data["hands"])

    def test_integration_with_dealer(self):
        for seed in range(200):
            dealer = Dealer(6, rng=random.Random(seed))
            dealer.deal_all()
            result = determine_winners(
                dict(enumerate(dealer.hole_cards)), dealer.community_cards
            )
            self.assertGreaterEqual(len(result.winners), 1)
            self.assertEqual(result.is_draw, len(result.winners) > 1)
            best = max(result.hand_ranks.values())
            for w in result.winners:
                self.assertEqual(result.hand_ranks[w], best)
