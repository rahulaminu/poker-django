"""Test tampilan Game History, Game Details, dan Poker Rules (Issue #7).
Letakkan di apps/history/tests/ (folder yang sama dengan test_history.py)."""
from django.contrib.auth import get_user_model
from django.template import Context, Template
from django.test import TestCase
from django.urls import reverse

from apps.game.models import GameSession
from apps.history.tutorial import CATEGORIES

User = get_user_model()
PASSWORD = "KataSandiKuat123!"

CATEGORY_ORDER = [
    "High Card", "One Pair", "Two Pair", "Three of a Kind", "Straight",
    "Flush", "Full House", "Four of a Kind", "Straight Flush",
]
# Tidak boleh ada elemen taruhan/uang (PRD bagian 1 dan 5). Poin juga tidak
# ditampilkan di MVP (PRD bagian 7).
FORBIDDEN = r"(?i)\b(chip|chips|pot|saldo|taruhan|bet|raise|blind|ante|wallet|balance|points?|poin)\b"


def card(rank, suit):  # format PRD 18.1
    return {"rank": rank, "suit": suit, "display": f"{rank}"}


def make_finished(user, winner="player", legacy_cards=False):
    if legacy_cards:  # format engine: rank angka, suit huruf kecil
        a, k, q, j, t = (
            {"rank": 14, "suit": "spades"}, {"rank": 13, "suit": "spades"},
            {"rank": 12, "suit": "spades"}, {"rank": 11, "suit": "spades"},
            {"rank": 10, "suit": "spades"},
        )
    else:
        a, k, q, j, t = (card("A", "SPADES"), card("K", "SPADES"), card("Q", "SPADES"),
                         card("J", "SPADES"), card("10", "SPADES"))
    return GameSession.objects.create(
        user=user, status="completed", stage="showdown",
        player_cards=[a, k],
        cpu_cards=[{"rank": 2, "suit": "hearts"}, {"rank": 7, "suit": "clubs"}],
        community_cards=[q, j, t, {"rank": 3, "suit": "diamonds"}, {"rank": 9, "suit": "hearts"}],
        deck_order=[], burned_cards=[], next_card_index=0,
        winner=winner,
        player_hand_category="Straight Flush",
        cpu_hand_category="High Card",
        player_best_five=[a, k, q, j, t],
        cpu_best_five=[q, j, t, {"rank": 9, "suit": "hearts"}, {"rank": 7, "suit": "clubs"}],
    )


class FilterTests(TestCase):
    def render(self, tpl, **ctx):
        return Template("{% load history_extras %}" + tpl).render(Context(ctx)).strip()

    def test_rank_label_both_formats(self):
        for raw, want in ((14, "A"), ("14", "A"), ("A", "A"), (13, "K"), ("q", "Q"),
                          (11, "J"), ("10", "10"), (7, "7"), (None, "?"), ("x", "?")):
            self.assertEqual(self.render("{{ v|rank_label }}", v=raw), want, raw)

    def test_suit_both_formats(self):
        self.assertEqual(self.render("{{ v|suit_symbol }}", v="SPADES"), "♠")
        self.assertEqual(self.render("{{ v|suit_symbol }}", v="hearts"), "♥")
        self.assertEqual(self.render("{{ v|suit_color }}", v="DIAMONDS"), "red")
        self.assertEqual(self.render("{{ v|suit_color }}", v="clubs"), "black")

    def test_suit_api_codes_and_full_names(self):
        """Kartu dari API memakai S/H/D/C; keduanya harus tampil, bukan '?'."""
        for raw, symbol, name, color in (
            ("S", "♠", "Sekop", "black"),
            ("H", "♥", "Hati", "red"),
            ("D", "♦", "Wajik", "red"),
            ("C", "♣", "Keriting", "black"),
            ("SPADES", "♠", "Sekop", "black"),
        ):
            self.assertEqual(self.render("{{ v|suit_symbol }}", v=raw), symbol, raw)
            self.assertEqual(self.render("{{ v|suit_name }}", v=raw), name, raw)
            self.assertEqual(self.render("{{ v|suit_color }}", v=raw), color, raw)

    def test_outcome_labels_follow_prd(self):
        self.assertEqual(self.render("{{ v|outcome_label }}", v="win"), "Kamu Menang")
        self.assertEqual(self.render("{{ v|outcome_label }}", v="lose"), "CPU Menang")
        self.assertEqual(self.render("{{ v|outcome_label }}", v="tie"), "Seri")


