import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.game.models import GameSession
from apps.history.services import get_user_history, get_user_stats

User = get_user_model()
PASSWORD = "KataSandiKuat123!"


def make_session(user, winner="player", status="completed", **extra):
    """Buat GameSession untuk test.

    Jika model final Akbar punya field wajib lain, tambahkan di sini.
    """
    completed = status == "completed"
    data = dict(
        user=user,
        status=status,
        stage="showdown" if completed else "pre_flop",
        player_cards=[], cpu_cards=[], community_cards=[],
        deck_order=[], burned_cards=[], next_card_index=0,
        winner=winner if completed else None,
        player_hand_category="One Pair" if completed else None,
        cpu_hand_category="High Card" if completed else None,
    )
    data.update(extra)
    return GameSession.objects.create(**data)


class HistoryAccessTests(TestCase):
    def setUp(self):
        self.a = User.objects.create_user("a", password=PASSWORD)
        self.b = User.objects.create_user("b", password=PASSWORD)

    def test_login_required(self):
        for url in (
            reverse("history:list"),
            reverse("history:detail", args=[uuid.uuid4()]),
        ):
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302)
            self.assertIn("/accounts/login/", resp.url)

    def test_user_only_sees_own_history(self):
        make_session(self.a)
        make_session(self.b)
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:list"))
        self.assertEqual(len(resp.context["results"]), 1)
        self.assertEqual(resp.context["stats"]["total_games"], 1)

    def test_cannot_view_other_users_detail(self):
        other = make_session(self.b)
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:detail", args=[other.pk]))
        self.assertEqual(resp.status_code, 404)

    def test_can_view_own_detail(self):
        mine = make_session(self.a, winner="draw")
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:detail", args=[mine.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.context["result"].outcome, "tie")
        self.assertEqual(resp.context["result"].points, 1)

    def test_active_session_not_listed_nor_viewable(self):
        active = make_session(self.a, status="active")
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:list"))
        self.assertFalse(resp.context["has_history"])
        resp = self.client.get(reverse("history:detail", args=[active.pk]))
        self.assertEqual(resp.status_code, 404)

    def test_unknown_uuid_404(self):
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:detail", args=[uuid.uuid4()]))
        self.assertEqual(resp.status_code, 404)

    def test_empty_state_flag(self):
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:list"))
        self.assertFalse(resp.context["has_history"])
        self.assertEqual(resp.context["stats"]["total_games"], 0)


class HistoryStatsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a", password=PASSWORD)

    def test_stats_and_points(self):
        make_session(self.user, "player")
        make_session(self.user, "player")
        make_session(self.user, "cpu")
        make_session(self.user, "draw")
        make_session(self.user, status="active")  # tidak dihitung
        self.assertEqual(get_user_stats(self.user), {
            "total_games": 4, "wins": 2, "losses": 1,
            "ties": 1, "total_points": 7,
        })

    def test_stats_empty(self):
        stats = get_user_stats(self.user)
        self.assertEqual(stats["total_games"], 0)
        self.assertEqual(stats["total_points"], 0)

    def test_history_annotations(self):
        make_session(self.user, "player")
        make_session(self.user, "cpu")
        make_session(self.user, "draw")
        got = {s.outcome: s.points for s in get_user_history(self.user)}
        self.assertEqual(got, {"win": 3, "lose": 0, "tie": 1})

    def test_pagination_ten_per_page(self):
        for _ in range(12):
            make_session(self.user)
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:list"))
        self.assertEqual(len(resp.context["results"]), 10)
        resp = self.client.get(reverse("history:list") + "?page=2")
        self.assertEqual(len(resp.context["results"]), 2)
