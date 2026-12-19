# Test Plan Poker Django

- Versi: 1.0
- Tujuan: memverifikasi aturan poker, integritas sesi, kontrak API, keamanan, dan alur pengguna.

## 1. Strategi Pengujian

| Level | Fokus | Lokasi yang disarankan |
|---|---|---|
| Unit test | Deck, dealer, evaluator, tie-breaker, winner | `apps/game/tests/` atau paket test game logic |
| Service test | Mulai game dan transisi stage | `apps/game/tests/` |
| API/integration test | Endpoint, status code, respons, kepemilikan sesi | `apps/game/tests/` |
| Authentication test | Registrasi, login, logout, proteksi halaman | `apps/accounts/tests/` |
| History test | Filter riwayat berdasarkan pengguna | `apps/history/tests/` |
| UI/manual test | Tampilan kartu, tahap, error, responsive | Checklist manual browser |

## 2. Unit Test Deck dan Dealer

| ID | Skenario | Hasil yang diharapkan |
|---|---|---|
| DECK-01 | Membuat deck standar | Tepat 52 kartu. |
| DECK-02 | Memeriksa keunikan deck | Tidak ada kode kartu duplikat. |
| DECK-03 | Memeriksa rank dan suit | Terdapat 13 rank dan empat suit sesuai spesifikasi. |
| DEAL-01 | Membagikan hole cards | Player memperoleh dua kartu dan CPU memperoleh dua kartu. |
| DEAL-02 | Mengambil flop | Tiga community cards baru dibuka setelah satu burn card. |
| DEAL-03 | Mengambil turn | Satu community card baru dibuka setelah satu burn card. |
| DEAL-04 | Mengambil river | Satu community card baru dibuka setelah satu burn card. |
| DEAL-05 | Memeriksa keseluruhan kartu | Tidak ada kartu ganda di hole cards, community cards, dan burn cards. |

## 3. Unit Test Hand Evaluator

Gunakan input lima atau tujuh kartu yang eksplisit dan pastikan evaluator memilih tepat lima kartu terbaik.

| ID | Kategori/skenario | Hasil yang diharapkan |
|---|---|---|
| HAND-01 | High Card | Kategori High Card terdeteksi. |
| HAND-02 | One Pair | Satu pair terdeteksi. |
| HAND-03 | Two Pair | Dua pair terdeteksi dan diurutkan dari pair tertinggi. |
| HAND-04 | Three of a Kind | Triplet terdeteksi. |
| HAND-05 | Straight | Lima rank berurutan terdeteksi. |
| HAND-06 | Wheel Straight A-2-3-4-5 | Straight terdeteksi dengan high card bernilai 5. |
| HAND-07 | Broadway Straight 10-J-Q-K-A | Straight terdeteksi dengan high card bernilai 14. |
| HAND-08 | Flush | Lima kartu satu suit terdeteksi dan rank diurutkan. |
| HAND-09 | Full House | Triplet dan pair terdeteksi. |
| HAND-10 | Dua triplet dalam tujuh kartu | Full House menggunakan triplet tertinggi dan triplet berikutnya sebagai pair jika itu kombinasi terbaik. |
| HAND-11 | Four of a Kind | Empat rank sama dan kicker terdeteksi. |
| HAND-12 | Straight Flush | Lima rank berurutan dengan suit sama terdeteksi. |
| HAND-13 | Royal Flush | Ditampilkan sebagai Straight Flush dengan high card Ace. |
| HAND-14 | Pemilihan 5 terbaik dari 7 | Evaluator memeriksa 21 kombinasi dan memilih skor tertinggi. |

## 4. Unit Test Tie-Breaker

| ID | Skenario | Hasil yang diharapkan |
|---|---|---|
| TIE-01 | Pair Ace vs Pair King | Pair Ace menang. |
| TIE-02 | Pair sama, kicker pertama berbeda | Kicker pertama tertinggi menang. |
| TIE-03 | Two Pair dengan pair tertinggi berbeda | Pair tertinggi menentukan pemenang. |
| TIE-04 | Two Pair sama, pair kedua berbeda | Pair kedua tertinggi menentukan pemenang. |
| TIE-05 | Two Pair sama, kicker berbeda | Kicker tertinggi menentukan pemenang. |
| TIE-06 | Flush dengan kartu tertinggi berbeda | Bandingkan rank flush dari tertinggi secara berurutan. |
| TIE-07 | Straight dengan high card berbeda | Straight dengan high card lebih tinggi menang. |
| TIE-08 | Full House dengan triplet berbeda | Triplet lebih tinggi menang. |
| TIE-09 | Four of a Kind sama, kicker berbeda | Kicker lebih tinggi menang. |
| TIE-10 | Nilai lima kartu terbaik identik | Hasil Draw, tanpa tie-breaker suit. |
| TIE-11 | Straight A-2-3-4-5 vs 2-3-4-5-6 | Straight 2-3-4-5-6 menang. |

## 5. Service dan Transisi Stage

