# Task Assignment

## 1. Tujuan

Dokumen ini menetapkan tanggung jawab, area kerja, deliverables, dan dependensi tujuh anggota tim Poker Django. Pembagian ini digunakan sebagai acuan GitHub Issues dan GitHub Projects.

## 2. Ringkasan Anggota dan Peran

| Anggota | Peran | Fokus |
|---|---|---|
| Rahul Aminu | Project Manager dan QA Lead | Koordinasi, dokumentasi, integrasi, dan pengujian |
| Adit | Technical Lead dan Game Engine Developer | Logika kartu, evaluator, dan penentuan pemenang |
| Akbar | Backend dan Database Developer | Model, service, alur permainan, dan endpoint |
| Hafiz | Authentication dan History Backend Developer | Akun, autentikasi, dan penyediaan data riwayat |
| Abe | UI Foundation dan Shared Component Developer | Layout utama, komponen bersama, dan CSS global |
| Fariz | Game Interface Developer | Antarmuka permainan dan interaksi frontend |
| Sabil | History UI dan Tutorial Developer | Tampilan riwayat dan tutorial ranking kartu |

## 3. Rincian Tanggung Jawab

### 3.1 Rahul Aminu - Project Manager dan QA Lead

**Tanggung jawab:**

- Menyusun dan memelihara Project Charter, SRS, workflow, task assignment, dan test plan.
- Mengelola GitHub Projects, prioritas, milestone, dan pembagian Issue.
- Memantau progres serta dependensi pekerjaan.
- Mengadakan koordinasi dan membantu menyelesaikan hambatan integrasi.
- Menyusun skenario pengujian end-to-end dan regression testing.
- Memeriksa kesiapan aplikasi untuk demonstrasi atau rilis.
- Memastikan hasil pekerjaan memenuhi acceptance criteria.

**Area file utama:**

- `docs/`
- `tests/` untuk pengujian lintas aplikasi dan integrasi
- `README.md` bersama kontribusi anggota terkait

**Deliverables:**

- Dokumentasi manajemen proyek.
- Issue dan Project yang terkelola.
- Test plan dan catatan hasil pengujian.
- Laporan bug dan checklist rilis.

### 3.2 Adit - Technical Lead dan Game Engine Developer

**Tanggung jawab:**

- Menentukan rancangan teknis game engine bersama tim.
- Membuat representasi kartu dan deck 52 kartu.
- Mengimplementasikan shuffle dan pembagian kartu.
- Mengevaluasi kombinasi lima kartu terbaik dari tujuh kartu.
- Mengimplementasikan sembilan kategori hand ranking.
- Mengimplementasikan tie-breaker, kicker, Ace-low straight, dan Draw.
- Menyediakan unit tests untuk game engine.
- Menyepakati interface fungsi dengan Akbar.

**Area file utama:**

- `apps/game/logic/`
- Test unit game engine pada area test yang disepakati

**Rencana modul:**

- `deck.py`
- `dealer.py`
- `evaluator.py`
- `winner.py`

**Deliverables:**

- Game engine yang tidak bergantung pada Django View atau Template.
- Unit tests evaluator dan winner.
- Dokumentasi interface pemakaian engine.

### 3.3 Akbar - Backend dan Database Developer

**Tanggung jawab:**

- Merancang model database sesi dan hasil permainan.
- Membuat dan memelihara migration.
- Mengimplementasikan game service dan stage service.
- Mengatur alur Pre-Flop sampai Showdown di backend.
- Mengintegrasikan fungsi dari game engine Adit.
- Membuat View atau endpoint untuk permainan.
- Memvalidasi kepemilikan sesi dan transisi tahap.
- Memastikan hole cards CPU tidak dikirim ke browser sebelum Showdown.
- Menyediakan tests backend dan service.

**Area file utama:**

- `apps/game/models.py`
- `apps/game/services/`
- `apps/game/views.py`
- `apps/game/urls.py`
- `apps/game/tests/`

**Deliverables:**

- Model dan migration.
- Service permainan dan transisi tahap.
- Endpoint atau View game.
- Integrasi game engine.
- Tests backend.

### 3.4 Hafiz - Authentication dan History Backend Developer

