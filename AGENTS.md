# Underdrone

Game drone 3D di browser: jelajah Jakarta Pusat malam hari (Monas sampai Bundaran HI, dari OpenStreetMap), balapan, garasi, baterai, dan main bareng online tanpa login. Alurnya terinspirasi NFS Underground.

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
node tools/kota.mjs          # buat ulang public/kota.js; --segar untuk mengambil data peta terbaru
blender -b -P tools/drone.py       # buat ulang public/3d/drone.glb, perlu Blender 5
blender -b -P tools/kendaraan.py   # buat ulang public/3d/kendaraan.glb
python tools/jalur_tempat.py        # salin jalur dan tabrakan tempat rintangan untuk tools/tempat.py
blender -b -P tools/tempat.py      # buat ulang public/3d/tempat/*.glb
blender -b -P tools/bangunan.py    # buat ulang public/3d/bangunan.glb
blender -b -P tools/pohon.py       # buat ulang public/3d/pohon.glb
blender -b -P tools/rintangan.py   # buat ulang public/3d/rintangan.glb
python tools/promosi.py      # buat ulang ikon dan banner, perlu Playwright, Pillow, dan internet
python tools/suara.py        # olah ulang public/suara dari tools/.suara, perlu numpy dan ffmpeg

pip install playwright       # sekali saja, untuk uji
playwright install chromium
python tests/solo.py         # peta, tabrakan, lalu lintas, gambar, 15 balapan, 5 tempat rintangan. Satu bagian: python tests/solo.py balapan
python tests/kinerja.py      # waktu bingkai, segitiga, panggilan gambar. acuan menyimpan, banding membandingkan
python tests/remote.py        # remote DJI dengan port serial tiruan
python tests/suara.py        # musik, suara drone, kendaraan, mengisi daya
python tests/bentuk.py       # model 3D drone dan kendaraan
python tests/terbang.py      # mesin, mendarat, hover, akro
python tests/cuaca.py       # cuaca, angin, debu
python tests/tampilan.py     # tata letak semua layar di 14 ukuran, PC sampai HP kecil
python tests/peta.py         # peta, teleport, autopilot, cheat
python tests/online.py       # 3 browser: balapan, keluar, macet, server mati, ruang pribadi
python tests/statistik.py    # hitungan, penyimpanan, privasi, dan halaman /visitors
```

Jalankan `solo.py` setelah mengubah mekanik, kota, atau `tools/kota.mjs`, dan `online.py` setelah mengubah `server.js` atau bagian "Main bareng".
Server membaca isi `public/` saat mulai, jadi jalankan ulang server setelah mengubah `index.html` atau `kota.js`.

## Berkas

| Berkas | Isi |
|---|---|
| `public/index.html` | Seluruh game: HTML, CSS, JavaScript. Tidak ada proses build. |
| `public/three.min.js` | three.js 0.147 versi UMD (global `THREE`). Jangan dinaikkan tanpa diminta: shader menempel ke versi ini. |
| `public/kota.js` | Data peta: bangunan, jalan, lintasan, garasi, SPKLU, lampu, pohon, rel. Hasil `tools/kota.mjs`, jangan diubah dengan tangan. |
| `public/3d/drone.glb`, `public/3d/kendaraan.glb` | Model 3D buatan Blender. Hasil `tools/drone.py` dan `tools/kendaraan.py`, jangan diubah dengan tangan. |
| `public/3d/bangunan.glb` | Garasi, SPKLU, dan isi ruang garasi menu, hasil `tools/bangunan.py`. Tabrakannya tetap `solidB()` di bagian "garasi dan SPKLU". |
| `public/3d/pohon.glb` | Empat jenis pohon, hasil `tools/pohon.py`. |
| `public/3d/rintangan.glb` | Benda rintangan balapan jalanan (tiang jalan layang, ekskavator, crane, tenda, gapura, dan lain-lain), hasil `tools/rintangan.py`. Tabrakannya di `ADEGAN`. |
| `public/suara/` | Musik dan efek suara dari ElevenLabs, hasil `tools/suara.py`. Prompt tiap suara ada di skrip itu. `daftar.json` berisi panjang putaran, jangan diubah dengan tangan. |
| `public/ui/` | Foto kartu di menu dan layar Pilih cara main, dari mockup desain pemilik. |
| `public/ikon/`, `public/promo/` | Ikon dan gambar promosi, hasil `tools/promosi.py`. Yang diubah tangan hanya `ikon.svg`. Banner memakai adegan asli dari game dan wajib memuat tulisan OpenStreetMap. |
| `tools/bentuk.py` | Alat pemodelan yang dipakai ketiga skrip Blender itu: bentuk dasar, bayangan celah, penulis GLB, pratinjau. |
| `tools/kota.mjs` | Pengolah data OpenStreetMap. Rute balapan (`JALUR`), lokasi garasi dan SPKLU (`MAU`), dan tinggi gedung (`TINGGI`) diatur di sini. Data mentah disimpan di `tools/.osm/` dan tidak masuk git. |
| `server.js` | Berkas statis dan WebSocket `/ws`. Satu-satunya dependensi: `ws`. |
| `statistik.js`, `public/visitors.html` | Statistik pengunjung: penghitung di server, dan halaman publik `/visitors` yang membaca `/visitors/data`. |
| `tests/` | Uji otomatis dengan Playwright. |

## Peta `public/index.html`

Cari judul komentar `/* ---------- Nama ---------- */`:

| Bagian | Isi penting |
|---|---|
| Data simpanan | `SHOP` (suku cadang dan drone), `perf()`, `sv` (simpanan pemain) |
| Lintasan | `TR[]` dari `KOTA.lintasan`, `TMP[]` (lima tempat rintangan: rute, tinggi, medali, kemampuan lawan, lampu), `useTrack(i)`, `TOP` (batas tinggi saat balapan), `DS` (ukuran drone) |
| Panggung | `U` (uniform bersama), `lampu()`, shader fasad `FACADE`, `patch()` |
| Tabrakan dan bentuk | `solidB()` kotak miring, `solidP()` poligon, `near()`, `keB()` (jarak ke dinding), `Geo()` |
| Petak dunia | `TL` (petak 250 m; `fac`/`solid` dipecah 125 m), `MT` (bahan bersama), `SM` dan `ED` (graf jalan), `keJalan()` |
| Kota | `POI` (garasi, SPKLU, balapan), `EV` (daftar balapan), gedung, tanah, marka, rel, penyeberangan |
| Landmark | Monas, Bundaran HI, Istiqlal, Katedral, Istana Merdeka |
| Rintangan | Balapan jalanan: `ADEGAN` (daftar adegan: panjang, lebar jalan yang cocok, bobot, isi), `taruhR()` (model), `kotakR()` dan `batangR()` (tabrakan), `kendR()` (kendaraan berhenti), `tulisR()` dan `TULIS` (semua tulisan), `isiAdegan()` (pemilihan), `susunRintangan()` (yang terlihat) |
| Tempat rintangan | `tempat()` (kerangka bersama), `dinding()`, `benda()`, `pintu()`, `kipas()`, `ayun()`, `ban()`, `lift()`, `pintuGeser()`, `pecah()`, `celah()` (jarak ke rintangan), `tempatHidup()`. Isi tiap tempat di bawahnya |
| Hanya gambar yang terlihat | `saring()` (petak terlihat, `Box3`, occlusion `diBalik()`), `susunLampu()`, `alir()` (lepas/unggah buffer GPU), `perabot()` (benda kecil dibuat saat didekati), peta cahaya |
| Lalu lintas Jakarta | `VT` (jenis kendaraan), `drive()`, `muncul()`, `lanjut()` (pilih belokan), `susunMobil()` (pilih yang terlihat, dekat atau jauh), KRL |
| Drone | `MD` (model dari GLB), `muatGlb()`, `RANGKA` (letak rotor dan baterai tiap bodi), `mkDrone()` |
| Suara | `SU` (rekaman), `saluran()` (suara berulang), `sekali()`, `droneSnd()` (motor buatan kode, beda tipis tiap baling-baling di `BILAH`), `jalanSnd()` (6 kendaraan terdekat, KRL, SPKLU), `klakson()`, empat jalur keras-pelan (`mus`, `jD`, `jK`, `jE`), panel `#aud` di Jeda dan di Kontrol & audio (`JALUR`, simpanan `sv.aV` dan kawan-kawan, 80 = bawaan), `lagu()` (musik garasi dan kota). Balapan memakai irama buatan kode di `music()`. |
| Main bareng | `NT`, `wsRoom()`, `connect()`, `netTick()`, `remStep()`, `raceGone()` |
| Adegan mulai dan finis | `ADE`, `mulaiAdegan()`, `akhiri()`, `kameraAdegan()`, `lewati()`. Hanya kamera, waktu balapan tidak berubah |
| Balapan | `start()`, `step()`, `contact()`, `finish()` |
| Gambar | Kamera, kemudi mouse, `pose()` |
| Cuaca dan angin | `CUACA` (sebelum Suara), `cuacaJam()` (urutan dari jam dunia, sama untuk semua pemain), `angin()`, `DEBU`, `SALJU`, `sal()` di shader |
| Mode akro | Hanya di kota, pilihan `sv.ak`. 1 = akro: tombol mode stabil dengan manuver curam (`manuver()`, `m.ap` dongak, `m.ab` miring, `m.gb` condong karena gas dan rem, `m.ka` dongak yang diikuti kamera; semuanya lewat `pegas()` supaya tombol keyboard tetap halus) dan salto (`mulaiS()`, `salto()`, `m.sa`). 2 = akro manual ala FPV: `akro()`, `m.q` (arah badan), `akroM()`, `pulih()`. `trik()` untuk keduanya |
| Mesin | `m.kd` (terbang, turun, darat, mati, naik), `mesin()`, `tombolMesin()`, `alasDi()` (permukaan di bawah), `diAir()` |
| Plang cheat | `PLANG` (tiga reklame di kota), `gambarPlang()` menulis isi `CHEAT` menurut alat yang dipakai |
| Peta dengan controller | `petaPad()` (geser dan zum), `bidikPeta()` (A memilih tempat di bidikan), `PV.j`. D-pad untuk daftar |
| Autopilot | `AP`, `rute()` (A* di graf jalan), `kemudiAP()`. Hanya mengisi kemudi di `roam()` |
| Jelajah kota | `roam()`, baterai, tembok, peta |
| Garasi, Controller | Toko, panel, tombol, gamepad |
| Gaya dan kerangka layar | Satu lembar gaya di `<head>`. Pola bersama: `.k` (kartu bergambar), `.tb` (tombol, `.ya` kuning), `.seg`, `.chip`, `.pil`, `.kt`, `.layar`. `data-lapis` di `<html>` menyembunyikan layar yang tertutup |
| Panel terbang | Overlay seperti monitor drone (`#dash`): `gauge()` (baterai, tegangan, sisa waktu dari `m.bo`, turbo), `telemetri()` (tinggi, laju naik), `gambarOsd()` (cakrawala, kompas, pita laju dan tinggi di kanvas `#osd`, tiap bingkai) |
| Pengisi layar | `isi()`, `tulisK()`, `hudRoam()`, `hud()`, `dot()` (penanda peta), `hasil()`, `isiJeda()`, `KD` (daftar tombol) |
| Remote DJI | `RC`, `rcOpen()`, `rcFeed()` (paket DUML), `rcPad()` (menyamar menjadi gamepad untuk `readPad()`) |

