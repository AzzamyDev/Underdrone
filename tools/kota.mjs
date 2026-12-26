/* Membuat public/kota.js dari OpenStreetMap: kawasan Monas sampai Bundaran HI, Jakarta Pusat.
     node tools/kota.mjs            pakai data tersimpan di tools/.osm/, ambil kalau belum ada
     node tools/kota.mjs --segar    ambil ulang dari OpenStreetMap
   Data peta (c) OpenStreetMap contributors, lisensi ODbL: https://www.openstreetmap.org/copyright
   Satuan: meter. x ke timur, z ke selatan, titik nol di tengah kawasan. Disimpan sebagai desimeter bulat (lintasan: sentimeter). */
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
import { fileURLToPath } from 'url';

const AKAR = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), SIMPAN = path.join(AKAR, 'tools', '.osm');
const LAT0 = -6.18325, LON0 = 106.8255, KX = 111320 * Math.cos(LAT0 * Math.PI / 180), KZ = 110574;
const KOTAK = [-6.1995, 106.8160, -6.1670, 106.8350];                 // selatan, barat, utara, timur
const BATAS = { x0: -1050, x1: 1050, z0: -1795, z1: 1795 };            // isi peta
const TERBANG = { x0: -960, x1: 960, z0: -1700, z1: 1700 };            // batas terbang

/* ---------- ambil data ---------- */
const KUERI = {
  bangunan: 'way["building"];relation["building"]["type"="multipolygon"];',
  jalan: 'way["highway"~"^(primary|secondary|tertiary|unclassified|residential|living_street|busway|primary_link|secondary_link|tertiary_link|pedestrian)$"];',
  lain: 'way["natural"~"^(water|tree_row|wood)$"];relation["natural"="water"];way["waterway"~"^(river|canal|stream)$"];way["leisure"~"^(park|garden|pitch)$"];relation["leisure"="park"];way["railway"="rail"];way["landuse"~"^(grass|recreation_ground)$"];node["highway"="traffic_signals"];node["natural"="tree"];node["historic"];way["historic"];node["tourism"="artwork"];way["amenity"~"^(parking|fountain|fuel)$"];',
  monas: 'way["highway"~"^(footway|path|service|steps|pedestrian|cycleway|track)$"];way["area:highway"];way["place"="square"];way["man_made"];way["barrier"~"^(fence|wall|hedge)$"];way["leisure"];way["amenity"];way["landuse"];way["natural"];way["tourism"];way["surface"]["area"="yes"];relation["highway"];relation["leisure"];relation["landuse"];relation["natural"];node["historic"];node["tourism"="artwork"];way["historic"];'
};
const KOTAK_MONAS = [-6.1835, 106.8215, -6.1690, 106.8315];           // Medan Merdeka, diambil lebih rinci
const SERVER = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'];
async function ambil(nama, segar) {
  const berkas = path.join(SIMPAN, nama + '.json');
  if (!segar && fs.existsSync(berkas)) return JSON.parse(fs.readFileSync(berkas, 'utf8')).elements;
  for (let k = 0; k < 6; k++) {
    try {
      const r = await fetch(SERVER[k % 2], { method: 'POST', headers: { Accept: 'application/json', 'User-Agent': 'osm-game-map/1.0', 'Content-Type': 'application/x-www-form-urlencoded' },
        body: 'data=' + encodeURIComponent(`[out:json][timeout:60][bbox:${nama === 'monas' ? KOTAK_MONAS : KOTAK}];(${KUERI[nama]});out body geom qt;`), signal: AbortSignal.timeout(70000) });
      const teks = await r.text(), j = JSON.parse(teks); if (j.remark) throw new Error(j.remark);
      fs.mkdirSync(SIMPAN, { recursive: true }); fs.writeFileSync(berkas, teks); return j.elements;
    } catch (e) { console.log(`  ${nama}: ${String(e).slice(0, 80)}, coba lagi`); await new Promise(r => setTimeout(r, 3000)); }
  }
  throw new Error('OpenStreetMap tidak bisa dihubungi: ' + nama);
}