| ID | Skenario | Hasil yang diharapkan |
|---|---|---|
| GAME-01 | Membuat sesi baru | Status active, stage pre_flop, dua hole cards tiap pihak di server, community kosong. |
| GAME-02 | Advance dari pre_flop | Stage menjadi flop, tiga community cards dibuka. |
| GAME-03 | Advance dari flop | Stage menjadi turn, total empat community cards. |
| GAME-04 | Advance dari turn | Stage menjadi river, total lima community cards. |
| GAME-05 | Advance dari river | Stage menjadi showdown, CPU cards dibuka dan hasil dihitung. |
| GAME-06 | Advance setelah showdown | Ditolak dengan GAME_ALREADY_COMPLETED. |
| GAME-07 | Melompat tahap | Ditolak; hanya satu tahap berikutnya yang valid. |
| GAME-08 | Expected stage usang | Ditolak dengan STAGE_CONFLICT. |
| GAME-09 | Dua request advance bersamaan | Tidak boleh terjadi kartu ganda atau stage terlewati. |

## 6. API dan Authorization Test

| ID | Skenario | Hasil yang diharapkan |
|---|---|---|
| API-01 | POST start oleh pengguna login | HTTP 201 dan data sesi awal. |
| API-02 | GET sesi milik sendiri | HTTP 200 dan state yang sesuai. |
| API-03 | POST advance dengan expected_stage benar | HTTP 200 dan stage maju satu langkah. |
| API-04 | POST tanpa expected_stage | HTTP 400 VALIDATION_ERROR. |
| API-05 | POST dengan expected_stage tidak cocok | HTTP 409 STAGE_CONFLICT. |
| API-06 | Akses tanpa login | HTTP 401 atau redirect login sesuai pola endpoint yang dipilih; untuk API JSON targetnya 401. |
| API-07 | Mengakses sesi pengguna lain | HTTP 403 atau 404 sesuai kebijakan anti-enumeration yang diterapkan; tidak ada data bocor. |
| API-08 | UUID tidak ditemukan | HTTP 404 GAME_NOT_FOUND. |
| API-09 | POST tanpa CSRF valid | Ditolak oleh proteksi CSRF. |

## 7. Security Test: CPU Card Privacy

| ID | Skenario | Hasil yang diharapkan |
|---|---|---|
| SEC-01 | Respons setelah start | Tidak terdapat properti `cpu_cards`. |
| SEC-02 | Respons pada Flop | Tidak terdapat properti `cpu_cards`. |
| SEC-03 | Respons pada Turn | Tidak terdapat properti `cpu_cards`. |
| SEC-04 | Respons pada River | Tidak terdapat properti `cpu_cards`. |
| SEC-05 | Respons Showdown | `cpu_cards` baru tersedia setelah stage showdown. |
| SEC-06 | Inspect HTML/JavaScript/browser network sebelum Showdown | Tidak ada CPU cards, deck order, atau burn cards dalam payload. |
| SEC-07 | Pengguna mencoba mengubah winner dari frontend | Backend mengabaikan/menolak input dan menghitung hasil sendiri. |

## 8. Authentication dan History Test

| ID | Skenario | Hasil yang diharapkan |
|---|---|---|
| AUTH-01 | Registrasi valid | Akun berhasil dibuat. |
| AUTH-02 | Registrasi dengan username yang sudah digunakan | Validasi gagal dengan pesan yang sesuai. |
| AUTH-03 | Login valid | Pengguna masuk ke aplikasi. |
| AUTH-04 | Login invalid | Pengguna tidak masuk dan menerima pesan error. |
| AUTH-05 | Logout | Session autentikasi diakhiri. |
| HIST-01 | Pengguna membuka history miliknya | Hanya sesi milik pengguna tersebut yang tampil. |
| HIST-02 | Belum ada riwayat | Empty state ditampilkan. |
| HIST-03 | Mengakses detail game milik pengguna lain | Akses ditolak tanpa membocorkan data. |

## 9. Manual UI Test

- Pastikan dua kartu Player tampil pada Pre-Flop.
- Pastikan jumlah community cards berubah 0, 3, 4, lalu 5.
- Pastikan CPU hole cards tidak tampil sebelum Showdown.
- Pastikan tombol lanjut tidak tersedia atau nonaktif pada Showdown.
- Pastikan loading state dan error state tampil dengan benar.
- Pastikan kategori hand dan pemenang tampil setelah Showdown.
- Uji layout desktop dan mobile.
- Pastikan tidak ada kontrol Bet, Call, Raise, Fold, chip, pot, atau saldo.

## 10. Exit Criteria

Rilis/demo dapat dipertimbangkan jika:

1. `python manage.py check` berhasil.
2. Unit test, service test, dan integration test yang relevan lulus.
3. Alur permainan dari Pre-Flop sampai Showdown berfungsi.
4. Kesembilan kategori dan tie-breaker utama sudah diuji.
5. Tidak ada kebocoran CPU cards sebelum Showdown.
6. Pengguna hanya dapat mengakses sesi dan riwayat miliknya.
7. Tidak ada bug Critical/High yang belum diselesaikan.
8. README dan dokumentasi setup telah diperbarui.