Mode game (`mode`): `menu`, `roam` (kota), `count` (hitung mundur), `race`, `end`.

Aturan gambar kota:
- Lapangan Monas digambar rinci dari `KOTA.monas` (jalur, plaza, rumput, pagar tanaman, kolam, patung). Jalurnya tidak masuk graf lalu lintas.
- Isi kota masuk lewat `di(x,z,bahan)` supaya ikut petaknya. Jangan menambah mesh kota langsung ke `S`: ia akan selalu digambar.
- Benda kota tidak bergerak dan ada di grup `DIAM`, posisinya dihitung sekali saja.
- Lapisan tanah digambar berurutan (`URUT`) tanpa kedalaman, jadi ketinggiannya semua 0.
- Lapis kamera 0 ikut dipantulkan jalan, lapis 1 tidak.
- Di shader pakai `uC` untuk posisi kamera. `cameraPosition` tidak diisi three.js untuk `MeshBasicMaterial`.
- Noise permukaan rapat memakai `nsK()`: di HP `uNf` 0, dan noise yang lebih kecil dari piksel dipudarkan supaya jalan yang kena lampu tidak berbintik.
- Tekstur aspal `aspalT` di HP tidak memakai 17.000 bintik kecil; tambalan dan retakan tetap ada.
- `terang(x,z,jari,warna,kuat)` menambah cahaya ke peta cahaya, `titik()` menambah titik lampu.
- Tiang lampu tidak masuk geometri petak: letaknya di `t.lp`, digambar `LAMPUG` lewat `susunLampu()`.
- Rambu hijau memakai satu atlas `rambuT`. Papan nama sudah atlas.
- Petak di atas 150 m memakai `MT.facL`/`facJL`: shader `FACADEJ` tanpa ruang di balik jendela.
- Occlusion: peta cakrawala 256 arah. Sembunyikan hanya bila seluruh benda lebih rendah dan lebih jauh dari gedung penutup. Dilewati di atas 32 m, di dalam gedung, atau di bawah tanah. `droneLiar.tutup = false` mematikannya.
- `alir()` membuang buffer GPU petak yang lebih jauh dari jarak pandang + 90 m, mengunggah paling banyak 2 petak per bingkai. Data tabrakan tetap di memori. Jangan `dispose` geometri pohon: dipakai bersama.
- MSAA kanvas hanya di grafik ringan. Grafik sedang dan tinggi sudah digambar ke `rtM`.
- Rasio piksel: PC `[1.1,1.25,1.6][GQ]`, HP/sentuh `[1.5,2,2][GQ]`, keduanya dibatasi `devicePixelRatio`. Turun otomatis tidak di bawah 0.75 di PC dan 1.25 di HP.
- Turun grafik otomatis disimpan di `sv.gqA`. Pilihan manual `sv.gfx` tidak ditimpa.
- `rintangan.glb` diunduh setelah drone, kendaraan, pohon, dan bangunan siap, atau segera saat balapan dipilih.

