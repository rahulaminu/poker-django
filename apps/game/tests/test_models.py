import uuid

from django.db.models import Case, CharField, Value, When
from django.test import TestCase

from apps.game.models import GameSession
from apps.game.services import create_game

from .helpers import create_user


class GameSessionModelTests(TestCase):
    def setUp(self):
        self.user = create_user()

    def test_create_game_persists_owner_cards_and_initial_state(self):
        game = create_game(self.user)

        self.assertIsInstance(game.pk, uuid.UUID)
        self.assertEqual(game.user, self.user)
        self.assertEqual(game.status, GameSession.Status.ACTIVE)
        self.assertEqual(game.stage, GameSession.Stage.PRE_FLOP)
        self.assertEqual(len(game.player_cards), 2)
        self.assertEqual(len(game.cpu_cards), 2)
        self.assertEqual(game.community_cards, [])
        self.assertEqual(game.burned_cards, [])
        self.assertIsNone(game.winner)
        self.assertIsNone(game.completed_at)
        self.assertIsNotNone(game.created_at)
        self.assertIsNotNone(game.updated_at)

        # 52 kartu dikurangi 4 hole card = 48 tersisa di deck.
        self.assertEqual(len(game.deck_order), 48)
        self.assertEqual(game.next_card_index, 0)

        stored = GameSession.objects.get(pk=game.pk)
        self.assertEqual(stored.user, self.user)

    def test_no_duplicate_cards_across_hole_and_deck(self):
        game = create_game(self.user)
        codes = [c["code"] for c in game.player_cards + game.cpu_cards + game.deck_order]
        self.assertEqual(len(codes), 52)
        self.assertEqual(len(set(codes)), 52)

    def test_outcome_and_burn_cards_aliases_follow_prd(self):
        game = create_game(self.user)
        self.assertEqual(game.burn_cards, game.burned_cards)
        self.assertIsNone(game.outcome)

        game.winner = GameSession.Winner.PLAYER
        self.assertEqual(game.outcome, "PLAYER_WIN")
        game.winner = GameSession.Winner.CPU
        self.assertEqual(game.outcome, "CPU_WIN")
        game.winner = GameSession.Winner.DRAW
        self.assertEqual(game.outcome, "DRAW")

    def test_is_finished_only_for_completed_status(self):
        game = create_game(self.user)
        self.assertFalse(game.is_finished)
        game.status = GameSession.Status.COMPLETED
        self.assertTrue(game.is_finished)

    def test_ordering_newest_first(self):
        first = create_game(self.user)
        second = create_game(self.user)
        games = list(GameSession.objects.filter(user=self.user))
        self.assertEqual(games[0].pk, second.pk)
        self.assertEqual(games[1].pk, first.pk)

    def test_history_annotation_can_override_outcome_alias(self):
        """History Hafiz menganotasi `outcome`; jangan bentrok dengan property."""
        game = create_game(self.user)
        game.status = GameSession.Status.COMPLETED
        game.stage = GameSession.Stage.SHOWDOWN
        game.winner = GameSession.Winner.PLAYER
        game.save()

        annotated = GameSession.objects.filter(pk=game.pk).annotate(
            outcome=Case(
                When(winner="player", then=Value("win")),
                default=Value("lose"),
                output_field=CharField(),
            )
        ).get()
        self.assertEqual(annotated.outcome, "win")
        self.assertEqual(GameSession.objects.get(pk=game.pk).outcome, "PLAYER_WIN")
