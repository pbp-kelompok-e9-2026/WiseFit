# WiseFit

## Deskripsi Aplikasi

WiseFit adalah aplikasi sustainable fashion yang membantu pengguna membuat keputusan belanja pakaian yang lebih bijak dan memberikan rekomendasi terbaik untuk memperpanjang life cycle penggunaan pakaian.

Sebelum membeli pakaian baru, pengguna dapat mengecek apakah barang tersebut worth to buy berdasarkan harga, estimasi frekuensi pemakaian, cost per wear, material, serta estimasi carbon footprint. Setelah barang dimiliki, pengguna dapat memasukkannya ke dalam digital wardrobe untuk memantau seberapa sering pakaian digunakan. Untuk pakaian lama atau rusak, aplikasi memberikan rekomendasi repair, reuse, atau recycle agar pakaian tidak langsung dibuang.  

## Daftar Modul Rencana
### 1. Wardrobe Management

**Penanggung jawab:** Ali Jundi Qowi (2506611585)

- **Create:** Menambahkan pakaian baru ke wardrobe (nama, kategori, material, harga, tanggal beli, foto)
- **Read:** Melihat daftar dan detail pakaian, termasuk jumlah pemakaian
- **Update:** Mengubah data pakaian dan menambah jumlah pemakaian
- **Delete:** Menghapus pakaian dari wardrobe

### 2. Worth to Buy Analyzer

**Penanggung jawab:** Khalishah Nafisah (2506605840)

- **Create:** Menginput calon barang beserta harga, material, dan estimasi frequency of use, lalu menghitung cost per wear dan purchase score
- **Read:** Melihat hasil analisis dan riwayat pengecekan calon barang
- **Update:** Mengubah data input atau estimasi pemakaian untuk menghitung ulang purchase score
- **Delete:** Menghapus calon barang dan hasil analisisnya
- **Role Analyzer:** Mengelola database referensi pakaian melalui ruang khusus
  setelah login: tambah, lihat, edit, hapus, serta simpan sebagai draft atau
  terbitkan ke katalog user. Referensi terbit dapat digunakan sebagai isian awal
  analisis pribadi user.

### 3. Carbon Footprint & Sustainability

**Penanggung jawab:** Zidan Fauzan Ikrar (2506589616)

- **Create:** Membuat estimasi carbon footprint pakaian berdasarkan material dan kategori
- **Read:** Melihat hasil estimasi, sustainability score, dan comparison antar pakaian atau material
- **Update:** Mengubah material atau kategori untuk menghitung ulang estimasi dan sustainability score
- **Delete:** Menghapus data estimasi carbon footprint

### 4. Repair & Clothing Lifecycle

**Penanggung jawab:** Raden Stanislaus Airell Prakosa Sinaga (2506657251)

- **Create:** Mencatat kondisi pakaian dan membuat rekomendasi repair, reuse, atau recycle
- **Read:** Melihat riwayat kondisi pakaian, rekomendasi, dan repair guide
- **Update:** Memperbarui kondisi pakaian dan status tindak lanjut rekomendasi
- **Delete:** Menghapus catatan kondisi dan rekomendasi

### 5. Dashboard, Profile, & Eco Challenge

**Penanggung jawab:** Brigitta Elissa Rebecca Simanjuntak (2506601855)

- **Create:** Menginput data ke database untuk dianalisis dan mengikuti eco challenge baru
- **Read:** Melihat statistik wardrobe, money saved, carbon saved, progres eco challenge, dan profile
- **Update:** Mengubah data profile, progres eco challenge, dan data database yang sudah diinput
- **Delete:** Menghapus data database yang tidak diperlukan dan keluar dari eco challenge

## AI Disclosure

### Worth to Buy Analyzer

Bantuan AI digunakan untuk memperbaiki sebagian kode modul Worth to Buy Analyzer yang kurang tepat dan membantu memahami konsep integrasi Tailwind v4, serta pengujian. Perubahan diverifikasi melalui pengujian otomatis dan pengecekan antarmuka. Penanggung jawab modul tetap perlu meninjau, memahami, dan memvalidasi hasil sebelum menggabungkannya ke proyek kelompok.

## Public API / Mock API

