# Development Workflow

## 1. Tujuan

Dokumen ini menjelaskan standar kolaborasi dan pengelolaan source code Poker Django. Seluruh anggota tim mengikuti alur branch, commit, Pull Request, code review, testing, dan merge yang sama.

## 2. Struktur Branch

| Branch | Fungsi | Aturan |
|---|---|---|
| `main` | Versi stabil dan rilis proyek | Tidak menerima push langsung; perubahan melalui Pull Request |
| `develop` | Integrasi pekerjaan tim | Tidak menerima push langsung; perubahan melalui Pull Request |
| `feat/<nama-fitur>` | Pengembangan fitur atau pekerjaan tertentu | Dibuat dari `develop` dan diajukan ke `develop` |
| `fix/<nama-bug>` | Perbaikan bug yang terarah | Dibuat dari `develop` dan diajukan ke `develop` |
| `docs/<nama-dokumentasi>` | Perubahan dokumentasi saja, bila dipisahkan dari fitur | Dibuat dari `develop` dan diajukan ke `develop` |

Konvensi utama fitur menggunakan prefix `feat/`, sesuai kesepakatan tim. Contoh branch anggota:

- `feat/game-engine`
- `feat/game-backend`
- `feat/authentication`
- `feat/game-ui`
- `feat/ui-foundation`
- `feat/history-ui`
- `feat/project-docs`

Gunakan satu branch untuk satu Issue atau satu pekerjaan yang ruang lingkupnya jelas. Jangan menggunakan satu branch untuk beberapa fitur yang tidak berkaitan.

## 3. Alur Memulai Pekerjaan

Sebelum mulai coding:

1. Pastikan undangan repository sudah diterima.
2. Buka GitHub Projects dan pilih Issue yang menjadi tanggung jawab.
3. Periksa deskripsi, acceptance criteria, dependency, dan target file.
4. Pastikan Issue tidak sedang dikerjakan anggota lain tanpa koordinasi.
5. Sinkronkan branch lokal dengan `develop`.
6. Buat branch pekerjaan dari `develop`.

Contoh perintah:

```bash
git switch develop
git pull origin develop
git switch -c feat/game-engine
```

Push branch baru ke GitHub:

```bash
git push -u origin feat/game-engine
```

## 4. Sinkronisasi Selama Pengembangan

Sebelum memulai sesi kerja atau ketika `develop` berubah, periksa pembaruan:

```bash
git fetch origin
git switch develop
git pull origin develop
```

Kembali ke branch fitur:

```bash
git switch feat/nama-fitur
```

Gabungkan pembaruan `develop` ke branch fitur jika diperlukan:

```bash
git merge develop
```

Selesaikan konflik secara hati-hati. Jangan menghapus perubahan anggota lain tanpa koordinasi. Setelah konflik diselesaikan, jalankan pengujian yang relevan.

## 5. Konvensi Commit

Gunakan pola Conventional Commits:

```text
<type>: <pesan singkat dalam bentuk perintah>
```

Jenis commit yang digunakan:

| Type | Penggunaan | Contoh |
|---|---|---|
| `feat` | Menambahkan fitur | `feat: add poker hand evaluator` |
| `fix` | Memperbaiki bug | `fix: handle ace-low straight` |
| `docs` | Mengubah dokumentasi | `docs: finalize poker game rules` |
| `test` | Menambahkan atau memperbaiki test | `test: cover full house evaluation` |
| `refactor` | Merapikan kode tanpa mengubah perilaku | `refactor: separate card evaluation logic` |
| `style` | Perubahan format atau styling tanpa perubahan logika | `style: improve game table layout` |
| `chore` | Konfigurasi dan pemeliharaan | `chore: add issue templates` |

Contoh:

```bash
git add apps/game/logic/
git commit -m "feat: add poker hand evaluator"
git push
```

Buat commit yang fokus pada satu perubahan. Hindari pesan seperti `update`, `fix`, atau `changes` tanpa penjelasan.

## 6. Pull Request Workflow

Semua pekerjaan fitur normal diajukan ke `develop`.

1. Push branch fitur ke GitHub.
2. Buat Pull Request dengan base `develop` dan compare branch fitur.
3. Gunakan Pull Request Template repository.
4. Hubungkan PR dengan Issue terkait menggunakan kata kunci seperti `Closes #12` jika PR memang menyelesaikan Issue tersebut.
5. Jelaskan ringkasan, perubahan utama, cara menguji, dan risiko.
6. Tambahkan screenshot apabila perubahan memengaruhi tampilan.
7. Minta minimal satu reviewer.
8. Perbaiki temuan reviewer dan selesaikan percakapan review.
9. Merge setelah seluruh persyaratan branch protection terpenuhi.

Jangan mengajukan Pull Request kosong atau mencampurkan perubahan yang tidak berkaitan.

## 7. Code Review

Reviewer memeriksa:

