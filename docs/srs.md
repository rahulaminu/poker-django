# Software Requirements Specification (SRS)

- Nama proyek: Poker Django
- Versi: 1.0
- Jenis aplikasi: Web application
- Varian permainan: Texas Hold'em Heads-Up (Player vs CPU)

## 1. Tujuan Dokumen

Dokumen ini mendefinisikan kebutuhan fungsional, batasan, dan kebutuhan kualitas minimum untuk implementasi Poker Django.

## 2. Deskripsi Produk

Poker Django adalah aplikasi web pembelajaran permainan Texas Hold'em antara satu pengguna dan satu CPU. Aplikasi menggunakan deck standar 52 kartu, dua hole cards untuk masing-masing pihak, lima community cards, dan penentuan pemenang melalui kombinasi lima kartu terbaik.

Permainan tidak menggunakan taruhan, chip, saldo, pot, blind, ante, Bet, Call, Raise, atau Fold.

## 3. Aktor

| Aktor | Tanggung jawab |
|---|---|
| Pengguna | Registrasi/login, memulai permainan, melanjutkan tahap, melihat hasil dan riwayat miliknya. |
| CPU | Menjadi lawan otomatis. CPU tidak membutuhkan strategi taruhan. |
| Administrator | Mengelola data aplikasi melalui fasilitas administrasi Django bila diperlukan. |

## 4. Kebutuhan Fungsional

### FR-01 Autentikasi

Sistem menyediakan registrasi, login, dan logout pengguna. Halaman yang bersifat privat hanya dapat diakses oleh pengguna yang sudah login.

### FR-02 Memulai permainan

Pengguna yang login dapat membuat sesi baru. Backend membuat deck, mengacak deck, membagikan dua hole cards kepada Player dan CPU, menyimpan sesi, serta menetapkan stage awal `pre_flop`.

### FR-03 Pengelolaan deck dan pembagian kartu

Backend menggunakan satu deck 52 kartu unik per sesi. Backend mencegah kartu yang sama dibagikan lebih dari sekali dan mengelola burn cards sebelum Flop, Turn, dan River.

### FR-04 Transisi tahap

Sistem mendukung urutan `pre_flop`, `flop`, `turn`, `river`, dan `showdown`. Setiap permintaan hanya dapat memajukan satu tahap. Backend menolak tahap yang tidak valid atau sesi yang sudah selesai.

### FR-05 Kerahasiaan kartu CPU

Sebelum Showdown, CPU hole cards tetap berada di server dan tidak dikirim pada HTML, JSON, atau payload frontend. Kartu CPU baru dikirim pada respons Showdown.

### FR-06 Evaluasi hand

Sistem memilih lima kartu terbaik dari tujuh kartu untuk Player dan CPU. Evaluator memeriksa seluruh 21 kombinasi lima kartu dan mengenali sembilan kategori hand ranking.

### FR-07 Tie-breaker dan pemenang

Sistem membandingkan kategori dan nilai kicker sesuai aturan poker. Jika seluruh pembanding sama, sistem menetapkan Draw. Suit tidak digunakan untuk memecahkan seri.

### FR-08 Penyimpanan hasil

Sistem menyimpan status sesi, tahap, kartu, hasil evaluasi, pemenang, dan waktu penyelesaian. Data hasil hanya dapat dibaca oleh pemilik sesi.

### FR-09 Riwayat permainan

Pengguna dapat melihat daftar permainan miliknya, termasuk waktu, hasil, dan informasi hand yang sudah selesai. Pengguna tidak dapat membaca riwayat milik pengguna lain.

### FR-10 Tutorial

Sistem menyediakan informasi sembilan kategori hand ranking beserta urutan dan contoh visual.

### FR-11 Dashboard

Sistem menyediakan halaman utama yang mengarahkan pengguna ke permainan, tutorial, dan riwayat sesuai status autentikasi.

## 5. Kebutuhan Nonfungsional

### NFR-01 Keamanan

Backend menjadi sumber kebenaran untuk kartu, tahap, evaluasi, dan hasil. Setiap query game dibatasi ke pemilik sesi. Request POST berbasis session menggunakan CSRF protection.

### NFR-02 Integritas permainan

Tidak boleh terdapat kartu duplikat. Transisi tahap harus valid dan tidak boleh diproses dua kali akibat request bersamaan atau request usang.

### NFR-03 Maintainability

Game engine harus dipisahkan dari Django views, templates, dan detail HTTP sehingga dapat diuji secara mandiri.

### NFR-04 Usability

Tampilan harus menunjukkan tahap permainan dengan jelas, menampilkan loading/error state, dan mudah digunakan pada desktop maupun mobile.

### NFR-05 Testability

Evaluator, dealer, service game, endpoint, autentikasi, serta hak akses harus dapat diuji dengan automated tests.

## 6. Batasan Teknis

- Backend: Python dan Django.
- Database awal pengembangan: SQLite. Pilihan database produksi ditentukan kemudian.
- Frontend: Django Templates, HTML, CSS, dan JavaScript.
- Aplikasi Django dipisah menjadi `accounts`, `game`, `dashboard`, dan `history`.
- Logika deck, deal, evaluator, dan winner berada pada `apps/game/logic/`.
- Orkestrasi sesi dan transisi berada pada `apps/game/services/`.

## 7. Di Luar Ruang Lingkup MVP

Multiplayer, chat, betting, chip, saldo, pot, blind, ante, Fold, turnamen, pembayaran, pembelian, leaderboard kompetitif, dan CPU AI kompleks tidak termasuk MVP.

## 8. Dokumen Acuan

- `docs/game-rules.md`: aturan permainan dan evaluator.
- `docs/data-contract.md`: endpoint, request, response, dan error.
- `docs/database-erd.md`: model data dan relasi.
- `docs/test-plan.md`: skenario pengujian.
