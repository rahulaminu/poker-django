from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class AccountAuthenticationTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="player",
            password="Poker-pass-123!",
        )

    def test_login_get_redirects_to_home_with_auth_query(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/?auth=login", response.url)

    def test_login_post_valid_creates_user_and_logs_in(self):
        response = self.client.post(reverse("accounts:login"), {"username": "player", "password": "Poker-pass-123!"})
        self.assertEqual(response.status_code, 302)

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

    def test_login_post_invalid_password_reopens_dialog(self):
        response = self.client.post(reverse("accounts:login"), {"username": "player", "password": "wrong-password"})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/?auth=login", response.url)
        home = self.client.get(response.url)
        self.assertContains(home, "Nama pengguna atau kata sandi tidak sesuai.")

    def test_login_post_invalid_username_reopens_dialog(self):
        response = self.client.post(reverse("accounts:login"), {"username": "nope", "password": "x"})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/?auth=login", response.url)

    def test_login_get_preserves_next_param(self):
        response = self.client.get(f"{reverse('accounts:login')}?next={reverse('history:list')}")
        self.assertEqual(response.status_code, 302)
        self.assertIn(f"&next={reverse('history:list')}", response.url)

    def test_login_post_with_next_redirects_to_next(self):
        response = self.client.post(reverse("accounts:login"), {"username": "player", "password": "Poker-pass-123!", "next": reverse("history:list")})
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("history:list"))

    def test_registration_creates_and_authenticates_user(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "new-player",
            "password1": "Strong-password-987!",
            "password2": "Strong-password-987!",
        })
        self.assertRedirects(response, reverse("dashboard:home"))
        user = get_user_model().objects.get(username="new-player")
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertTrue(user.check_password("Strong-password-987!"))

    def test_registration_rejects_mismatched_passwords(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "new-player",
            "password1": "Strong-password-987!",
            "password2": "different-password",
        })
        self.assertEqual(response.status_code, 302)
        self.assertFalse(get_user_model().objects.filter(username="new-player").exists())

    def test_registration_rejects_duplicate_username_case_insensitive(self):
        get_user_model().objects.create_user(username="Budi", password="Strong-password-987!")
        response = self.client.post(reverse("accounts:register"), {
            "username": "budi", "password1": "Strong-password-987!", "password2": "Strong-password-987!",
        })
        self.assertEqual(response.status_code, 302)
        home = self.client.get(response.url)
        self.assertContains(home, "Nama pengguna sudah dipakai.", html=False)
        self.assertEqual(get_user_model().objects.count(), 2)  # player + Budi

    def test_registration_rejects_existing_username(self):
        get_user_model().objects.create_user(username="new-player", password="Strong-password-987!")
        response = self.client.post(reverse("accounts:register"), {
            "username": "new-player", "password1": "Strong-password-987!", "password2": "Strong-password-987!",
        })
        self.assertEqual(response.status_code, 302)
        home = self.client.get(response.url)
        self.assertContains(home, "Nama pengguna sudah dipakai.", html=False)
        self.assertEqual(get_user_model().objects.count(), 2)  # player + Budi


    def test_logout_requires_post_and_ends_session(self):
        self.client.force_login(self.user)
        get_response = self.client.get(reverse("accounts:logout"))
        self.assertEqual(get_response.status_code, 405)

        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("dashboard:home"))
        home = self.client.get(reverse("dashboard:home"))
        self.assertContains(home, 'id="login-button"')
