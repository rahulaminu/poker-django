# Shared UI components

Extend `base.html` for a page. Put page-only styles in `static/css/pages/` and load them through the `extra_css` block; keep shared styles in `static/css/style.css`.

## Playing card

Include `components/playing_card.html` with a rank and suit. Suits can be the symbols `♠`, `♥`, `♦`, `♣` or the names `spades`, `hearts`, `diamonds`, `clubs`.

```django
{% include "components/playing_card.html" with rank=card.rank suit=card.suit only %}
```

An optional `modifier_class` adds page-specific classes without duplicating the card markup.

## Button

Include `components/button.html` with a `label`. Buttons use the `primary`, `secondary`, or `ghost` variant. Supplying `href` renders a link; otherwise it renders a button, with optional `button_type`, `button_id`, `dialog_id`, `close_dialog`, and `disabled`.

```django
{% include "components/button.html" with label="Start game" href=game_url variant="primary" only %}
{% include "components/button.html" with label="Deal cards" button_type="submit" variant="secondary" only %}
```
