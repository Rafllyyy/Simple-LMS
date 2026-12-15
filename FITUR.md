# Inventaris Fitur — LMS ala Kulino

Dokumen ini merangkum fitur yang **sudah ada** di proyek, untuk memudahkan analisis gap (apa yang belum ada).

## Stack

- Backend: Django 4.2 + Django REST Framework 3.15 (Token Authentication berbatas waktu)
- Frontend: React 19 + Vite + Tailwind CSS 4 (SPA, tanpa Django template)
- Database: PostgreSQL 17 (Docker) / SQLite (mode lokal)
- Lainnya: django-cors-headers, Django Admin, Django Silk (`/silk/`, khusus admin)

## Role

- `admin`
- `dosen`
- `mahasiswa`

Role disimpan di model `Profile`; ada fallback otomatis jika profil belum ada. Admin dapat mengelola pengguna dan role dari UI.

## Matriks Fitur per Role

| Fitur | Admin | Dosen | Mahasiswa |
|---|---|---|---|
| Login / logout | ✅ | ✅ | ✅ |
| Ubah profil sendiri | ✅ | ✅ | ✅ |
| Ganti password sendiri | ✅ | ✅ | ✅ |
| Dashboard statistik sesuai role | ✅ | ✅ | ✅ |
| Lihat daftar & detail mata kuliah | semua MK | MK diampu/diikuti | MK diikuti |
| Tambah mata kuliah + pilih dosen | ✅ | — | — |
| Edit / hapus / arsip mata kuliah | ✅ | — | — |
| Regenerasi kode gabung | ✅ | ✅ (MK diampu) | — |
| Gabung mata kuliah via kode | — | — | ✅ |
| Keluar dari mata kuliah | — | — | ✅ |
| Lihat / tambah / keluarkan peserta | ✅ | ✅ (MK diampu) | — |
| Kelola pengguna (buat/edit/hapus/role) | ✅ | — | — |
| Buat / edit / hapus pengumuman | ✅ (semua MK) | ✅ (MK diampu) | — |
| Lihat pengumuman | ✅ | ✅ | ✅ |
| Tambah / edit / hapus materi (judul, deskripsi, video, lampiran, urutan) | ✅ | ✅ | — |
| Lihat/unduh materi | ✅ | ✅ | ✅ |
| Komentar/diskusi pada materi | ✅ | ✅ | ✅ |
| Edit / hapus komentar sendiri (atau sebagai pengelola) | ✅ | ✅ | ✅ |
| Buat / edit / hapus tugas (judul, instruksi, deadline, nilai maks) | ✅ | ✅ | — |
| Lihat tugas + status terlambat | ✅ | ✅ | ✅ |
| Kumpulkan / perbarui tugas (teks + lampiran) | — | — | ✅ |
| Lihat daftar pengumpulan | ✅ | ✅ | — |
| Nilai tugas + umpan balik | ✅ | ✅ | — |
| Lihat nilai & feedback tugas | ✅ | ✅ | ✅ |
| Buat / edit / hapus kuis (judul, deskripsi, durasi, publikasi) | ✅ | ✅ | — |
| Tambah / edit / hapus soal pilihan ganda A–D + jawaban + poin | ✅ | ✅ | — |
| Kerjakan kuis (sekali) + timer server + skor otomatis | — | — | ✅ |
| Kunci soal setelah kuis dikerjakan | ✅ | ✅ | — |
| Lihat hasil/pengerjaan kuis | ✅ | ✅ | ✅ (milik sendiri) |
| Buat / edit / hapus topik forum | ✅ | ✅ | ✅ |
| Balas / edit / hapus balasan forum | ✅ | ✅ | ✅ |
| Buku nilai kelas (semua mahasiswa, persentase) | ✅ | ✅ | — |
| Buku nilai pribadi + rata-rata | — | — | ✅ |
| Ekspor nilai CSV | ✅ | ✅ | — |
| Notifikasi in-app (pengumuman, materi, tugas, kuis, nilai, forum, peserta) | ✅ | ✅ | ✅ |
| Presensi: sesi + jam + buka/tutup & auto-tutup lewat waktu, mahasiswa presensi sendiri | ✅ | ✅ (MK diampu) | ✅ (presensi sendiri + rekap) |
| Pencarian course & pengguna | ✅ | ✅ | ✅ (course) |
| Filter status course | ✅ | ✅ | ✅ |

