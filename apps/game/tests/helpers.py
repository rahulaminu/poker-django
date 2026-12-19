"""Helper bersama untuk test game."""

from django.contrib.auth import get_user_model

from apps.game.logic import Card
from apps.game.models import GameSession
from apps.game.services import card_to_dict, cards_to_dicts

User = get_user_model()
PASSWORD = "KataSandiKuat123!"


def create_user(username="pemain"):
    return User.objects.create_user(username, password=PASSWORD)


def to_cards(codes):
    return [Card.from_str(code) for code in codes]


def to_json(codes):
    return cards_to_dicts(to_cards(codes))


def card_json(code):
    return card_to_dict(Card.from_str(code))


def make_river_session(user, player_codes, cpu_codes, board_codes):
    """Sesi deterministik yang siap di-advance ke Showdown."""
    return GameSession.objects.create(
        user=user,
        status=GameSession.Status.ACTIVE,
        stage=GameSession.Stage.RIVER,
        player_cards=to_json(player_codes),
        cpu_cards=to_json(cpu_codes),
        community_cards=to_json(board_codes),
        deck_order=[],
        next_card_index=0,
        burned_cards=[],
    )