Lintasan bertingkat dan rintangan:
- Titik lintasan boleh punya `py` (tinggi dasar) dan `tt` (tinggi langit-langit). `P(s,x,y)` sudah menambahkan `py`, jadi `y` selalu dihitung dari lantai lintasan. Lintasan jalanan tidak memakainya.
- Rintangan `OB`: `{s,x,y,hx,hy}` ditambah `z` (padat, memantul), `f(t)` (bergerak), `g(x,y,t)` (bentuk khusus), `aman(t)` (titik lewat untuk AI), `pecah` (bisa ditembus), `bd` (satu bidang tembok). Waktu `t` adalah waktu balapan supaya sama untuk pemain online.
- `gs(t)` menggeser rintangan sepanjang lintasan (kereta, kuda komidi).
- Lahan tiap tempat ditulis di `TEMPAT` pada `tools/kota.mjs`; cari lahan kosong dengan `--lahan`.
- Stasiun Hantu ada di bawah tanah: `rongga`, `dasar`, dan `buka` di `TMP`. `lantaiKota()` memberi tinggi lantai saat jelajah.
- Nomor `EV` dipakai simpanan dan online, jadi jangan digeser: 0-3 jalanan, 4 duel, 5-9 tempat rintangan, 10-14 jalanan tambahan.
- Di tempat rintangan, gambar, tabrakan jelajah, dan rintangan balapan dibuat dari satu panggilan `dinding()`. Ubah lubangnya di situ saja.
- AI di tempat rintangan memakai `bidik()`. Di jalan ia melihat seluruh adegan terdekat lewat `depanR()`.
- Susunan rintangan jalanan acak tetap per lintasan (`seed`), supaya sama di semua perangkat. `python tests/solo.py jalanan` memeriksa bentuknya cocok dengan tabrakannya dan selalu ada jalan lewat.