**Tanggung jawab:**

- Mengimplementasikan registrasi, login, dan logout.
- Menggunakan autentikasi bawaan Django.
- Melindungi halaman yang membutuhkan sesi login.
- Menyediakan query dan data riwayat permainan.
- Memastikan pengguna hanya dapat membaca riwayat miliknya.
- Menyediakan data statistik dasar jika data hasil sudah tersedia.
- Berkoordinasi dengan Sabil mengenai data yang diperlukan tampilan riwayat.

**Area file utama:**

- `apps/accounts/`
- `apps/history/views.py`
- `apps/history/urls.py`
- `apps/history/tests/`

**Deliverables:**

- Registrasi, login, dan logout.
- Proteksi halaman.
- View dan URL riwayat.
- Query data riwayat dan statistik.
- Tests autentikasi dan isolasi data.

### 3.5 Abe - UI Foundation dan Shared Component Developer

**Tanggung jawab:**

- Mengembangkan base layout dan template inheritance.
- Mengembangkan navbar dan footer bersama.
- Membuat reusable Playing Card component.
- Menyiapkan CSS global, warna, tipografi, spacing, dan komponen dasar.
- Menjaga responsivitas layout.
- Berkoordinasi dengan Fariz dan Sabil untuk penggunaan komponen bersama.

**Area file utama:**

- `templates/base.html`
- `templates/includes/`
- `templates/components/`
- `static/css/style.css`

**Deliverables:**

- Base layout.
- Navbar dan footer.
- Playing Card component.
- Global CSS dan responsive foundation.

### 3.6 Fariz - Game Interface Developer

**Tanggung jawab:**

- Membuat tampilan meja poker.
- Menampilkan kartu pemain dan community cards sesuai tahap.
- Menghubungkan interaksi frontend dengan endpoint backend.
- Menampilkan status Pre-Flop, Flop, Turn, River, dan Showdown.
- Menampilkan hasil akhir, kombinasi terbaik, dan pemenang.
- Menangani loading dan error state.
- Menjaga agar kartu CPU tidak diterima atau ditampilkan sebelum Showdown.
- Berkoordinasi dengan Akbar mengenai request dan response serta dengan Abe mengenai komponen.

**Area file utama:**

- `apps/game/templates/game/`
- `static/js/game.js`
- `static/css/game.css`

**Deliverables:**

- Game table interface.
- Interaksi frontend dengan backend.
- Tampilan kartu dan hasil permainan.
- Responsive game UI.

### 3.7 Sabil - History UI dan Tutorial Developer

**Tanggung jawab:**

- Membuat halaman daftar riwayat permainan.
- Membuat tampilan detail hasil permainan jika tersedia.
- Membuat empty state untuk pengguna tanpa riwayat.
- Membuat tutorial sembilan kategori hand ranking.
- Menampilkan contoh visual kombinasi kartu.
- Menghubungkan navigasi History dan Tutorial.
- Berkoordinasi dengan Hafiz mengenai data riwayat serta Abe mengenai komponen bersama.

**Area file utama:**

- `apps/history/templates/history/`
- `static/css/history.css`

**Deliverables:**

- History list page.
- History detail page.
- Empty state.
- Poker ranking tutorial.
- Responsive history and tutorial UI.

## 4. Pemetaan Issue

| Issue | Pekerjaan | PIC utama | Priority awal |
|---|---|---|---|
| P-01 | Finalisasi aturan poker dan kontrak data | Rahul | High |
| P-02 | Implementasi Poker Game Engine | Adit | High |
| P-03 | Implementasi Game Backend dan Database | Akbar | High |
| P-04 | Implementasi Authentication dan History Backend | Hafiz | High |
| P-05 | Implementasi UI Foundation dan Shared Components | Abe | Medium |
| P-06 | Implementasi Game Interface | Fariz | High |
| P-07 | Implementasi History UI dan Tutorial | Sabil | Medium |
| P-08 | Integrasi, End-to-End Testing, dan Release Preparation | Rahul | High |
| P-09 | Finalisasi Dokumentasi Manajemen Proyek | Rahul | Medium |

Assignee GitHub ditetapkan setelah akun anggota menerima undangan repository dan tersedia pada pilihan assignee.

