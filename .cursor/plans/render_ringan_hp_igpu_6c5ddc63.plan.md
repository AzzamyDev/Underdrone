---
name: Render ringan HP iGPU
overview: Naikkan FPS di HP dan laptop tanpa GPU khusus, tampilan tetap sama. Ukur dulu, lalu kurangi piksel mahal yang tertutup, tambah occlusion, perhalus frustum, dan stream buffer GPU per petak.
todos:
    - id: ukur
      content: Buat tests/kinerja.py, catat acuan waktu, segitiga, panggilan, memori, dan tangkapan layar
      status: completed
    - id: piksel
      content: Depth prepass fasad, MSAA kanvas, dan simpan tingkat grafik otomatis
      status: completed
    - id: frustum
      content: Subpetak 125 m dengan Box3 dan uji arah untuk siluet jauh
      status: completed
    - id: occlusion
      content: Peta cakrawala CPU dan uji gambar dengan/tanpa occlusion
      status: completed
    - id: aset
      content: Instancing tiang lampu, atlas rambu, varian fasad jauh
      status: completed
    - id: streaming
      content: Lepas dan unggah buffer GPU per petak, tunda rintangan.glb
      status: completed
    - id: periksa
      content: Ukur ulang, jalankan semua uji terkait, perbarui AGENTS.md
      status: completed
isProject: false
---

# Render ringan untuk HP dan laptop tanpa GPU

## Temuan

- Dugaan utama: beban piksel, bukan cuma segitiga. Shader `FACADE` berat, dan gedung tertutup tetap bisa dihitung karena urutan gambar per bahan dan per petak. Belum diukur, jadi tahap 1 membuktikannya.
- PC selalu mulai di grafik tertinggi (`GQ=2`: MSAA 4x, pantulan, bloom), termasuk iGPU. Turunnya bertahap tiap sekitar 70 bingkai lambat, hanya bila di bawah sekitar 36 FPS, dan diulang setiap game dibuka.
- Kanvas memakai `antialias:true` walau grafik sedang/tinggi digambar ke `rtM` dulu, jadi MSAA kanvas itu mubazir.
- Belum ada occlusion. Petak 250 m kasar. `facJ`/`solidJ` selalu `visible` se-kota.

## Tahap (semua di [public/index.html](public/index.html), kecuali disebut lain)

**1. Ukur dulu**

- Buat `tests/kinerja.py`: 5 lokasi x 4 arah seperti `gambar()` di [tests/solo.py](tests/solo.py), ditambah satu balapan dan satu posisi terbang tinggi, pada `GQ` 0, 1, 2.
- Catat ms per bingkai (dipaksa selesai dengan `readPixels`), segitiga, panggilan gambar, dan memori geometri. Simpan tangkapan layar acuan.
- Uji beban piksel: resolusi dikecilkan. Kalau waktu ikut turun jauh, tahap 2 terbukti prioritas.

**2. Kurangi beban piksel**

- Depth prepass untuk `fac`/`facJ`: tulis kedalaman dulu dengan bahan polos, lalu `FACADE` hanya jalan di piksel yang terlihat. Hasil gambar sama. Dipertahankan hanya di tingkat grafik yang terbukti lebih cepat, karena titik sudut diproses dua kali.
- Matikan MSAA kanvas saat mulai di `GQ` 1 atau 2.
- Simpan tingkat grafik hasil deteksi otomatis, supaya pembukaan berikutnya langsung lancar. Pilihan manual pemain tidak disentuh.

**3. Frustum lebih rapat**

- Pecah `fac` dan `solid` menjadi subpetak 125 m, uji dengan `Box3` asli, bukan bola. Lapisan tanah tetap 250 m supaya panggilan gambar tidak melonjak.
- Beri `facJ`/`solidJ` uji arah di `saring()`; siluet jauh yang masuk layar tetap tampil.

**4. Occlusion di CPU**

- Peta cakrawala: layar dibagi sekitar 256 arah. Gedung dekat (`t.b`, denah dan `H` sudah ada) mengisi sudut tertinggi yang ditutupnya; subpetak di belakangnya disembunyikan hanya bila seluruhnya lebih rendah.
- Dipilih daripada occlusion query GPU: tidak telat satu bingkai, jadi benda tidak muncul mendadak.
- Penutup hanya gedung padat dari tanah (`y0=0`, bukan `j=6`). Dilewati saat kamera di dalam gedung atau bawah tanah.
- Berlaku juga untuk pohon, perabot, dan mobil. Untung terbesar saat terbang rendah, kecil saat terbang tinggi.

**5. Aset**

- Instancing tiang lampu jalan, yang sekarang disalin penuh ke geometri tiap petak.
- Atlas untuk rambu hijau (`KOTA.rambu`), yang sekarang satu tekstur per rambu. Papan nama sudah atlas.
- LOD gedung: petak di atas 150 m memakai varian `FACADE` tanpa cabang ruangan dalam jendela, yang memang sudah tidak tampil di jarak itu.

**6. Streaming**

- Buffer GPU petak dilepas dengan `geometry.dispose()` saat jauh dari jarak pandang, diunggah lagi sebelum terlihat, paling banyak 1-2 petak per bingkai dan mendahulukan arah terbang.
- Data tabrakan dan peta tetap di memori, jadi mekanik dan online tidak berubah.
- `rintangan.glb` baru diunduh setelah aset kota siap, atau segera saat balapan dipilih.

## Tidak dikerjakan

- Tidak menaikkan three.js, tidak mengubah `kota.js`, jarak pandang, atau server.
- Data kota per petak dari server: hanya mempercepat muat awal, bukan FPS.
- Mengganti noise shader dengan tekstur: bisa menghemat, tetapi pola dinding dan jalan berubah. Ditawarkan terpisah kalau hasil masih kurang.

## Pemeriksaan

- Tiap tahap diukur ulang terhadap acuan. Yang tidak menambah FPS dibatalkan.
- Bandingkan gambar sebelum dan sesudah, termasuk pantulan. Khusus occlusion: gambar dengan dan tanpa occlusion harus sama di banyak posisi dan ketinggian.
- Jalankan `solo.py`, `peta.py`, `cuaca.py`, `tampilan.py`, `online.py`. Batas 520 panggilan gambar tetap berlaku.
- Perbarui `AGENTS.md`.
- FPS di HP asli perlu dicek pemilik; uji di komputer ini tidak bisa mewakilinya.
