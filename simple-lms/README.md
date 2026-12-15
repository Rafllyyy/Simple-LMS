# 🎓 Simple LMS ala Kulino — UTS Pemrograman Sisi Server

LMS (Learning Management System) dengan **backend Django REST API** dan **frontend React (Vite)**. Fitur mengikuti pola LMS kampus seperti Kulino: login multi-role, mata kuliah, materi, tugas & pengumpulan, kuis, forum diskusi, pengumuman, dan buku nilai.

---

## ✨ Fitur

| Fitur | Dosen | Mahasiswa | Admin |
|---|---|---|---|
| Login & role | ✅ | ✅ | ✅ |
| Dashboard ringkasan | ✅ | ✅ | ✅ |
| Daftar & detail mata kuliah | ✅ | ✅ | ✅ |
| Tambah/edit/hapus mata kuliah + pilih dosen | — | — | ✅ |
| Gabung / keluar mata kuliah via kode | — | ✅ | — |
| Kelola peserta + ganti kode kelas | ✅ | — | ✅ |
| Materi (file/link/video) + edit/hapus | ✅ | lihat + komentar | ✅ |
| Pengumuman + edit/hapus | ✅ | lihat | ✅ |
| Tugas + deadline + edit/hapus | ✅ | kumpulkan | ✅ |
| Penilaian, umpan balik, penanda terlambat | ✅ | lihat nilai | ✅ |
| Kuis pilihan ganda + timer server + edit/hapus | ✅ | kerjakan | ✅ |
| Forum diskusi + edit/hapus | ✅ | ✅ | ✅ |
| Buku nilai + ekspor CSV | ✅ | lihat sendiri | ✅ |
| Presensi (sesi + jam pertemuan, buka/tutup + auto-tutup lewat waktu, mahasiswa presensi sendiri, catatan, rekap) | ✅ | presensi sendiri + rekap | ✅ |
| Notifikasi in-app (pengumuman, tugas, nilai, forum, dll.) | ✅ | ✅ | ✅ |
| Manajemen pengguna | — | — | ✅ |
| Profil & ganti password | ✅ | ✅ | ✅ |

Catatan: token API punya masa berlaku (default 24 jam), login dibatasi 5 percobaan/menit, upload divalidasi tipe/ukuran (maks 10 MB), dan timer kuis ditegakkan di server.

---

## 🛠️ Tech Stack

- **Backend:** Django 4.2, Django REST Framework 3.15, Token Authentication
- **Database:** PostgreSQL 17 (default Docker) atau SQLite (mode lokal)
- **Profiling:** Django Silk (`/silk/`)
- **Frontend:** React 19 + Vite + Tailwind CSS 4
- **CORS:** `django-cors-headers`
- **Container:** Docker & Docker Compose

---

## 📁 Struktur

