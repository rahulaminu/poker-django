from ..deck import Card


def cards(text: str):
    """``cards("As Kd 2c")`` -> [Card, Card, Card]"""
    return [Card.from_str(t) for t in text.split()]
