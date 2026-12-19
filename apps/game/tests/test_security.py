"""Regresi keamanan: kerahasiaan kartu CPU dan kepemilikan sesi."""

import json

from django.test import TestCase
from django.urls import reverse

from apps.game.models import GameSession
from apps.game.services import create_game

from .helpers import PASSWORD, create_user, make_river_session

HIDDEN_KEYS = {
    "cpu_cards",
    "cpu_hand",
    "cpu_best_five",
    "burned_cards",
    "burn_cards",
    "deck_order",
    "next_card_index",
    "winner",
    "outcome",
    "user",
}


def iter_keys(value):
    if isinstance(value, dict):
        for key, nested in value.items():
            yield key
            yield from iter_keys(nested)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from iter_keys(item)


def iter_codes(value):
    if isinstance(value, dict):
        if "code" in value:
            yield value["code"]
        for nested in value.values():
            yield from iter_codes(nested)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from iter_codes(item)


class GameSecurityTests(TestCase):
    def setUp(self):
        self.user = create_user("pemain")
        self.other = create_user("penyusup")
        self.assertTrue(
            self.client.login(username=self.user.username, password=PASSWORD)
        )

    def _state_after_advances(self, count):
        game = create_game(self.user)
        for _ in range(count):
            response = self.client.post(
                reverse("game:api-game-advance", args=[game.pk]),
                data=json.dumps({"action": "ADVANCE"}),
                content_type="application/json",
            )
            self.assertEqual(response.status_code, 200)
        detail = self.client.get(reverse("game:api-game-detail", args=[game.pk]))
        self.assertEqual(detail.status_code, 200)
        return game, detail.json()["data"]

    def test_cpu_cards_never_leak_before_showdown(self):
        for count, expected_stage in enumerate(("pre_flop", "flop", "turn", "river")):
            game, state = self._state_after_advances(count)
            game.refresh_from_db()
            self.assertEqual(state["stage"], expected_stage)

            self.assertFalse(HIDDEN_KEYS & set(iter_keys(state)))
            cpu_codes = {c["code"] for c in game.cpu_cards}
            self.assertFalse(cpu_codes & set(iter_codes(state)))

            detail = self.client.get(
                reverse("game:api-game-detail", args=[game.pk])
            ).json()["data"]
            self.assertFalse(HIDDEN_KEYS & set(iter_keys(detail)))
            self.assertFalse(cpu_codes & set(iter_codes(detail)))

    def test_showdown_reveals_cpu_cards_and_result(self):
        game, state = self._state_after_advances(4)
        game.refresh_from_db()
        self.assertEqual(game.status, GameSession.Status.COMPLETED)
        self.assertEqual(
            {c["code"] for c in state["cpu_cards"]},
            {c["code"] for c in game.cpu_cards},
        )
        self.assertIsNotNone(state["result"]["winner"])
        self.assertEqual(len(state["result"]["player_hand"]["best_five"]), 5)

    def test_browser_cannot_force_the_winner(self):
        game = make_river_session(
            self.user, ["AS", "AH"], ["KS", "KH"], ["QS", "QH", "2C", "3D", "4C"]
        )
        response = self.client.post(
            reverse("game:api-game-advance", args=[game.pk]),
            data=json.dumps({
                "action": "ADVANCE",
                "expected_stage": "river",
                "winner": "cpu",
                "outcome": "CPU_WIN",
                "stage": "showdown",
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        state = response.json()["data"]
        self.assertEqual(state["result"]["winner"], "player")
        self.assertEqual(state["result"]["outcome"], "PLAYER_WIN")

        game.refresh_from_db()
        self.assertEqual(game.winner, GameSession.Winner.PLAYER)

    def test_other_user_cannot_read_or_mutate_session(self):
        game = create_game(self.other)
        self.assertNotEqual(game.user, self.user)

        detail = reverse("game:api-game-detail", args=[game.pk])
        advance = reverse("game:api-game-advance", args=[game.pk])
        self.assertEqual(self.client.get(detail).status_code, 404)
        self.assertEqual(
            self.client.post(
                advance,
                data=json.dumps({"action": "ADVANCE"}),
                content_type="application/json",
            ).status_code,
            404,
        )

    def test_api_does_not_return_raw_model_fields(self):
        game = create_game(self.user)
        state = self.client.get(
            reverse("game:api-game-detail", args=[game.pk])
        ).json()["data"]
        self.assertNotIn("_state", state)
        self.assertNotIn("deck_order", state)
        self.assertNotIn("user_id", state)