Aturan model 3D:
- Bodi, motor, baling-baling, dan baterai adalah model terpisah karena suku cadang bisa diganti. Letaknya di `RANGKA` harus cocok dengan bodi di `tools/drone.py`.
- Bentuk dan warna diatur di skrip Blender, bahan dan kilapnya di `mkDrone()`. Geometri dipakai bersama semua drone, jadi `drop()` hanya membuang bahan.
- Kendaraan harus muat di `hl`, `hw`, `hh` pada `VT` karena itu kotak tabrakannya. Yang jauh dibuat dari fungsi yang sama dengan `KASAR`, `vGeo()` hanya dipakai selama unduhan. Pergantiannya memakai pola titik (`PUDAR`).
- Titik roda ditandai `M.putaran()`, lalu diputar shader memakai atribut `jln` (jarak tempuh).
- Semua `InstancedMesh` yang berbagi satu bahan harus sama-sama punya warna per salinan (`setColorAt`). Kalau tidak, three.js 0.147 membuang warna semuanya.
- Hiasan tempat rintangan (`tools/tempat.py`) tidak punya tabrakan dan tidak boleh masuk jalur: pakai `Tata.bebas()`. Dinding dan rintangannya tetap dari `tempat()`, permukaannya digambar shader `tempat` (`RINCI`) menurut jenis dari warnanya. Warna yang salah tebak didaftarkan di `JNS`. Batas tiap model 60.000 segitiga. Setelah memindahkan `TEMPAT`, periksa geseran `w2` di `RINCI` supaya sambungan tekstur tetap di luar bangunan.
- Pohon punya tiga tingkat: dekat disalin tiap bingkai oleh `susunPohon()`, sedang dan jauh menetap per petak. Shader `pohon0` sampai `pohon2` mengatur batas dan pudarnya.
- Pratinjau tanpa membuka game: `blender -b -P tools/drone.py -- gambar <folder> layangan`.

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
- **Kota** adalah Jakarta Pusat asli dari OpenStreetMap. Kota petak lama sudah diganti, jangan dikembalikan.
- **Hanya yang terlihat yang digambar.** Pertahankan saat menambah isi kota.
- **Kabut bercahaya** tidak dipilih pemilik.
- **Tempat rintangan** ada lima: Gedung Mangkrak, Mal Sepi, Pabrik Tua, Taman Ria Sunyi, Stasiun Hantu. Jendela dan lubang adalah jalurnya, menabrak hanya melambatkan (tanpa nyawa). Rintangan berbahaya (listrik, uap) dan jalur pintas tidak dipilih. Bangunannya fiktif di lahan kosong, jangan dipindah ke gedung asli.
- **Rintangan balapan jalanan harus realistis:** adegan jalan Jakarta yang utuh, dan tiang selalu berderet. Jemuran di tengah jalan, kabel tanpa tiang, dan satu tiang sendirian sudah dibuang.
- **Arena balapan** sudah dipersempit 20%.
- **Tampilan** memakai desain "Kota malam" dari mockup pemilik: huruf Bricolage Grotesque, panel gelap membulat, kuning `--am` untuk yang penting. Ukuran memakai rem (1rem = 10px pada 1440x810 dan 844x390), kecuali tombol sentuh yang tetap px. HP tegak tidak ada di mockup, diturunkan dari gaya yang sama. Panel terbang tidak lagi mengikuti mockup: pemilik memintanya seperti monitor drone asli.
- **Grafik:** nuansa Jakarta, sedikit mendekati realistis, jalan tidak terlalu memantulkan cahaya.
- **Asap** di belakang drone tipis seperti asap, bukan garis padat.
- **Suara drone** memakai motor buatan kode (`mkMotors()`), tiap baling-baling hanya beda tipis. Rekaman ElevenLabs untuk drone sudah dicoba dan tidak dipilih.
- **Online per sesi browser**, tanpa akun atau login.