class PokerRulesPageTests(TestCase):
    def setUp(self):
        self.resp = self.client.get(reverse("history:tutorial"))

    def test_guest_can_open(self):
        self.assertEqual(self.resp.status_code, 200)

    def test_stylesheet_loaded_in_head(self):
        html = self.resp.content.decode()
        self.assertIn("css/history.css", html)
        self.assertLess(html.index("css/history.css"), html.index("<body"))

    def test_nine_categories_in_rank_order(self):
        self.assertEqual([c["name"] for c in CATEGORIES], CATEGORY_ORDER)
        self.assertEqual([c["rank"] for c in CATEGORIES], list(range(1, 10)))
        for name in CATEGORY_ORDER:
            self.assertContains(self.resp, name)

    def test_each_category_has_five_example_cards_and_tiebreak(self):
        for c in CATEGORIES:
            self.assertEqual(len(c["cards"]), 5, c["name"])
            self.assertTrue(c["tiebreak"], c["name"])

    def test_special_rules_and_cta(self):
        self.assertContains(self.resp, "Ace-low Straight")
        self.assertContains(self.resp, "Royal Flush")
        self.assertContains(self.resp, "Mulai Bermain")
        # Tamu tidak diarahkan langsung ke Dashboard (PRD bagian 17).
        dashboard = reverse("dashboard:home")
        self.assertNotRegex(
            self.resp.content.decode(),
            r'href="%s"[^>]*>\s*Mulai Bermain' % dashboard,
        )

    def test_logged_in_cta_goes_to_dashboard(self):
        User.objects.create_user("a", password=PASSWORD)
        self.client.login(username="a", password=PASSWORD)
        resp = self.client.get(reverse("history:tutorial"))
        self.assertRegex(
            resp.content.decode(),
            r'href="%s"[^>]*>\s*Mulai Bermain' % reverse("dashboard:home"),
        )

    def test_no_betting_or_points(self):
        self.assertNotRegex(self.resp.content.decode(), FORBIDDEN)


class HistoryPagesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("a", password=PASSWORD)
        self.client.login(username="a", password=PASSWORD)

    def test_empty_state(self):
        resp = self.client.get(reverse("history:list"))
        self.assertContains(resp, "Mejamu menunggu.")

    def test_list_shows_results_stats_and_no_points(self):
        make_finished(self.user, "player")
        make_finished(self.user, "cpu")
        make_finished(self.user, "draw")
        resp = self.client.get(reverse("history:list"))
        for text in ("Kamu Menang", "CPU Menang", "Seri", "Straight Flush", "High Card",
                     "Total Permainan", "Menang", "Kalah", "Lihat Detail", "Selesai"):
            self.assertContains(resp, text)
        self.assertNotContains(resp, "Mejamu menunggu.")
        self.assertNotRegex(resp.content.decode(), FORBIDDEN)

    def test_detail_prd_card_format(self):
        game = make_finished(self.user, "player")
        resp = self.client.get(reverse("history:detail", args=[game.pk]))
        for text in ("Kartu Bersama", "Kartu Pribadi", "Lima Kartu Terbaik", "Pemenang",
                     "Kamu Menang", "Kembali ke Riwayat", "Kembali ke Beranda", "♠",
                     "Kombinasi:", "Straight Flush", "High Card",
                     'aria-label="As dari Sekop"'):
            self.assertContains(resp, text)
        self.assertNotRegex(resp.content.decode(), FORBIDDEN)

    def test_detail_engine_card_format(self):
        game = make_finished(self.user, "cpu", legacy_cards=True)
        resp = self.client.get(reverse("history:detail", args=[game.pk]))
        self.assertContains(resp, 'aria-label="As dari Sekop"')
        self.assertContains(resp, "CPU Menang")

    def test_detail_api_card_format_has_no_question_marks(self):
        game = make_finished(self.user, "player")
        game.player_cards = [{"rank": "A", "suit": "S", "code": "AS"}]
        game.cpu_cards = [{"rank": "K", "suit": "H", "code": "KH"}]
        game.save(update_fields=["player_cards", "cpu_cards"])
        resp = self.client.get(reverse("history:detail", args=[game.pk]))
        html = resp.content.decode()
        self.assertContains(resp, 'aria-label="As dari Sekop"')
        self.assertContains(resp, "♠")
        self.assertNotContains(resp, "Tidak diketahui")
        self.assertNotRegex(html, r'class="hx-card__suit" aria-hidden="true">\?')