## Halaman Frontend

1. **Login** (`/`)
   - Form username/password.
   - Tombol isi cepat akun demo (hanya muncul di mode development).
   - Redirect otomatis jika sudah punya token.
2. **Dashboard** (`/admin/dashboard`)
   - Statistik berbeda per role.
   - Daftar 6 mata kuliah terbaru.
3. **Mata Kuliah** (`/admin/courses`)
   - Daftar course (card: kode, nama, dosen, jumlah materi/tugas/kuis/anggota).
   - Pencarian dan filter status (aktif/nonaktif).
   - Mahasiswa: tombol **Gabung Mata Kuliah** via kode.
   - Admin: tombol **Tambah Mata Kuliah** (kode, nama, dosen pengampu, deskripsi, status aktif).
4. **Detail Mata Kuliah** (`/admin/courses/:id`)
   - Header: kode, role, nama, dosen, deskripsi, statistik.
   - Admin: edit/hapus course; dosen/admin: regenerasi kode dan kelola peserta.
   - Mahasiswa: keluar dari course.
   - Tab **Ringkasan**: pengumuman + form buat/edit/hapus (dosen/admin).
   - Tab **Materi**: daftar materi, lampiran, link video, diskusi/komentar (semua role).
   - Tab **Tugas**: buat/edit/hapus tugas, kumpulkan (mahasiswa), lihat pengumpulan, nilai + feedback (dosen/admin), penanda terlambat.
   - Tab **Kuis**: buat/edit/hapus kuis, tambah/edit/hapus soal, kerjakan kuis dengan countdown, hasil otomatis, rekap pengerjaan.
   - Tab **Forum**: buat/edit/hapus topik, balas/edit/hapus balasan, jumlah balasan.
   - Tab **Nilai**: tabel nilai kelas + ekspor CSV (dosen/admin) atau nilai pribadi + rata-rata (mahasiswa).
   - Tab **Presensi**: dosen/admin membuat sesi pertemuan dengan tanggal + jam mulai/selesai, membuka/menutup presensi, mengisi status Hadir/Izin/Sakit/Alfa + catatan (atau Hadir Semua), dan melihat rekap jumlah per status; presensi otomatis tertutup setelah lewat jam selesai dan tidak bisa dibuka lagi. Mahasiswa melihat jam pertemuan + status jadwal (Belum Waktunya / Dibuka / Ditutup / Waktu Habis), hanya bisa presensi sendiri (Hadir/Izin/Sakit + catatan) saat dalam rentang jam dan sesi dibuka, lalu melihat rekap kehadiran dan status miliknya tiap pertemuan.
   - Tab **Peserta**: daftar peserta, tambah mahasiswa, keluarkan peserta (dosen/admin).
5. **Notifikasi** (`/admin/notifications`)
   - Badge jumlah belum dibaca di navbar (polling 30 detik).
   - Filter semua/belum dibaca, tandai satu/semua dibaca, hapus.
   - Klik **Buka** menuju halaman terkait (course + tab yang sesuai).
6. **Pengguna** (`/admin/users`, khusus admin)
   - Daftar, pencarian, filter role.
   - Buat/edit/hapus pengguna, ubah role, NIM/NIP, telepon.
7. **Profil** (`/admin/profile`)
   - Edit nama, email, NIM/NIP, telepon.
   - Ganti password dengan verifikasi password lama.

## Endpoint API

Semua endpoint butuh header `Authorization: Token <token>`, kecuali login.

### Auth, pengguna, sistem

| Method | Endpoint | Fungsi |
|---|---|---|
| POST | `/api/auth/login/` | Login, dapat token + user (di-throttle) |
| POST | `/api/auth/logout/` | Hapus token |
| POST | `/api/auth/change-password/` | Ganti password sendiri |
| GET | `/api/health/` | Health check (tanpa auth) |
| GET/PATCH | `/api/me/` | Lihat/edit profil sendiri |
| GET/POST | `/api/users/` | Daftar (bisa `?role=`, `?q=`) / buat pengguna (admin) |
| GET/PATCH/DELETE | `/api/users/<id>/` | Detail/edit/hapus pengguna (admin) |
| GET | `/api/notifications/` | Daftar notifikasi sendiri (bisa `?unread=1`) + unread count |
| POST | `/api/notifications/<id>/read/` | Tandai satu notifikasi dibaca |
| POST | `/api/notifications/read-all/` | Tandai semua notifikasi dibaca |
| DELETE | `/api/notifications/<id>/` | Hapus notifikasi sendiri |
| GET | `/api/dashboard/` | Statistik sesuai role |

