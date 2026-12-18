# PRODUCT REQUIREMENTS DOCUMENT (PRD)
# Akbar — Game Backend & Database Developer

**Versi:** 1.0  
**Status:** Draft untuk persetujuan tim  
**Pemilik:** Akbar  
**Peran:** Backend & Database Developer  
**Issue utama:** P-03 Implementasi Game Backend dan Database  
**Branch:** `feat/game-backend`  
**Ownership:** `apps/game/models.py`, `apps/game/services/`, game views dan endpoints

## 1. Tujuan Peran

Mengimplementasikan backend game Django yang mengelola siklus sesi, menyimpan state permainan, memvalidasi urutan tahap, mengintegrasikan pure game engine dari Adit, mengamankan kartu CPU, serta menyediakan data aman untuk frontend Fariz.

## 1. Konteks Produk dan Aturan Bersama

Poker Django adalah aplikasi web edukatif Texas Hold'em Heads-Up: satu pengguna bermain melawan satu CPU. MVP menggunakan satu deck standar berisi 52 kartu tanpa Joker. Setiap pihak menerima dua hole cards dan lima community cards dibuka bertahap.

Aturan yang wajib dijaga oleh seluruh anggota:

- Tahapan permainan: `PRE_FLOP` → `FLOP` → `TURN` → `RIVER` → `SHOWDOWN`.
- Flop membuka tiga community cards. Turn membuka satu kartu keempat. River membuka satu kartu kelima.
- Sebelum Flop, Turn, dan River, backend membakar satu kartu (burn card). Burn card tidak ditampilkan dan tidak dihitung.
- Tidak ada betting, chip, koin, saldo, pot, blind, ante, Bet, Call, Raise, atau Fold.
- Sistem mendukung sembilan kategori: High Card, One Pair, Two Pair, Three of a Kind, Straight, Flush, Full House, Four of a Kind, dan Straight Flush. Royal Flush adalah Straight Flush tertinggi, bukan kategori kesepuluh.
- Pada Showdown, evaluator memilih lima kartu terbaik dari tujuh kartu yang tersedia untuk setiap pihak. Ada 21 kombinasi lima kartu yang perlu dibandingkan.
- Ace dapat menjadi nilai tertinggi atau terendah untuk Straight A-2-3-4-5. Suit tidak digunakan untuk memecahkan hasil seri.
- Hasil akhir: `PLAYER_WIN`, `CPU_WIN`, atau `DRAW`.
- Kartu CPU harus tetap berada di server dan tidak boleh muncul pada response, HTML, hidden input, JavaScript payload, atau DOM sebelum Showdown.
- Backend Django adalah sumber kebenaran untuk deck, pembagian kartu, tahap permainan, evaluasi, dan pemenang. Frontend tidak boleh menentukan hasil akhir.

Bahasa UI baseline adalah English agar konsisten dengan scaffold frontend yang sudah ada. Dokumentasi dan koordinasi tim menggunakan Bahasa Indonesia. Arah visual awal: dark forest green dan emerald, minimal, responsif, serta tidak menyerupai antarmuka perjudian.

## 2. Ruang Lingkup MVP Bersama

MVP mencakup Home, Register, Login, Dashboard, Poker Rules/Tutorial, permainan Player vs CPU, Showdown/Result, Game History, dan History Detail. Fitur multiplayer, chat, taruhan, pembayaran, turnamen, leaderboard publik, AI strategis kompleks, aplikasi mobile native, dan sistem achievement tidak termasuk MVP.

## 3. Cara Menggunakan PRD Individual

Dokumen ini menerjemahkan PRD tim menjadi tanggung jawab satu anggota. Jika ada perbedaan antara dokumen individual dan keputusan produk bersama, aturan produk bersama serta keputusan terbaru yang disetujui pada GitHub Issues/PRD utama menjadi acuan. Perubahan scope harus dibahas melalui GitHub Issue dan Pull Request.

## 4. Scope Pekerjaan

### In Scope

