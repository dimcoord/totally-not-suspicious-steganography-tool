# Catatan perubahan website

Dokumen ini mencatat perubahan yang dibuat selama perapian halaman web dan penambahan tampilan hasil decrypt.

## 1. Perapian tampilan

- `templates/index.html`: halaman diberi struktur HTML yang lengkap, judul dan petunjuk diperjelas, serta input gambar dan pesan diberi label.
- `static/styles.css`: ditambahkan tata letak terpusat, kartu formulir, warna, tombol, dan penyesuaian untuk layar kecil. CSS ini memakai font bawaan sistem tanpa library tambahan.
- Formulir tetap mengirim permintaan `POST` ke `/` dengan nama field `file` dan `message` seperti sebelumnya.

Cuplikan struktur halaman dan pemanggilan CSS:

```html
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="{{ url_for('static', filename='styles.css') }}">
<main class="page">
  <header class="intro">...</header>
  <section class="card" aria-labelledby="form-title">...</section>
</main>
```

```css
.page { width: min(100% - 32px, 680px); margin: 0 auto; padding: 28px 0; }
.card { padding: 22px 26px; background: #fff; border: 1px solid #e2e7f0; border-radius: 18px; }
```

## 2. Pilihan Encrypt dan Decrypt

- `templates/index.html`: ditambahkan dua pilihan mode. Encrypt menampilkan input gambar dan pesan yang wajib diisi di browser. Decrypt hanya menampilkan input gambar.
- `static/styles.css`: ditambahkan gaya pilihan mode dan aturan untuk menampilkan formulir yang dipilih.
- Kedua formulir tetap mengirim data ke endpoint `/`. Pada tahap ini proses Python belum dipisah menurut mode.

Cuplikan pilihan mode dan input yang berbeda:

```html
<input id="mode-encrypt" type="radio" name="mode" {% if mode != 'decrypt' %}checked{% endif %}>
<label for="mode-encrypt">Encrypt</label>
<input id="mode-decrypt" type="radio" name="mode" {% if mode == 'decrypt' %}checked{% endif %}>
<label for="mode-decrypt">Decrypt</label>

<form class="encrypt-form" method="POST" action="/" enctype="multipart/form-data">
  <input type="hidden" name="mode" value="encrypt">
  <input id="encrypt-file" type="file" name="file" accept="image/*" required>
  <input id="message" type="text" name="message" required>
</form>
<form class="decrypt-form" method="POST" action="/" enctype="multipart/form-data">
  <input type="hidden" name="mode" value="decrypt">
  <input id="decrypt-file" type="file" name="file" accept="image/*" required>
</form>
```

```css
.decrypt-form, #mode-decrypt:checked ~ .encrypt-form { display: none; }
#mode-decrypt:checked ~ .decrypt-form { display: grid; }
```

## 3. Tinggi halaman diringkas

- `static/styles.css`: jarak atas, ukuran judul, padding kartu, dan sela antar-elemen dikurangi agar formulir lebih mudah muat dalam satu layar. Pada layar yang pendek atau zoom browser yang tinggi, halaman masih dapat di-scroll.

Contoh aturan yang diringkas:

```css
.page { padding: 28px 0; }
.intro { margin-bottom: 18px; }
h1 { margin: 8px 0; font-size: clamp(1.8rem, 4vw, 2.35rem); }
form { display: grid; gap: 8px; }
```

## 4. Hasil decrypt tampil di halaman

- `templates/index.html`: tiap formulir mengirim field tersembunyi `mode` (`encrypt` atau `decrypt`). Setelah Decrypt, halaman menampilkan pesan yang terbaca atau keterangan jika hasilnya kosong. Pilihan Decrypt tetap aktif setelah halaman dimuat ulang.
- `main.py`: setelah proses yang sudah ada selesai, permintaan dengan `mode=decrypt` membaca `output/decrypt.txt` dan mengirim isinya ke template.
- `static/styles.css`: ditambahkan gaya kotak hasil decrypt.
- `processor.py` dan `analysis.py` tidak diubah. Kedua mode masih menjalankan proses gambar dan analisis yang sama; pilihan mode hanya menentukan input yang terlihat dan apakah hasil decrypt ditampilkan.

Kode utama di `main.py` setelah gambar diproses:

```python
mode = request.form.get('mode')
# ... file disimpan dan processor.process(...) serta analysis.analyze(...) dijalankan
if mode == 'decrypt':
    with open('output/decrypt.txt', encoding='utf-8') as result_file:
        decrypted_message = result_file.read()
    return render_template('index.html', mode=mode, decrypted_message=decrypted_message)
return render_template('index.html', mode=mode)
```

Kode hasil di `templates/index.html` dan gayanya di `static/styles.css`:

```html
{% if mode == 'decrypt' %}
<div class="result" role="status">
  <h3>Hasil decrypt</h3>
  <p>{{ decrypted_message if decrypted_message else 'Tidak ada pesan yang terbaca dari gambar ini.' }}</p>
</div>
{% endif %}
```

```css
.result { margin-top: 20px; padding: 16px; border-radius: 9px; background: #eaf0ff; overflow-wrap: anywhere; }
.result p { margin: 0; white-space: pre-wrap; }
```

## Titik kembali sebelum perubahan terakhir

Jika ingin membatalkan **hanya penambahan hasil decrypt di halaman**, pertahankan perapian tampilan dan pilihan mode dari bagian 1–3, lalu:

1. Di `main.py`, hapus pembacaan `mode`, blok yang membaca `output/decrypt.txt`, dan pengiriman `mode`/`decrypted_message` ke `render_template`. Setelah `analysis.analyze(path)`, kembalikan `return render_template("index.html")`.
2. Di `templates/index.html`, hapus dua input tersembunyi `mode`, blok `{% if mode == 'decrypt' %}` yang menampilkan hasil, dan kondisi Jinja pada kedua radio. Kembalikan radio Encrypt sebagai `checked` dan radio Decrypt tanpa `checked`.
3. Di `static/styles.css`, hapus aturan `.result`, `.result h3`, dan `.result p`.

Catatan: `output/decrypt.txt` dan berkas CSV di `output/` adalah hasil proses aplikasi, bukan bagian dari perubahan tampilan ini.
