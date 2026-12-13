import unittest

from ..deck import Card, Rank
from ..evaluator import (
    HandCategory as C,
    evaluate_best,
    evaluate_five,
    iter_five_card_combinations,
)
from .helpers import cards


def five(text):
    return evaluate_five(cards(text))


def best(text):
    return evaluate_best(cards(text))


class CategoryTests(unittest.TestCase):
    """Satu test untuk tiap sembilan kategori."""

    def test_high_card(self):
        self.assertEqual(five("As Kd 9c 5h 2s").category, C.HIGH_CARD)

    def test_one_pair(self):
        self.assertEqual(five("As Ad 9c 5h 2s").category, C.ONE_PAIR)

    def test_two_pair(self):
        self.assertEqual(five("As Ad 9c 9h 2s").category, C.TWO_PAIR)

    def test_three_of_a_kind(self):
        self.assertEqual(five("As Ad Ac 5h 2s").category, C.THREE_OF_A_KIND)

    def test_straight(self):
        self.assertEqual(five("5s 6d 7c 8h 9s").category, C.STRAIGHT)

    def test_flush(self):
        self.assertEqual(five("As Ks 9s 5s 2s").category, C.FLUSH)

    def test_full_house(self):
        self.assertEqual(five("As Ad Ac 5h 5s").category, C.FULL_HOUSE)

    def test_four_of_a_kind(self):
        self.assertEqual(five("As Ad Ac Ah 2s").category, C.FOUR_OF_A_KIND)

    def test_straight_flush(self):
        self.assertEqual(five("5s 6s 7s 8s 9s").category, C.STRAIGHT_FLUSH)

    def test_royal_flush_is_highest_straight_flush(self):
        royal = five("Ts Js Qs Ks As")
        self.assertEqual(royal.category, C.STRAIGHT_FLUSH)
        self.assertTrue(royal.is_royal_flush)
        self.assertEqual(royal.name, "Royal Flush")
        self.assertGreater(royal, five("9s Ts Js Qs Ks"))
        self.assertFalse(five("9s Ts Js Qs Ks").is_royal_flush)

    def test_categories_strictly_ascending(self):
        ladder = [
            "As Kd 9c 5h 2s",   # high card
            "2s 2d 9c 5h 3s",   # pair
            "2s 2d 9c 9h 3s",   # two pair
            "2s 2d 2c 9h 3s",   # trips
            "2s 3d 4c 5h 6s",   # straight
            "2s 5s 9s Js Ks",   # flush
            "2s 2d 2c 9h 9s",   # full house
            "2s 2d 2c 2h 9s",   # quads
            "2s 3s 4s 5s 6s",   # straight flush
        ]
        ranks = [five(t) for t in ladder]
        for lower, higher in zip(ranks, ranks[1:]):
            self.assertLess(lower, higher)
        self.assertEqual([int(r.category) for r in ranks], list(range(1, 10)))


class StraightAceTests(unittest.TestCase):
    def test_ace_low_wheel(self):
        wheel = five("As 2d 3c 4h 5s")
        self.assertEqual(wheel.category, C.STRAIGHT)
        self.assertEqual(wheel.tiebreakers, (5,))
        self.assertEqual([c.rank for c in wheel.best_five][-1], Rank.ACE)

    def test_ace_high_broadway(self):
        self.assertEqual(five("Ts Jd Qc Kh As").tiebreakers, (14,))

    def test_wheel_is_lowest_straight(self):
        self.assertLess(five("As 2d 3c 4h 5s"), five("2s 3d 4c 5h 6s"))

    def test_broadway_beats_king_high_straight(self):
        self.assertGreater(five("Ts Jd Qc Kh As"), five("9s Td Jc Qh Ks"))

    def test_no_wraparound(self):
        self.assertEqual(five("Qs Kd As 2c 3h").category, C.HIGH_CARD)
        self.assertEqual(five("Ks Ad 2s 3c 4h").category, C.HIGH_CARD)

    def test_wheel_straight_flush(self):
        sf = five("As 2s 3s 4s 5s")
        self.assertEqual(sf.category, C.STRAIGHT_FLUSH)
        self.assertEqual(sf.tiebreakers, (5,))
        self.assertLess(sf, five("2s 3s 4s 5s 6s"))

    def test_wheel_in_seven_cards(self):
        r = best("As 2d 3c 4h 5s Kd 9c")
        self.assertEqual((r.category, r.tiebreakers), (C.STRAIGHT, (5,)))


