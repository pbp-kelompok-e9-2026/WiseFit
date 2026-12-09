### Modul 2: Worth to Buy Analyzer (`worth_to_buy_analyzer`)

**Penanggung jawab:** Khalishah Nafisah (2506605840)

Membantu pengguna mempertimbangkan pembelian pakaian berdasarkan kebutuhan, budget, dan rencana pemakaian. Modul ini memisahkan analisis pribadi user dari referensi pakaian bersama yang dikelola akun Analyzer.

#### Fitur dan alur penggunaan

- **User:** membuat analisis dari isian sendiri atau referensi yang sudah diterbitkan, melihat hasil dan riwayat, mengedit isian, serta menghapus analisis melalui halaman konfirmasi.
- Hasil menampilkan cost per wear, kesesuaian budget, target jumlah pemakaian, purchase score beserta rinciannya, dan rekomendasi pembelian.
- User dapat menyimpan keputusan akhir dan catatan. Jika isian analisis diubah, keputusan kembali menjadi belum diputuskan agar dipertimbangkan ulang.
- Material dan berat bersifat opsional untuk menyertakan estimasi karbon dari modul Carbon Footprint. Kegagalan layanan karbon tidak menghalangi penyimpanan analisis.
- **Analyzer:** menambah, melihat, mengedit, dan menghapus referensi pakaian; menyimpan draft; serta menerbitkan atau menarik referensi dari katalog user.
- Referensi yang dipilih hanya mengisi data awal pakaian. Budget, kebutuhan, dan rencana pemakaian tetap diisi user. Perubahan atau penghapusan referensi tidak mengubah analisis pribadi yang sudah tersimpan.

#### Model

| Model | Data utama | Fungsi |
|---|---|---|
| `PurchaseAnalysis` | Pemilik, identitas pakaian, harga, budget, kondisi pakaian serupa, tujuan, rencana pemakaian, target CPW, keputusan, catatan, dan snapshot karbon | Menyimpan analisis pribadi yang hanya dapat diakses pemiliknya |
| `ClothingReference` | Nama, kategori, merek, link produk, harga, material, berat, sumber data, catatan, status publikasi, serta akun pembuat/pengubah | Menyimpan referensi bersama yang dikelola Analyzer |

#### Perhitungan dan rekomendasi

| Besaran | Rumus |
|---|---|
| Cost per wear (CPW) | `harga / perkiraan_total_pemakaian` |
| Pemakaian untuk mencapai target | `ceil(harga / target_CPW)` |
| Perkiraan bulan mencapai target | `ceil(pemakaian_untuk_target / pemakaian_per_bulan)`, jika pemakaian per bulan diisi |
| Karbon per pemakaian | `snapshot_karbon / perkiraan_total_pemakaian`, jika snapshot tersedia |

Purchase score menggunakan empat komponen berikut:

| Komponen | Nilai |
|---|---|
| Cost per wear | `40 × min(1, target_CPW / CPW)` |
| Budget | `30 × min(1, budget / harga)` |
| Pakaian serupa yang dimiliki | Belum ada: 20; perlu diperbaiki: 10; masih layak: 0 |
| Tujuan pemakaian | Kebutuhan rutin/pengganti: 10; acara tertentu: 5; variasi koleksi: 0 |

Jumlah komponen dibulatkan menjadi skor 0–100. Perhitungan uang memakai `Decimal`; CPW ditampilkan dengan dua angka desimal. Skor adalah aturan pertimbangan pembelian aplikasi, bukan penilaian ilmiah keberlanjutan.

Rekomendasi mempertimbangkan pakaian serupa yang masih layak atau dapat diperbaiki terlebih dahulu, lalu budget, kebutuhan acara tertentu, target CPW, dan tujuan menambah variasi. Hasilnya dapat menyarankan memakai atau memperbaiki pakaian yang ada, meminjam/menyewa, mencari alternatif, menunda, atau membeli dengan rencana pemakaian. Keputusan akhirnya tetap disimpan oleh user.

#### URL

Semua nama URL memakai namespace `worth_to_buy_analyzer:`. `<id>` pada tabel adalah ID integer analisis atau referensi.

