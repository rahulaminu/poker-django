from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import Http404
from django.shortcuts import render

from .services import get_user_history, get_user_history_item, get_user_stats


@login_required
def history_list(request):
    """Daftar riwayat + statistik pengguna yang login.

    CONTEXT CONTRACT (untuk Sabil) -> history/list.html
        page_obj    : Page (iterable; has_next, has_previous, number, paginator)
        results     : sama dengan page_obj
        stats       : {"total_games", "wins", "losses", "ties", "total_points"}
        has_history : bool; False -> tampilkan empty state

    Tiap item di `results` adalah GameSession selesai dengan tambahan:
        item.outcome : "win" | "lose" | "tie"  (dari sudut pandang Player)
        item.points  : 3 | 0 | 1
    Field lain dari model: id, created_at, completed_at, winner,
        player_hand_category, cpu_hand_category.
    """
    paginator = Paginator(get_user_history(request.user), 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    context = {
        "page_obj": page_obj,
        "results": page_obj,
        "stats": get_user_stats(request.user),
        "has_history": paginator.count > 0,
    }
    return render(request, "history/list.html", context)


@login_required
def history_detail(request, pk):
    """Detail satu permainan selesai.

    CONTEXT CONTRACT (untuk Sabil) -> history/detail.html
        result : GameSession selesai (+ result.outcome, result.points) dengan
                 player_cards, cpu_cards, community_cards, player_best_five,
                 cpu_best_five, player_hand_category, cpu_hand_category,
                 winner, created_at, completed_at.
    """
    result = get_user_history_item(request.user, pk)
    if result is None:
        raise Http404("Hasil permainan tidak ditemukan.")
    return render(request, "history/detail.html", {"result": result})
