### Modul 1: Wardrobe Management (`wardrobe`)

**Penanggung jawab:** Ali Jundi Qowi (2506611585)

Membantu pengguna mengelola koleksi pakaian pribadi secara digital, mencatat frekuensi pemakaian harian, serta memantau nilai guna setiap pakaian melalui perhitungan *Cost per Wear* (CPW). Modul ini memastikan setiap koleksi pakaian terisolasi secara pribadi untuk masing-masing akun pengguna.

#### Fitur dan alur penggunaan

- **User:** melihat daftar koleksi pakaian pribadi dalam tampilan katalog, menyaring pakaian berdasarkan kategori, mencari item berdasarkan nama atau material, menambahkan pakaian baru (dengan unggah foto lokal maupun tautan gambar eksternal), memperbarui detail pakaian, mencatat pemakaian harian (`+ Pakai` / `- Pakai`), serta menghapus pakaian dari lemari.
- Setiap penambahan atau pengurangan jumlah pemakaian memperbarui nilai *Cost per Wear* (CPW) secara langsung di layar tanpa perlu memuat ulang seluruh halaman.
- Unggah foto pakaian mendukung berkas gambar lokal maupun URL gambar eksternal sebagai alternatif, dengan gambar fallback apabila tidak diisi.
- Seluruh data pakaian bersifat pribadi; pengguna hanya dapat melihat, mengubah, dan menghapus item miliknya sendiri.

#### Model

| Model | Data utama | Fungsi |
|---|---|---|
| `ClothingItem` | `id` (UUID), pemilik (`user`), nama, kategori, material, harga, tanggal beli, foto unggahan (`image`), tautan foto (`image_url`), jumlah pemakaian (`wear_count`), serta waktu dibuat/diperbarui | Menyimpan koleksi pakaian pribadi beserta riwayat jumlah pemakaiannya |

Kategori pakaian yang didukung mencakup Atasan (`TOP`), Bawahan (`BOTTOM`), Luaran (`OUTER`), Gaun (`DRESS`), Sepatu (`SHOES`), dan Aksesori (`ACC` / `ACCESSORY`).

#### Perhitungan dan logika utama

| Besaran | Rumus |
|---|---|
| Cost per Wear (CPW) | `harga / wear_count` (jika `wear_count == 0`, maka `CPW = harga`) |

Perhitungan nilai uang menggunakan tipe data `Decimal` untuk menjaga akurasi nominal harga dan hasil pembagian CPW. Nilai CPW memberikan gambaran objektif seberapa optimal pakaian dimanfaatkan dibandingkan biaya pembeliannya.

#### URL

Semua nama URL web memakai namespace `wardrobe:`. `<uuid>` pada tabel adalah UUID unik milik `ClothingItem`.

| Path | Nama URL | Metode | Fungsi |
|---|---|---|---|
| `/wardrobe/` | `index` | GET | Halaman utama katalog digital wardrobe |
| `/wardrobe/json/` | `get_clothing_json` | GET | Mengambil daftar pakaian milik user dalam format JSON (mendukung filter `?category=`) |
| `/wardrobe/add-ajax/` | `add_clothing_ajax` | POST | Menambahkan item pakaian baru secara asinkronus (AJAX) |
| `/wardrobe/edit-ajax/<uuid>/` | `edit_clothing_ajax` | POST | Memperbarui data item pakaian milik user secara asinkronus |
| `/wardrobe/increment-wear/<uuid>/` | `increment_wear` | POST | Menambah frekuensi pemakaian (`+1`) dan menghitung ulang CPW |
| `/wardrobe/decrement-wear/<uuid>/` | `decrement_wear` | POST | Mengurangi frekuensi pemakaian (`-1`, batas minimum `0`) dan menghitung ulang CPW |
| `/wardrobe/delete-ajax/<uuid>/` | `delete_clothing_ajax` | POST | Menghapus item pakaian milik user |

#### Peran dan pembatasan akses