```text
UTS PSS/
├── simple-lms/                      # Backend Django
│   ├── core/
│   │   ├── api/
│   │   │   ├── helpers.py           # Helper respons, parsing input, validasi upload
│   │   │   ├── serializers/         # Serialisasi dictionary per domain
│   │   │   │   ├── users.py         # role_of, user_to_dict
│   │   │   │   ├── courses.py       # course_to_dict
│   │   │   │   ├── contents.py      # Materi, komentar, pengumuman
│   │   │   │   ├── assignments.py   # Tugas & submission
│   │   │   │   ├── quizzes.py       # Kuis, soal, attempt
│   │   │   │   ├── forum.py         # Topik & balasan forum
│   │   │   │   ├── notifications.py # Notifikasi in-app
│   │   │   │   ├── attendance.py    # Sesi presensi & rekap
│   │   │   │   └── common.py        # Format tanggal/jam
│   │   │   ├── services/            # Aturan bisnis lintas view
│   │   │   │   ├── permissions.py   # Akses & role mata kuliah
│   │   │   │   ├── notifications.py # Pembuatan notifikasi
│   │   │   │   ├── grading.py       # Perhitungan buku nilai
│   │   │   │   └── attendance.py    # Jadwal & auto-tutup presensi
│   │   │   └── views/               # Endpoint REST API per fitur
│   │   │       ├── auth.py, users.py, notifications.py, courses.py
│   │   │       ├── contents.py, assignments.py, quizzes.py, forum.py
│   │   │       └── grades.py, attendance.py, system.py
│   │   ├── models/                  # Model Django per domain
│   │   │   ├── users.py, courses.py, contents.py, assignments.py
│   │   │   ├── quizzes.py, forum.py, notifications.py, attendance.py
│   │   │   └── __init__.py          # Re-export semua model
│   │   ├── tests/                   # Regression test per domain
│   │   │   ├── base.py              # Shared fixture/helper test
│   │   │   ├── test_auth.py, test_permissions.py, test_assignments.py
│   │   │   ├── test_quizzes.py, test_grades.py
│   │   │   ├── test_notifications.py, test_attendance.py
│   │   │   └── __init__.py
│   │   ├── api_views.py             # Facade kompatibilitas core.api.views
│   │   ├── api_utils.py             # Facade kompatibilitas serializer/service
│   │   ├── api_urls.py              # Routing /api/
│   │   ├── views.py                 # Legacy Django server-rendered views
│   │   ├── urls.py                  # Routing legacy
│   │   ├── admin.py                 # Django Admin
│   │   ├── signals.py               # Auto-create Profile
│   │   ├── authentication.py        # Token authentication dengan expiry
│   │   ├── throttles.py             # Throttle login
│   │   └── management/commands/seed_lms.py
│   ├── config/settings.py
│   ├── docker-compose.yml
│   └── requirements.txt
└── admin-16066/                     # Frontend React
    ├── src/pages/                   # Login, Dashboard, Courses, CourseDetail, Notifications
    ├── src/components/course/       # Tab materi, tugas, kuis, forum, nilai, presensi
    ├── src/utils/api.js             # API client
    └── src/utils/session.js         # Token & user session
```

Catatan arsitektur backend:
- `core/api_views.py` dan `core/api_utils.py` tetap tersedia sebagai compatibility facade; URL lama dan import lama tidak berubah.
- View endpoint berada di `core/api/views/`, serialisasi di `core/api/serializers/`, aturan bisnis di `core/api/services/`, dan helper umum di `core/api/helpers.py`.
- Model tetap terdaftar di app `core` dan diekspor dari `core/models/__init__.py`; tidak ada perubahan skema maupun migration.
- `core/views.py` adalah view Django server-rendered legacy dan dipisahkan dari REST API.

---

## 🚀 Menjalankan

### Opsi A — Docker (PostgreSQL, sesuai UTS)

```bash
cd simple-lms
cp .env.example .env          # sesuaikan kredensial
docker compose up -d --build
docker compose exec web python manage.py seed_lms
```

Backend: <http://localhost:8000>  
Frontend (terminal terpisah):

```bash
cd admin-16066
npm install
npm run dev
```

Buka <http://localhost:5173>.

### Opsi B — Lokal tanpa Docker (SQLite)

```bash
cd simple-lms
python3.11 -m venv .venv
.venv/bin/pip install -r requirements.txt
DJANGO_USE_SQLITE=1 .venv/bin/python manage.py migrate
DJANGO_USE_SQLITE=1 .venv/bin/python manage.py seed_lms
DJANGO_USE_SQLITE=1 .venv/bin/python manage.py runserver 8000
```

Frontend sama seperti di atas. Base URL API dapat diubah lewat `admin-16066/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

---

## 🧪 Menjalankan Test

Regression test (37 test) berada di `core/tests/` yang dipecah per domain (`test_auth.py`, `test_permissions.py`, `test_assignments.py`, `test_quizzes.py`, `test_grades.py`, `test_notifications.py`, `test_attendance.py`) dengan fixture bersama di `core/tests/base.py`. Cakupannya mencakup keamanan token, throttle login, penyembunyian kunci jawaban, timer & penguncian soal kuis, normalisasi buku nilai, penanda keterlambatan, izin per role, privasi data pengguna, validasi upload, notifikasi in-app, presensi (self check-in mahasiswa, buka/tutup sesi oleh dosen, auto-tutup lewat waktu & tolak sebelum waktunya, isolasi data mahasiswa), health check, dan ekspor CSV.

```bash
cd simple-lms

