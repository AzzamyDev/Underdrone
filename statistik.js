'use strict';
/* Statistik pengunjung untuk halaman /visitors. Yang disimpan hanya angka per hari dan kode acak pengunjung yang sudah diacak ulang (hash).
   Nama, alamat IP, dan lokasi tidak pernah disimpan. Hari dan jam memakai WIB.
   Satu kunjungan = satu browser. Kembali dalam 30 menit, memuat ulang, atau membuka tab kedua tetap dihitung kunjungan yang sama. */
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const JEDA = 30 * 60e3;       // jeda sampai dianggap kunjungan baru
const DIAM = 6000;            // tanpa kabar selama ini, waktunya tidak dihitung sebagai bermain
const HARI_KODE = 31;         // kode pengunjung dibuang setelah sekian hari, angkanya tetap
const MAKS_KODE = 20000;      // kode pengunjung per hari
const HARI = 864e5, tgl = t => new Date(t + 7 * 36e5).toISOString().slice(0, 10), jamWib = t => new Date(t + 7 * 36e5).getUTCHours();
const angka = v => Number.isFinite(v) && v > 0 ? v : 0;

module.exports = berkas => {
  let D = { v: 1, garam: crypto.randomBytes(16).toString('hex'), mulai: tgl(Date.now()), hari: {} }, sesi = new Map(), kotor = false, menulis = false, hangat = null;
  if (berkas && fs.existsSync(berkas)) {
    try {
      const o = JSON.parse(fs.readFileSync(berkas, 'utf8')); if (o.v !== 1 || !o.garam || !o.hari) throw new Error('isi tidak dikenal');
      D = { v: 1, garam: o.garam, mulai: o.mulai, hari: {} }; sesi = new Map(o.sesi || []);
      for (const [t, h] of Object.entries(o.hari)) D.hari[t] = { k: angka(h.k), u: angka(h.u), id: new Set(h.id || []), kota: angka(h.kota), balap: angka(h.balap), jam: Array.from({ length: 24 }, (_, i) => angka(h.jam && h.jam[i])), puncak: angka(h.puncak), b: h.b || {} };
    } catch (e) { const ke = berkas + '.rusak-' + Date.now(); fs.renameSync(berkas, ke); console.error(`Statistik tidak terbaca (${e.message}). Berkas lama dipindah ke ${ke}, hitungan dimulai dari nol.`); }
  }
  const hari = t => D.hari[tgl(t)] ||= { k: 0, u: 0, id: new Set(), kota: 0, balap: 0, jam: Array(24).fill(0), puncak: 0, b: {} };
  const isi = () => { const kini = Date.now(), batas = tgl(kini - HARI_KODE * HARI); for (const t in D.hari) if (t < batas) D.hari[t].id.clear(); for (const [k, t] of sesi) if (kini - t > JEDA) sesi.delete(k); return JSON.stringify({ ...D, hari: Object.fromEntries(Object.entries(D.hari).map(([t, h]) => [t, { ...h, kota: Math.round(h.kota), balap: Math.round(h.balap), id: [...h.id] }])), sesi: [...sesi] }); };
  const tmp = berkas + '.baru', gagal = e => { if (!gagal.sudah) { gagal.sudah = true; console.error(`Statistik tidak bisa disimpan ke ${berkas}: ${e.message}`); } kotor = true; };
  /* ditulis ke berkas sementara lalu diganti namanya, jadi berkas lama tetap utuh kalau server mati di tengah jalan */
  const simpan = async () => { if (!berkas || !kotor || menulis) return; menulis = true; kotor = false; try { await fs.promises.mkdir(path.dirname(berkas), { recursive: true }); await fs.promises.writeFile(tmp, isi()); await fs.promises.rename(tmp, berkas); gagal.sudah = false; } catch (e) { gagal(e); } menulis = false; };
  const tutup = () => { if (!berkas || !kotor) return; try { fs.mkdirSync(path.dirname(berkas), { recursive: true }); fs.writeFileSync(tmp, isi()); fs.renameSync(tmp, berkas); kotor = false; } catch (e) { gagal(e); } };
  if (berkas) { setInterval(simpan, 20000).unref(); process.on('exit', tutup); for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(s, () => process.exit(0)); }

  /* c: sambungan pemain. c.st = {id, m: 0 menu atau diam, 1 kota, 2 balapan, at, bl: balapan terakhir dihitung} */
  const detak = c => { const s = c.st; if (!s) return; const t = Date.now(), d = t - s.at; s.at = t; sesi.set(s.id, t); if (s.m && d <= DIAM) { hari(t)[s.m === 1 ? 'kota' : 'balap'] += d / 1000; kotor = true; } };
  return {
    detak, tutup,
    hadir(c, vid) {
      const t = Date.now(), id = crypto.createHash('sha256').update(D.garam + vid).digest('hex').slice(0, 12), h = hari(t), baru = !(t - sesi.get(id) < JEDA);
      if (baru) { h.k++; h.jam[jamWib(t)]++; } if (!h.id.has(id) && h.id.size < MAKS_KODE) { h.id.add(id); h.u++; }
      c.st = { id, m: 0, at: t, bl: 0 }; sesi.set(id, t); kotor = true; hangat = null;
    },
    ramai(n) { const h = hari(Date.now()); if (n > h.puncak) { h.puncak = n; kotor = true; } },
    keadaan(c, m, b) {
      if (!c.st || ![0, 1, 2].includes(m)) return; detak(c); c.st.m = m;
      if (m === 2 && Number.isInteger(b) && b >= 0 && b < 64 && Date.now() - c.st.bl > 3000) { c.st.bl = Date.now(); const h = hari(c.st.bl); h.b[b] = (h.b[b] || 0) + 1; kotor = true; }
    },
    /* semua angka untuk halaman, tanpa kode pengunjung. pemain: daftar sambungan yang sedang online */
    ringkas(pemain) {
      const kini = Date.now(); if (hangat && kini - hangat.at < 2000) return hangat.teks;
      const kosong = { k: 0, u: 0, id: new Set(), kota: 0, balap: 0, jam: [], puncak: 0, b: {} }, T = Array.from({ length: 30 }, (_, i) => tgl(kini - (29 - i) * HARI)), H = T.map(t => D.hari[t] || kosong), on = [0, 0, 0]; for (const c of pemain) on[c.st ? c.st.m : 0]++;
      const rentang = n => { const L = H.slice(-n), S = new Set(); for (const h of L) for (const i of h.id) S.add(i); return { k: L.reduce((s, h) => s + h.k, 0), u: S.size, main: Math.round(L.reduce((s, h) => s + h.kota + h.balap, 0)) }; }, b = {}; for (const h of H) for (const i in h.b) b[i] = (b[i] || 0) + h.b[i]; const A = Object.values(D.hari);
      const o = { waktu: kini, mulai: D.mulai, online: { total: on[0] + on[1] + on[2], menu: on[0], kota: on[1], balap: on[2], puncak: H[29].puncak }, hari: rentang(1), kemarin: H[28].k, minggu: rentang(7), bulan: rentang(30), semua: { k: A.reduce((s, h) => s + h.k, 0), main: Math.round(A.reduce((s, h) => s + h.kota + h.balap, 0)) },
        harian: H.map((h, i) => ({ t: T[i], k: h.k, u: h.u, kota: Math.round(h.kota), balap: Math.round(h.balap) })), jam: Array.from({ length: 24 }, (_, j) => H.reduce((s, h) => s + (h.jam[j] || 0), 0)), balapan: Object.entries(b).map(([i, n]) => [+i, n]).sort((a, c) => c[1] - a[1]) };
      hangat = { at: kini, teks: JSON.stringify(o) }; return hangat.teks;
    }
  };
};
