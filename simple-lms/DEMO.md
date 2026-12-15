# 🎬 Panduan Demo LMS ala Kulino

## 1. Start backend

```bash
cd simple-lms
docker compose up -d --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_lms
```

Cek:

```bash
docker compose ps
curl http://localhost:8000/api/courses/
```

> Tanpa Docker: gunakan `DJANGO_USE_SQLITE=1` seperti pada README.

## 2. Start frontend

```bash
cd admin-16066
npm install
npm run dev
```

Buka <http://localhost:5173>.

## 3. Demo sebagai Dosen (`dosen1` / `dosen123`)

1. Login → Dashboard menampilkan jumlah MK, mahasiswa, tugas, dan pengumpulan belum dinilai.
2. Buka **Mata Kuliah → PSS01**.
3. **Ringkasan:** buat pengumuman baru.
4. **Materi:** tambah materi + lampiran.
5. **Tugas:** buat tugas, lalu buka **Lihat Pengumpulan** dan beri nilai + feedback.
6. **Kuis:** buat kuis, publikasikan, lalu **Tambah Soal** (A–D + jawaban benar).
7. **Forum:** buat topik dan balas diskusi.
8. **Nilai:** lihat rekap nilai seluruh mahasiswa.

## 4. Demo sebagai Mahasiswa (`mhs1` / `mhs123`)

1. Dashboard menampilkan tugas belum dikumpulkan dan kuis tersedia.
2. Buka **PSS01**:
   - **Materi:** buka diskusi dan kirim komentar.
   - **Tugas:** kumpulkan jawaban (teks/lampiran), lihat nilai & feedback.
   - **Kuis:** kerjakan kuis → skor otomatis muncul.
   - **Forum:** buat topik / balas.
   - **Nilai:** lihat nilai sendiri dan rata-rata.
3. Di halaman **Mata Kuliah**, coba **+ Gabung Mata Kuliah** dengan kode `WEB01`.

## 5. Demo sebagai Admin (`admin` / `admin123`)

1. Dashboard menampilkan seluruh MK, jumlah pengguna, mahasiswa, dan dosen.
2. Buka **Mata Kuliah → + Tambah Mata Kuliah**, isi kode, nama, pilih dosen pengampu, lalu simpan.
3. Buka mata kuliah mana pun untuk melihat konten dan buku nilai.

## 6. Tunjukkan backend

- Django Admin: <http://localhost:8000/admin/> (`createsuperuser`).
- Profiling: <http://localhost:8000/silk/>.
- API contoh:

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"username":"dosen1","password":"dosen123"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["token"])')

curl -H "Authorization: Token $TOKEN" http://localhost:8000/api/courses/
curl -H "Authorization: Token $TOKEN" http://localhost:8000/api/courses/1/
curl -H "Authorization: Token $TOKEN" http://localhost:8000/api/courses/1/grades/
```

## 7. Stop

```bash
docker compose down
```
