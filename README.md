# Simple LMS

Simple LMS adalah aplikasi Learning Management System (LMS) yang terdiri dari backend berbasis Django REST Framework dan frontend berbasis React.

## Teknologi

### Backend
- Python
- Django
- Django REST Framework
- PostgreSQL
- Docker

### Frontend
- React
- Vite
- JavaScript
- Tailwind CSS

## Struktur Repository

```text
Simple-LMS/
├── admin-16066/          # Frontend React
├── simple-lms/           # Backend Django REST Framework
├── FITUR.md              # Dokumentasi fitur aplikasi
├── FITUR-BELUM-ADA-CEK.md
├── .gitignore
└── README.md
```

## Persyaratan

Pastikan sudah menginstal:
- Git
- Python 3.11
- Node.js dan npm
- Docker dan Docker Compose

## Instalasi dan Menjalankan Backend

Masuk ke direktori backend:

```bash
cd simple-lms
```

Buat file environment berdasarkan contoh:

```bash
cp .env.example .env
```

Sesuaikan konfigurasi pada `.env` dengan lingkungan lokal.

Jalankan aplikasi menggunakan Docker Compose:

```bash
docker compose up --build
```

Untuk menjalankan migrasi database:

```bash
docker compose exec web python manage.py migrate
```

Untuk menjalankan pengujian:

```bash
docker compose exec web python manage.py test
```

## Instalasi dan Menjalankan Frontend

Buka terminal baru, kemudian masuk ke direktori frontend:

```bash
cd admin-16066
```

Buat file environment:

```bash
cp .env.example .env
```

Instal dependensi:

```bash
npm install
```

Jalankan development server:

```bash
npm run dev
```

Frontend dapat diakses melalui alamat lokal yang ditampilkan oleh Vite.

## Dokumentasi Fitur

Informasi fitur aplikasi dapat dilihat pada:
- [Daftar Fitur](FITUR.md)
- [Fitur yang Belum Ada / Perlu Pengecekan](FITUR-BELUM-ADA-CEK.md)

## Pengujian Backend

Backend telah melalui pemeriksaan Django dan pengujian otomatis:

- Django system check: berhasil.
- Unit tests: 37 pengujian berhasil.
- Migration check: tidak ditemukan perubahan migrasi baru.

## Catatan

- Jangan mengunggah file `.env` ke repository.
- Gunakan `.env.example` sebagai referensi konfigurasi.
- Folder dependensi, file database lokal, media, dan file backup tidak disertakan dalam repository.