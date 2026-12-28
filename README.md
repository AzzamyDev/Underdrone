# Underdrone

Game balap drone 3D di browser di Jakarta Pusat malam hari, dari Monas sampai Bundaran HI, dengan jalan dan bangunan asli. Jelajahi kota, cari balapan, modifikasi drone di garasi, dan main bareng teman tanpa login.

## Menjalankan

Perlu Node.js 18 atau lebih baru.

```
npm install
npm start
```

Buka http://localhost:3000. HP dan laptop di WiFi yang sama bisa membuka alamat "Satu WiFi" yang muncul di terminal. Kalau tidak terbuka, izinkan Node.js di firewall komputer.

## Isi game

- **Jelajah kota:** ±2 × 3,5 km dan 7.624 bangunan sesuai peta. Ada Monas, Bundaran HI, Istiqlal, Katedral, Istana Merdeka, Thamrin, gang Kebon Kacang, Menteng, dan KRL layang.
- **10 balapan di jalan asli:** Sirkuit Kebon Kacang, Lingkar Thamrin, Menteng Malam, Keliling Monas, Duel Raja Gelasan, Lingkar Istiqlal, Abdul Muis Malam, Gondangdia Kencang, Putaran Suropati, dan Gang Kampung Bali.
- **Rintangan khas Jakarta:** proyek jalan layang, galian dengan ekskavator, crane mengangkat balok, kendaraan mogok, warung tenda, dan spanduk. Di gang ada tenda hajatan, gapura, kabel semrawut, dan gerobak.
- **Lawan berubah-ubah:** tiap balapan bisa santai, biasa, atau sengit. Makin sering menang, makin sering lawannya sengit.
- **5 tempat rintangan:** lawan 3 drone, bareng teman, atau sendirian mengejar medali emas, perak, dan perunggu.
  - **Gedung Mangkrak:** keluar masuk jendela sampai atap, lalu menukik turun.
  - **Mal Sepi:** pecahkan etalase, hindari lift, keluar lewat atap kaca.
  - **Pabrik Tua:** mesin pres, roda gigi, ban berjalan, dan lubang atap.
  - **Taman Ria Sunyi:** rel roller coaster, bianglala, dan rumah hantu.
  - **Stasiun Hantu:** terowongan bawah tanah dengan kereta yang masih lewat.
- **6 drone:** Capung, Walet, Kumbang, Elang, Garuda, dan Layangan.
- **Garasi:** motor, baterai, dan baling-baling memengaruhi performa. Neon dan motif untuk gaya.
- **Cuaca:** cerah, berawan, kabut, gerimis, hujan, badai, dan sesekali salju. Sama untuk semua pemain online, atau pilih sendiri di Kontrol. Angin makin kuat di tempat tinggi.
- **Baterai:** isi di SPKLU. Kalau habis di jalan, drone diderek dan uang berkurang.

## Kontrol

| Aksi | Keyboard dan mouse | Controller |
|---|---|---|
| Maju | W | RT |
| Rem, mundur | S | LT |
| Kiri, kanan | A, D | Stik kiri |
| Naik, turun | E, Q | Stik kiri |
| Navigasi | Tahan klik kiri | Stik kiri |
| Putar kamera | Tahan klik kanan | Stik kanan |
| Turbo | Spasi | A |
| Masuk garasi, mulai balapan | F | X |
| Main bareng | G | |
| Lihat belakang | C | Y |
| Ganti sudut kamera | V | LB |
| Peta (geser dengan seret, perbesar dengan roda mouse atau dua jari) | N | Select |
| Mendarat, matikan atau nyalakan mesin | X | D-pad bawah |
| Jeda, berisi pengaturan suara, kontrol, dan grafis | P | Start |

Di HP, tombol muncul di layar.

### Remote DJI (RC-N1, RC-N2, RC-N3)

1. Matikan drone asli, nyalakan remote, lalu colok USB-C bagian bawah remote ke komputer.
2. Buka game di Chrome atau Edge lewat `http://localhost:3000` atau alamat https. Alamat WiFi `http://192.168...` tidak bisa karena browser menolaknya.
3. Pilih Kontrol > Remote DJI > Sambungkan remote, lalu pilih "DJI USB VCOM For Protocol".

Kalau port tidak muncul di Windows, pasang DJI Assistant 2 untuk drivernya, lalu tutup program itu sebelum bermain.

| Remote | Fungsi |
|---|---|
| Stik kiri | Naik, turun, putar arah |
| Stik kanan | Maju, mundur, geser kiri kanan |
| Rekam | Tahan: turbo. Di menu: pilih |
| Foto/video | Masuk garasi, mulai balapan. Tahan: balapan bareng |
| Fn | Ganti sudut kamera. Tahan: peta |
| RTH | Jeda. Di menu: kembali |
| Roda kiri | Kamera atas, bawah |

Saat balapan, arah drone mengikuti lintasan, jadi stik kiri dan kanan sama-sama menggeser drone.

### Peta

Buka peta, lalu pilih marker di peta atau di daftar:

- **Titik sendiri:** klik kanan di peta, atau tahan setengah detik di layar sentuh. Di controller, arahkan bidikan lalu tekan X.
- **Dengan controller:** stik kiri menggeser peta, RT dan LT untuk zum, A memilih tempat di bidikan, dan D-pad untuk daftar. Di remote DJI: stik kanan menggeser, roda kiri untuk zum, stik kiri untuk daftar.
- **Tandai:** panah penunjuk arah.
- **Autopilot:** drone terbang sendiri mengikuti jalan. Baterai tetap berkurang. Tekan tombol gerak untuk membatalkan.
- **Teleport:** Rp10 rb ditambah Rp2 rb per 100 m.

### Cheat

Masukkan saat menu Jeda terbuka. Daftarnya juga ada di tiga plang di kota: dekat Garasi Sarinah, SPKLU Monas Selatan, dan Garasi Menteng.

| Cheat | Keyboard | HP, usap di layar | Controller |
|---|---|---|---|
| Uang +Rp100 rb | `UANGKAGET` | kiri, atas, kiri, kanan | D-pad ↑ ↑ ↓ ↓ ← →, lalu X |
| Turbo tanpa batas, nyala atau mati | `NITRO` | kanan, atas, kanan, kiri | D-pad ← → ← → ↑ ↑, lalu Y |

Turbo tanpa batas tidak berlaku di balapan bareng teman, dan waktunya tidak dicatat sebagai rekor atau medali.

### Mode akro

Hanya di kota, balapan tetap memakai mode stabil. Ganti di Kontrol > Mode terbang, atau tekan R (controller: D-pad atas).

- **Akro:** tombolnya sama dengan mode stabil, tetapi sambil melaju drone menikung jauh lebih tajam, menanjak, dan menukik curam. Tukikan mendatar sendiri sebelum menyentuh tanah. Lepas tombolnya dan drone rata lagi.
- **Akro manual:** seperti drone FPV asli. Drone tidak rata sendiri, dan harus dimiringkan dulu supaya maju.

| Akro | Keyboard | Controller | HP |
|---|---|---|---|
| Salto depan, belakang, roll | Ketuk panah dua kali | Stik kanan | Tombol Salto, arahnya dari stik kiri |

| Akro manual | Keyboard | Controller | HP |
|---|---|---|---|
| Miring depan, belakang, samping | Panah, atau tahan klik kiri | Stik kanan | Stik kanan |
| Gas naik turun dan putar arah | W, S, A, D | Stik kiri | Stik kiri |
| Pulih ke posisi datar | Spasi dua kali | L3 | Ketuk dua kali stik kanan |

## Main bareng

- Tiap tab browser yang membuka game menjadi satu pemain.
- **Ruang umum:** buka alamat biasa, semua orang bertemu di sini.
- **Ruang pribadi:** Main bareng > Buat ruang pribadi, lalu kirim link-nya.
- Mulai balapan: datangi titik balapan dan tekan G. Teman menekan G untuk ikut.
- Pemain yang menutup browser langsung keluar dari balapan.

Uang, drone, dan nama tersimpan di browser masing-masing.

## Memasang di internet

Hosting harus bisa menjalankan Node.js terus-menerus dan mendukung WebSocket. Hosting yang hanya melayani berkas statis atau PHP tidak cukup.

### Render

1. Unggah proyek ini ke GitHub.
2. Pilih New > Web Service, lalu hubungkan repository-nya.
3. Build Command `npm install`, Start Command `npm start`.

Paket gratisnya tertidur setelah 15 menit tanpa aktivitas dan butuh sekitar satu menit untuk bangun.

### VPS dengan Nginx

Jalankan `npm install` dan `npm start` lewat pengelola proses seperti systemd atau pm2, lalu teruskan domain ke port 3000:

```nginx
location / {
    proxy_pass http://127.0.0.1:3000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

Baris `Host` wajib ada. Tanpa itu, server menolak sambungan online.

## Pengaturan

| Variabel | Bawaan | Arti |
|---|---|---|
| `PORT` | 3000 | Port server |
| `MAX_PER_ROOM` | 16 | Pemain per ruang |
| `MAX_TOTAL` | 200 | Pemain di seluruh server |
| `STATISTIK` | `data/statistik.json` | Letak berkas statistik, atau `mati` supaya tidak disimpan |

Buka `/status` untuk melihat jumlah pemain dan ruang.

## Statistik pengunjung

Buka `/visitors`. Halaman ini terbuka untuk umum: jumlah yang sedang online, kunjungan, lama bermain, jam ramai, dan balapan yang paling sering dimainkan.

Lama bermain hanya dihitung saat terbang di kota atau balapan. Nama, alamat IP, dan lokasi tidak disimpan; pengunjung dibedakan lewat kode acak di browser.

Angkanya disimpan di `data/statistik.json`, jadi hosting perlu penyimpanan tetap. Di hosting yang menghapus berkas tiap dipasang ulang, seperti paket gratis Render, angkanya kembali nol.

## Data peta

Peta memakai data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) dengan lisensi ODbL. Tulisan sumber di layar awal dan di peta wajib dipertahankan. Datanya ada di `public/kota.js` dan dibuat oleh `tools/kota.mjs`. Game tidak menghubungi OpenStreetMap saat dimainkan.

Tinggi sebagian besar bangunan adalah perkiraan, karena hanya sekitar 550 bangunan yang tingginya tercatat di peta.

## Mengembangkan

Peta kode, protokol online, dan cara menguji ada di [AGENTS.md](AGENTS.md).