# Game Backend API (Akbar — P-03)

Backend adalah satu-satunya sumber kebenaran untuk deck, stage, evaluasi, dan
pemenang. Semua endpoint memakai Django session authentication dan CSRF untuk POST.

## Endpoint

| Method | Kontrak tim | Alias PRD Akbar | Fungsi | Sukses |
|---|---|---|---|---:|
| POST | `/api/games/` | `/game/new/` | Buat sesi baru | 201 |
| GET | `/api/games/{uuid}/` | `/game/{uuid}/` | Ambil state aman | 200 |
| POST | `/api/games/{uuid}/advance/` | `/game/{uuid}/advance/` | Maju satu tahap | 200 |

Nama URL (namespace `game`): `api-game-list`, `api-game-detail`,
`api-game-advance`, `game-new`, `game-detail`, `game-advance`.

## Request

Buat sesi: body boleh kosong. Backend mengacak deck 52 kartu, membagikan dua
hole card ke Player dan dua ke CPU (tanpa taruhan/chip/pot), lalu menyiapkan
`pre_flop`.

Advance — dua gaya body diterima:

```json
{ "expected_stage": "pre_flop" }   // kontrak tim (disarankan)
{ "action": "ADVANCE" }            // alias PRD Akbar
```

`expected_stage` wajib sama dengan stage di database; bila berbeda, response
`409 STAGE_CONFLICT` (melindungi tab usang dan double click). Field `session_id`
boleh dikirim frontend dan harus sama dengan UUID di URL.

## Response

Sebelum Showdown:

```json
{
  "data": {
    "id": "...", "game_id": "...",
    "status": "active", "stage": "pre_flop", "stage_label": "Pre-Flop",
    "player_cards": [], "community_cards": [],
    "next_stage": "flop", "available_action": "ADVANCE",
    "result": null, "is_showdown": false,
    "created_at": "...Z", "updated_at": "...Z", "completed_at": null
  }
}
```

Field berikut **tidak pernah** dikirim sebelum Showdown: `cpu_cards`,
`cpu_hand`, `burned_cards`/`burn_cards`, `deck_order`, `next_card_index`,
`winner`/`outcome`, `user`.

Pada Showdown response menambahkan `cpu_cards` dan `result` berisi `winner`
(`player`/`cpu`/`draw`), `outcome` (`PLAYER_WIN`/`CPU_WIN`/`DRAW`),
`player_hand` dan `cpu_hand` (category, display_name, `best_five`,
`best_five_cards`, tiebreakers), `winner_label`, dan `points_earned`
(statistik: menang 3, seri 1, kalah 0 — bukan saldo/taruhan). Alias
`player_evaluation`/`cpu_evaluation` disediakan untuk frontend.

## Transisi dan burn card

| Stage saat ini | Aksi | Stage berikutnya | Community | Burn |
|---|---|---|---:|---:|
| `pre_flop` | ADVANCE | `flop` | 3 | 1 |
| `flop` | ADVANCE | `turn` | 4 | 1 |
| `turn` | ADVANCE | `river` | 5 | 1 |
| `river` | ADVANCE | `showdown` | 5 | 0 |
| `showdown` | — | selesai | 5 | 0 |

Burn card disimpan di `burned_cards` dan tidak pernah masuk board maupun response.

## Error

```json
{ "error": { "code": "STAGE_CONFLICT", "message": "...", "details": {} } }
```

| HTTP | code |
|---:|---|
| 400 | `VALIDATION_ERROR` |
| 401 | `AUTHENTICATION_REQUIRED` |
| 403 | CSRF / forbidden (Django standar) |
| 404 | `GAME_NOT_FOUND` |
| 409 | `STAGE_CONFLICT`, `GAME_ALREADY_COMPLETED`, `INVALID_GAME_STAGE` |
| 500 | `INTERNAL_ERROR` (tanpa traceback/secret) |

## Integrasi

- Engine Adit: `apps/game/logic/` (deck, dealer, evaluator, winner) dari
  `origin/develop` / `feat/game-engine`. Service memanggil `Deck`,
  `determine_winners`, dan `evaluate_best`; tidak menulis ulang algoritma.
- Model `GameSession` mengikuti `docs/database-erd.md` agar history service
  Hafiz (`winner`, `status=completed`, `*_hand_category`, `*_best_five`) bekerja.
- Field PRD `outcome` dan `burn_cards` tersedia sebagai property alias.

## Menjalankan test

```bash
python manage.py makemigrations game
python manage.py migrate
python manage.py test apps.game -v 2
```