- [Climatiq](https://www.climatiq.io/docs/api-reference)

## Tautan Deployment PWS

- [PWS](https://zidan-fauzan-wearwise.pws.cs.ui.ac.id)

## Design Plan

- [Figma](https://www.figma.com/design/PVHrNdTOolsl7Ke1kR2Fv8/Untitled?node-id=0-1&p=f&t=FQ7cldO460FBvFS6-0)

## Peran Pengguna

### 1. User
- Input pakaian yang ingin dibeli
- Cek Worth-to-Buy Score
- Cek Carbon Footprint
- Mendapat rekomendasi life cycle pakaian
- Menyimpan wardrobe

### 2. Analyzer
- Akun khusus untuk mengelola referensi pakaian, berbeda dari user yang melakukan analisis pribadi.
- Mengisi identitas, harga, bahan/berat, dan sumber referensi; mengelola draft serta publikasi.
- Role diberikan admin melalui grup `Analyzer`, bukan dipilih saat registrasi.
- Setelah login diarahkan ke `/worth-to-buy/workspace/`.

### 3. Admin
- Mengelola data user
- Monitor perilaku user atau problem


## Dokumentasi
### Modul 1: Wardrobe Management ('wardrobe')

Bertanggungjawab menyimpan, meneglompokkan, dan mengelola koleksi pakaian digital milik pengguna yang sudah login. 

#### Fitur
- CRUD Pakaian Berbasis AJAX: Tambah item baru pakai modal popover serta hapus item yang dilakukan secara asinkronus

- Kalkulasi Cost Per Wear: hitung otomatis rasio kehematan pakaian tiap user menambah jumlah pemakaian
CPW  = Harga Beli / Jumlah Pemakaian

- Filter Kategori Dinamis: Mengambil dan menyaring daftar pakaian berdasarkan kategori secara real-time menggunakan query parameter JSON

- Isolasi data: setiap entri pakaian hanya bisa diakses oleh pemiliknya sendiri, menggunakan @login_required

#### Model 'ClothingItem'
`id (UUID)`, `user (ForeignKey)`, `name`, `category`, `material`, `price`, `purchase_date`, `image`, `image_url`, `wear_count (default 0)`, `created_at`, `updated_at`

#### URL
| Path | Nama | Fungsi |
|---|---|---|
|/wardrobe/|	wardrobe:index | Halaman utama digital wardrobe|
|/wardrobe/json/|	wardrobe:get_clothing_json | Ambil data pakaian JSON (dukungan filter ?category=) |
|/wardrobe/add-ajax/|wardrobe:add_clothing_ajax|Tambah pakaian baru via AJAX|
|/wardrobe/increment-wear/<id>/|wardrobe:increment_wear|Tambah frekuensi pemakaian (+1) via AJAX|
|/wardrobe/delete-ajax/<id>/|wardrobe:delete_clothing_ajax|	
Hapus item pakaian via AJAX|

#### Konfigurasi
Daftarkan modul di `settings.py`:
```python
INSTALLED_APPS = [
    # ...
    'wardrobe',
]
```
Atur konfigurasi media file di `settings.py` untuk mendukung unggah foto pakaian:
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```


Semua endpoint perlu otentikasi pengguna
#### Menjalankan
```bash
python manage.py makemigrations wardrobe
python manage.py migrate
python manage.py runserver
```
#### Pengujian
```bash
python manage.py test wardrobe
```
Test jalan mandiri agar semua fungsi pembuatan model, kalkulasi, kelancaran AJAX, serta keamanan berjalan sesuai yang diinginkan

### Modul 2: Worth to Buy Analyzer

Penanggung jawab: Khalishah Nafisah (2506605840).

Dokumentasi fitur, model, perhitungan, aturan akses, dan pengujian tersedia di [Dokumentasi Modul 2](docs/modul-2.md).

## Modul 3: Carbon Footprint & Sustainability (`carbon_footprint`)

Menghitung estimasi jejak karbon (kg CO₂e) tiap pakaian, lalu menampilkan biaya per pemakaian dan skor keberlanjutan. Modul punya dua sisi: halaman pribadi untuk user biasa (halaman utamanya bernama **Numbers**) dan ruang **Analyzer** untuk analisis gabungan.

Modul ini punya dua antarmuka yang memakai logika bisnis yang sama (`services.py`, `analysis.py`, `models.py`): halaman web Django dengan HTMX, dan **REST API** (Django REST Framework) yang dipakai aplikasi Flutter.

- Aplikasi web (deployment): https://zidan-fauzan-wearwise.pws.cs.ui.ac.id
- Dokumentasi API (Swagger UI): https://zidan-fauzan-wearwise.pws.cs.ui.ac.id/api/docs/

### 1. Fitur

| Sisi | Fitur |
|---|---|
| User | Numbers (angka satu item), daftar estimasi (cari, filter material, urutan), tambah, ubah, hapus, pratinjau saat mengisi form |
| Analyzer | Analisis gabungan seluruh data (anonim), pengaturan faktor emisi dan berat per kategori |
| REST API | Semua fitur di atas dalam bentuk JSON untuk Flutter, dengan autentikasi token, pagination, rate limiting, dan dokumentasi Swagger |

- Setiap estimasi hanya bisa diakses oleh pemiliknya. Data user selalu difilter per akun, jadi estimasi milik orang lain tidak bisa dibuka lewat URL maupun API (hasilnya 404).
- Halaman **Numbers** menampilkan estimasi terbaru: jumlah pemakaian, biaya per pemakaian, emisi CO₂e, dan skor keberlanjutan (0 sampai 100).

### 2. Perhitungan CO₂e

Perhitungan bersifat hybrid:

1. **Climatiq.** Jika harga diisi dan `CLIMATIQ_API_KEY` tersedia, emisi dihitung lewat [Climatiq](https://www.climatiq.io/) memakai faktor berbasis pengeluaran (spend-based) untuk Indonesia (CEDA 2025). Harga dalam rupiah dikonversi otomatis ke USD oleh Climatiq.
2. **Estimasi offline.** Tanpa harga atau tanpa API key, emisi dihitung dari **berat × faktor material**.
3. **Fallback otomatis.** Jika panggilan Climatiq gagal, aplikasi memakai cara kedua, jadi halaman dan API tidak error.

Kolom `source` pada setiap estimasi menyimpan asal angkanya (`climatiq` atau `fallback`).

Faktor material dan berat bawaan kategori ada di `constants.py`. Nilai yang diubah Analyzer disimpan di tabel `MaterialFactor` dan `CategoryWeight`, dan nilai ini yang dipakai saat perhitungan karena faktor dibaca dari database.

#### Rumus

| Besaran | Rumus |
|---|---|
| Emisi (offline) | `berat_kg × faktor_material` (kg CO₂e per kg) |
| Biaya per pemakaian | `harga / estimasi_pemakaian` |
| Skor | `100 × (1 − (CO₂e / pemakaian) / 0,75)`, dibatasi 0 sampai 100 |

Angka 0,75 kg CO₂e per pemakaian adalah batas skor 0. Nilai ini dan semua faktor bawaan ada di `carbon_footprint/constants.py`. Skor dihitung oleh `services.sustainability_score`.

Saat estimasi diubah (web maupun API), emisi hanya dihitung ulang kalau material, kategori, berat, atau harga berubah. Mengubah nama atau jumlah pemakaian tidak memanggil Climatiq lagi.

### 3. Model

**`CarbonEstimate`**: `user`, `name`, `category`, `material`, `weight_kg`, `price` (opsional), `estimated_wears` (default 30), `co2e_kg`, `source`, `created_at`, `updated_at`. Jika berat dikosongkan, dipakai berat rata-rata per kategori. Tabel ini punya tiga indeks database untuk daftar per user, filter material, dan analisis gabungan.

**`MaterialFactor`** dan **`CategoryWeight`**: menyimpan faktor emisi dan berat per kategori yang diubah Analyzer (menimpa nilai bawaan di `constants.py`).

### 4. URL halaman web

| Path | Nama | Akses |
|---|---|---|
| `/carbon/` | `carbon_footprint:index` (Numbers) | user biasa dan superuser |
| `/carbon/estimates/` | `carbon_footprint:list` | idem |
| `/carbon/estimates/new/` | `carbon_footprint:create` | idem |
| `/carbon/estimates/<id>/edit/` | `carbon_footprint:update` | idem |
| `/carbon/estimates/<id>/delete/` | `carbon_footprint:delete` (hanya POST) | idem |
| `/carbon/estimates/preview/` | `carbon_footprint:preview` (POST, HTMX) | idem |
| `/carbon/analyzer/` | `carbon_footprint:analyzer` | grup Analyzer atau superuser |
| `/carbon/analyzer/factors/` | `carbon_footprint:factors` | grup Analyzer atau superuser |

Semua halaman wajib login.

### 5. REST API

Semua endpoint ada di bawah `/api/carbon/`. Logika bisnisnya sama dengan versi web, jadi hasil perhitungan di aplikasi Flutter selalu sama dengan di situs.

#### 5.1 Autentikasi

Memakai **DRF TokenAuthentication**. Endpoint autentikasi dikelola aplikasi `main` dan dipakai semua modul.

| Method | URL | Fungsi |
|---|---|---|
| POST | `/api/auth/register/` | Daftar akun (`username`, `password`, `password_confirm`), langsung mendapat token |
| POST | `/api/auth/login/` | Login (`username`, `password`), mendapat token |
| POST | `/api/auth/logout/` | Menghapus token (204) |
| GET | `/api/auth/me/` | Profil dan peran user yang sedang login |

Respons login dan register (token hanya contoh, bukan asli):

```json
{
  "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b",
  "user": {"id": 1, "username": "zidan", "role": "user", "can_open_analyzer": false}
}
```

Field `role` bernilai `user`, `analyzer`, atau `superuser`, dan dipakai Flutter untuk memilih halaman awal. Setiap request berikutnya mengirim header:

```
Authorization: Token <token>
```

Cookie session tidak diterima oleh API, jadi tidak ada risiko CSRF.

#### 5.2 Endpoint Carbon Footprint

| Method | URL | Akses | Fungsi |
|---|---|---|---|
| GET | `/api/carbon/options/` | login | Pilihan dropdown, berat default per kategori, mata uang |
| GET | `/api/carbon/numbers/?item=<id>` | user | Angka satu item (default item terbaru) |
| GET | `/api/carbon/estimates/` | user | Daftar dipaginasi, dengan `q`, `material`, `sort`, `page`, `page_size` |
| POST | `/api/carbon/estimates/` | user | Tambah estimasi |
| GET, PUT, PATCH, DELETE | `/api/carbon/estimates/<id>/` | user | Detail, ubah, hapus (204) |
| POST | `/api/carbon/estimates/preview/` | user | Pratinjau offline, tidak disimpan |
| GET | `/api/carbon/analyzer/analysis/` | analyzer | Analisis gabungan anonim, filter `material`, `category`, `source` |
| GET, PUT | `/api/carbon/analyzer/factors/` | analyzer | Lihat dan ubah faktor emisi dan berat kategori |
| POST | `/api/carbon/analyzer/factors/reset/` | analyzer | Kembalikan semua faktor ke bawaan |

Nilai `sort`: `newest` (default), `co2e_desc`, `co2e_asc`, `name`.

Contoh body `POST /api/carbon/estimates/`:

```json
{"name": "Oversized Cotton Shirt", "category": "shirt", "material": "cotton", "price": 300000, "estimated_wears": 24}
```

Contoh body `PUT /api/carbon/analyzer/factors/` (hanya key yang dikirim yang diubah):

```json
{"materials": {"cotton": 25.0}, "categories": {"shirt": 0.5}, "recalculate": true}
```

Angka desimal (`co2e_kg`, `weight_kg`, `price`) dikirim sebagai angka JSON, bukan string.

#### 5.3 Pagination

Daftar estimasi dipaginasi (`?page=<n>&page_size=<n>`, default 10, maksimum 100):

```json
{
  "count": 42, "page": 1, "page_size": 10, "total_pages": 5,
  "next": "https://.../api/carbon/estimates/?page=2", "previous": null,
  "results": [ ... ]
}
```

Urutan selalu memakai `pk` sebagai pembeda tambahan, jadi item dengan nilai sama tidak muncul dua kali atau hilang di antara halaman. Panjang batang (`bar_pct`) dihitung dari nilai tertinggi di seluruh hasil filter, bukan hanya halaman yang sedang dibuka. Halaman di luar jangkauan menghasilkan 404.

#### 5.4 Format error seragam

Semua error API memakai satu bentuk, di semua modul:

```json
{"success": false, "code": "validation_error", "message": "Data yang dikirim tidak valid.", "errors": {"weight_kg": ["..."]}}
```

| Status | `code` |
|---|---|
| 400 | `validation_error` atau `bad_request` |
| 401 | `not_authenticated` |
| 403 | `permission_denied` |
| 404 | `not_found` |
| 429 | `throttled` |
| 500 | `server_error` (pesan umum, detail hanya masuk log server) |

Belum login mendapat 401 dan akun tanpa izin mendapat 403, jadi Flutter bisa membedakan "belum login" dan "tidak boleh". Penanganan ini ada di `WiseFit/api.py`.

#### 5.5 Rate limiting

| Scope | Batas |
|---|---|
| Anonim | 60 per menit |
| User login | 300 per menit |
| Login dan register | 10 per menit |

Melewati batas menghasilkan 429 dengan header `Retry-After`. Hitungan memakai cache per proses server.

#### 5.6 Dokumentasi interaktif

Skema OpenAPI dibuat otomatis oleh `drf-spectacular`:

| URL | Isi |
|---|---|
| `/api/docs/` | Swagger UI (bisa mencoba endpoint, tombol Authorize untuk token) |
| `/api/redoc/` | Redoc |
| `/api/schema/` | Skema OpenAPI mentah |

#### 5.7 Optimasi query

- Daftar estimasi dan hitungan total berjalan di database dengan indeks `(user, updated_at)`, `(user, material)`, dan `(material, category, source)`.
- Nilai tertinggi untuk `bar_pct` dihitung dengan satu query agregat (`Max`), tidak dengan memuat semua baris ke Python.
- Faktor emisi hanya disimpan di database kalau berbeda dari bawaan, dan perubahan beberapa faktor berjalan dalam satu transaksi.

### 6. Peran Analyzer

Peran didefinisikan satu kali di `worth_to_buy_analyzer/roles.py` (grup `Analyzer`) dan dipakai bersama modul Worth to Buy. Grup dibuat oleh migrasi `worth_to_buy_analyzer.0005`. Cara memberi peran: Django admin, Users, Groups, pilih `Analyzer`.

- Akun Analyzer mendapat 403 di halaman pribadi (web dan API).
- User biasa dan staff tanpa peran mendapat 403 di ruang Analyzer. Yang belum login diarahkan ke login (web) atau mendapat 401 (API).
- Analisis hanya menampilkan angka gabungan. Nama user dan nama item tidak tampil, termasuk di respons API.
- Tautan "Analyzer" di halaman pribadi hanya muncul untuk superuser.
- Perubahan faktor berlaku juga untuk snapshot karbon di Worth to Buy. Opsi "Hitung ulang" hanya memperbarui estimasi offline, hasil Climatiq tidak diubah.
- Aturan akses API ada di `api_permissions.py` (`IsRegularUser` dan `IsAnalyzerOrSuperuser`), dengan aturan yang sama seperti `access.py` di versi web.

### 7. HTMX

HTMX 2.0.4 ada di `static/carbon_footprint/js/htmx.min.js`, tanpa instalasi tambahan. Prinsipnya progressive enhancement: permintaan dengan header `HX-Request: true` mendapat potongan HTML, permintaan biasa mendapat halaman penuh, jadi semua tetap jalan tanpa JavaScript.

| Halaman | Perilaku | Potongan |
|---|---|---|
| Numbers | pemilih item mengganti angka | `_numbers.html` |
| Estimates | cari (debounce 300 ms), filter, urutan, hapus + toast; URL ikut berubah | `_rows.html` |
| Form | pratinjau CO₂e, cost per wear, skor saat mengetik (selalu offline, tidak memanggil Climatiq) | `_preview.html` |
| Analisis | filter bahan, kategori, sumber data | `_analysis.html` |
| Faktor emisi | simpan, reset, dan error validasi mengganti form di tempat | `_factors_form.html` |

Toast dikirim server lewat header `HX-Trigger` (`cf:toast`) dan ditampilkan oleh `cf.js`. `cf.js` juga mengisi placeholder berat sesuai kategori, pintasan `/` untuk fokus ke kolom cari, dan penanda "diubah" pada kolom faktor. Tombol Back memakai halaman penuh (`HX-History-Restore-Request`).

### 8. Struktur

```
carbon_footprint/
  access.py            izin akses web (memakai ulang peran dari worth_to_buy_analyzer.roles)
  analysis.py          agregasi untuk halaman Analyzer (anonim)
  constants.py         pilihan kategori/material, faktor bawaan, ID faktor Climatiq
  forms.py             CarbonEstimateForm, FactorsForm
  models.py            CarbonEstimate, MaterialFactor, CategoryWeight (dengan indeks)
  services.py          compute_co2e, sustainability_score, panggilan Climatiq
  views.py             semua view web (versi penuh dan potongan HTMX)
  urls.py              namespace carbon_footprint
  serializers.py       serializer API (estimasi, pratinjau, faktor emisi)
  api_views.py         semua view API
  api_urls.py          namespace carbon_api, dipasang di /api/carbon/
  api_permissions.py   IsRegularUser, IsAnalyzerOrSuperuser
  admin.py
  migrations/          termasuk migrasi indeks database
  management/commands/setup_analyzer.py   jalan pintas membuat grup Analyzer
  static/carbon_footprint/css/carbon_footprint.css
  static/carbon_footprint/js/{htmx.min.js,cf.js}
  templates/carbon_footprint/   index, list, form, confirm_delete, analyzer, factors, dan potongan (_*.html)
  tests.py             test versi web (termasuk CarbonAdapterTests di worth_to_buy_analyzer)
  tests_api.py         test API: akses, format error, CRUD, pagination, analyzer
```

Komponen API yang dipakai bersama semua modul ada di luar app ini:

```
WiseFit/api.py         pagination standar, penanganan error global, throttle login
main/api_auth_*.py     register, login, logout, me (token)
```

### 9. Styling

CSS biasa, tanpa Tailwind:
- `static/css/wearwise.css` (design system bersama: token warna, sidebar, topbar), dimuat oleh `base.html` setelah `styles.css` tim.
- `carbon_footprint.css` memakai variabel dari `wearwise.css` dan menambah token `--cf-*`. Dimuat lewat `_assets.html`.
- Halaman Analyzer memakai kelas `wtb-*` dan `ref-*` milik Worth to Buy lewat `references/_layout.html`, supaya kedua modul tampil sebagai satu ruang kerja.

Catatan: `_assets.html` harus memuat CSS dan dua `<script>` (`htmx.min.js` dan `cf.js`). Tanpa dua script itu fitur HTMX tidak jalan, tapi halaman tetap berfungsi.

### 10. Konfigurasi

Paket yang dibutuhkan (sudah ada di `requirements.txt`):

```bash
pip install djangorestframework drf-spectacular
```

Di `settings.py`:

```python
INSTALLED_APPS = [
    # ...
    "rest_framework",
    "rest_framework.authtoken",
    "drf_spectacular",
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.TokenAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_PAGINATION_CLASS": "WiseFit.api.StandardPagination",
    "EXCEPTION_HANDLER": "WiseFit.api.api_exception_handler",
    "DEFAULT_THROTTLE_CLASSES": [
        "rest_framework.throttling.AnonRateThrottle",
        "rest_framework.throttling.UserRateThrottle",
    ],
    "DEFAULT_THROTTLE_RATES": {"anon": "60/min", "user": "300/min", "auth": "10/min"},
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}
```

Konfigurasi Climatiq (nilai rahasia jangan di-commit):

```python
import os
CLIMATIQ_API_KEY = os.environ.get("CLIMATIQ_API_KEY", "")
CLIMATIQ_DATA_VERSION = "^38"   # versi data Climatiq
```

Set variabel lingkungan sebelum menjalankan server:

```bash
# macOS/Linux
export CLIMATIQ_API_KEY="isi-api-key"
# PowerShell
$env:CLIMATIQ_API_KEY = "isi-api-key"
```

Tanpa API key, modul tetap berjalan memakai estimasi offline.

### 11. Pemasangan

1. Salin app `carbon_footprint/` ke proyek, tambahkan ke `INSTALLED_APPS`, dan sertakan URL di `urls.py`:
   ```python
   path("carbon/", include("carbon_footprint.urls")),
   path("api/carbon/", include("carbon_footprint.api_urls")),
   ```
2. Pasang dependensi dan jalankan migrasi (termasuk tabel token dan indeks):
   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   ```
3. Opsional: set `CLIMATIQ_API_KEY` di environment atau settings (lihat bagian Konfigurasi).
4. Beri peran Analyzer ke akun yang perlu lewat admin (atau `python manage.py setup_analyzer` untuk lokal).
5. Di `worth_to_buy_analyzer`, adapter karbon memakai `carbon_footprint.services.compute_co2e`.
6. Untuk deployment, jalankan juga `python manage.py collectstatic --noinput`.
7. Jalankan server:
   ```bash
   python manage.py runserver
   ```
8. Buka `http://127.0.0.1:8000/api/docs/` untuk mencoba API. Emulator Android mengakses server lokal lewat `http://10.0.2.2:8000`.

### 12. Pengujian

```bash
python manage.py test carbon_footprint
python manage.py test main
python manage.py test worth_to_buy_analyzer.tests.CarbonAdapterTests
```

Test berjalan offline (API key dikosongkan dan panggilan jaringan diblokir) lewat `OfflineTestCase`, jadi tidak memanggil Climatiq sungguhan dan hasilnya sama di semua komputer. Cakupannya:

- konsistensi konstanta, rumus skor, parsing balasan Climatiq, dan fallback;
- CRUD web termasuk pembatasan akses antar user, serta akses per peran;
- HTMX: potongan HTML, filter, hapus dengan toast;
- API: 401 untuk yang belum login, 403 per peran, format error seragam, CRUD, pagination (tanpa tumpang tindih saat nilai urutan sama), pratinjau offline, analisis tanpa data pribadi, ubah dan reset faktor;
- autentikasi token: register, login, logout, `me`, dan rate limit login (di `main/tests_api.py`).

Test yang memanggil `compute_co2e` harus memakai `TestCase` (bukan `SimpleTestCase`), karena faktor dibaca dari database.

### 13. Catatan dan batasan

- Faktor offline per material berasal dari data publik (CAEP 2022, basis produksi Tiongkok), jadi sifatnya perkiraan kasar, bukan angka resmi untuk Indonesia. Analyzer dapat menyesuaikannya lewat halaman faktor emisi.
- Faktor berbasis pengeluaran (CEDA) menghitung emisi dari nilai uang, sehingga barang mahal berbahan sama bisa tampak lebih berdampak daripada yang murah.
- Pratinjau di form selalu memakai estimasi offline, jadi angkanya bisa berbeda dari hasil akhir bila Climatiq dipakai saat menyimpan.
- Data bahan dari database berlisensi (misalnya ecoinvent) tidak dipakai karena memerlukan langganan Climatiq.
- Token API tidak kedaluwarsa sendiri. Token berlaku sampai user logout, jadi kalau skala atau kebutuhan keamanan naik, pindah ke JWT dengan refresh token. Untuk satu backend dan satu klien, token biasa dipilih karena logout langsung mencabut akses dan implementasinya lebih sederhana.
- Rate limiting memakai cache memori per proses. Dengan beberapa worker, batas dihitung per worker.
- Pengaturan DRF di `settings.py` berlaku untuk semua modul, jadi daftar, format error, autentikasi, dan throttle modul lain ikut mengikuti aturan yang sama.
- Daftar `/api/carbon/estimates/` tidak lagi memuat `filters` dan `filtered` seperti versi web, karena klien sudah tahu filter yang ia kirim.

### 14. AI Disclosure

- **Alat:** Claude Sonnet 5.5, dipakai lewat percakapan untuk membantu menulis dan meninjau kode.
- **Bagian yang dibantu AI:** konversi view web menjadi REST API (serializer, view, permission, URL), autentikasi token, pagination, penanganan error global, rate limiting, konfigurasi Swagger, test API, dan peninjauan bug pada kode yang sudah ada.
- **Strategi prompt:** memberikan kode modul yang sudah jadi (models, forms, views, services, test) sebagai konteks, menyebutkan aturan yang harus dipertahankan (logika bisnis tidak diubah, akses per peran sama dengan versi web), lalu meminta hasil yang bisa diuji dan menjalankan test untuk memverifikasinya.
- **Keterbatasan AI yang ditemui:** AI tidak bisa menjalankan proyek lengkap karena modul teman tidak tersedia, jadi hasilnya diverifikasi dengan `python manage.py test` di komputer sendiri. Kode awal juga tidak mengantisipasi beberapa hal, seperti login yang mengembalikan 403 bukan 401 pada view tanpa authenticator, dan hitungan throttle yang ikut terpakai oleh request register di dalam test.
- **Perbaikan manual:** memasang dependensi dan membuat ulang virtualenv setelah folder proyek berganti nama, membuang sisa konfigurasi JWT dari percobaan sebelumnya, membuat migrasi indeks, memperbaiki dua test yang gagal, dan menyelaraskan format respons dengan kebutuhan aplikasi Flutter.
- Seluruh keluaran AI ditinjau dan diuji sebelum digabungkan ke repositori.



### Modul 4: Repair & Clothing Lifecycle (`lifecycle`)

Mencatat kondisi pakaian yang sudah dimiliki, lalu memberi rekomendasi apakah pakaian sebaiknya di-**repair**, **reuse**, atau **recycle**, lengkap dengan panduan langkahnya. Tujuannya supaya pakaian dipakai selama mungkin sebelum dibuang.

#### Fitur
- CRUD catatan kondisi: tambah, lihat riwayat, ubah, dan hapus. Setiap catatan hanya bisa diakses oleh pemiliknya.
- Dropdown pakaian hanya berisi pakaian milik user sendiri (dari modul Wardrobe).
- Rekomendasi dihitung otomatis dari kondisi setiap kali catatan dibuat atau diubah.
- AJAX: tambah catatan, filter, ubah status, dan hapus tanpa reload halaman.
- Filter riwayat berdasarkan rekomendasi dan status tindak lanjut.
- Repair guide berisi langkah praktis untuk Repair, Reuse, dan Recycle.
- Endpoint JSON untuk data riwayat milik user yang login.

#### Aturan rekomendasi
| Kondisi | Rekomendasi |
|---|---|
| Masih bagus | Reuse |
| Rusak ringan | Repair |
| Rusak berat | Repair |
| Tidak layak pakai | Recycle |

Aturan dan isi repair guide ada di `lifecycle/services.py`.

#### Model `ConditionRecord`
`user`, `item` (relasi ke `ClothingItem` milik Wardrobe), `condition`, `damage_description`, `notes`, `recommendation`, `status` (Belum ditindaklanjuti / Sedang dikerjakan / Selesai), `created_at`, `updated_at`.

#### URL
| Path | Nama | Fungsi |
|---|---|---|
| `/lifecycle/` | `lifecycle:index` | Riwayat, form tambah, filter, dan repair guide |
| `/lifecycle/create/` | `lifecycle:create` | Tambah catatan (tanpa AJAX) |
| `/lifecycle/<id>/edit/` | `lifecycle:update` | Ubah catatan |
| `/lifecycle/<id>/delete/` | `lifecycle:delete` | Konfirmasi dan hapus catatan |
| `/lifecycle/json/` | `lifecycle:json` | Data riwayat dalam JSON |
| `/lifecycle/ajax/create/` | `lifecycle:create_ajax` | Tambah catatan via AJAX (POST) |
| `/lifecycle/<id>/ajax/status/` | `lifecycle:status_ajax` | Ubah status via AJAX (POST) |
| `/lifecycle/<id>/ajax/delete/` | `lifecycle:delete_ajax` | Hapus via AJAX (POST) |

Semua halaman wajib login. Mengakses catatan milik user lain menghasilkan 404.

#### Pengujian
```bash
python manage.py test lifecycle
```
28 test mencakup aturan rekomendasi, repair guide, CRUD, filter, JSON, AJAX, dan pembatasan akses antar user.

#### Struktur
```
lifecycle/
├── services.py    # aturan rekomendasi dan isi repair guide
├── models.py  forms.py  views.py  urls.py  admin.py
├── templates/lifecycle/   # list, form, confirm_delete, field
│   ├── tailwind.html      # memuat Tailwind (tanpa preflight) + warna Figma
│   └── guide_icon.html    # ikon Repair, Reuse, Recycle
├── static/lifecycle/css/lifecycle.css   # gaya khusus Lifecycle
├── static/lifecycle/js/lifecycle.js     # AJAX
└── tests.py
```

#### AI Disclosure
- **Tools:** Gemini (Google).
- **Link chat Gemini:** (https://share.gemini.google/oJvsIBapX0qo)
- **Tujuan:** menjelaskan konsep Django (ModelForm, `commit=False`, `get_object_or_404`, AJAX + CSRF, unit test), memandu langkah pengerjaan dan alur Git, serta membantu menyusun dan meninjau kode modul ini (model, view, form, AJAX, test, styling) dan dokumentasinya.
- **Strategi prompt:** bertanya per langkah kecil sesuai fitur yang sedang dikerjakan, menempelkan kode atau pesan error untuk dicek, dan meminta penjelasan alasan di balik kode. Setiap perubahan diterapkan sendiri di VS Code, lalu dicek lewat `python manage.py test lifecycle` dan browser sebelum di-commit.
- **Keterbatasan dan perbaikan manual:**
  - Saran AI tidak selalu sesuai konteks tim, misalnya letak file JS. Akhirnya disimpan per app mengikuti kesepakatan kelompok dan jawaban asisten dosen.
  - AI sempat tidak mengingatkan syarat wajib framework CSS, sehingga styling perlu ditinjau ulang. Tailwind akhirnya dipakai untuk sebagian layout sesuai keputusan kelompok.
  - Beberapa error muncul saat menerapkan kode (indentasi, nama template, file belum tersimpan, kode tertempel di tempat yang salah) dan diperbaiki manual dengan membaca pesan error.
  - Desain repair guide dari AI ditinjau ulang dan disesuaikan dengan design system kelompok.