## Aturan permainan

- Angka uang dalam ribuan rupiah: `sv.uang = 200` berarti Rp200 rb.
- Baterai hanya berkurang di kota. Isi di SPKLU, Rp500 per persen.
- Baterai habis: diderek ke SPKLU terdekat, bayar paling banyak Rp150 rb, baterai menjadi 30%.
- Duel Raja Gelasan terbuka setelah menang satu balapan sendirian.
- Suasana balapan (`SUASANA`): santai, biasa, atau sengit, dipilih acak tiap mulai. `sv.rn` menghitung menang atau kalah beruntun: makin sering menang makin sering sengit. `semangat()` mengatur serangan sesaat tiap lawan. Paksa lewat konsol dengan `droneLiar.suasana = 2` (`null` untuk acak). Tidak berlaku di balapan bareng.
- Tempat rintangan punya dua cara main: lawan 3 drone, dan lawan waktu (`lw`) dengan medali. Hadiah medali penuh hanya saat naik tingkat, mengulang dapat seperempatnya.
- Batas tinggi terbang di kota tergantung jenis drone (`ceil`).
- Suku cadang dan jenis drone memengaruhi kecepatan, tarikan, kelincahan, turbo, dan baterai.
- Teleport: Rp10 rb + Rp2 rb per 100 m (`tarif()`). Autopilot gratis, tetapi baterai berkurang.
- Angin mendorong drone hanya di kota dan mulai terasa di atas 15 m. `ang` di `SHOP` mengatur ketahanannya. Di balapan, cuaca cuma tampilan.
- Mode Stabil adalah bawaan. Tujuan Akro menurut pemilik adalah manuver: belok curam, naik dan turun curam. W tetap maju dan S mundur. Flip otomatis saat naik atau turun ditahan sudah dicoba dan tidak dipilih. Akro yang harus dimiringkan sendiri terlalu sulit baginya, jadi dipindah ke Akro manual. Akro pilihan pemain, dan triknya hanya mengisi turbo, tidak memberi uang.
- Mesin hanya bisa mati setelah mendarat. Saat mati, baterai tidak berkurang dan tetap bisa diisi di SPKLU.
- Satu titik bebas (`TITIKM`, tersimpan di `sv.tt`, `sv.ttx`, `sv.ttz`). Bukan bagian dari `POI`.
- Cheat (`CHEAT`) hanya diterima saat Jeda. `NITRO` tidak berlaku di balapan bareng dan waktunya tidak masuk rekor (`pakaiN`).