## 5. Kepemilikan Folder dan Aturan File Bersama

| Area | Pemilik utama | Catatan koordinasi |
|---|---|---|
| `docs/` | Rahul | Anggota lain dapat mengusulkan perubahan melalui PR |
| `apps/game/logic/` | Adit | Engine harus terpisah dari Django |
| `apps/game/models.py` | Akbar | Perubahan model harus disertai migration |
| `apps/game/services/` | Akbar | Menggunakan interface engine yang disepakati dengan Adit |
| `apps/game/views.py` dan `urls.py` | Akbar | Koordinasi dengan Fariz untuk kontrak endpoint |
| `apps/accounts/` | Hafiz | Fokus autentikasi |
| `apps/history/views.py` dan `urls.py` | Hafiz | Menyediakan data untuk template Sabil |
| `apps/history/templates/history/` | Sabil | Tidak mengubah query backend tanpa koordinasi |
| `apps/game/templates/game/` | Fariz | Menggunakan komponen bersama Abe |
| `templates/base.html`, `includes/`, `components/` | Abe | Perubahan dapat berdampak ke semua halaman |
| `static/css/style.css` | Abe | CSS khusus game/history tetap dipisahkan |
| `static/css/game.css`, `static/js/game.js` | Fariz | Koordinasi dengan backend Akbar |
| `static/css/history.css` | Sabil | Koordinasi dengan komponen Abe |
| `tests/` | Rahul untuk test lintas aplikasi | Test unit di dalam aplikasi dimiliki developer terkait |

### Aturan file bersama

- Jangan mengubah file yang menjadi area utama anggota lain tanpa koordinasi.
- Perubahan pada `templates/base.html`, navbar, footer, komponen kartu, dan CSS global harus diberitahukan kepada Fariz dan Sabil.
- Perubahan model atau data contract harus dikomunikasikan kepada Adit, Akbar, Fariz, Hafiz, dan Sabil sesuai dampaknya.
- Hindari dua anggota mengerjakan file yang sama secara bersamaan jika tidak diperlukan.
- Jika konflik tidak dapat dihindari, selesaikan melalui diskusi dan Pull Request, bukan dengan menimpa perubahan anggota lain.

## 6. Dependensi Antarpekerjaan

| Pekerjaan | Membutuhkan |
|---|---|
| Game Engine (Adit) | Aturan kartu dan evaluator dari P-01 |
| Game Backend (Akbar) | Data contract P-01 dan interface engine Adit |
| Authentication dan History Backend (Hafiz) | Model serta data hasil permainan dari Akbar |
| UI Foundation (Abe) | Struktur halaman dan kebutuhan komponen bersama |
| Game Interface (Fariz) | Data contract P-01, endpoint Akbar, dan komponen Abe |
| History UI (Sabil) | Data riwayat Hafiz dan komponen Abe |
| QA dan Integrasi (Rahul) | Hasil pekerjaan seluruh anggota |

## 7. Mekanisme Koordinasi

- Setiap anggota memperbarui status Issue pada GitHub Projects.
- Pekerjaan aktif menggunakan status `In Progress`.
- Pekerjaan yang sudah diajukan melalui Pull Request menggunakan status `In Review`.
- Issue dipindahkan ke `Done` setelah PR di-merge dan acceptance criteria terpenuhi.
- Setiap anggota menjelaskan hambatan atau perubahan dependency melalui Issue atau diskusi tim.
- Perubahan kontrak data wajib disetujui oleh pemilik komponen yang terdampak sebelum implementasi dilanjutkan.

## 8. Definition of Done

Pekerjaan anggota dianggap selesai jika:

1. Semua acceptance criteria pada Issue terpenuhi.
2. Kode atau dokumentasi berada pada branch yang sesuai.
3. Pemeriksaan dan test terkait berhasil.
4. Tidak menyertakan secret atau file lokal yang dilarang.
5. Pull Request memiliki deskripsi dan cara pengujian.
6. Pull Request mendapatkan approval sesuai aturan repository.
7. Pull Request sudah di-merge ke branch tujuan.
8. Status Issue dan GitHub Projects sudah diperbarui.
