# Underdrone Online

Main bareng lewat browser. Tanpa login: tiap browser yang membuka game langsung menjadi satu pemain.

## Coba di komputer sendiri

1. Pasang Node.js 18 atau lebih baru dari https://nodejs.org
2. Buka terminal di folder ini, lalu jalankan:

   ```
   npm install
   npm start
   ```

3. Buka http://localhost:3000
4. HP dan laptop di WiFi yang sama membuka alamat "Satu WiFi" yang muncul di terminal.
   Kalau tidak terbuka, izinkan Node.js di firewall komputer.

## Pasang di internet (contoh: Render, paket gratis)

1. Unggah isi folder ini ke repository GitHub. Folder `node_modules` tidak perlu ikut.
2. Di https://render.com pilih New > Web Service, lalu hubungkan repository tadi.
3. Build Command: `npm install`
4. Start Command: `npm start`
5. Instance Type: Free
6. Setelah selesai, bagikan alamat https yang diberikan.

Paket gratis tertidur setelah 15 menit tanpa pemain. Pembuka pertama menunggu sekitar satu menit.
Hosting lain juga bisa, asalkan menjalankan Node.js terus-menerus dan mendukung WebSocket.

## Ruang

- Alamat biasa: ruang umum, semua orang bertemu di sini.
- Main bareng > Buat ruang pribadi: hanya yang punya link bisa masuk.
- Maksimal 16 pemain per ruang dan 200 per server. Ubah lewat variabel `MAX_PER_ROOM` dan `MAX_TOTAL`.
- `/status` menampilkan jumlah pemain yang sedang online.

## Yang perlu diketahui

- Peta memakai data © OpenStreetMap contributors (ODbL). Jangan hapus tulisan sumbernya di layar awal dan di peta.
- Uang, drone, dan nama tersimpan di browser masing-masing, bukan di server. Ganti browser berarti mulai dari awal.
- Server hanya meneruskan posisi pemain dan tidak menyimpan data. Waktu balapan dihitung di browser pemain, jadi belum tahan kecurangan.