/* ---------- geometri ---------- */
const titik = p => [(p.lon - LON0) * KX, -(p.lat - LAT0) * KZ], jarak = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const luas = r => { let s = 0; for (let i = 0; i < r.length; i++) { const a = r[i], b = r[(i + 1) % r.length]; s += a[0] * b[1] - b[0] * a[1]; } return s / 2; };
const tengah = r => { let x = 0, z = 0; for (const p of r) { x += p[0]; z += p[1]; } return [x / r.length, z / r.length]; };
const keRuas = (p, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], l = dx * dx + dz * dz, t = l ? Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / l)) : 0; return [Math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz), t]; };
const diDalam = (p, r) => { let d = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > p[1] !== r[j][1] > p[1] && p[0] < (r[j][0] - r[i][0]) * (p[1] - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) d = !d; return d; };
const potong = (a, b, c, d) => { const f = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return f(a, b, c) * f(a, b, d) < 0 && f(c, d, a) * f(c, d, b) < 0; };
const kePoli = (p, r) => { if (diDalam(p, r)) return 0; let m = 1e9; for (let i = 0; i < r.length; i++) m = Math.min(m, keRuas(p, r[i], r[(i + 1) % r.length])[0]); return m; };
const poliTemu = (a, b) => { if (diDalam(a[0], b) || diDalam(b[0], a) || a.some(p => diDalam(p, b)) || b.some(p => diDalam(p, a))) return true; for (let i = 0; i < a.length; i++) for (let j = 0; j < b.length; j++) if (potong(a[i], a[(i + 1) % a.length], b[j], b[(j + 1) % b.length])) return true; return false; };
function sederhana(g, tol) { /* Douglas-Peucker */
  if (g.length < 3) return g; let m = 0, k = 0; for (let i = 1; i < g.length - 1; i++) { const d = keRuas(g[i], g[0], g[g.length - 1])[0]; if (d > m) { m = d; k = i; } }
  return m <= tol ? [g[0], g[g.length - 1]] : [...sederhana(g.slice(0, k + 1), tol).slice(0, -1), ...sederhana(g.slice(k), tol)];
}
function cincin(g, tol) { /* poligon tertutup: rapikan, searah jarum jam dilihat dari atas */
  let r = g.slice(); if (r.length > 1 && jarak(r[0], r[r.length - 1]) < .05) r.pop(); if (r.length < 3) return null;
  let k = 1; for (let i = 2; i < r.length; i++) if (jarak(r[0], r[i]) > jarak(r[0], r[k])) k = i;
  r = [...sederhana(r.slice(0, k + 1), tol).slice(0, -1), ...sederhana([...r.slice(k), r[0]], tol).slice(0, -1)]; if (r.length < 3) return null;
  if (luas(r) < 0) r.reverse(); return r;
}
const silang = r => { for (let i = 0; i < r.length; i++) for (let j = i + 2; j < r.length; j++) if (!(i === 0 && j === r.length - 1) && potong(r[i], r[i + 1], r[j], r[(j + 1) % r.length])) return true; return false; };
function kotakMiring(r) { /* persegi panjang terkecil yang memuat r */
  let best = null; for (let i = 0; i < r.length; i++) { const b = r[(i + 1) % r.length], l = jarak(r[i], b); if (l < .3) continue; const u = [(b[0] - r[i][0]) / l, (b[1] - r[i][1]) / l]; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9;
    for (const p of r) { const s = p[0] * u[0] + p[1] * u[1], t = -p[0] * u[1] + p[1] * u[0]; a0 = Math.min(a0, s); a1 = Math.max(a1, s); b0 = Math.min(b0, t); b1 = Math.max(b1, t); }
    const A = (a1 - a0) * (b1 - b0); if (!best || A < best.A) best = { A, r: [[a0, b0], [a1, b0], [a1, b1], [a0, b1]].map(([s, t]) => [s * u[0] - t * u[1], s * u[1] + t * u[0]]) }; }
  if (best && luas(best.r) < 0) best.r.reverse(); return best;
}
const telusur = (g, jeda, awal, f) => { let s = awal; for (let i = 0; i < g.length - 1; i++) { const l = jarak(g[i], g[i + 1]); if (!l) continue; const t = [(g[i + 1][0] - g[i][0]) / l, (g[i + 1][1] - g[i][1]) / l]; while (s < l) { f([g[i][0] + t[0] * s, g[i][1] + t[1] * s], t); s += jeda; } s -= l; } };
class Kisi { /* pencarian tetangga */
  constructor(c) { this.c = c; this.m = new Map(); }
  tambah(o, x0, z0, x1, z1) { for (let i = Math.floor(x0 / this.c); i <= Math.floor(x1 / this.c); i++) for (let j = Math.floor(z0 / this.c); j <= Math.floor(z1 / this.c); j++) { const k = i * 8192 + j; let l = this.m.get(k); l || this.m.set(k, l = []); l.push(o); } }
  cari(x, z, r) { const s = new Set(); for (let i = Math.floor((x - r) / this.c); i <= Math.floor((x + r) / this.c); i++) for (let j = Math.floor((z - r) / this.c); j <= Math.floor((z + r) / this.c); j++) for (const o of this.m.get(i * 8192 + j) || []) s.add(o); return s; }
}
const kotakDari = (g, t = 0) => [Math.min(...g.map(p => p[0])) - t, Math.min(...g.map(p => p[1])) - t, Math.max(...g.map(p => p[0])) + t, Math.max(...g.map(p => p[1])) + t];
/* acak tetap dari id supaya hasil selalu sama */
const acak = (id, k = 0) => { let h = (id ^ (k * 0x9e3779b9)) >>> 0; h = Math.imul(h ^ h >>> 16, 0x45d9f3b); h = Math.imul(h ^ h >>> 16, 0x45d9f3b); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
const angka = s => { const v = parseFloat(String(s ?? '').replace(',', '.')); return Number.isFinite(v) ? v : 0; };

/* ---------- mulai ---------- */
const segar = process.argv.includes('--segar');
const [mB, mJ, mL] = [await ambil('bangunan', segar), await ambil('jalan', segar), await ambil('lain', segar)];
const muat = p => p[0] > BATAS.x0 && p[0] < BATAS.x1 && p[1] > BATAS.z0 && p[1] < BATAS.z1;

/* jalan: graf simpul dan ruas */
const LEBAR = { primary: 3, secondary: 2, tertiary: 2, primary_link: 1, secondary_link: 1, tertiary_link: 1, busway: 1 }, KELAS = ['primary', 'secondary', 'tertiary', 'residential', 'living_street', 'busway', 'pedestrian'];
const kelas = h => { const k = h.replace('_link', '').replace('unclassified', 'residential'); return KELAS.indexOf(k); };
const JL = []; for (const e of mJ) { const t = e.tags, h = t.highway; if (t.tunnel === 'yes' || t.area === 'yes' || !e.geometry) continue; const satu = t.oneway === 'yes' || !!t.junction, l = angka(t.lanes) || (LEBAR[h] || 2) * (satu || !LEBAR[h] ? 1 : 2);
  const w = h === 'busway' ? 1.9 : h === 'living_street' ? 1.7 : h === 'pedestrian' ? 2.6 : /residential|unclassified/.test(h) ? Math.max(2.6, l * 1.45) : Math.max(2.4, l * 1.62);
  JL.push({ id: e.id, k: kelas(h), satu, balik: t.oneway === '-1', l, w, n: t.name || '', link: /_link/.test(h), g: e.geometry.map(titik), v: e.nodes }); }

/* bangunan */
const TINGGI = { 'Grand Indonesia Shopping Town': 38, 'Kantor Pos Besar': 14, 'Metro Tanah Abang': 30, 'Hotel Sari Pacific Jakarta': 62, 'PT. Pertamina (Persero)': 70, 'Istana Negara': 11, 'Istana Merdeka': 13, 'Badan Pertanahan Nasional': 24, 'KOSTRAD': 16, 'BSI Tower': 118, 'BPPT II': 88, 'MNC Plaza': 80, 'Gedung Kesenian Jakarta': 13, 'Mövenpick Hotel Jakarta City Centre': 95,
  'Museum Nasional Indonesia': 14, 'Kementerian Pertahanan Republik Indonesia': 22, 'Hotel Aryaduta': 50, 'Gedung Garuda': 34, 'Pos Bloc Jakarta': 12, 'Perpustakaan Nasional Republik Indonesia': 126, 'GPIB Immanuel': 16, 'Hotel Mercure Sabang': 60, 'Stasiun Gambir': 8, 'Stasiun Gondangdia': 8, 'Stasiun Juanda': 8, 'Sarinah': 26, 'Grand Indonesia Sky Bridge': 26 };
/* dibuat dengan tangan di dalam game */
const KHUSUS = new Set([1159084257]);
/* kaki landmark: badan rendahnya dari peta, kubah dan menaranya dibuat di dalam game. 7 = dinding polos */
const KHAS = { 9627236: [13, 7], 97196698: [15, 3], 28703056: [11, 7] };
let B = []; const buang = { kecil: 0, luar: 0, dalam: 0 };
for (const e of mB) { const t = e.tags || {}; if (KHUSUS.has(e.id) || t['building:part'] && !t.building) continue;
  const bagian = e.type === 'relation' ? gabung(e.members.filter(m => m.role !== 'inner' && m.geometry).map(m => m.geometry.map(titik))) : [e.geometry.map(titik)];
  for (const g of bagian) { let r = cincin(g, .35); if (!r) { buang.kecil++; continue; } const c = tengah(r); if (!muat(c)) { buang.luar++; continue; } let A = luas(r); if (A < 14) { buang.kecil++; continue; }
    const q = kotakMiring(r); if (A < 700 && A / q.A > .84 || silang(r)) { r = q.r; A = q.A; } B.push({ id: e.id, t, n: t.name || '', r, A, c, rel: e.type === 'relation' }); } }
function gabung(L) { /* sambung potongan garis tepi menjadi cincin */
  const out = []; L = L.map(l => l.slice()); while (L.length) { let g = L.pop(), ubah = true; while (jarak(g[0], g[g.length - 1]) > .1 && ubah) { ubah = false; for (let i = 0; i < L.length; i++) { const l = L[i], u = g[g.length - 1]; if (jarak(l[0], u) < .1) g.push(...l.slice(1)); else if (jarak(l[l.length - 1], u) < .1) g.push(...l.reverse().slice(1)); else continue; L.splice(i, 1); ubah = true; break; } } out.push(g); } return out; }
const kB = new Kisi(30), pasangB = () => { kB.m.clear(); for (const b of B) { b.k = kotakDari(b.r); kB.tambah(b, ...b.k); } };
const kJ = new Kisi(40); for (const j of JL) for (let i = 0; i < j.g.length - 1; i++) { const a = j.g[i], b = j.g[i + 1]; kJ.tambah({ j, a, b }, Math.min(a[0], b[0]) - j.w, Math.min(a[1], b[1]) - j.w, Math.max(a[0], b[0]) + j.w, Math.max(a[1], b[1]) + j.w); }
const jalanDekat = (p, r, f = () => true) => { let m = r, o = null; for (const s of kJ.cari(p[0], p[1], r)) if (f(s.j)) { const [d, t] = keRuas(p, s.a, s.b); if (d - s.j.w < m) { m = d - s.j.w; o = { ...s, d, t }; } } return o && { ...o, tepi: m }; };

/* tinggi dan jenis bangunan: 0 beton, 1 rumah, 2 kantor kaca, 3 bata lama, 4 menara baru, 5 ruko, 6 atap terbuka */
for (const b of B) { const t = b.t, u = acak(b.id), v = acak(b.id, 1), lt = angka(String(t['building:levels'] || '').split(';')[0]), jenis = t.building; let H = angka(t.height) || (lt ? lt * (lt > 12 ? 3.75 : 3.6) + .8 : 0) || TINGGI[b.n] || 0; b.asli = !!H; b.y0 = 0;
  const besar = jalanDekat(b.c, 45, j => j.k <= 2), utama = jalanDekat(b.c, 60, j => j.k <= 1);
  if (!H) { if (/roof|carport|shed|kiosk|hut|guardhouse|toilets|service/.test(jenis) || /^(Halte|Pos |Gardu|Pompa)/.test(b.n)) H = 3.4 + u; else if (jenis === 'mosque' || t.amenity === 'place_of_worship') H = 7 + 4 * u; else if (/school|kindergarten/.test(jenis) || t.amenity === 'school') H = 7.5 + 3.6 * Math.floor(u * 2.4); else if (/government|public|hospital|university/.test(jenis)) H = 11 + 3.6 * Math.floor(u * 5);
    else if (b.A < 90) H = v < .55 ? 3.4 + u : 6.4 + u * 1.2; else if (b.A < 220) H = v < .3 ? 4 + u : v < .85 ? 6.6 + u * 1.4 : 10 + u; else if (b.A < 600) H = besar ? 9 + 3.6 * Math.floor(u * 4) : 6.5 + 3.6 * Math.floor(u * 2.2); else if (b.A < 1800) H = utama ? 16 + 3.7 * Math.floor(u * 9) : 8 + 3.6 * Math.floor(u * 3.2); else H = utama ? 14 + 3.7 * Math.floor(u * 6) : 9 + 3.6 * Math.floor(u * 2); }
  b.H = H; b.j = /roof|carport/.test(jenis) || /^Halte/.test(b.n) ? 6 : H > 95 ? 4 : H > 34 ? (v < .62 ? 2 : v < .8 ? 4 : 0) : H > 17 ? (v < .4 ? 2 : 0) : jenis === 'mosque' ? 0 : b.A < 260 && !(besar && besar.tepi < 14) ? 1 : b.A < 700 && besar && besar.tepi < 16 ? 5 : v < .25 ? 3 : v < .7 ? 0 : 1;
  if (/Museum|Kesenian|Pos Bloc|Kantor Pos|Istana|GPIB|Imanuel/.test(b.n)) b.j = 3; if (b.n === 'Grand Indonesia Sky Bridge') { b.y0 = 13; b.j = 2; } if (KHAS[b.id]) [b.H, b.j] = KHAS[b.id]; if (b.j === 6) { b.H = Math.min(b.H, 6.2); b.y0 = b.H - .5; } }
/* bangunan di dalam bangunan lain: menara di atas mal tetap, yang lebih rendah dibuang */
pasangB(); { const hapus = new Set(); for (const b of B) for (const o of kB.cari(b.c[0], b.c[1], 1)) if (o !== b && !hapus.has(o) && o.A >= b.A && b.H <= o.H + 1 && o.y0 === 0 && diDalam(b.c, o.r) && b.r.filter(p => kePoli(p, o.r) < .6).length > b.r.length * .7) { hapus.add(b); buang.dalam++; break; } B = B.filter(b => !hapus.has(b)); }
pasangB();

/* ---------- graf jalan ---------- */
const pakai = new Map(); for (const j of JL) j.v.forEach((v, i) => pakai.set(v, (pakai.get(v) || 0) + (i && i < j.v.length - 1 ? 1 : 2)));
const SP = [], idS = new Map(), RS = [];                                    // simpul dan ruas
const simpul = (v, p) => { let i = idS.get(v); if (i === undefined) { idS.set(v, i = SP.length); SP.push({ p, r: [] }); } return i; };
for (const j of JL) { let g = [j.g[0]], a = simpul(j.v[0], j.g[0]); for (let i = 1; i < j.g.length; i++) { g.push(j.g[i]); if (i === j.g.length - 1 || pakai.get(j.v[i]) > 1) { const b = simpul(j.v[i], j.g[i]); let L = 0; for (let k = 1; k < g.length; k++) L += jarak(g[k - 1], g[k]);
  if (L > .2) { const r = { j, a, b, L, g: j.balik ? g.slice().reverse() : g }; if (j.balik) [r.a, r.b] = [b, a]; RS.push(r); SP[a].r.push(r); SP[b].r.push(r); } a = b; g = [j.g[i]]; } } }

/* ---------- lintasan balap ---------- */
const JALUR = [
  { n: 'Sirkuit Kebon Kacang', lebar: 4.8, min: 3.2, halus: 5, gang: 1, lewat: [[-745, 760], [-745, 1100], [-750, 1140], [-600, 1172], [-545, 1180], [-520, 1010], [-505, 930], [-530, 872], [-560, 640]] },
  { n: 'Lingkar Thamrin', lebar: 7.6, min: 5.5, halus: 9, lewat: [[-290, 900], [-285, 425], [-36, 425], [-36, 620], [-36, 1180], [-50, 1430], [-204, 1340], [-325, 1297]] },
  { n: 'Menteng Malam', lebar: 7.2, min: 5, halus: 9, lewat: [[830, 700], [830, 1120], [560, 1240], [370, 1240], [377, 1000], [510, 810], [800, 540]] },
  { n: 'Keliling Monas', lebar: 7.8, min: 6, halus: 11, lewat: [[-310, -700], [-310, -1150], [-60, -1310], [150, -1310], [410, -1220], [500, -1085], [600, -790], [735, -335], [240, -300], [-200, -285]] },
  { n: 'Lingkar Istiqlal', lebar: 7, min: 4.5, halus: 9, lewat: [[600, -1190], [780, -1290], [866, -1385], [790, -1560], [600, -1690], [510, -1600], [440, -1330], [500, -1165]] },
  { n: 'Abdul Muis Malam', lebar: 6.6, min: 4, halus: 9, lewat: [[-450, -1040], [-600, -760], [-800, -420], [-700, -330], [-480, -310], [-330, -300], [-310, -700], [-310, -1200], [-420, -1330]] },
  { n: 'Gondangdia Kencang', lebar: 6.8, min: 4.5, halus: 9, lewat: [[500, -70], [840, -90], [960, 20], [860, 130], [700, 270], [545, 425], [530, 330], [535, 80]] },
  { n: 'Putaran Suropati', lebar: 6.6, min: 4.2, halus: 9, lewat: [[830, 1400], [830, 1600], [760, 1700], [600, 1740], [390, 1640], [377, 1400], [560, 1370], [780, 1290]] },
  { n: 'Gang Kampung Bali', lebar: 4.8, min: 3.2, halus: 5, gang: 1, lewat: [[-620, 70], [-560, 160], [-552, 300], [-545, 405], [-740, 415], [-742, 250], [-752, 172]] }];
const bobot = (r, maju) => r.L * [1, 1, 1, 1.1, 1.4, 5, 6][r.j.k] * (r.j.link ? 1.2 : 1) * (r.j.satu && !maju ? r.j.k <= 1 ? 1.3 : 1.05 : 1);
/* balapan menutup jalan, jadi median boleh dilintasi di simpang */
const SEBERANG = SP.map((s, i) => s.r.some(r => r.j.k <= 2) ? SP.map((o, k) => [k, jarak(s.p, o.p)]).filter(([k, d]) => k !== i && d < 24 && SP[k].r.some(r => r.j.k <= 2)).map(([k, d]) => ({ a: i, b: k, L: d * 1.4, j: { k: 0, satu: false }, g: [s.p, SP[k].p] })) : []);
/* rute tertutup terpendek yang melewati sekitar tiap titik secara berurutan; jalur kiri atau kanan jalan ganda dipilih sendiri */
function rute(lewat, dekatR = 32) { const calon = lewat.map(p => { let c = [], R = dekatR; for (; c.length === 0; R += 15) SP.forEach((s, i) => { if (s.r.some(r => r.j.k < 5) && jarak(s.p, p) < R) c.push(i); }); return new Set(c); }), n = lewat.length, S = SP.length; let best = null;
  for (const a of calon[0]) { const d = new Map([[a, 0]]), dari = new Map(), h = [[0, a]], naik = i => { while (i && h[i][0] < h[i - 1 >> 1][0]) { [h[i], h[i - 1 >> 1]] = [h[i - 1 >> 1], h[i]]; i = i - 1 >> 1; } }, ambilH = () => { const t = h[0], u = h.pop(); if (h.length) { h[0] = u; for (let i = 0; ;) { let m = i; for (const c of [2 * i + 1, 2 * i + 2]) if (c < h.length && h[c][0] < h[m][0]) m = c; if (m === i) break; [h[i], h[m]] = [h[m], h[i]]; i = m; } } return t; };
    while (h.length) { const [q, st] = ambilH(); if (q > d.get(st) || best && q >= best.q) continue; const u = st % S, k = st / S | 0; if (k === n - 1 && u === a && q > 0) { const out = []; for (let v = st; v !== a;) { const e = dari.get(v); out.unshift(e); v = e[0]; } best = { q, out }; break; }
      for (const r of [...SP[u].r, ...SEBERANG[u]]) { const maju = r.a === u, v = maju ? r.b : r.a, k2 = k < n - 1 && calon[k + 1].has(v) ? k + 1 : k, s2 = k2 * S + v, c = q + bobot(r, maju); if (c < (d.get(s2) ?? 1e9)) { d.set(s2, c); dari.set(s2, [st, r, maju]); h.push([c, s2]); naik(h.length - 1); } } } }
  if (!best) throw new Error('rute tidak ditemukan'); return best.out; }
const pangkas = (b, c, n, s) => { /* buang bagian poligon yang lebih dekat dari s meter ke garis lewat c dengan arah tegak n */
  const f = p => (p[0] - c[0]) * n[0] + (p[1] - c[1]) * n[1] - s, o = []; for (let i = 0; i < b.r.length; i++) { const p = b.r[i], q = b.r[(i + 1) % b.r.length], u = f(p), v = f(q); if (u >= 0) o.push(p); if (u < 0 !== v < 0) { const t = u / (u - v); o.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]); } } b.r = o; b.A = o.length > 2 ? Math.abs(luas(o)) : 0; b.c = o.length ? tengah(o) : b.c; };