## Online

Server hanya meneruskan keadaan antar pemain dalam satu ruang. Yang disimpan ke disk hanya statistik kunjungan (`data/statistik.json`, tidak masuk git).

| Arah | Pesan |
|---|---|
| Klien ke server | `{k:'hi',sid,vid,room}` sekali di awal, lalu `{k:'p',p}` untuk perubahan dan `{k:'st',m,b}` untuk statistik |
| Server ke klien | `{k:'all',me,peers}`, `{k:'u',peer,p}`, `{k:'bye',peer}` |

- `p` hanya boleh berisi `look`, `q`, dan `rc`. Nilai `null` menghapus kunci.
  - `look`: nama dan tampilan drone.
  - `q`: `[1,X,y,Z,yaw,v,turbo,vx,detak,angguk,miring,mesin]` di kota, `[2,p,y,x,0,v,turbo,vx,detak]` saat balapan, `[3,waktu,...]` setelah finis.
  - `rc`: koordinasi balapan antara tuan rumah dan peserta.
- `sid` adalah kode acak per tab dan bersifat rahasia. Pemain lain hanya melihat hasil hash-nya. Jangan pernah mengirim `sid` ke pemain lain.
- Data dari pemain lain tidak dipercaya: nama lewat `cleanN()` dan angka diperiksa di `onPeers()`. Pertahankan ini.
- Batas server: pesan 4 KB, 40 pesan per detik, 16 pemain per ruang, 200 pemain total.
- Pemain yang menutup tab langsung hilang. Tanpa kabar 5 detik, drone disembunyikan dan muncul lagi kalau ia kembali.
- Ruang ditentukan oleh alamat: tanpa hash berarti ruang umum, `#ruang-kode` berarti ruang pribadi.

