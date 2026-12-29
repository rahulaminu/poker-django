# AI untuk membantu pekerjaan
1. Claude
2. Gemini
3. Deepseek
4. Chat GPT

## Harness ai
1. opencode
2. antigravity

---

## Nama Anggota Tim
| Anggota | NIM |
|---------|----------------------------------|
| Achmad Fikri Abdad Al-Madhani | C030325058 |
| Muhammad Hafidz Nur Akbar | C030325025 |
| Sunta Aditya Pangestu | C030325051 |
| Hafidz Al Anshori | C030325012 |
| Achmad Syabila | C030325107 |
| M. Fariz Lutfi | C030325126 |
| Rahul Aminu | C030325115 |

---

# Poker Django

Web-based Poker Game built with Django.

Project ini merupakan aplikasi permainan antara pemain dan CPU untuk keperluan pembelajaran.

## Tech Stack

- Python 3.13
- Django 5.2
- HTML
- CSS
- JavaScript
- SQLite

## Main Features

- User authentication
- Login and account registration from the top-right menu
- Texas Hold'em gameplay
- Player vs CPU
- Nine poker hand rankings
- Game history
- Player statistics

## Game Rules

- Menggunakan satu deck berisi 52 kartu.
- Pemain dan CPU masing-masing mendapatkan dua kartu.
- Lima community cards dibagikan secara bertahap.
- Pemenang ditentukan berdasarkan kombinasi lima kartu terbaik.
- Tidak menggunakan sistem taruhan.

## Cara bermain

1. Daftar/masuk lewat tombol **Masuk** di kanan atas.
2. Klik **PLAY** (atau menu **Play**) untuk membuka meja.
3. Sesi baru dibuat otomatis; kartu Kamu dan community cards muncul sesuai tahap.
4. Klik **Lanjut** untuk Pre-Flop → Flop → Turn → River → Showdown.
5. Pada Showdown, kartu CPU dan pemenang ditampilkan. Riwayat tersedia di menu **History**.


## Installation

### 1. Clone repository

    git clone https://github.com/rahulaminu/poker-django.git
    cd poker-django

### 2. Create virtual environment

    py -m venv .venv

### 3. Activate environment

Windows PowerShell:

    .venv\Scripts\Activate.ps1

### 4. Install dependencies

    pip install -r requirements.txt

### 5. Run migrations

    python manage.py migrate

### 6. Start development server

    python manage.py runserver

Open http://127.0.0.1:8000/

## Team Development

Setiap anggota tim mengerjakan tugas berdasarkan pembagian di folder `docs/`.

Gunakan branch terpisah dan Pull Request untuk menggabungkan perubahan ke branch utama.

## Project Structure

```text
poker-django/
├── apps/
│   ├── accounts/
│   ├── dashboard/
│   ├── game/
│   └── history/
├── config/
├── docs/
├── static/
├── templates/
├── manage.py
└── requirements.txt
