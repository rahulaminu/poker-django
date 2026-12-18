# Project Charter

## 1. Informasi Proyek

| Item | Keterangan |
|---|---|
| Nama proyek | Poker Django |
| Repository | `rahulaminu/poker-django` |
| Jenis proyek | Aplikasi web permainan kartu untuk pembelajaran |
| Metode pengembangan | Kolaborasi tim menggunakan GitHub, Issues, Projects, dan Pull Requests |
| Backend | Python 3.13 dan Django 5.2 |
| Frontend | HTML, CSS, dan JavaScript |
| Database pengembangan awal | SQLite |
| Target permainan | Texas Hold'em Heads-Up, satu pemain melawan CPU |

## 2. Latar Belakang

Proyek Poker Django dikembangkan sebagai aplikasi web permainan poker berbasis Django. Proyek ini merupakan pengembangan dari permainan poker berbasis terminal Python. Versi web akan memiliki antarmuka pengguna, autentikasi, mekanisme permainan, riwayat permainan, dan tutorial kombinasi kartu.

Aplikasi menggunakan aturan Texas Hold'em Heads-Up. Permainan berlangsung antara satu pengguna dan satu CPU. Sistem tidak menggunakan taruhan atau uang virtual.

## 3. Tujuan Proyek

1. Mengembangkan permainan poker berbasis web menggunakan Django.
2. Memisahkan game engine dari framework Django agar logika permainan dapat diuji secara mandiri.
3. Menerapkan sembilan kategori hand ranking poker dan aturan tie-breaker yang benar.
4. Menyediakan autentikasi pengguna serta riwayat permainan.
5. Menyediakan antarmuka yang responsif dan mudah digunakan.
6. Menerapkan workflow kolaborasi tim melalui GitHub.

## 4. Ruang Lingkup

### 4.1 Termasuk dalam proyek

- Registrasi, login, dan logout pengguna.
- Dashboard sebagai halaman utama.
- Permainan Texas Hold'em antara satu pemain dan satu CPU.
- Deck standar 52 kartu.
- Dua hole cards untuk pemain dan dua hole cards untuk CPU.
- Lima community cards yang dibagikan bertahap.
- Tahapan Pre-Flop, Flop, Turn, River, dan Showdown.
- Evaluasi lima kartu terbaik dari tujuh kartu yang tersedia.
- Sembilan kategori hand ranking.
- Penentuan pemenang atau hasil seri.
- Penyimpanan hasil dan riwayat permainan.
- Tutorial kombinasi kartu poker.
- Pengujian unit, integrasi, dan end-to-end.
- Dokumentasi teknis dan dokumentasi pengembangan tim.

### 4.2 Tidak termasuk dalam proyek

- Multiplayer antarpengguna.
- Sistem taruhan, chip, saldo, pot, blind, atau ante.
- Aksi Bet, Call, Raise, dan Fold.
- Pembelian item atau transaksi uang.
- Turnamen dan sistem kompetisi kompleks.
- Chat antarpemain.
- AI CPU dengan strategi adaptif yang kompleks.

## 5. Aturan Utama Permainan

1. Permainan menggunakan satu deck standar berisi 52 kartu tanpa Joker.
2. Permainan melibatkan satu pengguna dan satu CPU.
3. Setiap pihak menerima dua hole cards.
4. Dealer membuka lima community cards secara bertahap: tiga pada Flop, satu pada Turn, dan satu pada River.
5. Sebelum Flop, Turn, dan River, satu burn card dikeluarkan dari permainan.
6. Pada Showdown, backend memilih kombinasi lima kartu terbaik dari tujuh kartu setiap pihak.
7. Pemenang ditentukan berdasarkan kategori hand dan tie-breaker.
8. Jika seluruh nilai pembanding sama, hasilnya Draw.
9. Tidak ada mekanisme taruhan atau uang virtual.
10. Kartu hole CPU harus tetap berada di server dan tidak dikirim ke browser sebelum Showdown.

Rincian aturan dan evaluasi kartu mengikuti `game-rules.md` serta format komunikasi mengikuti `data-contract.md`.

## 6. Teknologi dan Perangkat Pengembangan

| Teknologi | Penggunaan |
|---|---|
| Python 3.13 | Bahasa backend dan game engine |
| Django 5.2 | Web framework |
| HTML | Struktur halaman |
| CSS | Tampilan dan responsivitas |
| JavaScript | Interaksi frontend dengan backend |
| SQLite | Database pengembangan awal |
| Git | Version control |
| GitHub | Repository, Issues, Projects, Pull Requests, dan review kode |
| Visual Studio Code | Editor pengembangan |