- Merancang dan mengimplementasikan model sesi game MVP.
- Migration database.
- Game service untuk membuat dan melanjutkan sesi.
- Stage transition service.
- Integrasi engine Adit.
- View/endpoint untuk create, retrieve, dan advance game.
- Authentication check dan object ownership check untuk setiap sesi.
- Validasi stage, status, request, serta penanganan error.
- Penyimpanan hasil Showdown.
- Tests untuk model, service, endpoint, ownership, dan data leakage.

### Out of Scope

- Menulis ulang algoritma evaluator/deck milik Adit.
- UI template/CSS/JavaScript milik Fariz.
- Login/register backend milik Hafiz.
- Menentukan sendiri aturan game yang belum disetujui.
- CPU strategy kompleks dan betting.

## 5. Struktur File Ownership

```text
apps/game/
├── models.py
├── views.py
├── urls.py
├── services/
│   ├── __init__.py
│   ├── game_service.py
│   └── stage_service.py
└── tests/
    ├── test_models.py
    ├── test_services.py
    ├── test_views.py
    └── test_security.py
```

`apps/game/logic/` dimiliki Adit. Jika perlu membuat file baru atau mengubah interface di sana, lakukan koordinasi dan PR lintas ownership.

## 6. Rekomendasi Model MVP

Satu model `GameSession` cukup untuk MVP; model `GameResult` terpisah tidak wajib kecuali ada alasan teknis yang disepakati.

Field yang direkomendasikan:

| Field | Tipe | Aturan |
|---|---|---|
| `id` | UUID primary key | ID sesi yang tidak mudah ditebak |
| `user` | FK ke Django User | Pemilik sesi, wajib |
| `stage` | CharField choices | PRE_FLOP/FLOP/TURN/RIVER/SHOWDOWN |
| `status` | CharField choices | IN_PROGRESS/COMPLETED/ABANDONED jika kebijakan abandoned disetujui |
| `player_cards` | JSONField | Dua hole cards player |
| `cpu_cards` | JSONField | Dua hole cards CPU, server-side |
| `community_cards` | JSONField | 0/3/4/5 kartu sesuai stage |
| `burn_cards` | JSONField | Kartu burn, tidak diserialisasi ke frontend |
| `player_hand` | JSONField nullable | Evaluasi final setelah Showdown |
| `cpu_hand` | JSONField nullable | Evaluasi final setelah Showdown |
| `outcome` | CharField nullable | PLAYER_WIN/CPU_WIN/DRAW setelah selesai |
| `created_at` | DateTimeField | Waktu sesi dibuat |
| `completed_at` | DateTimeField nullable | Waktu sesi selesai |

Catatan: `updated_at` dapat ditambahkan bila dibutuhkan untuk audit state. Jangan menyimpan data turunan yang bisa dihitung ulang tanpa alasan. Struktur final harus diselaraskan dengan `docs/database-erd.md` dan kebutuhan history Hafiz.

## 7. State Machine dan Aturan Transisi

| Current stage | Aksi valid | Next stage | Community count |
|---|---|---|---:|
| PRE_FLOP | ADVANCE | FLOP | 3 |
| FLOP | ADVANCE | TURN | 4 |
| TURN | ADVANCE | RIVER | 5 |
| RIVER | ADVANCE | SHOWDOWN | 5 |
| SHOWDOWN | Tidak ada | Tetap selesai | 5 |

- `POST /game/new/` membuat deck, shuffle, dua hole cards untuk masing-masing pihak, dan sesi `PRE_FLOP`.
- Setiap ADVANCE dari Pre-Flop ke Flop, Flop ke Turn, dan Turn ke River melakukan burn satu kartu sebelum membuka kartu community yang sesuai.
- Advance dari River ke Showdown membuka CPU cards pada response aman dan menghasilkan evaluator result.
- Request ADVANCE pada stage yang tidak valid harus ditolak.
- Request ganda tidak boleh menggandakan community cards atau mengubah state dua kali. Gunakan transaction/locking atau validasi state yang aman.
- Setiap operasi memeriksa sesi dimiliki user aktif.