const boleh = b => (!b.n || /^Gardu/.test(b.n)) && b.A < 420 && b.H < 14, mati = new Set(); let nPangkas = 0, gagal = false;
const TRK = JALUR.map(J => { const g = []; for (const [, r, maju] of rute(J.lewat)) g.push(...(maju ? r.g : r.g.slice().reverse()).slice(0, -1));
  /* buang ruas bolak-balik */
  for (let ubah = true; ubah;) { ubah = false; for (let i = 0; i < g.length; i++) { const a = g[(i + g.length - 1) % g.length], b = g[(i + 1) % g.length]; if (jarak(a, b) < .5) { const k = [i, (i + 1) % g.length].sort((x, y) => y - x); k.forEach(x => g.splice(x, 1)); ubah = true; break; } } }
  const rata = (q, D) => { const L = q.reduce((s, p, i) => s + jarak(p, q[(i + 1) % q.length]), 0), N = Math.round(L / D), d = L / N, o = []; let i = 0, s = 0; for (let k = 0; k < N; k++) { while (s + jarak(q[i], q[(i + 1) % q.length]) < k * d) { s += jarak(q[i], q[(i + 1) % q.length]); i++; } const l = jarak(q[i], q[(i + 1) % q.length]) || 1, t = (k * d - s) / l, b = q[(i + 1) % q.length]; o.push([q[i][0] + (b[0] - q[i][0]) * t, q[i][1] + (b[1] - q[i][1]) * t]); } return o; };
  const licin = (q, sg) => { const n = q.length, R = Math.ceil(sg * 3), o = []; for (let i = 0; i < n; i++) { let x = 0, z = 0, W = 0; for (let k = -R; k <= R; k++) { const v = Math.exp(-k * k / (2 * sg * sg)), p = q[(i + k + n) % n]; x += p[0] * v; z += p[1] * v; W += v; } o.push([x / W, z / W]); } return o; };
  let q = rata(licin(rata(g, 1), J.halus), 2);
  /* belokan yang masih terlalu tajam dilicinkan lagi di tempatnya */
  const lengkung = (q, i) => { const n = q.length, a = q[(i + n - 3) % n], b = q[i], c = q[(i + 3) % n], u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - b[0], c[1] - b[1]]; return Math.abs(Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])) / 6; };
  const kmax = 1 / (J.min + 5.5); for (let it = 0; it < 150; it++) { const n = q.length, M = new Float32Array(n); let ada = false; for (let i = 0; i < n; i++) if (lengkung(q, i) > kmax) { ada = true; for (let k = -10; k <= 10; k++) M[(i + k + n) % n] = Math.max(M[(i + k + n) % n], 1 - Math.abs(k) / 11); } if (!ada) break; const h = licin(q, 2.5); q = q.map((p, i) => [p[0] + (h[i][0] - p[0]) * M[i], p[1] + (h[i][1] - p[1]) * M[i]]); } q = rata(q, 2);
  const n = q.length, lebar = [], halang = []; for (let i = 0; i < n; i++) { const p = q[i], a = q[(i + n - 1) % n], b = q[(i + 1) % n], l = jarak(a, b), t = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; let m = J.lebar;
    for (const o of kB.cari(p[0], p[1], J.lebar + 2)) { if (mati.has(o) || o.y0 > 9) continue; let d = kePoli(p, o.r); if (d < J.min + .5) { const A0 = o.A, r0 = o.r, c0 = o.c; const c = tengah(o.r), s = Math.sign(-(c[0] - p[0]) * t[1] + (c[1] - p[1]) * t[0]) || 1; pangkas(o, p, [-t[1] * s, t[0] * s], J.min + .55); nPangkas++; /* bangunan bernama atau besar hanya boleh dipotong sedikit di sudutnya */ if (!boleh({ ...o, A: A0 }) && o.j !== 6 && o.A < A0 * .8) { halang.push(`${o.n || o.id} (${A0 | 0} m2) di ${p.map(Math.round)}`); o.r = r0; o.A = A0; o.c = c0; continue; } if (o.A < 14 || o.j === 6) { mati.add(o); continue; } d = kePoli(p, o.r); } m = Math.min(m, d - .45); }
    lebar.push(Math.min(m, Math.max(J.min, 1 / Math.max(1e-4, lengkung(q, i)) - 1.6))); }
  if (halang.length) { console.log(`${J.n} terhalang:`, [...new Set(halang.map(h => h.split(' di ')[0]))].join('; '), 'contoh', halang.slice(0, 4).join('; ')); gagal = true; }
  const w2 = lebar.map((_, i) => { let m = 99; for (let k = -4; k <= 4; k++) m = Math.min(m, lebar[(i + k + n) % n]); return m; }), w3 = w2.map((_, i) => { let s = 0; for (let k = -4; k <= 4; k++) s += w2[(i + k + n) % n]; return s / 9; });
  const kk = Math.max(...q.map((_, i) => lengkung(q, i))), wm = Math.min(...w3); console.log(`lintasan ${J.n}: ${n * 2} m, lebar ${wm.toFixed(1)}..${Math.max(...w3).toFixed(1)}, radius terkecil ${(1 / kk).toFixed(1)}`); if (wm < J.min - .06) { console.log('  terlalu sempit'); gagal = true; } if (q.some((_, i) => 1 / Math.max(1e-4, lengkung(q, i)) < w3[i] + .9)) { console.log('  belokan terlalu tajam di', q.filter((_, i) => 1 / Math.max(1e-4, lengkung(q, i)) < w3[i] + .9).map(p => p.map(Math.round).join()).filter((_, i) => i % 3 === 0).join(' ')); gagal = true; }
  return { n: J.n, q, w: w3, gang: J.gang || 0 }; });
