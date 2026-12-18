# Aturan Permainan Poker Django

- Versi dokumen: 1.0
- Status: Spesifikasi awal untuk implementasi tim
- Varian: Texas Hold'em Heads-Up (1 pemain vs 1 CPU)

## 1. Tujuan

Dokumen ini menetapkan aturan permainan yang harus digunakan oleh game engine, backend Django, dan frontend. Semua keputusan di sini menjadi acuan bersama.

## 2. Ruang Lingkup dan Batasan

1. Permainan berlangsung antara satu pengguna dan satu CPU.
2. Permainan menggunakan satu deck standar berisi 52 kartu.
3. Setiap pihak menerima dua hole cards.
4. Permainan menggunakan lima community cards.
5. Permainan selalu berlanjut sampai Showdown.
6. Tidak ada sistem taruhan atau tindakan Fold.
7. Tidak ada chip, saldo, pot, blind, ante, Bet, Call, atau Raise.
8. Pemenang ditentukan dari kombinasi lima kartu terbaik yang dapat dibentuk dari tujuh kartu milik masing-masing pihak.

## 3. Deck dan Representasi Kartu

Deck terdiri dari 52 kartu unik, yaitu 13 rank pada masing-masing dari empat suit.

### 3.1 Rank

Urutan rank dari terendah ke tertinggi:

`2, 3, 4, 5, 6, 7, 8, 9, 10, J, Q, K, A`

Nilai numerik untuk evaluator:

| Rank | Nilai |
|---|---:|
| 2 sampai 10 | 2 sampai 10 |
| J | 11 |
| Q | 12 |
| K | 13 |
| A | 14 |

Ace bernilai 14 pada perbandingan normal. Untuk mendeteksi straight A-2-3-4-5, Ace juga diperlakukan sebagai nilai 1 secara khusus.

### 3.2 Suit

Kode suit:

| Kode | Nama |
|---|---|
| C | Clubs (keriting) |
| D | Diamonds (wajik) |
| H | Hearts (hati) |
| S | Spades (sekop) |

Suit tidak memiliki urutan kekuatan. Suit tidak boleh digunakan untuk memutus hasil seri.

### 3.3 Kode kartu

Kode kartu adalah gabungan rank dan suit. Contoh: `AS` = Ace of Spades, `10H` = Ten of Hearts, `7C` = Seven of Clubs.

## 4. Persiapan Permainan dan Pembagian Kartu

1. Backend membuat deck 52 kartu yang unik.
2. Backend mengacak deck satu kali untuk sesi tersebut.
3. Kartu dibagikan secara bergantian dalam dua putaran: satu kartu ke Player, satu kartu ke CPU, kemudian diulangi sekali. Masing-masing memperoleh dua hole cards.
4. Tahap awal permainan adalah `pre_flop`.
5. CPU hole cards disimpan di server dan tidak dikirim ke browser sebelum Showdown.
6. Satu kartu dibakar (burn card) sebelum membuka Flop, Turn, dan River. Burn card tidak menjadi bagian dari kartu Player, CPU, atau community cards.
7. Semua kartu yang dibagikan, dibakar, atau dibuka berasal dari deck yang sama. Tidak boleh ada kartu yang dibagikan dua kali.

Untuk hasil acak pada aplikasi, gunakan sumber acak yang layak untuk pengacakan kartu. Pada unit test, sediakan deck yang sudah ditentukan agar hasil pengujian deterministik.

## 5. Tahapan Permainan

Urutan tahap harus selalu:

`pre_flop -> flop -> turn -> river -> showdown`

Tidak boleh melewati tahap, mundur ke tahap sebelumnya, atau melanjutkan sesi yang sudah selesai.

| Tahap | Kartu Player | Kartu CPU (server) | Community cards yang dibuka |
|---|---:|---:|---:|
| Pre-Flop | 2 | 2 | 0 |
| Flop | 2 | 2 | 3 |
| Turn | 2 | 2 | 4 |
| River | 2 | 2 | 5 |
| Showdown | 2 | 2 | 5 |

### 5.1 Pre-Flop

Player dan CPU masing-masing telah menerima dua hole cards. Belum ada community cards. Pengguna dapat meminta permainan dilanjutkan ke Flop.

### 5.2 Flop

Backend membakar satu kartu, lalu membuka tiga community cards sekaligus. Total community cards menjadi tiga.

### 5.3 Turn

Backend membakar satu kartu, lalu membuka satu community card berikutnya. Total community cards menjadi empat.

### 5.4 River

Backend membakar satu kartu, lalu membuka satu community card terakhir. Total community cards menjadi lima.

### 5.5 Showdown

Backend membuka CPU hole cards untuk pertama kalinya kepada frontend, mengevaluasi tujuh kartu Player dan tujuh kartu CPU, memilih lima kartu terbaik masing-masing pihak, lalu menentukan Player Win, CPU Win, atau Draw. Status sesi berubah menjadi `completed`.

## 6. Evaluasi Kartu

1. Setiap pihak memiliki tujuh kartu pada Showdown: dua hole cards dan lima community cards.
2. Evaluator harus memeriksa seluruh kombinasi lima kartu yang dapat dibentuk dari tujuh kartu. Jumlah kombinasi adalah 21.
3. Evaluator memilih satu kombinasi lima kartu dengan ranking tertinggi.
4. Perbandingan dilakukan berdasarkan kategori hand terlebih dahulu, lalu nilai tie-breaker/kicker secara berurutan.
5. Hasil evaluasi harus deterministik untuk input kartu yang sama.

