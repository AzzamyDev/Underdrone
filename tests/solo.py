"""Uji main sendiri: peta, tabrakan, lalu lintas, gambar, semua balapan sampai finis, dan lima tempat rintangan.

    python tests/solo.py            semua bagian bersamaan
    python tests/solo.py balapan    satu bagian: peta, tabrakan, lalulintas, gambar, balapan, jalanan, lawan, gedung, mal, pabrik, taman, stasiun
"""
from alat import buka, cek, halaman, jalankan

AWAL = '() => { const G = droneLiar; G.manual = true; G.setGQ(0); G.sv.bat = 100 }'

def peta():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); js = pg.evaluate; js(AWAL)
        r = js('''() => { const G = droneLiar, n = [...G.TL.values()].reduce((s, t) => s + t.b.length, 0), o = {bangunan: n, tertutup: 0, poi: [], sempit: 99};
          for (const t of G.TR) if (!t.gd) for (let i = 0; i < t.N; i++) { o.sempit = Math.min(o.sempit, t.ww[i]); for (const k of G.near(t.px[i], t.pz[i])) if (k.y0 < 5 && k.H > 1 && G.keB(k, t.px[i], t.pz[i]) < t.ww[i] - .3) o.tertutup++ }
          for (const p of G.POI) { const x = p.x + p.fx * 9, z = p.z + p.fz * 9; if (p.k !== 'balap' && (G.near(p.x, p.z).some(k => k.y0 < 3 && G.keB(k, p.x, p.z) < 1) || G.keJalan(x, z, 12).e === null)) o.poi.push(p.n) }
          o.jembatan = G.TR.map(t => t.OB.filter(o => o.tetap).length); o.lolos = 0; G.TR.forEach(t => { if (!t.gd) for (let i = 0; i < t.N; i++) if (G.near(t.px[i], t.pz[i]).some(k => k.y0 >= 5 && k.y0 < 8.6 && G.keB(k, t.px[i], t.pz[i]) < 0) && !t.OB.some(o => o.tetap && Math.abs(o.s - i * t.D) < 6)) o.lolos++ }); o.jenis = ['garasi', 'spklu', 'balap'].map(k => G.POI.filter(p => p.k === k).length); return o }''')
        cek('bangunan asli termuat', r['bangunan'] > 7000, r['bangunan'])
        cek('lintasan bebas dari bangunan', r['tertutup'] == 0, f"sempit {r['sempit']} m")
        cek('garasi dan SPKLU kosong dan di tepi jalan', not r['poi'] and r['jenis'] == [4, 14, 15], r['poi'] or r['jenis'])
        cek('jembatan penyeberangan menjadi rintangan', r['lolos'] == 0 and sum(r['jembatan']) > 0, [r['jembatan'], r['lolos']])
        r = js('''() => { const G = droneLiar, o = []; for (const p of G.POI.filter(p => p.k === 'garasi')) { G.sv.g = G.POI.indexOf(p); G.fromGarage(); const m = G.me; o.push(G.near(m.X, m.Z).every(k => m.y > k.H || m.y < k.y0 || G.keB(k, m.X, m.Z) > .4)) } G.sv.g = 0; return o }''')
        cek('keluar dari tiap garasi tidak tersangkut', all(r), r)
        r = js('''() => { const G = droneLiar; G.toCity(100, -640, 0); G.me.y = 25; G.sv.bat = 100; G.key.g = 1; let d = 0, X = 100, Z = -640; for (let i = 0; i < 60 * 25; i++) { G.me.y = 25; if (Math.hypot(G.me.X - 100, G.me.Z + 640) > 180) { G.me.X = 100; G.me.Z = -640; X = 100; Z = -640 } G.sim(1/60); d += Math.hypot(G.me.X - X, G.me.Z - Z); X = G.me.X; Z = G.me.Z } G.key.g = 0;
          const pakai = 100 - G.sv.bat; G.sv.bat = 100; let jauh = 0; const S = G.POI.filter(p => p.k === 'spklu'); for (let x = G.B0[0]; x <= G.B0[1]; x += 80) for (let z = G.B0[2]; z <= G.B0[3]; z += 80) jauh = Math.max(jauh, Math.min(...S.map(p => Math.hypot(p.x - x, p.z - z)))); return {tempuh: d / pakai * 100, jauh} }''')
        cek('baterai standar cukup melintasi kota', r['tempuh'] > 3500 and r['jauh'] < 900, f"{r['tempuh']:.0f} m sekali isi, SPKLU terjauh {r['jauh']:.0f} m")
        r = js('''() => { const G = droneLiar; G.toCity(-262, 430, 0); G.hud(); G.hud(); G.hud(); const area = document.querySelector('#area').textContent; G.openMap(); return {area, tombol: document.querySelectorAll('#pl button').length, osm: document.querySelector('#osm').textContent} }''')
        cek('nama jalan dan peta', 'Thamrin' in r['area'] and r['tombol'] == 33, r['area'])
        mo = js('''() => { const G = droneLiar, M = window.KOTA.monas, baca = (a, s) => { const q = []; let x = 0, z = 0; for (let i = s; i < a.length; i += 2) { x += a[i]; z += a[i + 1]; q.push([x / 10, z / 10]) } return q }, J = M.jalur.map(a => [a[0] / 10, baca(a, 2)]); let pohon = 0; for (const t of G.TL.values()) for (const p of t.ph) for (const [w, q] of J) for (let i = 1; i < q.length; i++) { const a = q[i - 1], b = q[i], dx = b[0] - a[0], dz = b[1] - a[1], u = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz || 1))); if (Math.hypot(p[0] - a[0] - dx * u, p[1] - a[1] - dz * u) < w) pohon++ } return {n: [M.jalur.length, M.plaza.length, M.hijau.length, M.kolam.length, M.patung.length], pohon} }''')
        cek('Monas rinci: jalur, plaza, taman, kolam, patung', mo['n'][0] > 250 and mo['n'][1] >= 5 and mo['n'][2] > 200 and mo['n'][3] >= 4 and mo['n'][4] >= 1, mo['n']); cek('tidak ada pohon di tengah jalur Monas', mo['pohon'] == 0, mo['pohon'])
        cek('sumber peta dicantumkan', 'OpenStreetMap contributors' in r['osm'])
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def tabrakan():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL)
        r = pg.evaluate('''() => { const G = droneLiar; let R = 1; const r = () => (R = R * 16807 % 2147483647) / 2147483647, o = {uji: 0, tembus: [], macet: 0};
          for (let k = 0; k < 420; k++) { const e = G.ED[Math.floor(r() * G.ED.length)], i = Math.max(1, e.q.length >> 1), x = (e.q[i][0] + e.q[i-1][0]) / 2, z = (e.q[i][1] + e.q[i-1][1]) / 2; if (e.L < 12 || x < G.B0[0] || x > G.B0[1] || z < G.B0[2] || z > G.B0[3] || G.near(x, z).some(b => b.y0 < 3 && G.keB(b, x, z) < .4)) continue;
            G.toCity(x, z, r() * 6.28); G.me.y = 1.5 + r() * 18; G.sv.bat = 100; G.key.g = 1; o.uji++; let j = 0, X = x, Z = z;
            for (let i = 0; i < 240; i++) { if (i % 45 === 0) { G.key.l = r() < .3 ? 1 : 0; G.key.r = r() < .3 ? 1 : 0 } G.sim(1/60); const m = G.me; j += Math.hypot(m.X - X, m.Z - Z); X = m.X; Z = m.Z; if (G.near(X, Z).some(b => m.y < b.H && m.y > b.y0 && G.keB(b, X, Z) < -.25)) { o.tembus.push([X | 0, Z | 0, m.y | 0]); break } } if (j < 6) o.macet++ }
          G.key.g = G.key.l = G.key.r = 0; return o }''')
        cek('terbang acak tidak menembus bangunan', r['uji'] > 150 and not r['tembus'], f"{r['uji']} penerbangan {r['tembus'][:3]}")
        cek('terbang acak tidak tersangkut', r['macet'] == 0, r['macet'])
        r = pg.evaluate('''() => { const G = droneLiar; G.toCity(185, -780, 0); G.me.y = 8; G.key.g = 1; for (let i = 0; i < 240; i++) G.sim(1/60); G.key.g = 0; return G.me.Z }''')
        cek('Monas padat', r > -862, round(r))
        r = pg.evaluate('''() => { const G = droneLiar; G.toCity(-262, 700, 0); const c = G.CARS.find(c => c.e && !c.t.m), m = G.me; m.X = c.x; m.Z = c.z; m.y = c.hh + 1; let min = 9; for (let i = 0; i < 40; i++) { m.X = c.x; m.Z = c.z; G.key.d = 1; G.sim(1/60); min = Math.min(min, m.y) } G.key.d = 0; return [min, c.hh] }''')
        cek('mobil padat dari atas', r[0] > r[1], r)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def lalulintas():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL)
        r = pg.evaluate('''() => { const G = droneLiar, o = {n: 0, tembus: 0, lawan: 0, tempat: []}; for (const [x, z] of [[-300, 700], [-745, 900], [600, 900], [-300, -600], [600, -1300]]) { G.toCity(x, z, 0); let v = 0, n = 0, diam = 0, hidup = 0;
            for (let i = 0; i < 60 * 30; i++) { Object.assign(G.me, {X: x, Z: z, y: 20, v: 0}); G.sv.bat = 100; G.sim(1/60); if (i % 30) continue; for (const c of G.CARS) if (c.e) { o.n++; n++; v += c.v; diam += c.v < .1; if (c.e.satu && c.d < 0) o.lawan++; if (G.near(c.x, c.z).some(b => b.r && b.y0 < 2 && G.keB(b, c.x, c.z) < -.5)) o.tembus++ } }
            for (const c of G.CARS) hidup += !!c.e; o.tempat.push([hidup, +(v / n).toFixed(1), Math.round(100 * diam / n)]) } const a = G.KRT.r[0].s; for (let i = 0; i < 900; i++) G.sim(1/60); o.kereta = Math.abs(G.KRT.r[0].s - a); return o }''')
        cek('kendaraan hidup di sekitar pemain', all(t[0] > 60 for t in r['tempat']), r['tempat'])
        cek('kendaraan mengalir', all(t[1] > 4 and t[2] < 30 for t in r['tempat']))
        cek('kendaraan tidak melawan arah', r['lawan'] == 0, r['lawan'])
        cek('kendaraan tidak menembus bangunan', r['tembus'] < r['n'] * .001, f"{r['tembus']} dari {r['n']}")
        cek('KRL berjalan', r['kereta'] > 20, round(r['kereta']))
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def gambar():
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 960, 540)
        r = pg.evaluate('''async () => { const G = droneLiar, R = G.R; G.manual = true; G.setGQ(2); R.info.autoReset = false; let semua = 0; G.S.traverse(o => { if (o.isMesh && o.geometry.index) semua += o.geometry.index.count / 3 * (o.isInstancedMesh ? o.count : 1) }); const o = {semua, tempat: []};
          for (const [x, z] of [[-300, 700], [-300, 1150], [-745, 900], [100, -620], [600, 900]]) for (const w of [0, 1.57, 3.14, 4.71]) { G.toCity(x, z, w); for (let i = 0; i < 24; i++) { Object.assign(G.me, {X: x, Z: z, y: 6, yw: w, v: 0}); G.sim(1/60); G.draw(1/60); if (i % 8 === 0) await new Promise(r => setTimeout(r)) } R.info.reset(); G.draw(1/60); const petak = [...G.TL.values()]; o.tempat.push([R.info.render.triangles, R.info.render.calls, petak.filter(t => t.m.some(m => m.visible && !m.userData.jauh)).reduce((s, t) => s + t.b.length, 0)]) }
          o.shader = R.info.programs.filter(p => p.diagnostics && !p.diagnostics.runnable).length; return o }''')
        t = [a[0] for a in r['tempat']]; n = [a[2] for a in r['tempat']]
        cek('hanya sebagian kota yang digambar', max(t) < r['semua'] * .5, f"terbanyak {max(t)} dari {r['semua']:.0f} segitiga")
        cek('jumlah panggilan gambar wajar', max(a[1] for a in r['tempat']) < 520, max(a[1] for a in r['tempat']))
        cek('bangunan di petak terlihat', max(n) < 3000, f'rata-rata {sum(n) // len(n)}, terbanyak {max(n)}')
        cek('shader jalan', r['shader'] == 0)
        r = pg.evaluate('''async () => { const G = droneLiar; G.toCity(-262, 1100, 0); let hilang = 0, lama = []; for (let i = 0; i < 420; i++) { const z = 1100 - i * .67 * 4; Object.assign(G.me, {X: -262, Z: z, y: 25, yw: 0, v: 40}); G.sim(1/60); const a = performance.now(); G.draw(1/60); if (i > 30) lama.push(performance.now() - a); if (i % 20 === 0) { if (i > 60) for (const t of G.TL.values()) if (t.d < 100 && t.b.length && !t.det) hilang++; await new Promise(r => setTimeout(r)) } } lama.sort((a, b) => a - b); return {hilang, tengah: lama[lama.length >> 1], terlama: lama[lama.length - 3]} }''')
        cek('perabot siap saat terbang cepat', r["hilang"] == 0, f"{r['hilang']} petak terlambat")
        cek('tidak ada bingkai yang tersendat lama', r['terlama'] < max(40, r['tengah'] * 12), f"tengah {r['tengah']:.1f} ms, terlama {r['terlama']:.1f} ms")
        for q in (1, 0): pg.evaluate(f'droneLiar.setGQ({q}); droneLiar.draw(1/60)')
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def balapan():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL)
        for n, mode, t, hits, pos, rintangan in pg.evaluate('''() => { const G = droneLiar; G.sv.menang = 1; G.suasana = 1; return G.EV.map(e => { G.start(e); G.me.auto = true; let i = 0; for (; i < 60 * 300 && G.mode !== 'end'; i++) G.sim(1/60); return [e.n, G.mode, i / 60, G.s.hits, G.s.all.map(a => a[1]), !!e.v] }) }'''):
            cek(f'{n} sampai finis', mode == 'end' and 50 < t < 150, f'{t:.0f} detik, {hits} tabrakan')
            cek(f'{n}: lawan ikut sampai akhir', min(pos) > max(pos) * (.9 if rintangan else .93), pos)
        r = pg.evaluate('''() => { const G = droneLiar; localStorage.setItem('drone-liar', JSON.stringify({uang: 777, od: 3, id: 1, v2: 2, b0: 50, b1: 60, w1: 2})); return 1 }'''); pg.reload(); pg.wait_for_function('window.droneLiar')
        r = pg.evaluate('() => { const s = droneLiar.sv; return [s.uang, s.id, s.b0, s.b1, s.w1, s.v2] }')
        cek('simpanan lama: uang dan drone tetap, rekor direset', r == [777, 1, 0, 0, 2, 3], r)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def lawan():
    """Suasana balapan: makin sering menang makin sering sengit, dan lawan yang sengit memang lebih rapat."""
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); js = pg.evaluate; js(AWAL)
        r = js("""() => { const G = droneLiar, o = {}; let R = 5; Math.random = () => (R = R * 16807 % 2147483647) / 2147483647; const f = (m, n) => { G.sv.menang = m; G.sv.rn = n; const c = [0, 0, 0]; for (let i = 0; i < 3000; i++) { G.pilihSuasana(); c[G.suasana] += 1 / 3000 } return c.map(v => +v.toFixed(2)) }; G.start(G.EV[1]); return {baru: f(0, 0), biasa: f(1, 0), kalah: f(3, -4), menang: f(3, 4)} }""")
        cek('pemain baru tidak mendapat balapan sengit', r['baru'][2] == 0, r['baru']); cek('sengit hanya kadang-kadang, dan mengikuti hasil balapan', .1 < r['biasa'][2] < .3 and r['kalah'][2] < r['biasa'][2] < r['menang'][2] < .55 and r['kalah'][0] > r['biasa'][0], r)
        r = js("""() => { const G = droneLiar, o = []; G.sv.menang = 1; for (const e of [1, 6]) { const s = []; for (const m of [0, 2]) { let j = 0; for (const b of [11, 77, 501]) { let R = b; Math.random = () => (R = R * 16807 % 2147483647) / 2147483647; G.suasana = m; G.start(G.EV[e]); G.me.auto = true; for (let i = 0; i < 60 * 300 && G.mode !== 'end'; i++) G.sim(1/60); const p = G.racers().map(r => r.p); j += (p[0] - Math.max(...p.slice(1))) / 3 } s.push(+j.toFixed(1)) } o.push(s) } return o }""")
        cek('lawan sengit lebih rapat daripada santai', all(a > b + 15 for a, b in r), r)
        r = js("""() => { const G = droneLiar, o = []; G.suasana = 0; G.sv.rn = -3; const jalan = kalah => { G.start(G.EV[1]); G.me.auto = true; for (let i = 0; i < 60 * 300 && G.mode !== 'end'; i++) { if (kalah && G.mode === 'race' && i > 600) G.racers()[1].p = Math.max(G.racers()[1].p, G.me.p + 5); G.sim(1/60) } return G.sv.rn }; o.push(jalan(false), jalan(true), jalan(true)); return o }"""); cek('hasil balapan mengubah hitungan beruntun', r == [1, -1, -2], r)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def rintangan(k):
    """Satu tempat rintangan. k = urutan di TMP."""
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); js = pg.evaluate; js(AWAL); js('k => { window.E = droneLiar.EV[5 + k]; window.V = E.v }', k)
        # lubang di rintangan harus sama dengan lubang di bangunan yang sebenarnya
        r = js("""() => { const G = droneLiar; G.start(E); const O = G.OB, o = {lubang: 0, buntu: [], sempit: []}, bd = new Set(O.map(a => a.bd).filter(Boolean));
          for (const d of bd) { const a = O.find(a => a.bd === d); for (const [x, y] of d.to) { o.lubang++; for (const s of [-.6, 0, .4, .8]) { const p = G.P(a.s + s, x, y); if (G.near(p.x, p.z).some(k => p.y > k.y0 - .2 && p.y < k.H + .2 && G.keB(k, p.x, p.z) < .2)) o.buntu.push([a.s | 0, x.toFixed(1), y.toFixed(1)]) } } }
          /* jalur tengah tidak boleh menembus benda padat yang bukan rintangan */
          o.tertutup = []; const T = V.t; for (let i = 0; i < T.N; i++) { const s = i * T.D; let ada = false; for (let x = -1.6; x <= 1.6 && !ada; x += .8) for (let y = .7; y <= T.tt[i] - .3 && !ada; y += .8) { const p = G.P(s, x, y); ada = !G.near(p.x, p.z).some(k => p.y > k.y0 && p.y < k.H && G.keB(k, p.x, p.z) < .1) } if (!ada) o.tertutup.push(i) }
          /* sepanjang waktu selalu ada celah yang bisa dicapai pada tiap bidang */
          const at = (A, s) => A[Math.round(s / T.D) % T.N], S = O.filter(a => !a.gs).sort((a, b) => a.s - b.s); for (let i = 0; i < S.length;) { const g = S.filter(a => a.s >= S[i].s && a.s < S[i].s + 1.2), w = at(T.ww, S[i].s) - .33, atas = at(T.tt, S[i].s); i += g.length; let min = 9;
            for (let t = 0; t < 45; t += .15) { let m = -9; for (let x = -w; x <= w; x += .3) for (let y = .4; y <= atas; y += .3) { let c = 9; for (const a of g) if (!a.pecah) c = Math.min(c, G.celah(a, x, y, t)); m = Math.max(m, c) } min = Math.min(min, m) } if (min < .3) o.sempit.push([g[0].s | 0, g[0].n, +min.toFixed(2)]) } return o }""")
        cek('lubang di rute benar-benar terbuka', r['lubang'] >= 3 and not r['buntu'], r['buntu'][:4] or r['lubang'])
        cek('lintasan tidak tertutup bangunan', not r['tertutup'], r['tertutup'][:6]); cek('rintangan bergerak tidak pernah buntu', not r['sempit'], r['sempit'])
        r = js("""() => { const G = droneLiar, o = {}; G.start(E); G.me.auto = true; let i = 0; for (; i < 60 * 5; i++) G.sim(1/60); for (const q of V.pecah) for (let k = 0; k < 40 && !q.hancur; k++) { const m = G.me; if (!k) m.p = q.s - 1; m.x = q.x; m.y = q.y; m.v = 15; m.vx = m.vy = m.inv = 0; G.sim(1/60) } o.utuh = V.pecah.filter(p => !p.hancur).map(p => p.n); o.pecah = V.pecah.length; G.start(E); G.me.auto = true; i = 0; for (; i < 60 * 200 && G.mode !== 'end'; i++) G.sim(1/60); o.lawan = [G.mode, i / 60 | 0, G.racers().map(r => r.p | 0)]; G.start(E); o.pulih = V.pecah.every(p => !p.hancur && p.m.visible); return o }""")
        cek('benda pecah saat ditembus, pulih saat diulang', r['pecah'] >= 2 and not r['utuh'] and r['pulih'], r['utuh'] or r['pecah']); cek('AI tidak macet dan rapat', r['lawan'][0] == 'end' and min(r['lawan'][2]) > max(r['lawan'][2]) * .88, r['lawan'])
        # medali: batas waktu diganti supaya tiap hasil keluar, dari yang terendah
        r = js("""() => { const G = droneLiar, asli = V.medali, o = []; for (const m of [[1, 2, 3], [1, 2, 999], [1, 999, 999], [999, 999, 999], [999, 999, 999]]) { V.medali = m; const u = G.sv.uang; G.start(E, null, true); G.me.auto = true; for (let i = 0; i < 60 * 200 && G.mode !== 'end'; i++) G.sim(1/60); const mepet = +document.querySelector('#od').innerText.match(/mepet[^R]*Rp([\\d.]+)/)[1].replace('.', ''); o.push([document.querySelector('#ot').textContent, G.sv['m' + E.i], G.sv.uang - u - mepet, G.racers().length]) } V.medali = asli; return [o, G.sv['t' + E.i]] }""")
        cek('medali dan hadiah', [a[:3] for a in r[0]] == [['Belum dapat medali', 0, 50], ['Medali perunggu!', 1, 200], ['Medali perak!', 2, 350], ['Medali emas!', 3, 600], ['Medali emas!', 3, 150]] and all(a[3] == 1 for a in r[0]) and 40 < r[1] < 150, f'terbaik {r[1]:.0f} detik')
        # pemain bertombol: bisa diselesaikan dengan wajar
        r = js("""() => { const G = droneLiar, K = G.key; G.start(E, null, true); const m = G.me; m.lane = 0; m.tgt = {x: 0, y: 2.4}; for (let i = 0; i < 60 * 250 && G.mode !== 'end'; i++) { if (i % 12 === 0) { G.bidik(m); const x = m.tgt.x - m.x, y = m.tgt.y - m.y; K.ar = +(x > .22); K.al = +(x < -.22); K.u = +(y > .2); K.d = +(y < -.2); K.b = +(m.rem_ < .72 && m.v > 24); K.g = 1 - K.b } G.sim(1/60) } for (const k in K) K[k] = 0; return [G.mode, G.clock, G.s.hits, V.medali] }""")
        cek('pemain biasa sampai finis dan dapat medali', r[0] == 'end' and r[3][0] < r[1] < r[3][2], f'{r[1]:.0f} detik, {r[2]} tabrakan, batas {r[3]}')
        # layar pilihan
        js('() => { const G = droneLiar; G.toCity(E.x, E.z, 0); G.hud(); G.hud(); G.hud() }'); pg.keyboard.press('f')
        a = js("[!document.querySelector('#pilih').hidden && droneLiar.mode === 'roam', document.querySelector('#pih').textContent === E.n]"); pg.keyboard.press('Escape'); a.append(js("document.querySelector('#pilih').hidden"))
        pg.keyboard.press('f'); pg.click('#pi2'); a.append(js("droneLiar.mode === 'count' && droneLiar.lw && droneLiar.racers().length === 1 && droneLiar.TR[E.t] === V.t"))
        js("() => { droneLiar.toCity(E.x, E.z, 0) }"); pg.keyboard.press('f'); pg.keyboard.press('Enter'); a.append(js("droneLiar.mode === 'count' && !droneLiar.lw && droneLiar.racers().length === 4")); cek('layar pilihan: buka, tutup, lawan waktu, lawan drone', all(a), a)
        # jelajah bebas mulai dari titik-titik di rute
        r = js("""() => { const G = droneLiar, T = V.t; let R = 3; const r = () => (R = R * 16807 % 2147483647) / 2147483647, o = {uji: 0, tembus: [], jatuh: []}, titik = (i, x, y) => ({x: T.px[i] - T.tz[i] * x, y: T.py[i] + y, z: T.pz[i] + T.tx[i] * x}); for (let k = 0; k < 240; k++) { const i = Math.floor(r() * T.N), p = titik(i, (r() - .5) * 4, 1 + r() * 3); if (G.near(p.x, p.z).some(b => p.y > b.y0 - .5 && p.y < b.H + .5 && G.keB(b, p.x, p.z) < .5)) continue; G.toCity(p.x, p.z, r() * 6.28); G.me.y = p.y; G.sv.bat = 100; G.key.g = 1; o.uji++;
            for (let i = 0; i < 240; i++) { if (i % 40 === 0) { G.key.l = +(r() < .3); G.key.r = +(r() < .3); G.key.u = +(r() < .3); G.key.d = +(r() < .4) } G.sim(1/60); const m = G.me, q = [m.X - V.x | 0, +m.y.toFixed(1), m.Z - V.z | 0]; if (m.y < G.lantaiKota(m.X, m.Z, m.y) + .35) { o.jatuh.push(q); break } if (G.near(m.X, m.Z).some(b => m.y > b.y0 && m.y < b.H && G.keB(b, m.X, m.Z) < -.12)) { o.tembus.push(q); break } } } for (const k in G.key) G.key[k] = 0; return o }""")
        cek('jelajah bebas tidak menembus lantai atau tembok', r['uji'] > 90 and not r['tembus'] and not r['jatuh'], f"{r['uji']} penerbangan {r['tembus'][:4]} {r['jatuh'][:4]}")
        if k == 4:
            r = js("""() => { const G = droneLiar, T = V.t, lewat = (a, b) => { G.toCity(T.px[a], T.pz[a], 0); const m = G.me; m.y = T.py[a] + 1.5; let min = 9; for (let i = a, n = 0; i < b && n < 900; n++) { if (Math.hypot(T.px[i + 1] - m.X, T.pz[i + 1] - m.Z) < 2.5) i++; { m.yw = Math.atan2(-(T.px[i + 1] - m.X), -(T.pz[i + 1] - m.Z)); G.key.g = 1; G.key.d = m.y > T.py[i] + 1.5 ? 1 : 0; G.key.u = m.y < T.py[i] + 1 ? 1 : 0; m.v = Math.min(m.v, 12); G.sim(1/60) } min = Math.min(min, m.y) } G.key.g = G.key.d = G.key.u = 0; return [min, m.y] }; const i0 = T.py.findIndex(y => y < -.1) - 6; const turun = lewat(i0, i0 + 34); G.toCity(V.x - 20, V.z + 10, 0); G.me.y = 2; G.key.d = 1; for (let i = 0; i < 90; i++) G.sim(1/60); G.key.d = 0; return {turun, tanah: G.me.y} }""")
            cek('bisa terbang turun ke stasiun saat jelajah kota', r['turun'][0] < -5, r['turun']); cek('tanah di atas terowongan tetap padat', r['tanah'] > .1, r['tanah'])
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def adegan():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL)
        r = pg.evaluate('''() => { const G = droneLiar, o = {dinding: [], hitung: [], hasil: 0}; G.sv.menang = 1; G.paksaAdegan = true; for (const e of G.EV) { G.start(e); G.me.auto = true; let n = 0; for (; n < 900 && G.adegan; n++) { G.sim(1/60); if (n % 6 === 0) { G.draw(1/60); const c = G.cam.position; if (G.inside(c.x, c.z, c.y)) o.dinding.push([e.n, 'mulai', +(n / 60).toFixed(1)]) } } o.hitung.push(+(n / 60).toFixed(1), G.mode === 'count' && G.clock === 0); G.me.p = G.s.L * e.laps - 1; for (let i = 0; i < 400 && G.mode !== 'end'; i++) G.sim(1/60); for (n = 0; n < 900 && G.adegan; n++) { G.sim(1/60); if (n % 6 === 0) { G.draw(1/60); const c = G.cam.position; if (G.inside(c.x, c.z, c.y)) o.dinding.push([e.n, 'finis', +(n / 60).toFixed(1)]) } } if (G.mode === 'end' && !document.querySelector('#over').hidden) o.hasil++ } o.n = G.EV.length; return o }''')
        cek('kamera adegan tidak masuk dinding', len(r['dinding']) <= 3, r['dinding'][:8]); cek('hitung mundur menunggu adegan selesai', all(5 < a < 5.5 for a in r['hitung'][::2]) and all(r['hitung'][1::2]), r['hitung'][:4]); cek('papan hasil muncul setelah adegan finis', r['hasil'] == r['n'], [r['hasil'], r['n']])
        pg.evaluate('() => { const G = droneLiar; G.start(G.EV[1]); for (let i = 0; i < 40; i++) G.sim(1/60) }'); pg.keyboard.press('w'); r = pg.evaluate("[!droneLiar.adegan, droneLiar.mode, document.querySelector('#over').hidden]"); cek('adegan bisa dilewati', r == [True, 'count', True], r)
        r = pg.evaluate("() => { const G = droneLiar; G.sv.cs = 0; G.start(G.EV[1]); return !!G.adegan }"); cek('adegan bisa dimatikan', not r); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def jalanan():
    """Adegan rintangan di balapan jalanan: bentuk dan tabrakannya cocok, selalu ada jalan lewat, dan sama di semua perangkat."""
    SUSUN = '() => JSON.stringify(droneLiar.EV.filter(e => !e.v).map(e => droneLiar.TR[e.t].OB.map(o => [o.n, +o.s.toFixed(2), +o.x.toFixed(2), +o.y.toFixed(2), +o.hx.toFixed(2), +o.hy.toFixed(2)])))'
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); js = pg.evaluate; js(AWAL); pg.wait_for_function('Object.keys(droneLiar.RTM).length > 15', timeout=30000)
        r = js("""() => { const G = droneLiar, o = {adegan: 0, tiang: [], jemuran: 0, jenis: new Set()}; for (const e of G.EV) { if (e.v || e.duel) continue; const t = G.TR[e.t]; for (const g of new Set(t.OB.map(b => b.gr).filter(Boolean))) { o.adegan++; o.jenis.add(g.n); if (g.n === 'layang') o.tiang.push(t.rt.filter(r => r.n.startsWith('pilar') && r.s >= g.s && r.s < g.s + 60).length) } o.jemuran += t.OB.filter(b => /Jemuran|^Kabel$/.test(b.n)).length } return {...o, jenis: o.jenis.size} }""")
        cek('tiang selalu berderet, tidak ada jemuran di jalan', min(r['tiang']) >= 4 and r['jemuran'] == 0 and r['jenis'] >= 12, r)
        r = js("""() => { const G = droneLiar, T = THREE, o = {}, v = new T.Vector3(), beda = {}, kosong = {};
  for (const e of G.EV) { if (e.v || e.duel) continue; G.start(e); const t = G.TR[e.t], n = t.px.length, D = t.D, A = t.OB.filter(b => b.gr);
    const ke = (x, z, s0) => { let m = 1e9, k = 0; const i0 = Math.floor(s0 / D); for (let j = i0 - 10; j <= i0 + 10; j++) { const i = ((j % n) + n) % n, d = (t.px[i] - x) ** 2 + (t.pz[i] - z) ** 2; if (d < m) { m = d; k = i } } const dx = x - t.px[k], dz = z - t.pz[k]; return [k * D + dx * t.tx[k] + dz * t.tz[k], -dx * t.tz[k] + dz * t.tx[k], t.ww[k]] };
    for (const r of t.rt) { const g = G.RTM[r.n].d.geometry.attributes.position, dekat = A.filter(b => Math.abs(b.s - r.s) < 26); let buruk = 0, y = 0, jml = 0;
      for (let i = 0; i < g.count; i += 1 + (g.count >> 10)) { v.fromBufferAttribute(g, i).applyMatrix4(r.M); if (v.y < .5 || v.y > 8.5) continue; const [s, x, w] = ke(v.x, v.z, r.s); if (Math.abs(x) > w - .13) continue; jml++; let m = 1e9;
        for (const b of dekat) { const dl = b.z ? Math.max(b.s - s, s - b.s - b.z, 0) : Math.max(0, Math.abs(s - b.s) - .7), q = b.g ? b.g(x, v.y) : Math.max(Math.abs(x - b.x) - b.hx, Math.abs(v.y - b.y) - b.hy); m = Math.min(m, Math.max(dl - .3, q)) } if (m > buruk) { buruk = m; y = v.y } }
      const k = beda[r.n] ||= [0, 0, 0]; if (buruk > k[0]) beda[r.n] = [+buruk.toFixed(2), +y.toFixed(1), jml] } }
  return beda }""")
        r = {k: v for k, v in r.items() if v[0] > .35 and not (k == 'gapura' and v[1] > 6.4)}; cek('bentuk rintangan tidak keluar dari tabrakannya', not r, r)
        # jalan lewat: dari mana pun di awal adegan, bergeser paling cepat 0,3 m tiap meter maju
        r = js("""() => { const G = droneLiar, o = {n: 0, buntu: [], sempit: 9}, d = .3; for (const e of G.EV) { if (e.v || e.duel) continue; const t = G.TR[e.t], n = t.px.length; for (const g of new Set(t.OB.map(b => b.gr).filter(Boolean))) { o.n++; const A = t.OB.filter(b => b.gr === g), a = Math.min(...A.map(b => b.s)) - 1, z = Math.max(...A.map(b => b.s + (b.z || .5))) + 1; let S = null; for (let s = a; s < z; s += 1) { const w = t.ww[Math.floor(s / t.D) % n] - .4, B = A.filter(b => s + 1 >= b.s && s <= b.s + (b.z || .3)), nx = Math.floor(w / d), N = new Set(); for (let i = -nx; i <= nx; i++) for (let j = 2; j <= 27; j++) { if (S) { let ok = false; for (let u = -1; u < 2 && !ok; u++) for (let v = -1; v < 2; v++) if (S.has((i + u) * 100 + j + v)) { ok = true; break } if (!ok) continue } const x = i * d, y = j * d; if (B.every(b => (b.g ? b.g(x, y) : Math.max(Math.abs(x - b.x) - b.hx, Math.abs(y - b.y) - b.hy)) > .35)) N.add(i * 100 + j) } S = N; if (!S.size) { o.buntu.push([e.n, g.n, Math.round(s)]); break } o.sempit = Math.min(o.sempit, +(S.size * d * d).toFixed(1)) } } } return o }""")
        cek('setiap adegan bisa dilewati', r['n'] > 200 and not r['buntu'] and r['sempit'] > 3, r)
        r = js("""() => { const G = droneLiar, o = []; for (const [e, n] of [[1, 'Tiang'], [0, 'Tenda hajatan']]) { G.start(G.EV[e]); for (let i = 0; i < 300 && G.mode !== 'race'; i++) G.sim(1/60); const b = G.OB.find(b => b.n === n), m = G.me; for (const r of G.racers()) if (r !== m) r.p = 0; if (n === 'Tiang') { Object.assign(m, {p: b.s - 12, x: 0, y: 3, v: 40, vx: 0, vy: 0, inv: 0}); G.key.g = 1; const h = G.s.hits; let mx = 0; for (let i = 0; i < 90; i++) { G.sim(1/60); mx = Math.max(mx, m.p) } o.push(G.s.hits - h, mx < b.s) } else { Object.assign(m, {p: b.s + 4, x: .5, y: 2, v: 20, vx: 0, vy: 0, inv: 0}); G.key.g = 1; G.key.u = 1; let geser = 0, tembus = 0; for (let i = 0; i < 20; i++) { const x = m.x; G.sim(1/60); geser = Math.max(geser, Math.abs(m.x - x)); if (m.p < b.s + b.z && m.y > b.y - b.hy + .05) tembus++ } o.push(+geser.toFixed(2), tembus) } G.key.g = G.key.u = 0 } return o }""")
        cek('menabrak tiang memantul, naik di bawah tenda tertahan tanpa terlempar ke samping', r[0] >= 1 and r[1] and r[2] < .2 and r[3] == 0, r)
        r = js("""() => { const G = droneLiar, R = G.R, o = {segitiga: 0, panggil: 0}; R.info.autoReset = false; const hit = () => Object.values(G.RTM).reduce((s, m) => s + m.d.count + (m.j ? m.j.count : 0), 0); for (const e of [0, 1, 3]) { G.start(G.EV[e]); for (let p = 0; p < G.TR[G.EV[e].t].L; p += 160) { G.me.p = p; for (let i = 0; i < 3; i++) G.draw(1/60); R.info.reset(); G.draw(1/60); o.segitiga = Math.max(o.segitiga, R.info.render.triangles); o.panggil = Math.max(o.panggil, R.info.render.calls); o.terbanyak = Math.max(o.terbanyak || 0, hit()) } } G.toCity(100, -640, 0); G.draw(1/60); o.kota = hit(); return o }""")
        cek('rintangan hanya digambar saat balapan dan bebannya wajar', r['kota'] == 0 and r['terbanyak'] > 20 and r['segitiga'] < 900000 and r['panggil'] < 620, r)
        susun = js(SUSUN); c = b.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True); hp = c.new_page(); hp.route('**/rintangan.glb', lambda q: q.abort()); hp.goto(srv.url); hp.wait_for_function('window.droneLiar', timeout=30000)
        cek('susunan rintangan di HP sama dengan di PC', hp.evaluate(SUSUN) == susun and len(susun) > 5000, len(susun))
        r = hp.evaluate("() => { const G = droneLiar; G.manual = true; G.start(G.EV[1]); G.draw(1/60); const t = G.TR[1]; return [t.ks.visible, t.ks.geometry.index.count > 1000, Object.keys(G.RTM).length] }"); cek('selama model belum terunduh, bentuk sederhananya terlihat', r == [True, True, 0], r); c.close()
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

if __name__ == '__main__': jalankan(__file__, {'peta': peta, 'tabrakan': tabrakan, 'lalulintas': lalulintas, 'gambar': gambar, 'balapan': balapan, 'jalanan': jalanan, 'lawan': lawan, 'adegan': adegan, **{n: (lambda k=k: rintangan(k)) for k, n in enumerate(['gedung', 'mal', 'pabrik', 'taman', 'stasiun'])}})
