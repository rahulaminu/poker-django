from django.test import TestCase

from apps.game.models import GameSession
from apps.game.services import (
    GameAlreadyCompletedError,
    GameValidationError,
    InvalidGameStageError,
    StageConflictError,
    advance_game,
    create_game,
    serialize_game,
)

from .helpers import create_user, make_river_session


class GameServiceTests(TestCase):
    def setUp(self):
        self.user = create_user()

    def _advance(self, game, stage):
        return advance_game(self.user, game.pk, expected_stage=stage)

    def test_full_progression_burns_one_card_before_flop_turn_river(self):
        game = create_game(self.user)

        game = self._advance(game, "pre_flop")
        self.assertEqual(game.stage, "flop")
        self.assertEqual(len(game.community_cards), 3)
        self.assertEqual(len(game.burned_cards), 1)
        self.assertEqual(game.next_card_index, 4)

        game = self._advance(game, "flop")
        self.assertEqual(game.stage, "turn")
        self.assertEqual(len(game.community_cards), 4)
        self.assertEqual(len(game.burned_cards), 2)
        self.assertEqual(game.next_card_index, 6)

        game = self._advance(game, "turn")
        self.assertEqual(game.stage, "river")
        self.assertEqual(len(game.community_cards), 5)
        self.assertEqual(len(game.burned_cards), 3)
        self.assertEqual(game.next_card_index, 8)

        # River -> Showdown tidak membakar kartu dan tidak menambah board.
        game = self._advance(game, "river")
        self.assertEqual(game.stage, "showdown")
        self.assertEqual(game.status, GameSession.Status.COMPLETED)
        self.assertEqual(len(game.community_cards), 5)
        self.assertEqual(len(game.burned_cards), 3)
        self.assertIn(game.winner, ("player", "cpu", "draw"))
        self.assertIsNotNone(game.completed_at)
        self.assertEqual(len(game.player_best_five), 5)
        self.assertEqual(len(game.cpu_best_five), 5)

    def test_burned_cards_are_not_part_of_community(self):
        game = create_game(self.user)
        game = self._advance(game, "pre_flop")
        burned = {c["code"] for c in game.burned_cards}
        community = {c["code"] for c in game.community_cards}
        self.assertFalse(burned & community)

    def test_stale_expected_stage_is_rejected(self):
        game = create_game(self.user)
        self._advance(game, "pre_flop")
        with self.assertRaises(StageConflictError):
            self._advance(game, "pre_flop")
        game.refresh_from_db()
        self.assertEqual(game.stage, "flop")
        self.assertEqual(len(game.community_cards), 3)

    def test_invalid_action_is_rejected(self):
        game = create_game(self.user)
        with self.assertRaises(GameValidationError):
            advance_game(self.user, game.pk, action="FOLD")
        game.refresh_from_db()
        self.assertEqual(game.stage, "pre_flop")

    def test_prd_action_advance_is_supported(self):
        game = create_game(self.user)
        game = advance_game(self.user, game.pk, action="ADVANCE")
        self.assertEqual(game.stage, "flop")

    def test_advance_after_completed_is_rejected(self):
        game = make_river_session(
            self.user, ["AS", "AH"], ["KS", "KH"], ["QS", "QH", "2C", "3D", "4C"]
        )
        self._advance(game, "river")
        with self.assertRaises(GameAlreadyCompletedError):
            self._advance(game, "river")

    def test_unknown_stage_in_database_is_rejected(self):
        game = create_game(self.user)
        game.stage = "bogus"
        game.save(update_fields=["stage"])
        with self.assertRaises(InvalidGameStageError):
            advance_game(self.user, game.pk)

    def test_showdown_winner_comes_from_engine(self):
        # Player: two pair (A/Q), CPU: two pair (K/Q) -> Player menang.
        game = make_river_session(
            self.user, ["AS", "AH"], ["KS", "KH"], ["QS", "QH", "2C", "3D", "4C"]
        )
        game = self._advance(game, "river")

        self.assertEqual(game.winner, GameSession.Winner.PLAYER)
        self.assertEqual(game.player_hand_category, "Two Pair")
        self.assertEqual(game.cpu_hand_category, "Two Pair")

        state = serialize_game(game)
        self.assertEqual(state["result"]["winner"], "player")
        self.assertEqual(state["result"]["outcome"], "PLAYER_WIN")
        self.assertEqual(state["result"]["player_hand"]["category"], "two_pair")
        self.assertEqual(len(state["result"]["player_hand"]["best_five_cards"]), 5)
        self.assertIn("tiebreakers", state["result"]["player_hand"])

    def test_showdown_draw_when_hands_are_equal(self):
        # Kedua pemain memainkan straight 10-J-Q-K-A yang sama.
        game = make_river_session(
            self.user, ["AS", "10H"], ["AD", "10S"], ["KS", "QS", "JS", "2C", "3D"]
        )
        game = self._advance(game, "river")
        self.assertEqual(game.winner, GameSession.Winner.DRAW)
        self.assertEqual(game.outcome, "DRAW")

    def test_serialize_before_showdown_hides_hidden_data(self):
        game = create_game(self.user)
        for forbidden in (
            "cpu_cards",
            "cpu_hand",
            "burned_cards",
            "burn_cards",
            "deck_order",
            "next_card_index",
            "winner",
        ):
            self.assertNotIn(forbidden, serialize_game(game))

        state = serialize_game(create_game(self.user))
        self.assertIsNone(state["result"])
        self.assertEqual(state["next_stage"], "flop")
        self.assertEqual(state["available_action"], "ADVANCE")
