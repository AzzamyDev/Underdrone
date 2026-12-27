"""Uji model 3D: 6 drone dengan semua suku cadang, dan kendaraan yang dekat.

    python tests/bentuk.py             semua bagian bersamaan
    python tests/bentuk.py drone       satu bagian: drone, kendaraan, pohon
"""
import urllib.request
from alat import buka, cek, halaman, jalankan

SIAP = 'droneLiar.MD.capung && droneLiar.VT.every(t => t.dk)'

def drone():
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        for n in ('drone', 'kendaraan', 'pohon', 'bangunan'):
            r = urllib.request.urlopen(f'{srv.url}3d/{n}.glb'); isi = r.read(4)
            cek(f'server mengirim {n}.glb', r.headers['Content-Type'] == 'model/gltf-binary' and isi == b'glTF')
        galat = []; pg = halaman(b, srv.url, galat, 480, 320); pg.wait_for_function(SIAP, timeout=20000)
        r = pg.evaluate('''() => { const G = droneLiar, o = {buruk: [], n: 0, mesh: 0}; G.manual = true; G.setGQ(0);
          for (let id = 0; id < 6; id++) for (let k = 0; k < 5; k++) { Object.assign(G.sv, {id, im: k, ib: k, ip: k, neon: k, motif: k % 4, od: 63, om: 31, ob: 31, op: 31}); G.showroom('shop'); G.draw(1/60); const g = G.me.d.g; let n = 0, rusak = false;
            g.traverse(m => { if (!m.isMesh || !m.geometry.index) return; n++; const p = m.geometry.attributes.position.array; if (!m.material || p.some(v => !Number.isFinite(v))) rusak = true }); o.n++; o.mesh = Math.max(o.mesh, n);
            if (rusak || n < 12 || G.me.d.props.length !== (id === 2 ? 6 : 4) * (k === 3 ? 2 : 1)) o.buruk.push([id, k, n, G.me.d.props.length]) } return o }''')
        cek('6 drone dengan 5 set suku cadang', r['n'] == 30 and not r['buruk'], r['buruk'][:3] or f"paling banyak {r['mesh']} bagian")
        r = pg.evaluate('''() => { const G = droneLiar, m = G.R.info.memory, ulang = n => { for (let i = 0; i < n; i++) { G.sv.id = i % 6; G.sv.motif = i % 4; G.showroom('shop'); G.draw(1/60) } return [m.geometries, m.textures] }; const a = ulang(12), b = ulang(48); return [a, b] }''')
        cek('ganti drone berulang tidak menimbun memori', r[1][0] <= r[0][0] + 2 and r[1][1] <= r[0][1] + 2, r)
        r = pg.evaluate('''() => { const G = droneLiar; G.sv.id = 5; G.showroom('shop'); const d = G.me.d, q = () => d.g.children.filter(c => c.rotation.x > .05 && c.children.length && !d.props.includes(c)).map(c => c.rotation.x); d.goyang(0, 1); const diam = q(); d.goyang(40, 1); return [diam, q()] }''')
        cek('rumbai layangan menggantung saat diam dan melayang saat melaju', len(r[0]) == 4 and min(r[0]) > .9 and max(r[1] or [0]) < .5, r)
        for simpan in (5, 9):
            pg.evaluate('id => localStorage.setItem("drone-liar", JSON.stringify({uang: 10, od: 33, id, v2: 3}))', simpan); pg.reload(); pg.wait_for_function('window.droneLiar')
            a = pg.evaluate('droneLiar.sv.id'); cek(f'simpanan dengan drone nomor {simpan} tetap bisa dibuka', a == 5, a)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def kendaraan():
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 640, 400); pg.wait_for_function(SIAP, timeout=20000)
        r = pg.evaluate('''() => droneLiar.VT.map(t => { const g = t.dk.geometry; g.computeBoundingBox(); const a = g.boundingBox; return {n: t.m3, bawah: a.min.y, tinggi: a.max.y - t.hh, depan: -a.min.z - t.hl, belakang: a.max.z - t.hl, lebar: Math.max(-a.min.x, a.max.x) - t.hw, tri: g.index.count / 3, jauh: t.im.geometry.index.count / 3, em: [...new Set(g.attributes.em.array)].sort().join()} })''')
        buruk = [x['n'] for x in r if abs(x['bawah']) > .03 or not -.25 < x['tinggi'] < .12 or max(x['depan'], x['belakang']) > .25 or min(x['depan'], x['belakang']) < -.25 or x['lebar'] > .2]
        cek('ukuran kendaraan cocok dengan kotak tabrakan', not buruk, [x for x in r if x['n'] in buruk][:2] or f'{len(r)} jenis')
        cek('kendaraan cukup ringan', max(x['tri'] for x in r) < 6000 and max(x['jauh'] for x in r) < 2100, max((x['tri'], x['jauh'], x['n']) for x in r))
        cek('tiap kendaraan punya cat, kaca, dan lampu', all(x['em'].count(',') == 3 for x in r), r[0]['em'])
        r = pg.evaluate('''() => { const G = droneLiar; G.manual = true; G.setGQ(2); const o = {dekat: 0, jauh: 0, lewat: 0, warna: new Set()}; for (const [x, z] of [[-300, 700], [-745, 900], [600, 900]]) for (const w of [0, 1.57, 3.14, 4.71]) { G.toCity(x, z, w); for (let i = 0; i < 40; i++) { Object.assign(G.me, {X: x, Z: z, y: 8, yw: w, v: 0}); G.sim(1/60); if (i > 36) G.draw(1/60) }
            const hidup = G.CARS.filter(c => c.e).length, n = G.VT.reduce((s, t) => s + t.im.count + t.dk.count, 0); o.dekat += G.VT.reduce((s, t) => s + t.dk.count, 0); o.jauh += n; if (n > hidup * 1.4) o.lewat++; for (const t of G.VT) for (const m of [t.im, t.dk]) for (let i = 0; i < m.count; i++) o.warna.add([...m.instanceColor.array.slice(i * 3, i * 3 + 3)].map(v => v.toFixed(2)).join()) } o.warna = o.warna.size; return o }''')
        cek('kendaraan dekat memakai bentuk detail', r['dekat'] > 5 and not r['lewat'], r); cek('kendaraan berwarna-warni', r['warna'] > 12, r['warna'])
        # taksi biru harus tampil biru: menangkap warna salinan yang tidak sampai ke shader
        r = pg.evaluate('''() => { const G = droneLiar, m = G.me, hasil = []; G.setGQ(0); G.sv.cam = 2; for (const jauh of [false, true]) { const c = G.CARS.find(c => c.e && c.t.m3 === 'taksi'); if (!c) return null; const dk = c.t.dk; if (jauh) c.t.dk = null; m.X = c.x - c.hz * 4.6; m.Z = c.z + c.hx * 4.6; m.y = .95; m.v = 0; m.yw = Math.atan2(-(c.x - m.X), -(c.z - m.Z)); m.d.g.visible = false; for (let i = 0; i < 12; i++) G.draw(1/30);
            const g = G.R.getContext(), w = g.drawingBufferWidth, h = g.drawingBufferHeight, p = new Uint8Array(w * h * 4); G.draw(1/60); g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, p); let n = 0; for (let y = h * .3 | 0; y < h * .55; y++) for (let x = w * .3 | 0; x < w * .7; x++) { const i = (y * w + x) * 4; if (p[i + 2] > p[i] + 45) n++ } hasil.push(n / (w * h * .1)); c.t.dk = dk } G.sv.cam = 0; return hasil }''')
        cek('taksi biru tampil biru, dekat dan jauh', r and min(r) > .15, r)
        # satu mobil di jalan kosong, kamera diam: roda berputar menurut jarak tempuh, dan bentuk jauh mirip bentuk dekat
        r = pg.evaluate('''() => { const G = droneLiar; G.toCity(-266, 940, 0); G.setGQ(2); const m = G.me; G.sv.cam = 2; const c = G.CARS.find(c => c.t.m3 === 'mpv'); for (const k of G.CARS) k.e = null; Object.assign(c, {e: G.ED[0], x: -266, z: 900, hx: 1, hz: 0, jl: 0}); c.w.set('#6e1f22');
            const g = G.R.getContext(), foto = (d, y) => { Object.assign(m, {X: -266, Z: 900 + d, y, v: 0, yw: 0}); m.d.g.visible = false; for (let i = 0; i < 12; i++) G.draw(1e-6); const w = g.drawingBufferWidth, h = g.drawingBufferHeight, p = new Uint8Array(w * h * 4); G.draw(1e-6); g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, p); return [p, w, h] };
            const beda = (A, B, fx, fy) => { const [a, w, h] = A, b = B[0]; let s = 0, n = 0; for (let y = h * (.5 - fy) | 0; y < h * (.5 + fy); y++) for (let x = w * (.5 - fx) | 0; x < w * (.5 + fx); x++) { const i = (y * w + x) * 4; s += Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]); n++ } return s / n / 3 };
            const o = {}, A = foto(3.2, .5), A2 = foto(3.2, .5); c.jl = .2; const B = foto(3.2, .5); o.diam = beda(A, A2, .45, .45); o.putar = beda(A, B, .45, .45); c.jl = 0; const D = foto(22, 1.4), dk = c.t.dk; c.t.dk = null; const J = foto(22, 1.4); c.t.dk = dk; o.lod = beda(D, J, .09, .06); G.sv.cam = 0;
            const s0 = c.jl; G.toCity(-300, 700, 0); const k = G.CARS.find(c => c.e && c.v > 3), j0 = k.jl; for (let i = 0; i < 30; i++) G.sim(1/60); o.jarak = k.jl - j0; o.v = k.v; const q = G.CARS.find(c => c.e); q.v = 0; return o }''')
        cek('roda berputar menurut jarak dan diam saat berhenti', r['putar'] > r['diam'] + .15 and r['jarak'] > .5, r); cek('bentuk jauh mirip bentuk dekat', r['lod'] < 1.2, r['lod'])
        r = pg.evaluate('''() => { const G = droneLiar, o = {kendaraan: 0, tanpaKotak: 0, kurang: []}; for (const t of G.TR) { const A = t.ak || []; o.kendaraan += A.length; for (const a of A) { let ada = false; for (const b of t.OB) if (b.z && Math.abs(b.z - a.hl * 2) < .01) { const s = (b.s + b.z / 2) / t.D, k = Math.round(s) % t.px.length; if (Math.hypot(t.px[k] - a.x, t.pz[k] - a.z) < t.ww[k] + 2) { ada = true; break } } if (!ada) o.tanpaKotak++ }
          /* jatah salinan di HP 65%: yang terlihat bersamaan tidak boleh lebih dari itu */
          for (let i = 0; i < t.px.length; i += 10) { const c = {}; for (const a of A) if (Math.hypot(a.x - t.px[i], a.z - t.pz[i]) < 400) c[a.t.m3] = (c[a.t.m3] || 0) + 1; for (const v of G.VT) { const j = v.m3 === 'angkot' ? 40 : Math.ceil(v.n * .65); if (c[v.m3] > j) o.kurang.push([t.name, v.m3, c[v.m3], j]) } } } o.kurang = o.kurang.slice(0, 4); return o }''')
        cek('kendaraan penghalang punya tabrakan dan selalu tergambar', r['kendaraan'] > 60 and not r['tanpaKotak'] and not r['kurang'], r); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def bangunan():
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 900, 560); pg.wait_for_function('droneLiar.BGM.length >= 18', timeout=20000)
        r = pg.evaluate('''() => { const G = droneLiar, o = {luar: [], jalur: [], ganda: 0}; G.manual = true; G.setGQ(1); for (const p of G.BGM.filter((p, i, a) => a.findIndex(q => q.k === p.k) === i)) { const a = p.dekatM.geometry.attributes.position.array, K = -p.fz, Q = p.fx; for (let i = 0; i < a.length; i += 3) { const x = a[i], y = a[i + 1], z = a[i + 2]; if (Math.abs(x) > 11 || z < -13.5 || z > 12 || y > 8.8) o.luar.push([p.k, x, y, z]); /* jalur masuk: tidak ada hiasan setinggi terbang yang tidak punya tabrakan */ if (y > .3 && y < 5 && Math.abs(x) < 6 && z < 5) o.jalur.push([p.k, +x.toFixed(1), +y.toFixed(1), +z.toFixed(1)]) } }
          for (const p of G.BGM) { G.toCity(p.x + p.fx * 20, p.z + p.fz * 20, 0); G.draw(1/60); if (p.dekatM.visible === p.jauhM.visible) o.ganda++ } G.showroom('shop'); G.draw(1/60); const s = document.querySelector('#stats').getBoundingClientRect(), t = document.querySelector('#sheet').getBoundingClientRect(); o.panel = s.bottom <= t.top + 2; return o }''')
        cek('garasi dan SPKLU di dalam lahannya', not r['luar'], r['luar'][:3]); cek('jalur masuk bebas hiasan', not r['jalur'], r['jalur'][:4]); cek('bentuk dekat dan jauh tidak tampil bersamaan', r['ganda'] == 0, r['ganda']); cek('panel statistik tidak tertutup', r['panel']); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def tempat():
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 640, 400); pg.on('console', lambda m: m.type == 'error' and 'hader' in m.text and galat.append(m.text[:300])); pg.evaluate('droneLiar.manual = true; droneLiar.setGQ(1)')
        for id in pg.evaluate('[...droneLiar.HIAS]'):
            pg.evaluate('id => { const G = droneLiar, v = G.TMP.find(v => v.id === id); G.toCity(v.x, v.z - 40, 0); G.draw(1/60) }', id); pg.wait_for_function('id => droneLiar.TMP.find(v => v.id === id).hias', arg=id, timeout=15000)
            r = pg.evaluate('''id => { const G = droneLiar, v = G.TMP.find(v => v.id === id), t = G.TR[v.tr], g = v.hias.geometry, a = g.attributes.position.array, o = {masuk: 0, contoh: [], tri: g.index.count / 3}; for (let i = 0; i < a.length; i += 3) { const x = a[i] + v.x, y = a[i + 1], z = a[i + 2] + v.z; for (let k = 0; k < t.N; k += 2) { const q = y - t.py[k]; if (q < .45 || q > t.tt[k] - .35) continue; const dx = x - t.px[k], dz = z - t.pz[k]; if (Math.abs(dx * -t.tz[k] + dz * t.tx[k]) < t.ww[k] - .55 && Math.abs(dx * t.tx[k] + dz * t.tz[k]) < t.D * 1.2) { if (G.near(x, z).some(b => !b.r && y > b.y0 - .2 && y < b.H + .2 && Math.abs((x - b.cx) * b.ux + (z - b.cz) * b.uz) < b.a + .2 && Math.abs(-(x - b.cx) * b.uz + (z - b.cz) * b.ux) < b.b + .2) || (id === 'taman' && y > 4.2 && Math.hypot(a[i] - 9.6, a[i + 2] - 23) < 4.3)) break; /* melapisi benda padat, atau atap komidi putar yang sudah ada di index.html */ o.masuk++; if (o.contoh.length < 4) o.contoh.push([a[i], y, a[i + 2]].map(v => +v.toFixed(1))); break } } } G.draw(1/60); o.tampil = v.hias.visible; return o }''', id)
            cek(f'hiasan {id} tidak masuk jalur', r['masuk'] == 0, r); cek(f'hiasan {id} ringan dan tampil', r['tri'] < 60000 and r['tampil'], r['tri'])
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def pohon():
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 640, 400); pg.on('console', lambda m: m.type == 'error' and galat.append(m.text[:200])); pg.wait_for_function('droneLiar.DKP.length === 4', timeout=20000)
        r = pg.evaluate('''() => { const G = droneLiar, o = {hilang: 0, ganda: 0, jenis: new Set(), beda: 0}; G.manual = true; G.setGQ(2); let n = 0, m = 0; for (const t of G.TL.values()) { n += t.ph.length; m += t.dk.reduce((s, k) => s + k.count, 0); for (const k of t.dk) o.jenis.add(k.userData.j); if (t.jh.reduce((s, k) => s + k.count, 0) !== t.ph.length) o.beda++ } o.n = [n, m]; o.jenis = o.jenis.size;
          G.toCity(100, -640, 0); G.me.y = 3; for (let i = 0; i < 5; i++) G.draw(1/60); o.dekat = G.DKP.reduce((s, k) => s + k.count, 0); const c = G.cam.position; let harus = 0; for (const t of G.TL.values()) for (const a of t.ph) if (Math.hypot(a[0] - c.x, a[1] - c.z) < 44) harus++; o.harus = harus; o.tri = G.DKP.map(k => k.geometry.index.count / 3); G.showroom('home'); G.draw(1/60); o.menu = G.DKP.reduce((s, k) => s + k.count, 0); return o }''')
        cek('semua pohon punya bentuk sedang dan jauh', r['n'][0] == r['n'][1] and not r['beda'] and r['jenis'] == 4, r['n']); cek('pohon dekat memakai bentuk rinci', 0 < r['dekat'] <= r['harus'] and r['menu'] == 0, [r['dekat'], r['harus']]); cek('pohon cukup ringan', max(r['tri']) < 1000, r['tri'])
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

if __name__ == '__main__': jalankan(__file__, {'drone': drone, 'kendaraan': kendaraan, 'pohon': pohon, 'bangunan': bangunan, 'tempat': tempat})