## 7. Sembilan Kategori Hand Ranking

Urutan dari terendah ke tertinggi:

| Kekuatan | Kategori | Definisi |
|---:|---|---|
| 1 | High Card (`high_card`) | Tidak memiliki Pair, Straight, Flush, atau kategori lebih tinggi. |
| 2 | One Pair (`one_pair`) | Dua kartu dengan rank sama. |
| 3 | Two Pair (`two_pair`) | Dua pasang rank yang berbeda. |
| 4 | Three of a Kind (`three_of_a_kind`) | Tiga kartu dengan rank sama. |
| 5 | Straight (`straight`) | Lima rank berurutan, suit boleh berbeda. |
| 6 | Flush (`flush`) | Lima kartu dengan suit sama, rank tidak harus berurutan. |
| 7 | Full House (`full_house`) | Three of a Kind ditambah One Pair. |
| 8 | Four of a Kind (`four_of_a_kind`) | Empat kartu dengan rank sama. |
| 9 | Straight Flush (`straight_flush`) | Lima rank berurutan dengan suit sama. |

Royal Flush adalah Straight Flush dengan urutan A-K-Q-J-10. Royal Flush bukan kategori kesepuluh; tampilkan sebagai nama khusus dari Straight Flush tertinggi.

## 8. Tie-Breaker dan Kicker

Jika dua pihak memiliki kategori yang sama, bandingkan nilai pembanding dalam urutan berikut. Nilai rank menggunakan angka 2 sampai 14, dengan Ace = 14 kecuali pada wheel straight.

### 8.1 Bentuk skor internal evaluator

Evaluator sebaiknya menghasilkan skor yang dapat dibandingkan secara leksikografis:

`(category_strength, tie_breaker_1, tie_breaker_2, ...)`

`category_strength` menggunakan angka 1 sampai 9 sesuai tabel ranking. Jika kategori sama, bandingkan elemen tie-breaker dari kiri ke kanan. Nilai lebih besar menang. Hanya rank yang digunakan; suit tidak pernah dimasukkan ke skor.

Contoh bentuk internal:

- One Pair A dengan kicker K, 8, 4: `(2, 14, 13, 8, 4)`.
- Two Pair K dan 8 dengan kicker A: `(3, 13, 8, 14)`.
- Straight 9-high: `(5, 9)`.
- Flush A-J-8-5-2: `(6, 14, 11, 8, 5, 2)`.

Bentuk skor ini merupakan detail internal engine. Frontend tidak perlu menerima angka skor atau menghitung ulang hasil.

| Kategori | Urutan pembanding |
|---|---|
| Straight Flush | Rank tertinggi straight. Untuk A-2-3-4-5, nilai tertinggi adalah 5. |
| Four of a Kind | Rank empat kartu, kemudian rank kicker. |
| Full House | Rank Three of a Kind, kemudian rank Pair. Jika tersedia lebih dari satu triplet, triplet tertinggi menjadi set pertama dan triplet tertinggi berikutnya dapat menjadi pasangan. |
| Flush | Rank kartu tertinggi sampai terendah dari lima kartu flush, dibandingkan satu per satu. |
| Straight | Rank tertinggi straight. Untuk A-2-3-4-5, nilai tertinggi adalah 5. |
| Three of a Kind | Rank triplet, kemudian dua kicker tertinggi secara berurutan. |
| Two Pair | Rank pasangan tertinggi, rank pasangan kedua, kemudian kicker. |
| One Pair | Rank pasangan, kemudian tiga kicker tertinggi secara berurutan. |
| High Card | Lima rank dari tertinggi ke terendah, dibandingkan satu per satu. |

### 8.1 Aturan hasil seri

- Jika seluruh nilai pembanding sama, hasilnya Draw.
- Suit tidak digunakan untuk memecahkan seri.
- Jika kombinasi terbaik Player dan CPU menggunakan community cards yang sama dan nilainya identik, hasilnya tetap Draw.
- Jangan menggunakan urutan kartu dalam deck atau urutan suit sebagai tie-breaker.

## 9. Penentuan Pemenang

- `player`: nilai evaluasi Player lebih tinggi daripada CPU.
- `cpu`: nilai evaluasi CPU lebih tinggi daripada Player.
- `draw`: kedua nilai evaluasi sama.

Status sesi menjadi `completed` setelah hasil ditentukan. Satu sesi tidak boleh di-advance lagi setelah Showdown.

## 10. Ketentuan Keamanan Informasi Kartu

1. Seluruh pembagian kartu, pengacakan, pembukaan community cards, dan evaluasi dilakukan di backend.
2. Sebelum Showdown, respons API tidak boleh memuat CPU hole cards, deck yang belum dibagikan, atau burn cards.
3. Menyembunyikan kartu CPU hanya dengan CSS tidak cukup. Data kartu CPU tidak boleh dikirim ke browser sama sekali sebelum Showdown.
4. Frontend tidak boleh mengirim hasil evaluasi atau pemenang yang dianggap benar oleh backend. Backend menghitung hasil sendiri.

## 11. Di Luar Ruang Lingkup

Multiplayer antarpengguna, chat, betting, chip, saldo, pot, blind, ante, Fold, turnamen, pembelian, dan CPU AI kompleks tidak termasuk MVP.
