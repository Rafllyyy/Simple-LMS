# Hasil Cek — `FITUR-BELUM-ADA.md`

Dicek langsung terhadap kode `simple-lms` dan `admin-16066` pada 9 Nov 2026.
**Diperbarui 10 Nov 2026** setelah implementasi P1/P2.

**Ringkasan:** dari 55 item, sebagian besar **akurat**. Ada **2 hasil cek** dan **3 koreksi faktual**, plus beberapa celah yang belum tercatat. Sebagian besar temuan P1/P2 kini **sudah dikerjakan**; sisa gap ada di P3.

---

## 0. Sudah dikerjakan (pembaruan 10 Nov 2026)

### Keamanan
- ✅ Token berbatas waktu (`ExpiringTokenAuthentication`, `TOKEN_TTL_HOURS` default 24 jam); login memperbarui token kedaluwarsa.
- ✅ Throttle login (`LoginRateThrottle`, default `5/min`, env `DJANGO_LOGIN_THROTTLE`).
- ✅ `DJANGO_SECRET_KEY` dan `DJANGO_ALLOWED_HOSTS` wajib diisi saat `DEBUG=False` (default aman untuk dev).
- ✅ Tombol akun demo hanya tampil di build development (`import.meta.env.DEV`).
- ✅ `/silk/` dilindungi (`SILKY_AUTHORISATION=True`).
- ✅ Upload divalidasi ekstensi yang diizinkan + batas 10 MB.
- ✅ Email dan NIM/NIP disembunyikan dari sesama peserta pada komentar/forum (`public_user_dict`).

### Kebenaran data
- ✅ Deadline tugas ditegakkan; `Submission.is_late` dihitung dan ditampilkan sebagai “Terlambat”.
- ✅ Rata-rata buku nilai dinormalkan ke persentase (tugas & kuis), tidak lagi mencampur nilai mentah.
- ✅ Soal kuis terkunci setelah ada pengerjaan.
- ✅ Submit kuis ganda ditangani tanpa `IntegrityError`.
- ✅ `Course.code` memiliki conditional unique constraint untuk kode non-kosong.

### Pengelolaan
- ✅ Edit/hapus: course, materi, pengumuman, tugas, kuis, soal, topik forum, balasan, komentar.
- ✅ Manajemen pengguna dari UI: daftar/cari/filter role, buat, edit, hapus.
- ✅ Edit profil dan ganti password dari UI.
- ✅ Daftar & kelola peserta: lihat, tambah, keluarkan; mahasiswa dapat keluar course.
- ✅ Regenerasi kode gabung; admin dapat mengedit/mengarsipkan/mengaktifkan course.
- ✅ Dosen/admin dapat berkomentar pada materi.

### Nilai & kuis
- ✅ Ekspor nilai CSV.
- ✅ Timer kuis ditegakkan server (`/api/quizzes/<id>/start/`, `started_at`/`submitted_at`); attempt kedaluwarsa bernilai 0.
- ✅ Pencarian course & pengguna, filter status course.
- ✅ Endpoint health check `GET /api/health/`.

### Notifikasi
- ✅ Notifikasi in-app untuk pengumuman, materi, tugas, kuis, nilai, forum, dan perubahan peserta.
- ✅ Halaman Notifikasi + badge unread di navbar, filter, tandai dibaca, hapus, dan deep link ke tab course terkait.
- ❌ Notifikasi email/push dan pengingat deadline otomatis.

### Presensi
- ✅ Sesi presensi per pertemuan (topik, tanggal, jam mulai/selesai) dengan CRUD untuk dosen/admin.
- ✅ Dosen/admin membuka/menutup presensi (`is_open`); mahasiswa melakukan presensi sendiri (Hadir/Izin/Sakit + catatan) hanya saat dalam rentang jam pertemuan dan sesi dibuka; Alfa otomatis bila tidak presensi.
- ✅ Presensi belum waktunya ditolak sebelum jam mulai; sesi otomatis tertutup setelah lewat jam selesai dan tidak bisa dibuka lagi.
- ✅ Status Hadir/Izin/Sakit/Alfa + catatan, simpan massal (koreksi dosen), tombol Hadir Semua.
- ✅ Mahasiswa melihat status miliknya sendiri + rekap kelas; record kosong dihitung Alfa.