- Kesesuaian perubahan dengan Issue dan acceptance criteria.
- Kebenaran logika dan penanganan kondisi batas.
- Validasi input dan pemeriksaan kepemilikan data.
- Keamanan data, terutama hole cards CPU sebelum Showdown.
- Keterbacaan dan struktur kode.
- Test yang relevan.
- Dokumentasi dan konfigurasi yang ikut berubah.
- Tidak adanya file rahasia atau file lokal yang tidak seharusnya dikirim.

Reviewer memberikan salah satu keputusan:

- **Approve** jika perubahan memenuhi persyaratan.
- **Request changes** jika ada hal yang harus diperbaiki sebelum merge.
- **Comment** jika memberikan masukan tanpa memblokir PR.

Penulis PR tidak boleh menyetujui PR miliknya sendiri untuk memenuhi aturan satu approval. Approval harus berasal dari reviewer lain yang memiliki izin dan memenuhi aturan branch protection.

## 8. Aturan Merge

| Jenis PR | Base branch | Keterangan |
|---|---|---|
| Fitur atau perbaikan biasa | `develop` | Integrasi pekerjaan harian |
| Dokumentasi pengembangan | `develop` | Jika dokumen merupakan bagian dari pekerjaan tim |
| Rilis atau integrasi final | `main` | Source branch adalah `develop` |

Sebelum PR rilis `develop` ke `main`:

- Pastikan fitur yang termasuk rilis sudah digabung ke `develop`.
- Jalankan pemeriksaan dan pengujian utama.
- Periksa migrasi database dan README.
- Pastikan tidak ada bug kritis yang terbuka tanpa keputusan tim.
- Minta review dan approval sesuai branch protection.

Jangan mengubah aturan branch protection hanya untuk melewati proses review.

## 9. Standar Testing Sebelum Pull Request

Jalankan pemeriksaan dasar:

```bash
python manage.py check
```

Jalankan seluruh test Django:

```bash
python manage.py test
```

Jalankan test aplikasi tertentu bila diperlukan:

```bash
python manage.py test apps.game
```

Jika perubahan menyentuh model:

```bash
python manage.py makemigrations
python manage.py migrate
```

Periksa perubahan file:

```bash
git diff --check
git status
```

Test yang harus tersedia seiring pengembangan:

- Evaluasi sembilan kategori hand ranking.
- Tie-breaker, kicker, Ace-low straight, dan Draw.
- Tidak ada kartu duplikat.
- Transisi Pre-Flop sampai Showdown.
- Validasi sesi dan kepemilikan pengguna.
- Kerahasiaan hole cards CPU sebelum Showdown.
- Authentication dan isolasi riwayat pengguna.

## 10. File yang Tidak Boleh Di-commit

Jangan commit file dan data lokal berikut:

- `.env`
- `.venv/`, `venv/`, atau environment lokal lainnya.
- `db.sqlite3` untuk database pengembangan pribadi.
- `__pycache__/` dan file cache Python.
- File log atau credential.

Gunakan `.env.example` untuk mendokumentasikan nama variabel lingkungan tanpa memasukkan secret.

## 11. Pengelolaan GitHub Issues dan Projects

- Setiap pekerjaan harus memiliki GitHub Issue.
- Setiap Issue harus memiliki tujuan, ruang lingkup, deliverables, dan acceptance criteria.
- Gunakan Assignee untuk penanggung jawab.
- Gunakan Priority untuk urutan kepentingan.
- Perbarui Status Project sesuai kondisi: `Todo`, `In Progress`, `In Review`, atau `Done`.
- Pindahkan Issue ke `In Review` ketika pekerjaan sudah diajukan melalui PR.
- Tandai selesai setelah PR terkait di-merge dan acceptance criteria terpenuhi.
- Bug baru dicatat menggunakan Bug Report Issue Form.

## 12. Penyelesaian Pekerjaan

Sebuah pekerjaan dianggap selesai jika:

- Implementasi sesuai Issue.
- Test terkait berhasil.
- Dokumentasi diperbarui bila diperlukan.
- Pull Request mendapatkan approval.
- Pull Request berhasil di-merge ke branch target.
- GitHub Issue dan Project diperbarui.

## 13. Komunikasi dan Koordinasi

- Diskusikan perubahan kontrak data sebelum mengubah interface antarmodul.
- Adit dan Akbar harus menyepakati interface game engine dengan backend.
- Akbar dan Fariz harus menyepakati format response backend dengan frontend.
- Hafiz dan Sabil harus menyepakati format data riwayat dan kebutuhan UI.
- Abe, Fariz, dan Sabil harus berkoordinasi pada perubahan komponen dan stylesheet bersama.
- Rahul mengoordinasikan prioritas, integrasi, pengujian, dan dokumentasi proyek.

Jika ada pekerjaan yang memengaruhi file milik anggota lain, lakukan koordinasi sebelum mengubahnya.