if (process.argv.includes('--lihat')) fs.writeFileSync(path.join(SIMPAN, 'lihat.json'), JSON.stringify({ B: B.map(b => [b.H, b.j, b.r, b.n]), J: JL.map(j => [j.k, j.w, j.g, j.n]), T: TRK.map(t => ({ n: t.n, p: t.q })) }));
if (gagal) throw new Error('lintasan belum beres');
const kT = new Kisi(30); TRK.forEach(t => t.q.forEach((p, i) => kT.tambah({ p, w: t.w[i] }, p[0], p[1], p[0], p[1])));
const diLintasan = (p, r) => { for (const o of kT.cari(p[0], p[1], 12 + r)) if (jarak(o.p, p) < o.w + r) return true; return false; };

/* rel layang: dua jalur dirata-ratakan menjadi satu dek */
const rel = mL.filter(e => e.tags.railway === 'rail' && !e.tags.service).map(e => ({ g: e.geometry.map(titik), v: e.nodes })), rantai = awal => { let c = awal, g = c.g.slice(), u = c.v.at(-1); const pk = new Set([c]); for (;;) { c = rel.find(r => !pk.has(r) && r.v[0] === u); if (!c) return g; pk.add(c); g.push(...c.g.slice(1)); u = c.v.at(-1); } };
const ujung = rel.filter(r => !rel.some(o => o.v.at(-1) === r.v[0])).map(rantai).sort((a, b) => b.length - a.length), arahN = ujung.find(g => g[0][1] > g.at(-1)[1]), arahS = ujung.find(g => g[0][1] < g.at(-1)[1]);
const dekat = (p, g) => { let m = 1e9, o = p; for (let i = 0; i < g.length - 1; i++) { const [d, t] = keRuas(p, g[i], g[i + 1]); if (d < m) { m = d; o = [g[i][0] + (g[i + 1][0] - g[i][0]) * t, g[i][1] + (g[i + 1][1] - g[i][1]) * t]; } } return o; };
const REL = sederhana(arahN.map(p => { const o = dekat(p, arahS); return jarak(p, o) < 14 ? [(p[0] + o[0]) / 2, (p[1] + o[1]) / 2] : p; }), .3), keRel = p => { let m = 1e9; for (let i = 0; i < REL.length - 1; i++) m = Math.min(m, keRuas(p, REL[i], REL[i + 1])[0]); return m; };
for (const b of B) if (b.H > 8 && b.y0 === 0 && (keRel(b.c) < 7 || b.r.some(p => keRel(p) < 5.5))) b.H = 8;