### Verifikasi
- `manage.py check` dan `makemigrations --check` lolos.
- Frontend `npm run lint` dan `npm run build` lolos.
- E2E manual mencakup CRUD, peserta, penanda terlambat, timer, skor, penyembunyian kunci jawaban, ekspor nilai, normalisasi gradebook, presensi (buat sesi dengan jam, buka/tutup, presensi mandiri mahasiswa, auto-tutup lewat waktu, tolak sebelum waktunya, koreksi dosen, rekap mahasiswa), profil, dan penolakan password salah.
- ✅ Regression test Django di `core/tests.py` (37 test) lolos: kunci jawaban, timer & penguncian soal, normalisasi gradebook, keterlambatan, izin role, privasi, upload, token, health check, notifikasi, presensi (termasuk self check-in, buka/tutup sesi, auto-tutup & gating jadwal).

---

## 1. Hasil item bertanda (cek)

### ✅ `GET /api/quizzes/<id>/` tidak membocorkan kunci jawaban — AMAN
- `core/api_utils.py`: `correct_option` hanya ditambahkan saat `include_answer=True`.
- Cabang `include_answer=True` hanya untuk `access in ('admin', 'dosen')`.
- Mahasiswa menerima `question_to_dict(q)` tanpa `correct_option`.
- Endpoint soal mentah (`/api/quizzes/<id>/questions/`) hanya untuk dosen/admin.
- **Kesimpulan:** bukan celah. Test regresi otomatis masih disarankan.

### ✅ Tampilan responsif mobile — SUDAH ADA (basic)
- `index.html` punya `meta viewport`.
- Layout memakai `max-w-5xl px-4`, grid `sm:grid-cols-2` / `lg:grid-cols-4`, navbar `flex-wrap`, tabel `overflow-x-auto`, modal `max-h-[90vh]`.
- **Kesimpulan:** bukan fitur yang belum ada. Yang belum hanya peningkatan (navigasi mobile khusus, dsb.).

---

## 2. Koreksi faktual

| Klaim di dokumen | Fakta |
|---|---|
| "Docker untuk backend dan frontend (saat ini hanya database)" | **Salah.** Backend sudah Dockerized: `simple-lms/Dockerfile` + `docker-compose.yml` menjalankan `web` (Django) dan `db` (PostgreSQL). Yang belum: frontend belum di-container-kan. |
| "Konfigurasi produksi: DEBUG=False, SECRET_KEY dan ALLOWED_HOSTS dari environment variable" | **Sebagian sudah, kini diperketat.** Ketiganya dibaca dari env; saat `DEBUG=False`, `SECRET_KEY`/`ALLOWED_HOSTS` wajib diisi sehingga tidak ada default tidak aman. `CMD` Docker masih `runserver`. |
| "Docker ... saat ini hanya database" | Sama seperti di atas: container Django sudah ada; `CMD` masih `runserver`, jadi belum server produksi. |

---

## 3. Status item (setelah implementasi)

**Keamanan**
- ✅ Token DRF kini berbatas waktu; logout menghapus token saat ini.
- ✅ Throttle/rate limit login.
- ✅ Akun demo hanya di development.
- ✅ `/silk/` hanya untuk admin terautentikasi.
- ✅ Deadline tugas ditegakkan.
- ✅ Timer kuis ditegakkan server.
- ✅ Upload divalidasi tipe/ukuran. ⚠️ File masih disajikan dari `/media/` tanpa proteksi unduhan.

**Pengelolaan data**
- ✅ Edit/hapus course, materi, pengumuman, tugas, kuis, soal, komentar, dan post forum lewat API/UI.
- ✅ Manajemen user dari UI (`GET/POST /api/users/`, `GET/PATCH/DELETE /api/users/<id>/`).
- ✅ Edit profil dan ganti password dari UI.
- ❌ Registrasi mandiri, lupa password, verifikasi email.

**Kelas & peserta**
- ✅ Endpoint daftar peserta lengkap.
- ✅ Tambah/keluarkan mahasiswa, mahasiswa keluar course, regenerasi kode.
- ✅ Arsip/aktifkan course dari UI (field `is_active` + edit course).
- ❌ Kelas paralel.