| Path | Nama URL | Metode | Fungsi |
|---|---|---|---|
| `/worth-to-buy/` | `analyzer` | GET | Riwayat analisis pribadi |
| `/worth-to-buy/new/` | `create` | GET, POST | Membuat analisis; `?reference=<id>` mengisi data awal dari referensi terbit |
| `/worth-to-buy/<id>/` | `detail` | GET | Hasil dan rincian analisis |
| `/worth-to-buy/<id>/edit/` | `update` | GET, POST | Mengubah isian dan menghitung ulang |
| `/worth-to-buy/<id>/delete/` | `delete` | GET, POST | Konfirmasi pada GET, hapus pada POST |
| `/worth-to-buy/<id>/decision/` | `decide` | POST | Menyimpan keputusan dan catatan |
| `/worth-to-buy/<id>/refresh-carbon/` | `refresh_carbon` | POST | Memperbarui snapshot karbon |
| `/worth-to-buy/catalogue/` | `catalogue` | GET | Katalog referensi terbit dengan pencarian, filter kategori, dan paginasi |
| `/worth-to-buy/workspace/` | `reference_list` | GET | Daftar referensi dengan pencarian, filter status, dan paginasi |
| `/worth-to-buy/workspace/new/` | `reference_create` | GET, POST | Menambah referensi |
| `/worth-to-buy/workspace/<id>/` | `reference_detail` | GET | Detail referensi |
| `/worth-to-buy/workspace/<id>/edit/` | `reference_update` | GET, POST | Mengubah referensi |
| `/worth-to-buy/workspace/<id>/delete/` | `reference_delete` | GET, POST | Konfirmasi pada GET, hapus pada POST |
| `/worth-to-buy/workspace/<id>/publication/` | `reference_publish` | POST | Menerbitkan atau menarik referensi dari katalog |

#### Peran dan pembatasan akses

- Registrasi publik membuat user biasa. Role Analyzer diberikan admin melalui **Users → pilih akun → Groups → Analyzer**, lalu simpan.
- Grup `Analyzer` dibuat oleh migrasi `worth_to_buy_analyzer.0005`; akun tidak otomatis memperoleh role tersebut.
- Setelah login, akun Analyzer diarahkan ke `/worth-to-buy/workspace/`. Akun ini mengelola referensi, bukan analisis pribadi user.
- Ruang Analyzer dapat diakses anggota grup `Analyzer` dan superuser. User biasa atau staff tanpa role mendapat 403.
- Akun Analyzer tanpa status superuser mendapat 403 pada halaman analisis pribadi dan katalog user. Superuser dapat mengakses kedua sisi.
- Analisis pribadi selalu difilter berdasarkan pemilik. Permintaan terhadap analisis akun lain mendapat 404; perubahan data memerlukan POST dan token CSRF.
- Sidebar ruang Analyzer dipakai bersama modul karbon untuk tautan **Referensi pakaian**, **Analisis karbon**, dan **Faktor emisi**.

#### HTMX, styling, dan integrasi karbon

- HTMX memperbarui hasil pencarian/filter dan paginasi katalog maupun ruang Analyzer, status publikasi referensi, panel keputusan, serta panel karbon tanpa memuat ulang seluruh halaman.
- Form dan tautan biasa tetap tersedia tanpa JavaScript. Permintaan HTMX menerima potongan HTML; kunjungan biasa dan pemulihan riwayat menerima halaman penuh.
- Validasi dan pemeriksaan role tetap dilakukan di server. Jika sesi login berakhir saat permintaan HTMX, browser diarahkan ke halaman login.
- Styling dibangun dengan Tailwind v4 melalui CLI. Sumbernya berada di `static/src/worth_to_buy.css` dan `static/src/analyzer_workspace.css`, dengan hasil build di `static/css/`.
- Komponen memakai token warna dan font dari layout bersama. Reset global Preflight tidak dimuat agar styling modul lain tetap terjaga.
- `pnpm build` juga menyalin HTMX beserta lisensinya ke `static/vendor/`. Hasil build disertakan dalam repositori; `node_modules/` tidak perlu disertakan.
- Snapshot karbon memakai `carbon_footprint.services.compute_co2e`. Sumber, waktu, dan batas estimasi disimpan bersama analisis. Jika data tidak lengkap atau layanan gagal, nilai karbon belum tersedia dan tidak dianggap nol.
- Mengubah faktor emisi tidak otomatis memperbarui snapshot analisis yang sudah tersimpan. User dapat memakai tombol **Perbarui estimasi karbon** untuk mengambil perhitungan terbaru.

#### Menjalankan

Jalankan dari folder yang berisi `manage.py`, dengan virtual environment aktif, dependensi Python proyek terpasang, dan konfigurasi lingkungan Django (termasuk `SECRET_KEY`) sudah diisi:

```bash
python manage.py migrate
python manage.py runserver
```

Untuk mengubah atau membangun ulang frontend, gunakan Node.js 22.13 atau lebih baru dan pnpm 11.25.0 sesuai `package.json`:

```bash
pnpm install --frozen-lockfile
pnpm build
```

Saat mengembangkan CSS, jalankan `pnpm watch:css` untuk Worth to Buy atau `pnpm watch:workspace` untuk ruang Analyzer. Jalankan `pnpm build` setelah perubahan selesai agar hasil build siap disertakan saat deployment.

#### Pengujian

```bash
python manage.py test worth_to_buy_analyzer main
```

Cakupan tes meliputi rumus dan rekomendasi, validasi input, CRUD, kepemilikan data, CSRF, keputusan user, role dan login, publikasi/katalog referensi, snapshot karbon dan fallback, respons HTMX, serta tautan navigasi. Pengujian integrasi layanan karbon memakai konfigurasi offline atau mock.

#### REST API dan integrasi Flutter

Modul Worth to Buy memakai model dan perhitungan yang sama untuk web Django dan Flutter. Harga, cost per wear, purchase score, rekomendasi, serta snapshot karbon dihitung di server.

Autentikasi memakai API bersama `/api/auth/login/`. Flutter mengirim `Authorization: Token <token>` pada permintaan berikutnya. Form masuk hanya memakai akun yang sudah ada; registrasi dan pemberian role tetap mengikuti alur bersama. Sesi aplikasi disimpan di memori.

Endpoint Modul 2:

- `GET/POST /api/worth-to-buy/analyses/`: riwayat dan tambah analisis pribadi.
- `GET/PUT/PATCH/DELETE /api/worth-to-buy/analyses/<id>/`: lihat, ubah, atau hapus analisis sendiri.
- `POST /api/worth-to-buy/analyses/<id>/decision/`: simpan keputusan dan catatan.
- `POST /api/worth-to-buy/analyses/<id>/refresh-carbon/`: perbarui snapshot karbon.
- `GET/POST /api/worth-to-buy/references/`: daftar dan tambah referensi oleh Analyzer.
- `GET/PUT/PATCH/DELETE /api/worth-to-buy/references/<id>/`: kelola referensi oleh Analyzer.
- `POST /api/worth-to-buy/references/<id>/publication/`: kirim `is_published` untuk menerbitkan atau menarik referensi.
- `GET /api/worth-to-buy/catalogue/` dan `GET /api/worth-to-buy/catalogue/<id>/`: katalog referensi terbit untuk user.
- `GET /api/worth-to-buy/options/`: pilihan kategori, kondisi, tujuan, keputusan, dan bahan untuk form.

Analisis difilter menurut pemilik. Data akun lain mendapat 404; akses dengan role yang tidak sesuai mendapat 403. Mengubah isian analisis mengembalikan keputusan menjadi belum diputuskan. Kegagalan estimasi karbon tidak menghalangi penyimpanan analisis.

Daftar memakai `count`, `page`, `page_size`, `total_pages`, `next`, `previous`, dan `results`. Ukuran bawaan 12, maksimum 100; gunakan `page` dan `page_size` untuk paginasi. Katalog dan referensi mendukung `q` serta `category`; referensi mendukung `status=draft` atau `status=published`.

Nilai uang dan karbon dikirim sebagai string desimal. Hasil perhitungan ada pada `result`, sedangkan `notice` berisi pemberitahuan estimasi karbon. Error mengikuti format bersama `{success, code, message, errors}`; validasi field ada pada `errors`.

Untuk pengembangan lokal, jalankan Django dengan `python manage.py runserver 127.0.0.1:8000`, setelah memasang `requirements.txt` dan menjalankan migrasi. Di repo Flutter, jalankan `flutter pub get`, lalu `flutter run -d chrome --dart-define=API_BASE_URL=http://127.0.0.1:8000`. Emulator Android menggunakan `http://10.0.2.2:8000`. CORS lokal mengizinkan origin loopback saat DEBUG aktif; origin Flutter web produksi ditentukan melalui `CORS_ALLOWED_ORIGINS` di lingkungan Django.

Alur pengujian: user masuk, membuat analisis, melihat hasil, mengedit isian, menyimpan keputusan, lalu menghapusnya. Analyzer masuk untuk membuat, mengedit, menerbitkan, menarik, dan menghapus referensi. Referensi terbit dapat dipilih user untuk mengisi awal form analisis. Daftar dapat disegarkan, difilter, dan dipaginasi; loading, data kosong, serta error ditampilkan di halaman.

Jalankan tes Django dengan `python manage.py test worth_to_buy_analyzer main` dan tes Flutter dengan `flutter test`. Skema endpoint aktif tersedia pada `/api/schema/` dan Swagger UI pada `/api/docs/`.
