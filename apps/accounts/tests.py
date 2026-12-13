from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()
PASSWORD = "KataSandiKuat123!"


class AuthTests(TestCase):
    def test_register_creates_user_with_hashed_password(self):
        resp = self.client.post(reverse("accounts:register"), {
            "username": "budi", "password1": PASSWORD, "password2": PASSWORD,
        })
        self.assertRedirects(resp, reverse("dashboard:home"))
        user = User.objects.get(username="budi")
        self.assertNotEqual(user.password, PASSWORD)
        self.assertTrue(user.check_password(PASSWORD))
        self.assertIn("_auth_user_id", self.client.session)

    def test_register_rejects_mismatched_password(self):
        resp = self.client.post(reverse("accounts:register"), {
            "username": "budi", "password1": PASSWORD, "password2": "beda",
        })
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username="budi").exists())

    def test_register_rejects_duplicate_username_ignoring_case(self):
        User.objects.create_user("budi", password=PASSWORD)
        resp = self.client.post(reverse("accounts:register"), {
            "username": "BUDI", "password1": PASSWORD, "password2": PASSWORD,
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(User.objects.count(), 1)

    def test_register_page_redirects_if_logged_in(self):
        User.objects.create_user("sari", password=PASSWORD)
        self.client.login(username="sari", password=PASSWORD)
        resp = self.client.get(reverse("accounts:register"))
        self.assertRedirects(resp, reverse("dashboard:home"))

    def test_login_success(self):
        User.objects.create_user("sari", password=PASSWORD)
        resp = self.client.post(reverse("accounts:login"), {
            "username": "sari", "password": PASSWORD,
        })
        self.assertEqual(resp.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_wrong_password(self):
        User.objects.create_user("sari", password=PASSWORD)
        resp = self.client.post(reverse("accounts:login"), {
            "username": "sari", "password": "salah",
        })
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_requires_post_and_clears_session(self):
        User.objects.create_user("sari", password=PASSWORD)
        self.client.login(username="sari", password=PASSWORD)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.client.post(reverse("accounts:logout"))
        self.assertNotIn("_auth_user_id", self.client.session)
