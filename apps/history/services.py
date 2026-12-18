"""Query riwayat & statistik (sumber data: GameSession yang sudah selesai).

Sesuai docs/database-erd.md, hasil permainan disimpan di GameSession
(tidak ada tabel GameResult) dan poin TIDAK disimpan di database. Poin
dihitung dari `winner` dengan aturan: menang +3, seri +1, kalah +0.
Poin hanya statistik, bukan saldo/taruhan.

Semua query WAJIB dibatasi ke pengguna (filter user=...) dan hanya
mengambil sesi berstatus `completed`, sehingga kartu CPU yang belum
dibuka pada sesi aktif tidak pernah ikut terbaca.
"""
from django.db.models import Case, CharField, Count, IntegerField, Q, Value, When

from apps.game.models import GameSession

STATUS_COMPLETED = "completed"

WINNER_PLAYER = "player"
WINNER_CPU = "cpu"
WINNER_DRAW = "draw"

POINTS_WIN = 3
POINTS_DRAW = 1
POINTS_LOSS = 0


def _annotate(queryset):
    """Tambahkan `points` dan `outcome` (win/lose/tie) ke setiap baris."""
    return queryset.annotate(
        points=Case(
            When(winner=WINNER_PLAYER, then=Value(POINTS_WIN)),
            When(winner=WINNER_DRAW, then=Value(POINTS_DRAW)),
            default=Value(POINTS_LOSS),
            output_field=IntegerField(),
        ),
        outcome=Case(
            When(winner=WINNER_PLAYER, then=Value("win")),
            When(winner=WINNER_DRAW, then=Value("tie")),
            default=Value("lose"),
            output_field=CharField(),
        ),
    )


def _completed_for(user):
    return GameSession.objects.filter(user=user, status=STATUS_COMPLETED)


def get_user_history(user):
    """Riwayat permainan selesai milik user, terbaru dulu."""
    return _annotate(_completed_for(user)).order_by("-created_at")


def get_user_history_item(user, pk):
    """Detail satu permainan selesai milik user.

    Mengembalikan None bila tidak ada, bukan milik user, atau belum selesai
    (tidak dibedakan agar keberadaan data orang lain tidak bocor).
    """
    return _annotate(_completed_for(user)).filter(pk=pk).first()


def get_user_stats(user):
    """Ringkasan statistik. Satu query agregasi, konsisten dengan data hasil."""
    agg = _completed_for(user).aggregate(
        total_games=Count("pk"),
        wins=Count("pk", filter=Q(winner=WINNER_PLAYER)),
        losses=Count("pk", filter=Q(winner=WINNER_CPU)),
        ties=Count("pk", filter=Q(winner=WINNER_DRAW)),
    )
    agg["total_points"] = agg["wins"] * POINTS_WIN + agg["ties"] * POINTS_DRAW
    return agg