/* jalan yang tertutup bangunan: rumah kecil dipangkas, sisanya ditandai tanpa kendaraan */
let nTutup = 0; for (const r of RS) { if (r.j.k > 4) continue; const g = r.g; r.tutup = false;
  if (r.j.k === 4) { /* gang: motor tidak lewat kalau ada rumah di atas sumbunya */ telusur(g, 1.5, 0, p => { for (const o of kB.cari(p[0], p[1], 2)) if (!mati.has(o) && o.y0 < 3.5 && kePoli(p, o.r) < .45) r.tutup = true; }); if (r.tutup) nTutup++; continue; }
  for (let i = 0; i < g.length - 1; i++) { const l = jarak(g[i], g[i + 1]), t = [(g[i + 1][0] - g[i][0]) / l, (g[i + 1][1] - g[i][1]) / l]; for (let s = 0; s <= l; s += 3) { const p = [g[i][0] + t[0] * s, g[i][1] + t[1] * s]; for (const o of kB.cari(p[0], p[1], 6)) { if (mati.has(o) || o.y0 > 3.5) continue; const d = kePoli(p, o.r); if (d >= Math.min(2, r.j.w)) continue; if (boleh(o)) { const c = tengah(o.r), k = Math.sign(-(c[0] - p[0]) * t[1] + (c[1] - p[1]) * t[0]) || 1; pangkas(o, p, [-t[1] * k, t[0] * k], Math.min(2.2, r.j.w)); nPangkas++; if (o.A < 14) mati.add(o); } else if (d < 1.4) r.tutup = true; } } } if (r.tutup) nTutup++; }
B = B.filter(b => !mati.has(b)); pasangB();

/* ---------- garasi, SPKLU ---------- */
const AIR = [], TAMAN = []; for (const e of mL) { const t = e.tags || {}, G = e.type === 'relation' ? gabung(e.members.filter(m => m.role !== 'inner' && m.geometry).map(m => m.geometry.map(titik))) : e.geometry ? [e.geometry.map(titik)] : [];
  for (const g of G) { const tutup = jarak(g[0], g.at(-1)) < .1; if (t.natural === 'water' && tutup) { const r = cincin(g, .6); if (r && luas(r) > 25) AIR.push(r); } else if (t.waterway && !/yes|culvert/.test(t.tunnel || '') && !tutup) AIR.push({ g: sederhana(g, .6), w: angka(t.width) / 2 || (/Liwung/.test(t.name) ? 9 : /Molenvliet/.test(t.name) ? 6 : /Krukut|Kali Cideng/.test(t.name) ? 4.5 : 3) }); else if (tutup && (/park|garden|pitch/.test(t.leisure || '') || /grass|recreation/.test(t.landuse || '') || t.natural === 'wood')) { const r = cincin(g, .8); if (r && luas(r) > 60) TAMAN.push({ r, A: luas(r), hutan: t.natural === 'wood', lap: t.leisure === 'pitch' }); } } }
/* Medan Merdeka: jalur pejalan kaki, jalan dalam, plaza, pulau rumput, pagar tanaman, dan patung. Tidak masuk graf lalu lintas */
const mM = await ambil('monas', segar), MONAS = { jalur: [], plaza: [], hijau: [], patung: [] };
{ const T = e => e.tags || {}, garis = e => e.geometry.map(titik), batasM = cincin(garis(mM.find(e => e.type === 'way' && T(e).name === 'Taman Monas')), .5), IRTI = [[-135, -345], [145, -345], [145, -482], [-135, -482]], dalam = g => { const c = tengah(g); return kePoli(c, batasM) < 14 || diDalam(c, IRTI); };
  const tutup = g => g.length > 3 && jarak(g[0], g.at(-1)) < .1;
  for (const e of mM) { const t = T(e); if (e.type === 'node') { const p = titik(e); if (t.tourism === 'artwork' && p[0] > -260 && p[1] < -1000) MONAS.patung.push(p); continue; }
    const pjl = t.highway === 'pedestrian', rmp = /^(grass|greenery|forest)$/.test(t.landuse || '') || t.leisure === 'garden' || /^(shrubbery|scrub)$/.test(t.natural || ''), sem = /shrub|scrub/.test(t.natural || '');
    if (e.type === 'relation') { const R = r => gabung(e.members.filter(m => (m.role === 'inner') === r && m.geometry).map(m => m.geometry.map(titik))).filter(tutup).map(g => cincin(g, .3)).filter(Boolean), L = R(false), D = R(true); if (!L.length || !dalam(L[0])) continue; if (pjl) for (const r of L) MONAS.plaza.push({ r, d: D.filter(q => diDalam(tengah(q), r)) }); else if (rmp) { for (const r of L) MONAS.hijau.push({ r, j: 0, A: Math.abs(luas(r)) }); } continue; }
    const g = garis(e); if (!dalam(g)) continue;
    if (tutup(g) && (pjl && t.area === 'yes' || rmp || t.amenity === 'parking')) { const r = cincin(g, .3); if (!r || Math.abs(luas(r)) < 3) continue; if (pjl || t.amenity) MONAS.plaza.push({ r, d: [], p: t.amenity === 'parking' }); else MONAS.hijau.push({ r, j: sem ? 1 : 0, A: Math.abs(luas(r)) }); }
    else if (/^(footway|path|steps|cycleway)$/.test(t.highway || '') || t.highway === 'service') MONAS.jalur.push({ g: sederhana(g, .25), w: angka(t.width) / 2 || (t.highway === 'service' ? 2 : 1.15), j: t.highway === 'service' ? 1 : 0 }); }
  MONAS.hijau.sort((a, b) => a.j - b.j || b.A - a.A); MONAS.kotak = kotakDari(batasM); MONAS.kolam = AIR.filter(a => Array.isArray(a) && diDalam(tengah(a), batasM)); }
