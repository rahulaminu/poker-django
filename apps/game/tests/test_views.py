import json
import uuid

from django.test import TestCase
from django.urls import reverse

from apps.game.models import GameSession

from .helpers import PASSWORD, create_user, make_river_session


class GameViewTests(TestCase):
    def setUp(self):
        self.user = create_user("pemain")
        self.other = create_user("lawan")
        self.list_url = reverse("game:api-game-list")

    def login(self, user=None):
        user = user or self.user
        self.assertTrue(self.client.login(username=user.username, password=PASSWORD))

    def new_game(self):
        self.login()
        response = self.client.post(self.list_url)
        self.assertEqual(response.status_code, 201)
        return response.json()["data"]

    def test_create_requires_authentication(self):
        response = self.client.post(self.list_url)
        self.assertEqual(response.status_code, 401)
        self.assertEqual(
            response.json()["error"]["code"], "AUTHENTICATION_REQUIRED"
        )

    def test_authenticated_user_can_create_game(self):
        state = self.new_game()
        self.assertEqual(state["status"], "active")
        self.assertEqual(state["stage"], "pre_flop")
        self.assertEqual(state["player_cards"].__len__(), 2)
        self.assertNotIn("cpu_cards", state)
        self.assertEqual(uuid.UUID(state["id"]), uuid.UUID(state["game_id"]))
        self.assertTrue(GameSession.objects.filter(pk=state["id"]).exists())

    def test_get_state_of_own_game(self):
        state = self.new_game()
        self.login()
        response = self.client.get(
            reverse("game:api-game-detail", args=[state["id"]])
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["data"]["id"], state["id"])

    def test_other_user_cannot_get_or_advance_game(self):
        state = self.new_game()
        self.login(self.other)
        detail = reverse("game:api-game-detail", args=[state["id"]])
        advance = reverse("game:api-game-advance", args=[state["id"]])

        self.assertEqual(self.client.get(detail).status_code, 404)
        response = self.client.post(
            advance, data=json.dumps({"expected_stage": "pre_flop"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["error"]["code"], "GAME_NOT_FOUND")

    def test_advance_with_expected_stage(self):
        state = self.new_game()
        url = reverse("game:api-game-advance", args=[state["id"]])
        response = self.client.post(
            url,
            data=json.dumps({"expected_stage": "pre_flop"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()["data"]
        self.assertEqual(data["stage"], "flop")
        self.assertEqual(len(data["community_cards"]), 3)
        self.assertEqual(data["next_stage"], "turn")

    def test_prd_alias_endpoints_and_action_body(self):
        self.login()
        response = self.client.post(reverse("game:game-new"))
        self.assertEqual(response.status_code, 201)
        state = response.json()["data"]

        detail = self.client.get(reverse("game:game-detail", args=[state["game_id"]]))
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["data"]["game_id"], state["game_id"])

        advance = self.client.post(
            reverse("game:game-advance", args=[state["game_id"]]),
            data=json.dumps({"action": "ADVANCE"}),
            content_type="application/json",
        )
        self.assertEqual(advance.status_code, 200)
        self.assertEqual(advance.json()["data"]["stage"], "flop")

    def test_form_encoded_action_body_is_accepted(self):
        state = self.new_game()
        response = self.client.post(
            reverse("game:api-game-advance", args=[state["id"]]),
            data={"action": "ADVANCE"},
        )
        self.assertEqual(response.status_code, 200)

    def test_malformed_body_returns_validation_error(self):
        state = self.new_game()
        response = self.client.post(
            reverse("game:api-game-advance", args=[state["id"]]),
            data="{not json",
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"]["code"], "VALIDATION_ERROR")

    def test_stale_stage_returns_conflict(self):
        state = self.new_game()
        url = reverse("game:api-game-advance", args=[state["id"]])
        self.client.post(
            url,
            data=json.dumps({"expected_stage": "pre_flop"}),
            content_type="application/json",
        )
        response = self.client.post(
            url,
            data=json.dumps({"expected_stage": "pre_flop"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["error"]["code"], "STAGE_CONFLICT")

    def test_completed_game_returns_conflict(self):
        game = make_river_session(
            self.user, ["AS", "AH"], ["KS", "KH"], ["QS", "QH", "2C", "3D", "4C"]
        )
        advance_game = reverse("game:api-game-advance", args=[game.pk])
        self.login()
        self.client.post(
            advance_game,
            data=json.dumps({"expected_stage": "river"}),
            content_type="application/json",
        )
        response = self.client.post(
            advance_game,
            data=json.dumps({"expected_stage": "river"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.json()["error"]["code"], "GAME_ALREADY_COMPLETED")

    def test_session_id_mismatch_is_rejected(self):
        state = self.new_game()
        other = self.new_game()
        response = self.client.post(
            reverse("game:api-game-advance", args=[state["id"]]),
            data=json.dumps({
                "expected_stage": "pre_flop",
                "session_id": other["id"],
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    def test_wrong_http_method(self):
        self.login()
        self.assertEqual(self.client.get(self.list_url).status_code, 405)
        self.assertEqual(self.client.post(reverse("game:api-game-detail", args=[uuid.uuid4()])).status_code, 405)