# Lokal (SQLite)
DJANGO_USE_SQLITE=1 .venv/bin/python manage.py test core

# Docker (PostgreSQL)
docker compose exec web python manage.py test core
```

Validasi backend tanpa menjalankan test:

```bash
cd simple-lms

# Lokal (SQLite)
DJANGO_USE_SQLITE=1 .venv/bin/python manage.py check
DJANGO_USE_SQLITE=1 .venv/bin/python manage.py makemigrations --check --dry-run
DJANGO_USE_SQLITE=1 .venv/bin/python manage.py showmigrations core

# Docker (PostgreSQL)
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check --dry-run
docker compose exec web python manage.py showmigrations core
```

---

## 🔑 Akun Demo

| Role | Username | Password |
|---|---|---|
| Admin | `admin` | `admin123` |
| Dosen | `dosen1` | `dosen123` |
| Dosen | `dosen2` | `dosen123` |
| Mahasiswa | `mhs1` | `mhs123` |
| Mahasiswa | `mhs2` | `mhs123` |
| Mahasiswa | `mhs3` | `mhs123` |

Kode mata kuliah untuk fitur gabung: `PSS01`, `WEB01`, `BD01`.

---

## 🔌 Endpoint API

Semua endpoint (kecuali login) memerlukan header:

```http
Authorization: Token <token>
```

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/api/health/` | Health check (tanpa token; alias `/health/`) |
| POST | `/api/auth/login/` | Login, mengembalikan token + user |
| POST | `/api/auth/logout/` | Hapus token |
| POST | `/api/auth/change-password/` | Ganti password + refresh token |
| GET/PATCH | `/api/me/` | Profil user aktif / ubah profil |
| GET/POST | `/api/users/` | Daftar / tambah pengguna (admin) |
| GET/PATCH/DELETE | `/api/users/<id>/` | Detail / ubah / hapus pengguna (admin) |
| GET | `/api/notifications/` | Daftar notifikasi sendiri + `unread_count` |
| POST | `/api/notifications/<id>/read/` | Tandai satu notifikasi dibaca |
| POST | `/api/notifications/read-all/` | Tandai semua dibaca |
| DELETE | `/api/notifications/<id>/` | Hapus notifikasi sendiri |
| GET | `/api/dashboard/` | Statistik sesuai role |
| GET/POST | `/api/courses/` | Daftar / tambah mata kuliah (admin) |
| GET/PATCH/DELETE | `/api/courses/<id>/` | Detail / ubah / hapus mata kuliah |
| POST | `/api/courses/join/` | Mahasiswa gabung via `code` |
| POST | `/api/courses/<id>/leave/` | Mahasiswa keluar dari mata kuliah |
| GET/POST | `/api/courses/<id>/participants/` | Daftar / tambah peserta |
| DELETE | `/api/courses/<id>/participants/<member_id>/` | Keluarkan peserta |
| POST | `/api/courses/<id>/regenerate-code/` | Ganti kode mata kuliah |
| GET/POST | `/api/courses/<id>/contents/` | Daftar / tambah materi |
| GET/PATCH/DELETE | `/api/contents/<id>/` | Detail / ubah / hapus materi |
| GET/POST | `/api/contents/<id>/comments/` | Diskusi materi (dosen & mahasiswa) |
| PATCH/DELETE | `/api/comments/<id>/` | Ubah / hapus komentar |
| GET/POST | `/api/courses/<id>/announcements/` | Pengumuman |
| GET/PATCH/DELETE | `/api/announcements/<id>/` | Detail / ubah / hapus pengumuman |
| GET/POST | `/api/courses/<id>/assignments/` | Tugas |
| GET/PATCH/DELETE | `/api/assignments/<id>/` | Detail / ubah / hapus tugas |
| POST | `/api/assignments/<id>/submit/` | Kumpulkan tugas (multipart) |
| POST | `/api/submissions/<id>/grade/` | Nilai + feedback |
| GET/POST | `/api/courses/<id>/quizzes/` | Kuis |
| GET/PATCH/DELETE | `/api/quizzes/<id>/` | Detail / ubah / hapus kuis |
| POST | `/api/quizzes/<id>/start/` | Mulai / lanjutkan kuis (timer server) |
| POST | `/api/quizzes/<id>/submit/` | Kumpulkan jawaban kuis |
| GET/POST | `/api/quizzes/<id>/questions/` | Daftar / tambah soal |
| PATCH/DELETE | `/api/questions/<id>/` | Ubah / hapus soal (sebelum ada attempt) |
| GET/POST | `/api/courses/<id>/forum/` | Topik forum |
| GET/POST/PATCH/DELETE | `/api/forum/<id>/` | Detail / balas / ubah / hapus topik |
| POST | `/api/forum/<id>/reply/` | Balas topik |
| PATCH/DELETE | `/api/forum-posts/<id>/` | Ubah / hapus balasan |
| GET | `/api/courses/<id>/grades/` | Buku nilai |
| GET | `/api/courses/<id>/grades/export/` | Ekspor nilai CSV |
| GET/POST | `/api/courses/<id>/attendance/` | Daftar sesi presensi (+ rekap, auto-tutup sesi lewat waktu) / buat sesi dengan tanggal + jam mulai/selesai (dosen/admin) |
| GET/PATCH/DELETE | `/api/attendance/<id>/` | Detail / ubah (jam + `is_open`; tidak bisa dibuka lagi jika lewat waktu) / hapus sesi presensi |
| POST | `/api/attendance/<id>/check-in/` | Presensi sendiri oleh mahasiswa dalam rentang jam saat sesi dibuka |
| POST | `/api/attendance/<id>/records/` | Simpan massal status presensi mahasiswa (dosen/admin) |