### Mata kuliah & peserta

| Method | Endpoint | Fungsi |
|---|---|---|
| GET/POST | `/api/courses/` | Daftar (bisa `?q=`, `?status=`) / tambah course (admin) |
| GET/PATCH/DELETE | `/api/courses/<id>/` | Detail / edit / hapus course |
| POST | `/api/courses/join/` | Gabung course via kode (mahasiswa) |
| POST | `/api/courses/<id>/leave/` | Keluar dari course (mahasiswa) |
| GET/POST | `/api/courses/<id>/participants/` | Daftar / tambah peserta |
| DELETE | `/api/courses/<id>/participants/<member_id>/` | Keluarkan peserta |
| POST | `/api/courses/<id>/regenerate-code/` | Regenerasi kode gabung |

### Pembelajaran

| Method | Endpoint | Fungsi |
|---|---|---|
| GET/POST | `/api/courses/<id>/contents/` | Materi |
| GET/PATCH/DELETE | `/api/contents/<id>/` | Detail/edit/hapus materi |
| GET/POST | `/api/contents/<id>/comments/` | Komentar materi |
| PATCH/DELETE | `/api/comments/<id>/` | Edit/hapus komentar |
| GET/POST | `/api/courses/<id>/announcements/` | Pengumuman |
| PATCH/DELETE | `/api/announcements/<id>/` | Edit/hapus pengumuman |
| GET/POST | `/api/courses/<id>/assignments/` | Tugas |
| GET/PATCH/DELETE | `/api/assignments/<id>/` | Detail/edit/hapus tugas |
| POST | `/api/assignments/<id>/submit/` | Kumpulkan tugas (multipart) |
| POST | `/api/submissions/<id>/grade/` | Nilai + feedback |
| GET/POST | `/api/courses/<id>/quizzes/` | Kuis |
| GET/PATCH/DELETE | `/api/quizzes/<id>/` | Detail/edit/hapus kuis + rekap |
| POST | `/api/quizzes/<id>/start/` | Mulai kuis (timer server) |
| POST | `/api/quizzes/<id>/submit/` | Kumpulkan jawaban kuis |
| GET/POST | `/api/quizzes/<id>/questions/` | Soal kuis (dosen/admin) |
| PATCH/DELETE | `/api/questions/<id>/` | Edit/hapus soal |
| GET/POST | `/api/courses/<id>/forum/` | Topik forum |
| GET/POST/PATCH/DELETE | `/api/forum/<id>/` | Detail topik / balas / edit / hapus |
| POST | `/api/forum/<id>/reply/` | Balas topik |
| PATCH/DELETE | `/api/forum-posts/<id>/` | Edit/hapus balasan |
| GET | `/api/courses/<id>/grades/` | Buku nilai (persentase) |
| GET | `/api/courses/<id>/grades/export/` | Ekspor nilai CSV |
| GET/POST | `/api/courses/<id>/attendance/` | Daftar sesi presensi (+ rekap mahasiswa, auto-tutup sesi lewat waktu) / buat sesi dengan tanggal + jam mulai/selesai (dosen/admin) |
| GET/PATCH/DELETE | `/api/attendance/<id>/` | Detail / ubah (jam + `is_open` buka/tutup; tidak bisa dibuka lagi jika lewat waktu) / hapus sesi presensi (dosen/admin) |
| POST | `/api/attendance/<id>/check-in/` | Presensi sendiri oleh mahasiswa hanya dalam rentang jam & saat sesi dibuka (`status` Hadir/Izin/Sakit + `note`) |
| POST | `/api/attendance/<id>/records/` | Simpan massal status presensi mahasiswa (dosen/admin, untuk koreksi) |

## Model Data

