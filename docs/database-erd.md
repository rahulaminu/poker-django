# Database Design dan ERD

- Versi: 1.0
- Target: MVP Poker Django
- Database awal pengembangan: SQLite

## 1. Prinsip Desain

1. Setiap game session dimiliki tepat oleh satu pengguna.
2. Satu pengguna dapat memiliki banyak game session.
3. Data kartu dan hasil disimpan agar sesi dapat dilanjutkan dan riwayat dapat ditampilkan.
4. CPU cards dan deck state boleh disimpan di database, tetapi tidak boleh diserialisasi ke frontend sebelum Showdown.
5. Untuk MVP, data hasil disimpan pada GameSession. Tabel GameResult terpisah belum diperlukan.
6. Jangan membuat kolom yang berkaitan dengan taruhan, chip, saldo, pot, blind, atau ante.

## 2. ERD

```mermaid
erDiagram
    AUTH_USER ||--o{ GAME_SESSION : owns

    AUTH_USER {
        int id PK
        string username
        string email
    }

    GAME_SESSION {
        uuid id PK
        int user_id FK
        string status
        string stage
        json player_cards
        json cpu_cards
        json community_cards
        json deck_order
        int next_card_index
        json burned_cards
        string winner
        string player_hand_category
        string cpu_hand_category
        json player_best_five
        json cpu_best_five
        datetime created_at
        datetime updated_at
        datetime completed_at
    }
```

## 3. Model GameSession

Nama model: `GameSession`

Lokasi: `apps/game/models.py`

| Field | Tipe yang disarankan | Keterangan |
|---|---|---|
| `id` | UUIDField, primary key | Identitas sesi. |
| `user` | ForeignKey ke User | Pemilik sesi, on_delete sesuai kebijakan data akun. |
| `status` | CharField/choices | `active` atau `completed`. |
| `stage` | CharField/choices | `pre_flop`, `flop`, `turn`, `river`, `showdown`. |
| `player_cards` | JSONField | Dua hole cards Player. |
| `cpu_cards` | JSONField | Dua hole cards CPU, server-side. |
| `community_cards` | JSONField | Nol sampai lima community cards yang sudah dibuka. |
| `deck_order` | JSONField | Urutan deck hasil shuffle, server-side. |
| `next_card_index` | PositiveSmallIntegerField | Posisi kartu berikutnya yang akan diambil dari deck. |
| `burned_cards` | JSONField | Kartu yang dibakar sebelum Flop, Turn, River, server-side. |
| `winner` | nullable CharField/choices | `player`, `cpu`, atau `draw`; null sebelum selesai. |
| `player_hand_category` | nullable CharField | Kategori hand terbaik Player pada Showdown. |
| `cpu_hand_category` | nullable CharField | Kategori hand terbaik CPU pada Showdown. |
| `player_best_five` | nullable JSONField | Lima kartu terbaik Player. |
| `cpu_best_five` | nullable JSONField | Lima kartu terbaik CPU. |
| `created_at` | DateTimeField | Waktu sesi dibuat. |
| `updated_at` | DateTimeField | Waktu perubahan terakhir. |
| `completed_at` | nullable DateTimeField | Waktu Showdown diselesaikan. |

### 3.1 Bentuk JSON kartu di database

Contoh satu kartu:

```json
{"rank": "A", "suit": "S", "code": "AS"}
```

Contoh dua hole cards:

```json
[
  {"rank": "A", "suit": "S", "code": "AS"},
  {"rank": "10", "suit": "H", "code": "10H"}
]
```

Implementasi boleh menggunakan list kode kartu seperti `AS` dan `10H` secara internal apabila kontrak serializer tetap menghasilkan format Card object pada `docs/data-contract.md`.

## 4. Relasi dan Aturan Akses

- `AUTH_USER 1 -> N GAME_SESSION`.
- Query detail game harus menggunakan pemilik sesi, misalnya filter `id=game_id` dan `user=request.user`.
- Pengguna tidak boleh membaca, memajukan, atau mengubah sesi milik pengguna lain.
- Riwayat mengambil sesi milik pengguna yang login, umumnya diurutkan dari `created_at` terbaru.

## 5. Indeks yang Disarankan

Tambahkan indeks untuk pola query utama:

- `(user, created_at)` untuk daftar riwayat per pengguna.
- `(user, status)` jika dashboard menampilkan sesi aktif atau ringkasan status.

Primary key UUID sudah mengindeks identitas sesi.

## 6. Integritas Data

- `player_cards` harus berisi tepat dua kartu.
- `cpu_cards` harus berisi tepat dua kartu.
- `community_cards` hanya boleh berjumlah 0, 3, 4, atau 5 sesuai stage.
- Tidak boleh ada kode kartu duplikat di seluruh kartu yang telah dialokasikan pada sesi tersebut.
- `status=completed` hanya berlaku ketika `stage=showdown` dan `winner` sudah terisi.
- `winner` harus null selama status `active`.
- `deck_order`, `cpu_cards`, dan `burned_cards` adalah data internal server, bukan field publik API.

## 7. Catatan Implementasi

- Gunakan Django authentication User yang sudah ada. Custom User tidak diperlukan untuk MVP kecuali ada kebutuhan yang disepakati sebelum migration pertama.
- Gunakan `transaction.atomic()` dan penguncian baris yang sesuai saat memajukan stage agar dua request bersamaan tidak menarik kartu yang sama. Perhatikan bahwa dukungan `select_for_update()` berbeda antar database; verifikasi pada database target.
- Jangan menyimpan password atau kredensial secara manual.
- Jangan menyimpan saldo, nilai taruhan, pot, chip, atau transaksi uang.
- Jika kelak hasil permainan berkembang dan memerlukan banyak jenis ringkasan, tim dapat mempertimbangkan tabel GameResult terpisah melalui keputusan dan migration baru.
