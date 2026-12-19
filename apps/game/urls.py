"""URL game: kontrak tim + alias sesuai PRD Akbar."""

from django.urls import path

from . import views

app_name = "game"

urlpatterns = [
    # Halaman meja untuk pemain.
    path("play/", views.game_page, name="game-page"),
    # Kontrak tim (docs/data-contract.md).
    path("api/games/", views.new_game, name="api-game-list"),
    path("api/games/<uuid:game_id>/", views.game_detail, name="api-game-detail"),
    path("api/games/<uuid:game_id>/advance/", views.advance, name="api-game-advance"),
    # Alias PRD individual (Akbar).
    path("game/new/", views.new_game, name="game-new"),
    path("game/<uuid:game_id>/", views.game_detail, name="game-detail"),
    path("game/<uuid:game_id>/advance/", views.advance, name="game-advance"),
]
