# Underdrone

Game drone 3D di browser: jelajah kota malam bernuansa Jakarta, balapan, garasi, baterai, dan main bareng online tanpa login. Alurnya terinspirasi NFS Underground.

## Cara bekerja dengan pemilik proyek

- Jawab dalam bahasa Indonesia, singkat, padat, langsung ke inti.
- Ajukan pertanyaan klarifikasi sebelum memberi jawaban yang panjang.
- Untuk fakta yang bisa berubah, periksa sumber terbaru dulu.
- Semua teks di dalam game berbahasa Indonesia.

## Perintah

```
npm install                  # sekali saja
npm start                    # http://localhost:3000, ubah dengan PORT
node --check server.js

pip install playwright       # sekali saja, untuk uji
playwright install chromium
python tests/solo.py         # kota, lalu lintas, dan 5 balapan sampai finis
python tests/remote.py        # remote DJI dengan port serial tiruan
python tests/online.py       # 3 browser: balapan, keluar, macet, server mati, ruang pribadi
```

Jalankan `solo.py` setelah mengubah mekanik, dan `online.py` setelah mengubah `server.js` atau bagian "Main bareng".
Server membaca isi `public/` saat mulai, jadi jalankan ulang server setelah mengubah `index.html`.

## Berkas

| Berkas | Isi |
|---|---|
| `public/index.html` | Seluruh game: HTML, CSS, JavaScript. Tidak ada proses build. |
| `public/three.min.js` | three.js 0.147 versi UMD (global `THREE`). Jangan dinaikkan tanpa diminta: shader menempel ke versi ini. |
| `server.js` | Berkas statis dan WebSocket `/ws`. Satu-satunya dependensi: `ws`. |
| `tests/` | Uji otomatis dengan Playwright. |

## Peta `public/index.html`

Cari judul komentar `/* ---------- Nama ---------- */`:

| Bagian | Isi penting |
|---|---|
| Data simpanan | `SHOP` (suku cadang dan drone), `perf()`, `sv` (simpanan pemain) |
| Lintasan | `TR[]`, `useTrack(i)`, `cityTrack()`, `AREA`, `TOP` (batas tinggi saat balapan), `DS` (ukuran drone) |
| Panggung | Pencahayaan, shader fasad, tabrakan `solidB()` dan `near()` |
| Kota | `POI` (garasi, SPKLU, balapan), `EV` (daftar balapan) |
| Lalu lintas Jakarta | Mobil, motor, bus, lampu merah |
| Drone | `mkDrone()`: bentuk bodi, motor, baterai, baling-baling |
| Suara | Suara motor drone dan musik |
| Main bareng | `NT`, `wsRoom()`, `connect()`, `netTick()`, `remStep()`, `raceGone()` |
| Balapan | `start()`, `step()`, `contact()`, `finish()` |
| Gambar | Kamera, kemudi mouse, `pose()` |
| Jelajah kota | `roam()`, baterai, tembok, peta |
| Garasi, Controller | Toko, panel, tombol, gamepad |
| Remote DJI | `RC`, `rcOpen()`, `rcFeed()` (paket DUML), `rcPad()` (menyamar menjadi gamepad untuk `readPad()`) |

Mode game (`mode`): `menu`, `roam` (kota), `count` (hitung mundur), `race`, `end`.

Nama satu huruf dipakai global. `N`, `L`, `D` adalah data lintasan, `S` adalah scene, `R` adalah renderer, `T` adalah THREE. Jangan dipakai ulang di lingkup luar.

## Keputusan pemilik, jangan dibalik

- **Drift dan sikut dihapus.** Jangan dikembalikan.
- **Tidak ada maju otomatis.** W maju, S mundur, A dan D geser kiri kanan, Q dan E turun naik.
- **Mouse:** tahan klik kiri untuk navigasi, tahan klik kanan untuk memutar kamera.
- **Kamera controller** tidak boleh terlalu cepat.
- **Remote DJI** memakai Mode 2: stik kiri naik turun dan putar, stik kanan maju mundur dan geser. Stik di tengah berarti drone berhenti.
- **Tata letak tombol HP sudah disetujui.** Jangan diubah tanpa diminta.
- **Drone kecil** (`DS=.23`), sudah dua kali diminta mengecil.
- **Gerakan tidak terlalu cepat**, dan geseran kiri kanan saat balapan harus halus.
- **Arena balapan** sudah dipersempit 20%.
- **Grafik:** nuansa Jakarta, sedikit mendekati realistis, jalan tidak terlalu memantulkan cahaya.
- **Asap** di belakang drone tipis seperti asap, bukan garis padat.
- **Online per sesi browser**, tanpa akun atau login.