**Pembelajaran**
- ✅ Dosen/admin dapat berkomentar di materi.
- ❌ Progres materi, prasyarat, pin pengumuman, pengumuman lintas course, diskusi bertingkat, moderasi.

**Penilaian**
- ✅ Ekspor nilai CSV.
- ✅ Gradebook memakai persentase yang konsisten.
- ❌ Bobot komponen, rubrik, kebijakan pengumpulan ulang, tugas kelompok, deteksi plagiarisme.
- ⚠️ Kuis masih sekali kerja (`unique_together` + validasi); tanpa bank/acak soal; hanya pilihan ganda A–D.

**Akademik, UX, operasional, integrasi**
- ❌ Kalender/semester/jadwal/RPS.
- ⚠️ Pencarian & filter sudah ada; pagination dan sorting lanjutan belum.
- ✅ Notifikasi in-app sudah ada; ❌ notifikasi email/push, realtime, pengaturan aplikasi, dark mode, i18n.
- ⚠️ Health check dan regression test sudah ada; CI, audit log, OpenAPI, versioning API, cloud storage, backup/logging/monitoring, HTTPS/deploy produksi belum.
- ❌ SSO kampus atau integrasi Zoom/Meet.

---

## 4. Celah tambahan yang belum tercatat

1. ✅ **Rata-rata buku nilai bisa salah** jika `max_score` tugas ≠ 100 — sudah diperbaiki dengan normalisasi persentase.
2. ✅ **Soal kuis masih bisa ditambah setelah kuis dikerjakan** — soal kini terkunci setelah ada attempt.
3. ✅ **Email dan NIM/NIP terekspos ke sesama peserta** — serializer publik menyembunyikannya.
4. ✅ **`Course.code` tidak unik di level database** — conditional unique constraint ditambahkan.
5. ⚠️ **File upload bisa jadi vektor XSS** — ekstensi & ukuran dibatasi, tetapi file masih disajikan dari origin yang sama. Penyajian aman/terproteksi belum.
6. ⚠️ **Token disimpan di `localStorage`.** Belum dipindah ke cookie httpOnly.
7. ✅ **Belum ada endpoint health check** — `GET /api/health/` ditambahkan.
8. ⚠️ **`price` adalah field warisan yang tidak dipakai UI LMS.** Kosmetik/teknis.
9. ✅ **Race condition submit kuis ganda** — ditangani.
10. ✅ **Admin tidak bisa mengaktifkan kembali course nonaktif dari UI** — edit course sudah tersedia.

---

## 5. Perbaikan yang disarankan untuk `FITUR.md`

- ⚠️ Prefix rute `/admin/...` masih dipakai semua role. Pertimbangkan `/app/...`. (Belum diubah.)
- ✅ Tabel endpoint sudah mencakup rekap kuis dan endpoint peserta.
- ✅ Penanda ⚠️/✅ untuk status parsial sudah diterapkan di `FITUR.md`.

---

## 6. Sisa prioritas (P3)

1. **Notifikasi email/push** dan pengingat deadline otomatis (notifikasi in-app sudah ada).
2. ✅ **Presensi** perkuliahan (selesai: sesi dengan jam pertemuan, buka/tutup oleh dosen, auto-tutup setelah lewat waktu, tolak presensi sebelum waktunya, mahasiswa presensi sendiri, koreksi massal dosen, rekap, isolasi data mahasiswa).
3. **Kalender akademik**, semester, kelas paralel, jadwal, RPS/silabus, capaian pembelajaran, bobot nilai.
4. **Kuis lanjutan:** multi-attempt, bank soal, acak soal, tipe soal lain.
5. **Pagination & sorting** lanjutan; pencarian sudah ada.
6. **Penyajian file aman** (proteksi unduhan, cloud storage).
7. **Token di cookie httpOnly** dan hardening XSS.
8. **CI dan audit log** (regression test suite sudah ada di `core/tests.py`).
9. **Frontend Docker**, HTTPS, deploy produksi (Gunicorn/uvicorn), backup/logging/monitoring.
10. **SSO kampus, integrasi Zoom/Meet**, OpenAPI/versioning API.
11. **Dark mode, i18n, aksesibilitas lanjutan.**