### Statistik pengunjung

- Halaman `/visitors` sengaja publik dan tanpa rincian perangkat, atas permintaan pemilik.
- `vid` adalah kode acak tetap di `localStorage` (`drone-liar-kunjungan`). Server hanya menyimpan hash-nya, paling lama 31 hari, dan tidak pernah mengirimnya ke siapa pun. Nama, alamat IP, dan lokasi tidak disimpan.
- Satu kunjungan = satu browser; kembali dalam 30 menit masih kunjungan yang sama. Hari dan jam memakai WIB.
- `st.m`: 0 menu, jeda, atau 3 menit tanpa masukan; 1 kota; 2 balapan. Waktu hanya dihitung selama klien masih mengirim kabar. `b` = nomor `EV` balapan yang baru dimulai.
- `STATISTIK` mengatur letak berkasnya, `mati` berarti di memori saja. Semua uji memakai `mati` supaya data pemilik tidak tercemar.
- Nama balapan di `visitors.html` (`NAMA`) harus sama dengan `EV`.

## Menguji lewat konsol

`window.droneLiar` membuka isi game:

```js
droneLiar.manual = true          // hentikan putaran game
droneLiar.paksaAdegan = true     // adegan tetap diputar walau manual
droneLiar.setGQ(0)               // grafik ringan
droneLiar.tutup = false          // matikan occlusion
droneLiar.toCity(100, -640, 0)   // pindah ke kota (lapangan Monas)
droneLiar.start(droneLiar.EV[1]) // mulai balapan
droneLiar.me.auto = true         // drone pemain jalan sendiri
droneLiar.hujan = 1              // gerimis sekarang, 0 untuk berhenti
droneLiar.sim(1/60)              // maju satu langkah
droneLiar.draw(1/60)             // gambar satu bingkai
```

## Status

Sudah lolos uji otomatis: peta, tabrakan, semua balapan, lalu lintas, gambar, cuaca, tampilan, remote tiruan, dan online dengan tiga pemain di satu komputer. FPS di HP asli belum diukur.

Belum pernah diuji: HP sungguhan, controller sungguhan, remote DJI sungguhan, dan main lewat internet.

Keterbatasan yang diketahui:
- Tinggi sebagian besar bangunan ditebak dari luas dan jenisnya. Hanya sekitar 550 dari 7.624 yang tercatat di OpenStreetMap.
- Lalu lintas dan KRL dihitung di browser masing-masing, jadi berbeda antar pemain.
- Tulisan "© OpenStreetMap contributors" wajib tetap terlihat karena lisensi ODbL.
- Waktu balapan dihitung di browser pemain, jadi belum tahan kecurangan.
- Uang dan drone tersimpan di `localStorage` (`drone-liar`, `drone-liar-nama`). Kunci dan `window.droneLiar` sengaja memakai nama lama supaya simpanan pemain dan skrip uji tetap jalan. Ganti browser atau alamat berarti mulai dari awal.
- Huruf diambil dari Google Fonts. Tanpa internet, game memakai huruf bawaan.
- Ada versi lain game ini sebagai artifact di Claude yang online-nya memakai akun Claude. Perubahan di sini tidak otomatis masuk ke sana.

Berikutnya: memasang di hosting pemilik. Jenis hostingnya belum disebutkan, jadi tanyakan dulu.