const diKeras = (p, s) => { const k = MONAS.kotak; if (p[0] < k[0] - 20 || p[0] > k[2] + 20 || p[1] < k[1] - 20 || p[1] > k[3] + 160) return false; return MONAS.jalur.some(a => a.g.some((q, i) => i && keRuas(p, a.g[i - 1], q)[0] < a.w + s)) || MONAS.plaza.some(a => diDalam(p, a.r) && !a.d.some(d => diDalam(p, d)) && !MONAS.hijau.some(h => diDalam(p, h.r))) || MONAS.hijau.some(h => h.j && diDalam(p, h.r)); };
const diAir = (p, s) => AIR.some(a => Array.isArray(a) ? kePoli(p, a) < s : a.g.some((q, i) => i && keRuas(p, a.g[i - 1], q)[0] < a.w + s));
const TANDA = { monas: [184, -868, 82], hi: [-269, 1297, 50], istiqlal: [619, -1450, 125], katedral: [864, -1555, 48], istana: [-145, -1449, 62], kuda: [-297, -290, 26] }, diTanda = (p, s) => Object.values(TANDA).some(t => Math.hypot(p[0] - t[0], p[1] - t[1]) < t[2] + s);
/* lahan tempat rintangan (bangunan fiktif): tengah dan setengah ukuran. Lahan dicari dengan --lahan, lalu ditulis tetap di sini */
const TEMPAT = { gedung: [-432, 990, 42, 29], mal: [-640, -110, 42, 29], pabrik: [-760, -1230, 42, 29], taman: [900, 1020, 42, 29], stasiun: [540, -620, 42, 29] }, diTempat = (p, s) => Object.values(TEMPAT).some(t => Math.abs(p[0] - t[0]) < t[2] + s && Math.abs(p[1] - t[1]) < t[3] + s);
const cekLahan = (X, Z, a, b, maks) => { /* daftar rumah yang harus dibuang, atau null bila lahannya tidak bisa dipakai */
  if (Math.abs(X) + a > 950 || Math.abs(Z) + b > 1690) return null; const R = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => [X + x * a, Z + z * b]), out = []; for (const o of kB.cari(X, Z, Math.max(a, b) + 5)) if (poliTemu(R, o.r)) { if (!boleh(o) || out.length >= maks) return null; out.push(o); }
  for (let x = -a; x <= a; x += 6) for (let z = -b; z <= b; z += 5.8) { const p = [X + x, Z + z], j = jalanDekat(p, 5, j => j.k < 6); if (j && j.tepi < .6 || diLintasan(p, 1.5) || diAir(p, .5) || keRel(p) < 9 || diTanda(p, 2)) return null; } return out; };
if (process.argv.includes('--lahan')) { const taman = p => TAMAN.some(t => t.A > 1500 && diDalam(p, t.r)); for (const [a, b] of [[42, 29], [38, 27]]) { const L = []; for (let x = -900; x <= 900; x += 10) for (let z = -1650; z <= 1650; z += 10) { if (taman([x, z]) || taman([x + a, z + b]) || taman([x - a, z - b])) continue; const o = cekLahan(x, z, a, b, 9); if (o) L.push([o.length, x, z]); } L.sort((p, q) => p[0] - q[0]); const P = []; for (const l of L) if (P.every(q => Math.hypot(q[1] - l[1], q[2] - l[2]) > 160)) P.push(l); console.log(a * 2, 'x', b * 2, P.map(l => `${l[1]},${l[2]} (${l[0]} rumah)`).join(' | ')); } process.exit(); }
for (const [n, t] of Object.entries(TEMPAT)) { const o = cekLahan(...t, 9); if (!o) throw new Error('lahan tidak bisa dipakai: ' + n); o.forEach(b => mati.add(b)); } B = B.filter(b => !mati.has(b)); pasangB();
const POI = [], MAU = [['garasi', 'Garasi Sarinah', -120, 470], ['garasi', 'Garasi Kebon Kacang', -640, 1160], ['garasi', 'Garasi Menteng', 640, 1010], ['garasi', 'Garasi Kebon Sirih', 230, -150],
  ['spklu', 'SPKLU Harmoni', -430, -1300], ['spklu', 'SPKLU Juanda', 430, -1620], ['spklu', 'SPKLU Pejambon', 800, -760], ['spklu', 'SPKLU Petojo', -760, -900], ['spklu', 'SPKLU Budi Kemuliaan', -560, -330], ['spklu', 'SPKLU Monas Selatan', 60, -270], ['spklu', 'SPKLU Tugu Tani', 860, 60], ['spklu', 'SPKLU Kampung Bali', -560, 60], ['spklu', 'SPKLU Jaksa', 330, 330], ['spklu', 'SPKLU Kebon Kacang', -560, 560], ['spklu', 'SPKLU Bundaran HI', -110, 1120], ['spklu', 'SPKLU Teuku Umar', 700, 640], ['spklu', 'SPKLU Taman Menteng', 480, 1500], ['spklu', 'SPKLU Kebon Melati', -620, 1520]];
for (const [k, n, X, Z] of MAU) { let best = null; for (const s of new Set([...kJ.cari(X, Z, 230)])) { const j = s.j; if (j.k > 3 || j.w < 2.3 && j.k > 2 || /Kebon Sirih|Thamrin/.test(j.n) && k === 'garasi' && j.k === 0) continue; const l = jarak(s.a, s.b), t = [(s.b[0] - s.a[0]) / l, (s.b[1] - s.a[1]) / l];
    for (let q = 4; q < l - 3; q += 6) for (const d of [-1, 1]) { const f = [t[1] * d, -t[0] * d], m = [s.a[0] + t[0] * q, s.a[1] + t[1] * q], o = j.w + 13.2, p = [m[0] - f[0] * o, m[1] - f[1] * o], jr = Math.hypot(p[0] - X, p[1] - Z); if (jr > 230 || best && jr > best.nilai || p[0] < TERBANG.x0 + 14 || p[0] > TERBANG.x1 - 14 || p[1] < TERBANG.z0 + 14 || p[1] > TERBANG.z1 - 14) continue;
      const R = [[-11.6, -11.3], [11.6, -11.3], [11.6, 12.6], [-11.6, 12.6]].map(([x, z]) => [p[0] - f[1] * x - f[0] * z, p[1] + f[0] * x - f[1] * z]); if (luas(R) < 0) R.reverse(); let hapus = [], A = 0, ok = true; for (const b of kB.cari(p[0], p[1], 18)) if (poliTemu(R, b.r)) { if (!boleh(b)) { ok = false; break; } hapus.push(b); A += b.A; } if (!ok) continue; const nilai = jr + A * .35; if (best && nilai >= best.nilai) continue;
      const cek = []; for (let x = -11; x <= 11; x += 5.5) for (let z = -10.5; z <= 12; z += 5.6) cek.push([p[0] - f[1] * x - f[0] * z, p[1] + f[0] * x - f[1] * z]); if (cek.some(c => (jalanDekat(c, 9)?.tepi ?? 9) < .3 || diLintasan(c, 1.5) || diTanda(c, 2) || diTempat(c, 2) || keRel(c) < 8 || diAir(c, 1)) || POI.some(o => Math.hypot(o.x - p[0], o.z - p[1]) < 40)) continue; best = { k, n, x: p[0], z: p[1], f, R, hapus, nilai, jalan: j.n }; } }
  if (!best) throw new Error('tidak ada lahan untuk ' + n); for (const b of best.hapus) mati.add(b); POI.push(best); B = B.filter(b => !mati.has(b)); pasangB(); console.log(`  ${n}: ${best.x | 0},${best.z | 0} di ${best.jalan || '-'}, ${best.hapus.length} rumah dibuang`); }
const diPoi = (p, s) => POI.some(o => Math.hypot(o.x - p[0], o.z - p[1]) < 30 && kePoli(p, o.R) < s);
{ let m = 0; const S2 = POI.filter(p => p.k === 'spklu'); for (let x = TERBANG.x0; x <= TERBANG.x1; x += 60) for (let z = TERBANG.z0; z <= TERBANG.z1; z += 60) m = Math.max(m, Math.min(...S2.map(p => Math.hypot(p.x - x, p.z - z)))); console.log('titik terjauh dari SPKLU', m | 0, 'm'); }