## 8. Rekomendasi Endpoint dan Kontrak

| Method | Path | Fungsi | Auth |
|---|---|---|---|
| POST | `/game/new/` | Membuat sesi baru | Wajib |
| GET | `/game/<uuid>/` | Mengambil state aman | Wajib + owner |
| POST | `/game/<uuid>/advance/` | Maju satu tahap | Wajib + owner |

Request advance yang disarankan:

```json
{
  "action": "ADVANCE"
}
```

Response sebelum Showdown hanya berisi `game_id`, `stage`, `status`, `player_cards`, `community_cards`, dan `available_action`. Jangan mengirim `cpu_cards`, `cpu_hand`, `burn_cards`, deck order, atau data internal tersembunyi.

Response Showdown boleh berisi CPU cards, player/cpu hand evaluation, best five, tie-break values, dan outcome.

Error format:

```json
{
  "error": {
    "code": "INVALID_GAME_STAGE",
    "message": "This game cannot advance from its current stage."
  }
}
```

Status code acuan: 400 validation, 401 unauthenticated, 403 owner mismatch/forbidden, 404 not found, 409 invalid transition/concurrent state conflict, 500 unexpected server error.

## 9. Keamanan dan Integritas Data

- Seluruh endpoint game dilindungi login.
- Query game harus difilter berdasarkan `request.user`; jangan hanya mengandalkan UUID yang sulit ditebak.
- Jangan mengirim model object mentah ke JSON response.
- Gunakan serializer/response builder whitelist berdasarkan stage.
- CPU cards tidak boleh ada pada response sebelum Showdown, termasuk nested JSON, debug field, HTML data attribute, atau hidden form input.
- Jangan pernah menerima outcome/winner dari browser sebagai sumber kebenaran.
- Stage berasal dari database dan hanya backend yang boleh mengubahnya.
- Mutasi stage harus atomic untuk mengurangi race condition/double click.
- Jangan menyimpan credential atau secret ke database game.

## 10. Integrasi Engine

Adit menyediakan fungsi deck/deal/evaluator/winner. Akbar bertanggung jawab memanggil interface tersebut dari service, menyimpan hasil yang perlu disimpan, dan mengubah objek engine menjadi JSON contract. Jika interface belum stabil, hentikan integrasi dan sepakati contoh input-output dengan Adit sebelum mengunci service.

## 11. Acceptance Criteria

- [ ] Model sesi menyimpan pemilik, stage, status, kartu, dan hasil.
- [ ] Migration berhasil.
- [ ] User login dapat membuat game baru.
- [ ] Dua hole cards per pihak disimpan dengan benar.
- [ ] Community cards bertambah 3/1/1 sesuai stage.
- [ ] Burn card dicatat terpisah dari community cards.
- [ ] Hanya transisi stage yang valid diterima.
- [ ] Satu sesi hanya dapat diakses pemiliknya.
- [ ] CPU hole cards tidak muncul pada response sebelum Showdown.
- [ ] Pemenang dihitung backend melalui engine, bukan browser.
- [ ] Hasil tersimpan saat Showdown.
- [ ] Error response konsisten.
- [ ] Tests model, service, endpoint, invalid stage, owner access, dan secrecy lulus.
- [ ] Migration, service, endpoint, ownership/secrecy tests, serta dokumentasi API selesai dan direview.
- [ ] Tidak ada betting/chip/pot/saldo.

## 12. Handoff dan Dependencies

- P-01/Rahul: aturan game dan response contract.
- P-02/Adit: engine interface dan evaluator result.
- P-04/Hafiz: integrasi user model/auth, tidak perlu mengubah GameSession tanpa koordinasi.
- P-06/Fariz: contoh request/response dan stage display.
- P-07/Sabil: field history yang perlu ditampilkan; koordinasi melalui Hafiz.
- P-08/Rahul: security/integration test.