- `Profile` — role, NIM/NIP, telepon
- `Course` — kode (unik bila diisi), nama, deskripsi, dosen, status aktif
- `CourseMember` — enrollment mahasiswa
- `CourseContent` — materi, video, lampiran, urutan
- `Comment` — komentar materi (dosen/admin juga bisa)
- `Announcement` — pengumuman course
- `Assignment` — tugas, deadline, nilai maks
- `Submission` — jawaban, file, nilai, feedback, penilai, status terlambat
- `Quiz`, `Question` — kuis & soal pilihan ganda
- `QuizAttempt` — jawaban, skor, waktu mulai/selesai
- `ForumTopic`, `ForumPost` — forum diskusi
- `Notification` — notifikasi in-app (penerima, pemicu, jenis, judul, pesan, tautan, status baca)
- `AttendanceSession` — sesi pertemuan presensi (course, topik, tanggal, jam mulai/selesai, status buka/tutup, pembuat)
- `AttendanceRecord` — status kehadiran satu mahasiswa per sesi (Hadir/Izin/Sakit/Alfa + catatan)

## Fitur Teknis

- Token authentication berbatas waktu (`TOKEN_TTL_HOURS`, default 24 jam) + auto-logout saat respons `401`.
- Throttle login (default `5/min`, dapat diatur via `DJANGO_LOGIN_THROTTLE`).
- Permission per role dan per course (admin / dosen pengampu / peserta).
- Upload file materi & jawaban tugas dengan validasi ekstensi dan ukuran maksimal 10 MB.
- Auto-create `Profile` lewat signal; migrasi backfill untuk user lama.
- Dashboard & daftar course memakai `annotate` untuk menghitung relasi.
- Buku nilai menormalkan semua skor ke persentase (tugas dan kuis) agar rata-rata benar.
- Timer kuis ditegakkan server: attempt kedaluwarsa otomatis bernilai 0.
- Kunci soal kuis setelah ada pengerjaan; kunci jawaban tidak dikirim ke mahasiswa.
- Race condition submit kuis ganda ditangani (idempotent).
- Django Admin terdaftar untuk semua model.
- Silk hanya dapat diakses admin terautentikasi.
- Seed data demo: `python manage.py seed_lms`.
- Dokumentasi: `README.md`, `DEMO.md`.
- Notifikasi in-app otomatis saat pengumuman/materi/tugas/kuis dibuat, nilai diberikan, forum dibalas, dan peserta berubah.
- Presensi: mahasiswa melakukan presensi sendiri (`check-in`) hanya saat dalam rentang jam pertemuan (zona waktu Asia/Jakarta) dan dosen membuka sesi (`is_open=true`); sebelum jam mulai ditolak ("belum waktunya"), setelah jam selesai sesi otomatis ditutup (`is_open=false`, `phase="ended"`) dan tidak bisa dibuka lagi; field `phase` (`upcoming`/`open`/`closed`/`ended`) + `can_check_in` tersedia di respons; status Alfa otomatis bila tidak presensi; record yang belum diisi dianggap Alfa; mahasiswa hanya menerima status miliknya + rekap kelas, bukan daftar kehadiran peserta lain.
- Regression test Django (`core/tests.py`, 37 test): keamanan, timer kuis, gradebook, izin, privasi, upload, notifikasi, presensi (termasuk self check-in, buka/tutup sesi, dan auto-tutup/jadwal).
- Health check untuk monitoring/deploy: `GET /api/health/` dan alias `GET /health/`.

## Yang Belum Ada (kandidat pengembangan)

- Registrasi mandiri, lupa password, verifikasi email.
- Multi-attempt kuis, bank soal, acak soal, tipe soal selain pilihan ganda.
- Penyimpanan cloud dan proteksi unduhan file.
- Pagination (selain pencarian/filter), sorting lanjutan.
- Notifikasi email/push dan pengingat deadline otomatis.
- Kalender akademik, semester, kelas paralel, jadwal kuliah.
- RPS/silabus, capaian pembelajaran, bobot nilai per komponen.
- Diskusi bertingkat (reply-to-reply) dan moderasi forum.
- Foto profil, pengaturan aplikasi (branding, tahun ajaran).
- CI (GitHub Actions) dan audit log.
- Frontend Docker, HTTPS/deploy produksi.
- SSO kampus, integrasi Zoom/Meet.
- Dark mode, i18n, aksesibilitas lanjutan.
