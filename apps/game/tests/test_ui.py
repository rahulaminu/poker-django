"""Smoke test untuk halaman meja dan pintu masuknya."""

from django.test import TestCase
from django.urls import reverse

from .helpers import PASSWORD, create_user


class GamePageTests(TestCase):
    def test_page_requires_login(self):
        response = self.client.get(reverse("game:game-page"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

    def test_logged_in_user_sees_table(self):
        user = create_user("ui-player")
        self.assertTrue(self.client.login(username=user.username, password=PASSWORD))
        response = self.client.get(reverse("game:game-page"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="game-app"')
        self.assertContains(response, 'id="advance-button"')
        self.assertContains(response, reverse("game:api-game-list"))

    def test_home_play_button_links_to_game(self):
        response = self.client.get(reverse("dashboard:home"))
        self.assertContains(response, reverse("game:game-page"))