## Aturan permainan

- Angka uang dalam ribuan rupiah: `sv.uang = 200` berarti Rp200 rb.
- Baterai hanya berkurang di kota. Isi di SPKLU, Rp500 per persen.
- Baterai habis: diderek ke SPKLU terdekat, bayar paling banyak Rp150 rb, baterai menjadi 30%.
- Duel Raja Gelasan terbuka setelah menang satu balapan sendirian.
- Batas tinggi terbang di kota tergantung jenis drone (`ceil`).
- Suku cadang dan jenis drone memengaruhi kecepatan, tarikan, kelincahan, turbo, dan baterai.

## Online

Server hanya meneruskan keadaan antar pemain dalam satu ruang. Tidak ada data yang disimpan ke disk.

| Arah | Pesan |
|---|---|
| Klien ke server | `{k:'hi',sid,room}` sekali di awal, lalu `{k:'p',p}` untuk perubahan |
| Server ke klien | `{k:'all',me,peers}`, `{k:'u',peer,p}`, `{k:'bye',peer}` |

- `p` hanya boleh berisi `look`, `q`, dan `rc`. Nilai `null` menghapus kunci.
  - `look`: nama dan tampilan drone.
  - `q`: `[1,X,y,Z,yaw,v,turbo,vx,detak]` di kota, `[2,p,y,x,0,v,turbo,vx,detak]` saat balapan, `[3,waktu,...]` setelah finis.
  - `rc`: koordinasi balapan antara tuan rumah dan peserta.
- `sid` adalah kode acak per tab dan bersifat rahasia. Pemain lain hanya melihat hasil hash-nya. Jangan pernah mengirim `sid` ke pemain lain.
- Data dari pemain lain tidak dipercaya: nama lewat `cleanN()` dan angka diperiksa di `onPeers()`. Pertahankan ini.
- Batas server: pesan 4 KB, 40 pesan per detik, 16 pemain per ruang, 200 pemain total.
- Pemain yang menutup tab langsung hilang. Tanpa kabar 5 detik, drone disembunyikan dan muncul lagi kalau ia kembali.
- Ruang ditentukan oleh alamat: tanpa hash berarti ruang umum, `#ruang-kode` berarti ruang pribadi.

## Menguji lewat konsol

`window.droneLiar` membuka isi game:

```js
droneLiar.manual = true          // hentikan putaran game
droneLiar.setGQ(0)               // grafik ringan
droneLiar.toCity(-460, -100, 0)  // pindah ke kota
droneLiar.start(droneLiar.EV[1]) // mulai balapan
droneLiar.me.auto = true         // drone pemain jalan sendiri
droneLiar.sim(1/60)              // maju satu langkah
droneLiar.draw(1/60)             // gambar satu bingkai
```

## Status

Sudah lolos uji otomatis: semua balapan, lalu lintas, dan online dengan tiga browser di satu komputer.

Belum pernah diuji: HP sungguhan, controller sungguhan, remote DJI sungguhan, dan main lewat internet.

Keterbatasan yang diketahui:
- Waktu balapan dihitung di browser pemain, jadi belum tahan kecurangan.
- Uang dan drone tersimpan di `localStorage` (`drone-liar`, `drone-liar-nama`). Kunci dan `window.droneLiar` sengaja memakai nama lama supaya simpanan pemain dan skrip uji tetap jalan. Ganti browser atau alamat berarti mulai dari awal.
- Huruf diambil dari Google Fonts. Tanpa internet, game memakai huruf bawaan.
- Ada versi lain game ini sebagai artifact di Claude yang online-nya memakai akun Claude. Perubahan di sini tidak otomatis masuk ke sana.

Berikutnya: memasang di hosting pemilik. Jenis hostingnya belum disebutkan, jadi tanyakan dulu.