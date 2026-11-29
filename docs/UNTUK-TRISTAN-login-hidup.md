# Untuk Tristan — bikin login hidup di website

Ditulis supaya bisa dieksekusi langsung tanpa perlu tanya-tanya. Semua klaim di
sini sudah diverifikasi dari repo dan dari URL yang benar-benar diakses.

## Kondisi sekarang, apa adanya

```
althaftm.github.io/jualinaja
  login     : TIDAK jalan. Klik "Log in or sign up" tidak membuka form.
              POST /api/signup -> HTTP 405
  sebab     : Pages itu static hosting. Tidak ada Python, tidak ada SQLite.

mictlan.pythonanywhere.com
  server    : HIDUP. /api/me -> 200 {"user": null}
  database  : KOSONG. /api/listings -> {"total": 0}
  lambat    : 16 detik cold start (free plan tidur kalau tidak diakses)

https://8123-agq3khlycogygkr5hikwu5oeiq.instabox.tech
  status    : MATI. 404 "This URL is not published."
  dipakai di: tests/test_connection.cjs baris 61, dan pages.yml langkah
              "build _site-live"
```

## Tiga hal yang harus diperbaiki, berurutan

### 1. Deploy kode terbaru ke PythonAnywhere

Upload ke `~/bukatoko` di PythonAnywhere, lalu di Web tab pastikan WSGI-nya
memuat `deploy/pythonanywhere_wsgi.py`:

```python
import sys
sys.path.insert(0, "/home/<user>/bukatoko")
from deploy.pythonanywhere_wsgi import *
```

File itu sudah ada di repo sejak commit `00df078` dan sudah benar: dia set
`BUKATOKO_CLOUD=1`, menaruh DB di `~/.bukatoko/bukatoko.db`, dan memanggil
`init_db()` supaya tabel terbuat otomatis.

Cek setelah reload:

```
https://mictlan.pythonanywhere.com/api/me        -> 200, {"user": null}
https://mictlan.pythonanywhere.com/api/listings  -> 200, total > 0
```

Kalau `total` masih 0, database-nya kosong. Isi dengan menjalankan sekali dari
Bash console di PythonAnywhere:

```bash
cd ~/bukatoko/app && python3 -c "import server; server.init_db()"
```

### 2. Ganti origin yang mati

`tests/test_connection.cjs` baris 61 mengunci satu URL literal:

```js
assert.equal(context.window.BukatokoConfig.apiOrigin,'https://8123-agq3khlycogygkr5hikwu5oeiq.instabox.tech');
```

URL itu sudah 404. Ganti jadi:

```js
assert.equal(context.window.BukatokoConfig.apiOrigin,'https://mictlan.pythonanywhere.com');
```

Lalu di `.github/workflows/pages.yml`, langkah build `_site-live` juga disamakan:

```yaml
- run: python tools/build_pages.py --output _site-live --api-origin https://mictlan.pythonanywhere.com
```

### 3. Halaman yang di-upload harus `_site-live`, bukan `_site`

Ini bug yang paling menentukan dan mudah terlewat. Di `pages.yml`:

```yaml
- uses: actions/upload-pages-artifact@...
  with:
    path: _site          # <-- yang sekarang: read-only, pakai preview.js
```

Ganti jadi:

```yaml
  with:
    path: _site-live     # <-- yang connected, pakai runtime-config.js
```

Alasannya: `_site` memakai `preview.js`, adapter yang menolak semua operasi
tulis. `_site-live` memakai `runtime-config.js` yang mengarah ke API asli. Selama
yang di-upload `_site`, login tidak akan pernah jalan meskipun API-nya sempurna.

## Setelah ketiganya

```
https://althaftm.github.io/jualinaja/akun.html
  klik "Log in or sign up"  -> form muncul
  signup                    -> akun dibuat
  refresh                   -> masih login
```

Kalau masih gagal, periksa berurutan:

1. Buka DevTools, Console, cari `BukatokoConfig.apiOrigin`. Harus menunjuk
   `mictlan.pythonanywhere.com`, bukan instabox, bukan `undefined`.
2. Network tab, coba signup. Kalau 405 -> masih menyajikan `_site`.
   Kalau CORS error -> backend belum mengizinkan origin Pages.
3. Kalau CORS: `app/server.py` perlu mengirim `Access-Control-Allow-Origin` untuk
   `https://althaftm.github.io` plus `Access-Control-Allow-Credentials: true`,
   karena cookie session lintas origin. Ini satu-satunya perubahan kode server
   yang mungkin diperlukan, dan belum ada di repo.

## Catatan soal cold start

Free plan PythonAnywhere tidur. Juri yang membuka link pertama kali bisa menunggu
~16 detik. Kalau ini dianggap risiko, dua pilihan: pakai plan berbayar (selalu
hidup), atau kirim juga URL demo kedua yang sudah panas saat presentasi.

## Yang tidak perlu dilakukan

Merge branch `feat/backend-deploy` ke `main` **tidak** membuat login jalan
sendiri. Branch itu hanya menambah `backend/wsgi.py` dan `backend/schema.sql`
sebagai alternatif entrypoint. Perbaikan sebenarnya ada di tiga langkah di atas:
deploy, ganti origin, dan upload `_site-live`.
