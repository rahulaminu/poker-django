from django.contrib.auth import get_user_model
from django.test import TestCase
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountAuthenticationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="player",
            password="Poker-pass-123!",
        )

    def test_login_dialog_is_available_but_not_open_by_default(self):
        response = self.client.get(reverse("dashboard:home"))

        self.assertContains(response, 'aria-controls="auth-dialog"')
        self.assertContains(response, '<dialog class="app-dialog auth-dialog" id="auth-dialog"', html=False)
        self.assertNotContains(
            response,
            '<dialog class="app-dialog auth-dialog" id="auth-dialog" open',
            html=False,
        )

    def test_login_authenticates_and_shows_account_controls(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "player", "password": "Poker-pass-123!"},
        )

        self.assertRedirects(response, reverse("dashboard:home"))
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        home = self.client.get(reverse("dashboard:home"))
        self.assertContains(home, "Halo, player")
        self.assertContains(home, reverse("accounts:logout"))
        self.assertNotContains(home, 'id="auth-dialog"')

    def test_invalid_login_reopens_login_dialog(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "player", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, f"{reverse('dashboard:home')}?auth=login")
        home = self.client.get(response.url)
        self.assertContains(home, "Username atau password tidak sesuai.")

    def test_registration_creates_and_authenticates_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "new-player",
                "password1": "Strong-password-987!",
                "password2": "Strong-password-987!",
            },
        )

        self.assertRedirects(response, reverse("dashboard:home"))
        user = get_user_model().objects.get(username="new-player")
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertNotEqual(user.password, "Strong-password-987!")
        self.assertTrue(user.check_password("Strong-password-987!"))

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "new-player",
                "password1": "Strong-password-987!",
                "password2": "different-password",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(get_user_model().objects.filter(username="new-player").exists())

    def test_logout_requires_post_and_ends_session(self):
        self.client.force_login(self.user)
        get_response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(get_response.status_code, 405)

        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(response, reverse("dashboard:home"))
        home = self.client.get(reverse("dashboard:home"))
        self.assertContains(home, 'id="login-button"')