/* ---------- lampu, pohon, penyeberangan, rambu ---------- */
const kosong = (p, rb, rj) => { for (const b of kB.cari(p[0], p[1], rb + 1)) if (b.y0 < 4 && kePoli(p, b.r) < rb) return false; const j = jalanDekat(p, rj + 6); return !(j && j.tepi < rj) && !diLintasan(p, .7) && !diPoi(p, .6) && !diTempat(p, .8); };
const LAMPU = [], POHON = [], kP = new Kisi(12), kL = new Kisi(20), jauh = (k, p, r) => { for (const o of k.cari(p[0], p[1], r)) if (jarak(o, p) < r) return false; return true; };
const pohon = (p, s) => { if (!muat(p) || !jauh(kP, p, 3.6) || !kosong(p, 1.7, 1) || keRel(p) < 7 || diTanda(p, 1) || diAir(p, .8) || diKeras(p, .7)) return; POHON.push([p[0], p[1], s]); kP.tambah(p, p[0], p[1], p[0], p[1]); };
JL.forEach(j => { if (j.k > 4) return; const besar = j.k <= 2, jeda = besar ? 29 : j.k === 3 ? 33 : 27, o = j.w + (besar ? 1.3 : j.k === 3 ? .7 : .35); let q = acak(j.id, 5) < .5 ? 1 : -1; telusur(j.g, jeda, jeda * (.2 + .6 * acak(j.id, 6)), (p, t) => { for (const s of besar && !j.satu ? [q, -q] : [q, -q].slice(0, 1)) { const a = [p[0] - t[1] * s * o, p[1] + t[0] * s * o]; if (muat(a) && jauh(kL, a, besar ? 15 : 13) && kosong(a, .12, .1) && !diAir(a, .3)) { LAMPU.push([a[0], a[1], Math.atan2(t[0] * -s, t[1] * s), besar ? 0 : j.k === 3 ? 1 : 2]); kL.tambah(a, a[0], a[1], a[0], a[1]); if (besar && !j.satu) continue; break; } } q = -q; }); });
for (const e of mL) if (e.type === 'node' && e.tags?.natural === 'tree') { const p = titik(e); pohon(p, .9 + .5 * acak(e.id)); }
for (const e of mL) if (e.tags?.natural === 'tree_row') telusur(e.geometry.map(titik), 8, 1, p => pohon(p, .9 + .4 * acak(p[0] * 97 | 0, p[1] | 0)));
const menteng = p => p[0] > 60 && p[1] > 560 || p[0] > 420 && p[1] > 430;
JL.forEach(j => { if (j.k > 3 || j.link) return; const jeda = j.k <= 1 ? 11 : menteng(j.g[0]) ? 9.5 : 16, ya = j.k <= 1 ? .72 : menteng(j.g[0]) ? .85 : .4; for (const s of [-1, 1]) telusur(j.g, jeda, jeda * acak(j.id, s + 9), (p, t) => { const h = acak(p[0] * 131 | 0, p[1] * 17 | 0); if (h > ya) return; const o = j.w + 2.1 + h * .8; pohon([p[0] - t[1] * s * o, p[1] + t[0] * s * o], .8 + .75 * acak(p[0] * 53 | 0, p[1] | 0)); }); });
for (const t of TAMAN) { if (t.lap) continue; const [a, b, c, d] = kotakDari(t.r), st = t.hutan ? 7 : t.A > 40000 ? 15 : 10; for (let x = a; x < c; x += st) for (let z = b; z < d; z += st) { const h = acak(x * 71 | 0, z * 13 | 0), p = [x + (h - .5) * st, z + (acak(z * 91 | 0, x | 0) - .5) * st]; if (h < (t.hutan ? .95 : t.A > 40000 ? .42 : .6) && diDalam(p, t.r)) pohon(p, .85 + .9 * acak(p[0] * 53 | 0, p[1] | 0)); } }
const melintang = (p0, nama) => { let m = 1e9, o = null; for (const s of kJ.cari(p0[0], p0[1], 60)) if (s.j.k <= 1 && (!nama || s.j.n.includes(nama))) { const [d, t] = keRuas(p0, s.a, s.b); if (d < m) { m = d; const l = jarak(s.a, s.b); o = { p: [s.a[0] + (s.b[0] - s.a[0]) * t, s.a[1] + (s.b[1] - s.a[1]) * t], t: [(s.b[0] - s.a[0]) / l, (s.b[1] - s.a[1]) / l] }; } } const n = [-o.t[1], o.t[0]]; let a = 0, b = 0; for (const [d, set] of [[-1, v => a = v], [1, v => b = v]]) { let kos = 0; for (let s = 0; s < 60 && kos < 9; s++) { const q = [o.p[0] + n[0] * s * d, o.p[1] + n[1] * s * d], j = jalanDekat(q, 12); if (j && j.tepi < 0) { set(s * d); kos = 0; } else kos++; } } const c = (a + b) / 2; return { x: o.p[0] + n[0] * c, z: o.p[1] + n[1] * c, h: (b - a) / 2 + 3, a: Math.atan2(n[1], n[0]), t: o.t }; };
const JPO = [[-270, 760, 'Thamrin'], [-275, 230, 'Thamrin'], [-290, -620, 'Merdeka Barat'], [-290, 1560, 'Sudirman'], [260, -320, 'Merdeka Selatan'], [100, -1340, 'Merdeka Utara'], [390, 1480, 'Cokroaminoto']].map(([x, z, n]) => melintang([x, z], n)).filter(o => { for (let s = -o.h; s <= o.h; s += 1.5) for (const b of kB.cari(o.x + Math.cos(o.a) * s, o.z + Math.sin(o.a) * s, 4)) if (b.H > 5 && kePoli([o.x + Math.cos(o.a) * s, o.z + Math.sin(o.a) * s], b.r) < 2) return false; return true; });
const RAMBU = [[-262, 540, 'Thamrin', 'Monas', 'Tanah Abang', '↑←', -1], [-262, 1010, 'Thamrin', 'Sarinah', 'Monas', '↑↑', -1], [-295, 120, 'Thamrin', 'Bundaran HI', 'Menteng', '↑←', 1], [-300, -480, 'Merdeka Barat', 'Thamrin', 'Gambir', '↑←', 1], [-280, -1000, 'Merdeka Barat', 'Harmoni', 'Istana', '↑→', -1], [300, -340, 'Merdeka Selatan', 'Thamrin', 'Balai Kota', '↑↑', 0], [560, 750, 'Ratulangi', 'Menteng', 'Bundaran HI', '↑→', 0], [120, 412, 'Wahid Hasyim', 'Sarinah', 'Kebon Kacang', '↑↑', 0], [395, 1080, 'Cokroaminoto', 'Taman Menteng', 'Gondangdia', '↑→', 0]].map(([x, z, n, a, b, p, ar]) => { let m = 1e9, o = null; for (const s of kJ.cari(x, z, 80)) if (s.j.k <= 1 && s.j.n.includes(n)) { const [d, t] = keRuas([x, z], s.a, s.b), l = jarak(s.a, s.b), u = [(s.b[0] - s.a[0]) / l, (s.b[1] - s.a[1]) / l]; if (ar && Math.sign(u[1]) !== ar) continue; if (d < m) { m = d; o = { x: s.a[0] + (s.b[0] - s.a[0]) * t, z: s.a[1] + (s.b[1] - s.a[1]) * t, a: Math.atan2(u[1], u[0]), h: s.j.w + 1.2, s: [a, b, p] }; } } return o; }).filter(o => o && kosongRambu(o));
function kosongRambu(o) { return [-1, 1].every(s => { const p = [o.x - Math.sin(o.a) * o.h * s, o.z + Math.cos(o.a) * o.h * s]; for (const b of kB.cari(p[0], p[1], 2)) if (kePoli(p, b.r) < .5) return false; return true; }); }

