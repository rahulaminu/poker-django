# Data Contract Poker Django

- Versi dokumen: 1.0
- Status: Kontrak awal untuk integrasi backend dan frontend
- Format: JSON melalui HTTP
- Autentikasi: Django session authentication

## 1. Prinsip Kontrak

1. Backend Django adalah sumber kebenaran untuk kartu, deck, tahap permainan, evaluasi, dan hasil.
2. Frontend hanya meminta sesi dimulai, membaca keadaan sesi, dan meminta tahap berikutnya.
3. Frontend tidak boleh memilih kartu, mengirim kartu CPU, menentukan pemenang, atau memajukan tahap secara langsung.
4. Semua endpoint game hanya dapat diakses oleh pengguna yang sudah login.
5. Untuk request `POST` berbasis session, frontend harus menyertakan CSRF token Django.
6. Semua waktu menggunakan ISO 8601 dalam UTC dan dikirim dengan penanda zona waktu, misalnya `2026-12-08T04:00:00Z`.

## 2. Enum dan Format Data

### 2.1 Rank

Nilai `rank` berupa string: `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `J`, `Q`, `K`, `A`.

### 2.2 Suit

Nilai `suit` berupa salah satu dari `C`, `D`, `H`, `S`:

- `C`: Clubs
- `D`: Diamonds
- `H`: Hearts
- `S`: Spades

### 2.3 Card object

```json
{
  "rank": "A",
  "suit": "S",
  "code": "AS"
}
```

`code` adalah gabungan rank dan suit. Contoh lain: `10H`, `7C`, `QD`.

### 2.4 Stage

Nilai stage yang valid:

- `pre_flop`
- `flop`
- `turn`
- `river`
- `showdown`

Urutan transisi hanya satu arah: `pre_flop -> flop -> turn -> river -> showdown`.

### 2.5 Status dan Winner

Status sesi:

- `active`
- `completed`

Winner:

- `player`
- `cpu`
- `draw`

Winner bernilai `null` sebelum Showdown.

## 3. Endpoint API

Prefix endpoint yang disarankan: `/api/games/`.

| Method | Endpoint | Tujuan | Sukses |
|---|---|---|---:|
| POST | `/api/games/` | Membuat sesi baru | 201 |
| GET | `/api/games/{game_id}/` | Mengambil keadaan sesi milik pengguna | 200 |
| POST | `/api/games/{game_id}/advance/` | Memajukan sesi tepat satu tahap | 200 |

`game_id` menggunakan UUID.

## 4. Membuat sesi baru

### Request

`POST /api/games/`

Tidak membutuhkan input kartu atau input hasil dari frontend. Body dapat kosong (`{}`).

### Response 201

```json
{
  "data": {
    "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "status": "active",
    "stage": "pre_flop",
    "player_cards": [
      {"rank": "A", "suit": "S", "code": "AS"},
      {"rank": "10", "suit": "H", "code": "10H"}
    ],
    "community_cards": [],
    "next_stage": "flop",
    "result": null,
    "created_at": "2026-12-08T04:00:00Z",
    "updated_at": "2026-12-08T04:00:00Z"
  }
}
```

Respons tidak menyertakan `cpu_cards`, `deck_order`, `burned_cards`, atau kartu lain yang belum dibuka.

## 5. Mengambil keadaan sesi

### Request

`GET /api/games/{game_id}/`

### Response 200 sebelum Showdown

```json
{
  "data": {
    "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "status": "active",
    "stage": "flop",
    "player_cards": [
      {"rank": "A", "suit": "S", "code": "AS"},
      {"rank": "10", "suit": "H", "code": "10H"}
    ],
    "community_cards": [
      {"rank": "K", "suit": "S", "code": "KS"},
      {"rank": "Q", "suit": "S", "code": "QS"},
      {"rank": "J", "suit": "S", "code": "JS"}
    ],
    "next_stage": "turn",
    "result": null,
    "created_at": "2026-12-08T04:00:00Z",
    "updated_at": "2026-12-08T04:00:10Z"
  }
}
```

Ketentuan wajib: sebelum Showdown, properti `cpu_cards` tidak boleh ada di JSON. Jangan mengirim `cpu_cards: null`, placeholder kartu, deck, atau burn cards.

### Response 200 pada Showdown

```json
{
  "data": {
    "id": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
    "status": "completed",
    "stage": "showdown",
    "player_cards": [
      {"rank": "A", "suit": "S", "code": "AS"},
      {"rank": "10", "suit": "S", "code": "10S"}
    ],
    "cpu_cards": [
      {"rank": "9", "suit": "C", "code": "9C"},
      {"rank": "9", "suit": "D", "code": "9D"}
    ],
    "community_cards": [
      {"rank": "K", "suit": "S", "code": "KS"},
      {"rank": "Q", "suit": "S", "code": "QS"},
      {"rank": "J", "suit": "S", "code": "JS"},
      {"rank": "2", "suit": "C", "code": "2C"},
      {"rank": "3", "suit": "D", "code": "3D"}
    ],
    "next_stage": null,
    "result": {
      "winner": "player",
      "player_hand": {
        "category": "straight_flush",
        "display_name": "Straight Flush",
        "best_five_cards": ["AS", "KS", "QS", "JS", "10S"]
      },
      "cpu_hand": {
        "category": "one_pair",
        "display_name": "One Pair",
        "best_five_cards": ["9C", "9D", "KS", "QS", "JS"]
      }
    },
    "created_at": "2026-12-08T04:00:00Z",
    "updated_at": "2026-12-08T04:00:30Z"
  }
}
```

Catatan: data di atas adalah contoh bentuk respons. Nilai kartu dan hasil harus berasal dari engine, bukan ditulis tetap.

## 6. Memajukan tahap permainan

### Request

`POST /api/games/{game_id}/advance/`

Body wajib menyebut tahap yang diketahui frontend agar backend dapat mendeteksi tab/browser yang sudah usang.

```json
{
  "expected_stage": "pre_flop"
}
```

Backend harus memeriksa bahwa:

1. Sesi dimiliki oleh pengguna yang login.
2. Status sesi masih `active`.
3. `expected_stage` sama dengan stage saat ini di database.
4. Transisi berikutnya memang valid.

Backend kemudian memajukan tepat satu tahap dan mengembalikan bentuk objek `data` yang sama seperti endpoint GET.

Contoh: jika stage saat ini `pre_flop`, request di atas membuka Flop dan mengembalikan `stage: "flop"`, tiga community cards, serta `next_stage: "turn"`.

Pada transisi `river` ke `showdown`, backend membuka CPU cards, menghitung hasil, menyimpan hasil, dan mengubah status ke `completed`.

## 7. Format Error

Semua error aplikasi sebaiknya menggunakan bentuk berikut:

```json
{
  "error": {
    "code": "STAGE_CONFLICT",
    "message": "Game stage has changed. Refresh the game state and try again.",
    "details": {}
  }
}
```

### Kode HTTP dan error code

| HTTP | Error code | Kondisi |
|---:|---|---|
| 400 | `VALIDATION_ERROR` | Body atau `expected_stage` tidak valid/missing. |
| 401 | `AUTHENTICATION_REQUIRED` | Pengguna belum login. |
| 403 | `FORBIDDEN` | Pengguna mencoba mengakses sesi milik orang lain atau request ditolak karena CSRF. |
| 404 | `GAME_NOT_FOUND` | Sesi tidak ditemukan. |
| 409 | `STAGE_CONFLICT` | `expected_stage` berbeda dari stage terbaru di server. |
| 409 | `GAME_ALREADY_COMPLETED` | Sesi sudah Showdown dan tidak dapat dilanjutkan. |
| 500 | `INTERNAL_ERROR` | Kesalahan server yang tidak terduga. Jangan sertakan traceback atau secret di respons. |

Django dapat mengembalikan respons CSRF 403 standar jika CSRF gagal. Frontend tetap harus memperlakukan respons itu sebagai request yang ditolak dan tidak mengulang POST tanpa memperbaiki token.

## 8. Aturan Keamanan dan Validasi

- Jangan percaya nilai `winner`, hand category, kartu, deck, atau stage dari frontend.
- Jangan mengirim CPU hole cards sebelum Showdown.
- Jangan mengirim `deck_order`, `burned_cards`, atau posisi deck ke frontend.
- Query sesi harus dibatasi ke `request.user`.
- Gunakan CSRF protection untuk POST berbasis session.
- Validasi UUID dan body request.
- Gunakan transaksi database atau mekanisme penguncian yang sesuai saat memajukan tahap agar dua request bersamaan tidak membuka kartu ganda.
- `advance` harus memajukan satu tahap saja.

## 9. Kontrak Frontend

Frontend bertugas:

- Mengirim POST untuk memulai game.
- Menampilkan `player_cards`, `community_cards`, `stage`, dan `next_stage` dari backend.
- Mengirim `expected_stage` saat meminta tahap berikutnya.
- Menampilkan CPU cards dan result hanya jika properti tersebut sudah tersedia pada respons Showdown.
- Menampilkan pesan berdasarkan `error.code`.

Frontend tidak bertugas mengacak deck, membagikan kartu, mengevaluasi kombinasi, atau menentukan pemenang.