Versi dependency utama harus dicatat pada `requirements.txt`. Perubahan framework, database, atau dependency harus dibahas dan dicatat melalui Pull Request.

## 7. Deliverables

1. Source code aplikasi Poker Django.
2. Autentikasi dan dashboard.
3. Poker game engine beserta unit tests.
4. Backend permainan dan database.
5. Antarmuka permainan.
6. Riwayat permainan dan tutorial hand ranking.
7. Test plan dan hasil pengujian.
8. Dokumentasi pada folder `docs/`.
9. README berisi instruksi instalasi dan menjalankan aplikasi.
10. Repository GitHub dengan branch protection dan workflow Pull Request.

## 8. Tim dan Peran

| Anggota | Peran |
|---|---|
| Rahul | Project Manager dan QA Lead |
| Adit | Technical Lead dan Game Engine Developer |
| Akbar | Backend dan Database Developer |
| Hafiz | Authentication dan History Backend Developer |
| Fariz | Game Interface Developer |
| Abe | UI Foundation dan Shared Component Developer |
| Sabil | History UI dan Tutorial Developer |

Rincian tugas, kepemilikan folder, deliverables, dan dependensi terdapat pada `task-assignment.md`.

## 9. Pengelolaan Proyek

- GitHub Issues digunakan untuk mencatat pekerjaan, bug, dan usulan fitur.
- GitHub Projects digunakan untuk memantau status, assignee, prioritas, dan iterasi pekerjaan.
- Branch `main` digunakan untuk versi stabil.
- Branch `develop` digunakan untuk integrasi pekerjaan tim.
- Branch `feat/<nama-fitur>` digunakan untuk pengembangan fitur.
- Perubahan kode diajukan melalui Pull Request.
- Perubahan ke `main` dan `develop` mengikuti branch protection yang dikonfigurasi pada repository.
- Setiap Pull Request harus diperiksa minimal satu reviewer yang memenuhi aturan repository.

Rincian workflow terdapat pada `workflow.md`.

## 10. Kriteria Keberhasilan

Proyek dinyatakan memenuhi target ketika:

- Aplikasi dapat dijalankan mengikuti instruksi README.
- Pengguna dapat registrasi, login, dan logout.
- Permainan dapat berlangsung dari Pre-Flop sampai Showdown.
- Semua sembilan kategori hand ranking dikenali dengan benar.
- Tie-breaker, kicker, Ace-low straight, dan Draw diuji.
- Backend menjaga kerahasiaan kartu CPU sebelum Showdown.
- Hasil permainan tersimpan dan dapat dilihat pada riwayat pengguna.
- Pengguna tidak dapat mengakses sesi atau riwayat milik pengguna lain.
- Tidak terdapat sistem taruhan, chip, pot, atau saldo.
- Pengujian utama berhasil dan tidak ada bug kritis yang belum ditangani.
- Dokumentasi teknis dan panduan pengembangan tersedia.

## 11. Risiko dan Mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Perubahan kontrak data di tengah pengembangan | Integrasi frontend dan backend tertunda | Sepakati `data-contract.md` sebelum integrasi dan lakukan perubahan melalui PR |
| Konflik saat beberapa anggota mengubah file yang sama | Konflik merge dan kehilangan waktu | Tetapkan kepemilikan folder, koordinasikan perubahan lintas modul, dan lakukan PR kecil |
| Kesalahan evaluator kartu | Pemenang permainan salah | Buat unit tests untuk setiap kategori, kicker, wheel straight, dan hasil seri |
| Kartu CPU bocor ke browser | Informasi permainan tidak aman | Bentuk response backend berdasarkan tahap; jangan mengirim hole cards CPU sebelum Showdown |
| Anggota belum menerima undangan GitHub | Pekerjaan kolaboratif tertunda | Kirim ulang undangan dan siapkan instruksi setup lokal |
| Integrasi terlambat | Risiko fitur belum menyatu saat demo | Integrasikan secara bertahap ke `develop` dan lakukan smoke test rutin |
| Perbedaan konfigurasi lingkungan | Aplikasi gagal dijalankan di komputer anggota | Gunakan virtual environment, `requirements.txt`, `.env.example`, dan README |

## 12. Persetujuan dan Perubahan Dokumen

Dokumen ini menjadi acuan awal proyek. Perubahan pada ruang lingkup, aturan utama, teknologi inti, atau kriteria keberhasilan harus dibahas oleh tim dan dicatat melalui GitHub Issue serta Pull Request. Versi dokumen yang berlaku adalah versi yang sudah digabungkan ke branch integrasi proyek.