class TieBreakerTests(unittest.TestCase):
    def test_pair_rank_decides_first(self):
        self.assertGreater(five("Ks Kd 2c 3h 4s"), five("Qs Qd As Kh Jc"))

    def test_pair_kicker(self):
        self.assertGreater(five("As Ad Kc 3h 2s"), five("Ac Ah Qc Jh Ts"))

    def test_pair_third_kicker(self):
        self.assertGreater(five("As Ad Kc Qh 3s"), five("Ac Ah Kd Qs 2d"))

    def test_two_pair_high_pair(self):
        self.assertGreater(five("Ks Kd 2c 2h As"), five("Qs Qd Jc Jh As"))

    def test_two_pair_low_pair(self):
        self.assertGreater(five("Ks Kd Qc Qh 2s"), five("Kc Kh Jc Jd As"))

    def test_two_pair_kicker(self):
        self.assertGreater(five("Ks Kd Qc Qh As"), five("Kc Kh Qs Qd Js"))

    def test_trips_rank_beats_kickers(self):
        self.assertGreater(five("3s 3d 3c 2h 4s"), five("2s 2d 2c As Ks"))

    def test_trips_kickers(self):
        self.assertGreater(five("7s 7d 7c Ah 2s"), five("7h 7c 7d Kh Qs"))
        self.assertGreater(five("7s 7d 7c Ah 3s"), five("7h 7c 7d Ac 2s"))

    def test_straight_high_card(self):
        self.assertGreater(five("6s 7d 8c 9h Ts"), five("5s 6d 7c 8h 9s"))

    def test_flush_compares_card_by_card(self):
        self.assertGreater(five("As Ks 9s 5s 3s"), five("Ah Kh 9h 5h 2h"))
        self.assertGreater(five("As Qs 9s 5s 3s"), five("Kh Qh Jh Th 8h"))

    def test_full_house_trips_before_pair(self):
        # trips lebih tinggi menang walau pair-nya lebih rendah
        self.assertGreater(five("3s 3d 3c 2h 2s"), five("2c 2d 2h Ac Ad"))
        # trips sama -> pair menentukan
        self.assertGreater(five("3s 3d 3c 4h 4s"), five("3h 3c 3d 2h 2s"))

    def test_quads_rank_then_kicker(self):
        self.assertGreater(five("9s 9d 9c 9h 2s"), five("8s 8d 8c 8h Ac"))
        self.assertGreater(five("9s 9d 9c 9h As"), five("9s 9d 9c 9h Ks"))

    def test_high_card_all_five_matter(self):
        self.assertGreater(five("As Kd Qc Jh 9s"), five("Ac Kh Qd Js 8d"))

    def test_equal_hands_different_suits_are_equal(self):
        self.assertEqual(five("As Kd Qc Jh 9s"), five("Ac Kh Qd Js 9d"))


class SevenCardTests(unittest.TestCase):
    def test_21_combinations(self):
        pool = cards("As Kd Qc Jh 9s 7d 2c")
        combos = list(iter_five_card_combinations(pool))
        self.assertEqual(len(combos), 21)
        self.assertEqual(len(set(frozenset(c) for c in combos)), 21)

    def test_picks_best_of_seven(self):
        r = best("As Ad 2c 2h 9s 9d Kc")  # three pair -> pilih AA 99 + K
        self.assertEqual(r.category, C.TWO_PAIR)
        self.assertEqual(r.tiebreakers, (14, 9, 13))

    def test_three_pair_uses_best_kicker(self):
        r = best("As Ad Kc Kh 2s 2d Qc")  # kicker terbaik Q, bukan 2
        self.assertEqual(r.tiebreakers, (14, 13, 12))

    def test_two_trips_make_full_house(self):
        r = best("3s 3d 3c 2h 2s 2d Ac")
        self.assertEqual((r.category, r.tiebreakers), (C.FULL_HOUSE, (3, 2)))

    def test_full_house_over_flush_when_both_possible(self):
        r = best("As Ad Ac Ks Kd 2s 3s")
        self.assertEqual(r.category, C.FULL_HOUSE)

    def test_flush_with_six_suited_takes_top_five(self):
        r = best("As Ks Qs 9s 5s 2s Kd")
        self.assertEqual((r.category, r.tiebreakers), (C.FLUSH, (14, 13, 12, 9, 5)))

    def test_six_in_a_row_takes_highest_straight(self):
        r = best("4s 5d 6c 7h 8s 9d Kc")
        self.assertEqual((r.category, r.tiebreakers), (C.STRAIGHT, (9,)))

    def test_straight_and_flush_but_not_straight_flush(self):
        r = best("5s 6s 7s 8s Kd 9h 2s")  # flush spade + straight 5-9
        self.assertEqual(r.category, C.FLUSH)

    def test_straight_flush_found_among_seven(self):
        r = best("5s 6s 7s 8s 9s Ah Ad")
        self.assertEqual((r.category, r.tiebreakers), (C.STRAIGHT_FLUSH, (9,)))

    def test_quads_with_best_kicker(self):
        r = best("7s 7d 7c 7h 2s Ad Kc")
        self.assertEqual((r.category, r.tiebreakers), (C.FOUR_OF_A_KIND, (7, 14)))

    def test_best_five_has_five_unique_cards_from_input(self):
        pool = cards("As Ad 2c 2h 9s 9d Kc")
        r = evaluate_best(pool)
        self.assertEqual(len(r.best_five), 5)
        self.assertTrue(set(r.best_five) <= set(pool))

    def test_accepts_five_and_six_cards(self):
        self.assertEqual(best("As Ad 2c 2h 9s").category, C.TWO_PAIR)
        self.assertEqual(best("As Ad 2c 2h 9s 9d").tiebreakers, (14, 9, 2))


class ValidationTests(unittest.TestCase):
    def test_wrong_card_count(self):
        with self.assertRaises(ValueError):
            evaluate_five(cards("As Kd Qc Jh"))
        with self.assertRaises(ValueError):
            evaluate_best(cards("As Kd Qc Jh"))
        with self.assertRaises(ValueError):
            evaluate_best(cards("As Kd Qc Jh 9s 7d 2c 3c"))

    def test_duplicates_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_five(cards("As As Qc Jh 9s"))
        with self.assertRaises(ValueError):
            evaluate_best(cards("As As Qc Jh 9s 7d 2c"))

    def test_to_dict(self):
        data = five("Ts Js Qs Ks As").to_dict()
        self.assertEqual(data["name"], "Royal Flush")
        self.assertEqual(data["category"], 9)
        self.assertEqual(len(data["best_five"]), 5)