- Seluruh halaman dan endpoint modul Wardrobe memerlukan autentikasi login (`@login_required`). Pengguna yang belum masuk akan diarahkan ke halaman login.
- Query data pada seluruh operasi baca, ubah, tambah/kurang pemakaian, maupun hapus selalu difilter berdasarkan `user=request.user`.
- Permintaan akses atau modifikasi terhadap item milik pengguna lain ditolak dengan status `404 Not Found` atau `403 Forbidden`.
- Seluruh operasi perubahan data (tambah, edit, ubah jumlah pakai, hapus) mewajibkan metode `POST` beserta token CSRF yang valid pada aplikasi web.

#### AJAX, media, dan tampilan

- Interaksi katalog di sisi web menggunakan JavaScript `fetch` API (AJAX) untuk memuat ulang daftar kartu pakaian, menyaring kategori secara dinamis, dan memperbarui statistik CPW tanpa *full-page reload*.
- Penyimpanan gambar menggunakan `MEDIA_URL = '/media/'` dan `MEDIA_ROOT` pada konfigurasi Django untuk unggah berkas lokal, serta menyediakan fallback gambar default apabila pengguna tidak menyertakan foto maupun URL gambar.
- Komponen antarmuka mengikuti palet warna, tipografi, dan tata letak bersama aplikasi WiseFit.

#### Menjalankan

Jalankan dari folder yang berisi `manage.py`, dengan virtual environment aktif, dependensi Python proyek terpasang (termasuk `Pillow` untuk pemrosesan gambar), dan konfigurasi lingkungan Django sudah diisi:

```bash
python manage.py makemigrations wardrobe
python manage.py migrate
python manage.py runserver
```

#### Pengujian

```bash
python manage.py test wardrobe
```

Cakupan pengujian meliputi pembuatan dan validasi model `ClothingItem`, akurasi perhitungan `calculate_cost_per_wear()` (termasuk kondisi `wear_count = 0` dan `wear_count > 0`), operasi CRUD via AJAX, perubahan frekuensi pemakaian, filter kategori JSON, serta isolasi hak akses antar pengguna.

#### REST API dan integrasi Flutter

Modul Wardrobe menyediakan REST API berbasis Django REST Framework (DRF) agar aplikasi mobile Flutter menggunakan model, validasi, dan perhitungan CPW yang sama dengan versi web.

Autentikasi menggunakan endpoint bersama `/api/auth/login/`. Aplikasi Flutter menyertakan header `Authorization: Token <token>` (atau sesi aktif) pada setiap permintaan API.

Endpoint Modul 1:

- `GET/POST /api/wardrobe/`: melihat daftar pakaian pribadi (mendukung filter `?category=` dan pencarian `?search=`/`?q=`) serta menambahkan pakaian baru.
- `GET/PUT/PATCH/DELETE /api/wardrobe/<uuid>/`: melihat detail, mengubah data, atau menghapus item pakaian milik sendiri.
- `POST /api/wardrobe/<uuid>/increment-wear/`: menambah jumlah pemakaian (`+1`) dan mengembalikan data terbaru beserta CPW.
- `POST /api/wardrobe/<uuid>/decrement-wear/`: mengurangi jumlah pemakaian (`-1`) dan mengembalikan data terbaru beserta CPW.

Seluruh data difilter berdasarkan pemilik akun; akses ke UUID milik pengguna lain menghasilkan respons `404`. Nilai harga dan `cost_per_wear` dikirim dalam format numerik/string desimal yang konsisten dengan tampilan kartu di Flutter (`lib/screens/wardrobe_page.dart`).

Untuk pengujian lokal bersama Flutter, jalankan backend Django di `http://127.0.0.1:8000` (untuk Chrome/Web) atau gunakan `http://10.0.2.2:8000` (untuk emulator Android), lalu jalankan `flutter run` pada repositori `WiseFitMobile`. Skema endpoint dapat diperiksa melalui `/api/schema/` dan Swagger UI pada `/api/docs/`.