Contoh login:

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"dosen1","password":"dosen123"}'
```

---

## 🧠 Model Data

| Model | Fungsi |
|---|---|
| `Profile` | Role (`admin`/`dosen`/`mahasiswa`), NIM/NIP |
| `Course` | Mata kuliah, kode, dosen pengampu |
| `CourseMember` | Enrollment mahasiswa |
| `CourseContent` | Materi/pertemuan + lampiran |
| `Comment` | Diskusi pada materi |
| `Announcement` | Pengumuman course |
| `Assignment` | Tugas + deadline + nilai maks |
| `Submission` | Pengumpulan + nilai + feedback |
| `Quiz`, `Question` | Kuis pilihan ganda |
| `QuizAttempt` | Jawaban & skor kuis |
| `ForumTopic`, `ForumPost` | Forum diskusi |
| `Notification` | Notifikasi in-app per pengguna |
| `AttendanceSession` | Sesi/pertemuan presensi mata kuliah (tanggal, jam mulai/selesai, `is_open`) |
| `AttendanceRecord` | Status kehadiran mahasiswa per sesi (Hadir/Izin/Sakit/Alfa) |

Role ditentukan dari `Profile`. Jika profil belum ada, sistem fallback: admin → dosen (jika mengampu course) → mahasiswa.

---

## 🐳 Perintah Berguna

```bash
# Log container
docker compose logs -f web

# Migrasi & seed ulang
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_lms

# Django shell
docker compose exec web python manage.py shell

# Stop
docker compose down
```

---

## 📌 Catatan UTS

- Profiling query tersedia di `/silk/`.
- Query relasi memakai `select_related`, `prefetch_related`, `annotate`, dan `distinct` untuk menghindari N+1.
- Buku nilai mengambil seluruh submission & attempt dalam 2 query, bukan per mahasiswa.
- Presensi: mahasiswa melakukan presensi sendiri hanya saat dalam rentang jam pertemuan (Asia/Jakarta) dan sesi dibuka dosen; sebelum jam mulai ditolak, setelah jam selesai sesi otomatis ditutup dan tidak bisa dibuka lagi; Alfa otomatis bila tidak presensi; record kosong dihitung Alfa; mahasiswa hanya menerima status sendiri + rekap, bukan daftar peserta lain.
- Health check tersedia di `/api/health/` (alias `/health/`).
- Login memakai token; password tidak pernah dikirim ulang setelah login.
- Frontend dan backend berjalan terpisah (CORS diatur via `DJANGO_CORS_ORIGINS`).

Teknis: akun demo dibuat oleh `seed_lms`; data tersimpan di PostgreSQL/SQLite, bukan localStorage.