/* ---------- periksa ---------- */
{ let e = 0; for (const t of TRK) t.q.forEach((p, i) => { for (const b of kB.cari(p[0], p[1], t.w[i] + 1)) if (b.y0 < 9 && kePoli(p, b.r) < t.w[i]) e++; }); if (e) throw new Error(e + ' titik lintasan tertutup bangunan'); for (const p of POI) for (const b of kB.cari(p.x, p.z, 18)) if (poliTemu(p.R, b.r)) throw new Error(p.n + ' tertimpa bangunan');
  const lihat = new Set(), st = [RS.find(r => r.j.n.includes('Thamrin')).a]; while (st.length) { const u = st.pop(); if (lihat.has(u)) continue; lihat.add(u); for (const r of SP[u].r) st.push(r.a, r.b); } const sb = lihat.size / SP.length; console.log(`graf jalan: ${SP.length} simpul, ${RS.length} ruas, ${(sb * 100).toFixed(1)}% tersambung, ${nTutup} ruas tanpa kendaraan`); if (sb < .9) throw new Error('graf jalan terputus'); }

/* ---------- simpan ---------- */
const dm = v => Math.round(v * 10); let px = 0, pz = 0; const awal = () => { px = pz = 0; }, dorong = (o, p) => { const x = dm(p[0]), z = dm(p[1]); o.push(x - px, z - pz); px = x; pz = z; };
const UB = 250, petak = p => (Math.floor((p[1] + 1800) / UB)) * 100 + Math.floor((p[0] + 1100) / UB); B.sort((a, b) => petak(a.c) - petak(b.c) || a.c[1] - b.c[1] || a.c[0] - b.c[0]);
const oB = [], oS = [], oR = [], NJ = [''], oA = [], oT = [], oP = [], oL = []; awal(); for (const b of B) { oB.push(b.r.length, b.j, dm(b.H), dm(b.y0)); for (const p of b.r) dorong(oB, p); }
awal(); for (const s of SP) dorong(oS, s.p); awal(); for (const r of RS) { const g = sederhana(r.g, .25); let n = NJ.indexOf(r.j.n); if (n < 0) n = NJ.push(r.j.n) - 1; oR.push(r.a, r.b, r.j.k, dm(r.j.w), n, Math.min(9, r.j.l), (r.j.satu || r.j.balik ? 1 : 0) + (r.tutup ? 2 : 0) + (r.j.link ? 4 : 0), g.length - 2); px = dm(SP[r.a].p[0]); pz = dm(SP[r.a].p[1]); for (const p of g.slice(1, -1)) dorong(oR, p); }
for (const a of AIR) { const g = Array.isArray(a) ? a : a.g; if (!g.some(muat)) continue; const o = [Array.isArray(a) ? 0 : dm(a.w)]; awal(); for (const p of g) dorong(o, p); oA.push(o); } TAMAN.sort((a, b) => b.A - a.A); for (const t of TAMAN) { const o = [t.lap ? 2 : t.hutan ? 1 : 0]; awal(); for (const p of t.r) dorong(o, p); oT.push(o); }
const urut = L => L.sort((a, b) => petak(a) - petak(b) || a[1] - b[1]); awal(); for (const p of urut(POHON)) { dorong(oP, p); oP.push(dm(p[2])); } awal(); for (const l of urut(LAMPU)) { dorong(oL, l); oL.push(Math.round(((l[2] / (2 * Math.PI)) % 1 + 1) % 1 * 64) % 64, l[3]); }
const oJ = TRK.map(t => { const g = [], w = []; let x = 0, z = 0; for (const p of t.q) { const a = Math.round(p[0] * 100), b = Math.round(p[1] * 100); g.push(a - x, b - z); x = a; z = b; } let l = 0; for (const v of t.w) { w.push(dm(v) - l); l = dm(v); } return { n: t.n, g, w, gang: t.gang }; }), sinyal = mL.filter(e => e.type === 'node' && e.tags?.highway === 'traffic_signals').map(e => { const p = titik(e); let m = 25, k = -1; SP.forEach((s, i) => { const d = jarak(s.p, p); if (d < m && s.r.some(r => r.j.k <= 2)) { m = d; k = i; } }); return k; }).filter((v, i, a) => v >= 0 && a.indexOf(v) === i);
awal(); const oK = []; for (const p of REL) dorong(oK, p);
const KW = [['Monas', 160, -860], ['Istana Merdeka', -145, -1500], ['Istiqlal', 619, -1450], ['Lapangan Banteng', 980, -1400], ['Gambir', 640, -800], ['Harmoni', -500, -1650], ['Petojo', -800, -1150], ['Tanah Abang', -760, -560], ['Medan Merdeka Barat', -430, -760], ['Budi Kemuliaan', -480, -330], ['Kampung Bali', -650, 200], ['Sarinah', -200, 420], ['Kebon Sirih', 150, 40], ['Jalan Jaksa', 380, 260], ['Tugu Tani', 950, -60], ['Gondangdia', 780, 330], ['Kebon Kacang', -660, 800], ['Thamrin', -300, 800], ['Bundaran HI', -269, 1297], ['Grand Indonesia', -540, 1310], ['Kebon Melati', -750, 1560], ['Menteng', 420, 1150], ['Cikini', 960, 900], ['Taman Suropati', 792, 1700], ['Dukuh Atas', -200, 1720]];
const pak = (g, ...a) => { const o = [...a]; awal(); for (const p of g) dorong(o, p); return o; };
const oM = { jalur: MONAS.jalur.map(a => pak(a.g, dm(a.w), a.j)), plaza: MONAS.plaza.map(a => [a.p ? 1 : 0, pak(a.r), ...a.d.map(d => pak(d))]), hijau: MONAS.hijau.map(a => pak(a.r, a.j)), kolam: MONAS.kolam.map(r => pak(r)), patung: MONAS.patung.filter(p => !diLintasan(p, 3)).map(p => p.map(dm)) };
const K = { sumber: 'Data peta (c) OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright', batas: Object.values(BATAS), terbang: Object.values(TERBANG), b: oB, s: oS, r: oR, nj: NJ, air: oA, taman: oT, monas: oM, pohon: oP, lampu: oL, lintasan: oJ, sinyal, rel: oK, poi: POI.map(p => [p.k, p.n, dm(p.x), dm(p.z), +p.f[0].toFixed(4), +p.f[1].toFixed(4)]), tempat: Object.fromEntries(Object.entries(TEMPAT).map(([n, t]) => [n, [dm(t[0]), dm(t[1])]])), jpo: JPO.map(o => [dm(o.x), dm(o.z), +o.a.toFixed(4), dm(o.h)]), rambu: RAMBU.map(o => [dm(o.x), dm(o.z), +o.a.toFixed(4), dm(o.h), ...o.s]), kawasan: KW };
const teks = '/* Dibuat oleh tools/kota.mjs, jangan diubah dengan tangan.\n   ' + K.sumber + ' */\nwindow.KOTA=' + JSON.stringify(K) + ';\n'; fs.writeFileSync(path.join(AKAR, 'public', 'kota.js'), teks);
console.log(`bangunan ${B.length} (tinggi asli ${B.filter(b => b.asli).length}), dipangkas ${nPangkas}, dibuang ${mati.size}; lampu ${LAMPU.length}, pohon ${POHON.length}, air ${oA.length}, taman ${oT.length}, sinyal ${sinyal.length}, penyeberangan ${JPO.length}, rambu ${RAMBU.length}`);
console.log(`public/kota.js ${(teks.length / 1024).toFixed(0)} KB, gzip ${(zlib.gzipSync(teks).length / 1024).toFixed(0)} KB`);
if (process.argv.includes('--lihat')) fs.writeFileSync(path.join(SIMPAN, 'lihat.json'), JSON.stringify({ B: B.map(b => [b.H, b.j, b.r, b.n]), J: JL.map(j => [j.k, j.w, j.g, j.n]), T: TRK.map(t => ({ n: t.n, p: t.q })), P: POI.map(p => [p.k, p.x, p.z, p.n]) }));
