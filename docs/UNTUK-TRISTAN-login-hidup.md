# Verifikasi login di website publik

GitHub Pages menyajikan frontend JualinAja. Backend di
[PythonAnywhere](https://mictlan.pythonanywhere.com) mengelola akun, sesi, dan data
marketplace.

## Deploy dan konfigurasi

1. Deploy revisi yang sudah direview menggunakan [panduan hosting](CLOUD-DEPLOYMENT.md).
   WSGI memuat `deploy/pythonanywhere_wsgi.py` atau entry point kompatibel
   `backend/wsgi.py`. Keduanya memakai `~/.bukatoko` secara default supaya
   database dan unggahan tetap tersedia setelah reload.
2. Pastikan konfigurasi frontend di
   [runtime-config.js](https://althaftm.github.io/jualinaja/assets/runtime-config.js)
   menunjuk ke `https://mictlan.pythonanywhere.com`.
3. Workflow Pages harus membangun dan mengunggah `_site-live` dengan
   `--api-origin https://mictlan.pythonanywhere.com`.

## Cek setelah deploy

- Buka `/api/me` di backend dan pastikan sesi tamu mendapat HTTP 200.
- Buka [halaman akun](https://althaftm.github.io/jualinaja/akun.html), daftar
  atau masuk dengan akun uji, lalu muat ulang untuk memeriksa sesi. Browser
  perlu mengizinkan cookie lintas situs untuk frontend GitHub Pages. Uji di
  URL PythonAnywhere langsung jika browser memblokir cookie tersebut.
- Katalog boleh kosong. Untuk demo yang memang membutuhkan data contoh,
  jalankan `python backend/seed_demo.py --check` di host terlebih dahulu.
  Gunakan `--apply` hanya untuk database cloud yang sudah diinisialisasi dan
  kosong. Akun contoh tidak bisa dipakai login dan tidak punya akses moderator.

Jika formulir gagal mengambil data, periksa respons preflight di tab Network.
Origin GitHub Pages harus diizinkan oleh backend. Reload aplikasi setelah
mengubah konfigurasi WSGI.
