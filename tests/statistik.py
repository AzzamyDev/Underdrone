"""Uji statistik pengunjung: hitungan, penyimpanan, privasi, dan halaman /visitors.

    python tests/statistik.py            semua bagian bersamaan
    python tests/statistik.py hitung     satu bagian: hitung, simpan, halaman
"""
import json, pathlib, subprocess, tempfile, time, urllib.error, urllib.request
from alat import ROOT, buka, cek, halaman, jalankan

data = lambda srv: json.loads(urllib.request.urlopen(srv.url + 'visitors/data').read())

def hitung():
    """browser sungguhan dengan putaran game asli"""
    with buka() as (srv, b):
        a = b.new_context(viewport={'width': 640, 'height': 400}); pg = a.new_page(); galat = []; pg.on('pageerror', lambda e: galat.append(str(e))); kirim, terima = [], []
        pg.on('websocket', lambda w: (w.on('framesent', lambda f: kirim.append(str(f))), w.on('framereceived', lambda f: terima.append(str(f)))))
        siap = lambda p: (p.goto(srv.url), p.wait_for_function('window.droneLiar && droneLiar.NT.on', timeout=30000), p.evaluate('droneLiar.setGQ(0)')); siap(pg); time.sleep(2.2); d = data(srv)
        cek('satu kunjungan, sedang di menu', [d['hari']['k'], d['hari']['u'], d['online']['total'], d['online']['menu']] == [1, 1, 1, 1] and d['hari']['main'] == 0, d['online'])
        pg.evaluate('droneLiar.toCity(100, -640, 0)'); time.sleep(5); d = data(srv); kota = d['harian'][-1]['kota']; cek('terbang di kota dihitung', 3 <= kota <= 7 and d['online']['kota'] == 1, [kota, d['online']])
        pg.keyboard.press('p'); time.sleep(.4); a0 = data(srv); time.sleep(4.5); d = data(srv); cek('jeda tidak dihitung', d['harian'][-1]['kota'] - kota <= 2 and d['online']['menu'] == 1, [kota, d['harian'][-1], d['online']]); pg.keyboard.press('p')
        pg.evaluate('droneLiar.sv.cs = 0; droneLiar.start(droneLiar.EV[1])'); time.sleep(5); pg.keyboard.press('p'); time.sleep(.5); pg.keyboard.press('p'); time.sleep(2.2); d = data(srv); cek('balapan dihitung, jeda di tengahnya bukan balapan baru', d['harian'][-1]['balap'] >= 3 and d['balapan'] == [[1, 1]] and d['online']['balap'] == 1, [d['harian'][-1], d['balapan']])
        siap(pg); lain = a.new_page(); siap(lain); time.sleep(2.2); d = data(srv); cek('muat ulang dan tab kedua tetap satu kunjungan', d['hari']['k'] == 1 and d['hari']['u'] == 1 and d['online']['total'] == 2, [d['hari'], d['online']])
        c = b.new_context(viewport={'width': 640, 'height': 400}); p2 = c.new_page(); siap(p2); time.sleep(2.2); d = data(srv); cek('browser lain: kunjungan dan pengunjung kedua', d['hari']['k'] == 2 and d['hari']['u'] == 2 and d['online']['puncak'] == 3 and sum(d['jam']) == 2, d['hari'])
        kode = [x.evaluate("localStorage.getItem('drone-liar-kunjungan')") for x in (pg, p2)]; mentah = urllib.request.urlopen(srv.url + 'visitors/data').read().decode()
        cek('kode pengunjung hanya dikirim ke server, tidak ke pemain lain atau halaman', all(len(k) == 20 for k in kode) and kode[0] != kode[1] and any(kode[0] in f for f in kirim) and not any(k in f for k in kode for f in terima) and not any(k in mentah for k in kode + ['garam', '"id"', 'sesi']), [len(kirim), len(terima)])
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def simpan():
    """statistik.js langsung, dengan jam tiruan"""
    f = pathlib.Path(tempfile.mkdtemp()) / 'data' / 'statistik.json'
    r = json.loads(subprocess.run(['node', '-e', '''const fs = require('fs'), f = process.argv[1], buat = require('./statistik'), H = 864e5; let t = Date.UTC(2026, 11, 20, 18); Date.now = () => t; const o = {}, J = s => { t += 3000; return JSON.parse(s.ringkas([])) };
      let s = buat(f); const a = {}, b = {}; s.hadir(a, 'budi'); o.tanggal = J(s).harian.at(-1).t; o.jam = J(s).jam.indexOf(1); s.keadaan(a, 1); for (let i = 0; i < 20; i++) { t += 3000; s.detak(a) } o.kota = J(s).hari.main; t += 60e3; s.detak(a); o.putus = J(s).hari.main;
      t += 29 * 60e3; s.hadir(a, 'budi'); o.lanjut = J(s).hari.k; t += 31 * 60e3; s.hadir(a, 'budi'); o.balik = J(s).hari.k; t += H; s.hadir(a, 'budi'); s.hadir(b, 'sari'); s.keadaan(b, 2, 3); s.keadaan(b, 2, 3); s.keadaan(b, 2, 99); s.keadaan(b, 7); const d = J(s); o.besok = [d.hari.k, d.hari.u, d.kemarin, d.minggu.k, d.minggu.u, d.balapan]; s.tutup();
      const isi = fs.readFileSync(f, 'utf8'); o.nama = /budi|sari/.test(isi); s = buat(f); const e = J(s); o.sama = JSON.stringify([e.minggu, e.harian, e.balapan]) === JSON.stringify([d.minggu, d.harian, d.balapan]); s.hadir(a, 'budi'); o.lanjut2 = J(s).hari.k; t += 40 * H; const g = J(s); o.nanti = [g.bulan.k, g.semua.k]; s.hadir(a, 'budi'); s.tutup(); o.kode = Object.values(JSON.parse(fs.readFileSync(f)).hari).map(h => h.id.length);
      fs.writeFileSync(f, '{rusak'); const L = console.error; console.error = () => {}; s = buat(f); console.error = L; o.rusak = [J(s).semua.k, fs.readdirSync(require('path').dirname(f)).some(n => n.includes('rusak'))]; console.log(JSON.stringify(o)); process.exitCode = 0''', str(f)], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    cek('hari dan jam memakai WIB', r['tanggal'] == '2026-12-21' and r['jam'] == 1, [r['tanggal'], r['jam']]); cek('lama bermain dihitung, sambungan yang diam tidak', 58 <= r['kota'] <= 64 and r['putus'] == r['kota'], [r['kota'], r['putus']])
    cek('kembali dalam 30 menit masih kunjungan yang sama', [r['lanjut'], r['balik']] == [1, 2], [r['lanjut'], r['balik']]); cek('pengunjung berbeda tidak dihitung ganda antar hari, nomor balapan aneh ditolak', r['besok'] == [2, 2, 2, 4, 2, [[3, 1]]], r['besok'])
    cek('tersimpan dan terbaca lagi setelah server mati', r['sama'] and r['lanjut2'] == 2 and not r['nama']); cek('kode pengunjung dibuang setelah 31 hari, totalnya tetap', r['nanti'] == [0, 4] and r['kode'] == [0, 0, 1], [r['nanti'], r['kode']]); cek('berkas rusak disisihkan, bukan ditimpa', r['rusak'] == [0, True], r['rusak'])

def halaman_():
    with buka() as (srv, b):
        galat = []; g = halaman(b, srv.url, galat); nama = g.evaluate('droneLiar.EV.map(e => e.n)')
        for u in ('data/statistik.json', 'statistik.js', 'visitors/../data/statistik.json'):
            try: urllib.request.urlopen(srv.url + u); luar = True
            except urllib.error.HTTPError: luar = False
            if luar: break
        cek('berkas statistik tidak bisa diambil dari luar', not luar, u)
        D = data(srv); D['harian'] = [{**h, 'k': 5 + i, 'u': 3, 'kota': 300 * i, 'balap': 200 * i} for i, h in enumerate(D['harian'])]; D['jam'] = list(range(24)); D['balapan'] = [[i, 40 - i] for i in range(15)]; D['bulan'] = {'k': 600, 'u': 200, 'main': 217500}; D['online'].update(total=5, kota=3, balap=1, menu=1)
        for w, h in ((1440, 900), (820, 1100), (390, 844), (320, 640)):
            c = b.new_context(viewport={'width': w, 'height': h}); p = c.new_page(); p.on('pageerror', lambda e: galat.append(str(e))); p.route('**/visitors/data', lambda q: q.fulfill(json=D)); p.goto(srv.url + 'visitors'); p.wait_for_selector('#g2 .kol'); p.wait_for_timeout(300)
            r = p.evaluate('''() => { const K = [...document.querySelectorAll('.kt')].map(e => e.getBoundingClientRect()), o = {lebar: document.documentElement.scrollWidth - innerWidth, tumpuk: 0, potong: [...document.querySelectorAll('.ub b, .ub p, .btg span, h1, h3')].filter(e => e.scrollWidth > e.clientWidth + 2).map(e => e.textContent)}; K.forEach((a, i) => K.slice(i + 1).forEach(b => { if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1) o.tumpuk++ })); return o }''')
            cek(f'{w}x{h}: rapi, tidak ada yang keluar atau terpotong', r == {'lebar': 0, 'tumpuk': 0, 'potong': []}, r)
            if w == 1440:
                p.locator('#g2 .plot').scroll_into_view_if_needed(); p.wait_for_timeout(100); p.locator('#g2 .kol').nth(21).hover(); r = p.evaluate("[document.getElementById('ujung').hidden, document.getElementById('ujung').innerText]"); cek('menunjuk kolom memunculkan angkanya', not r[0] and '105 menit' not in r[1] and '1,8 jam' in r[1] and '70 menit' in r[1], r)
                p.mouse.move(2, 2); p.locator('#g1 .plot').focus(); p.keyboard.press('ArrowLeft'); r = p.evaluate("document.getElementById('ujung').innerText"); cek('bisa dibaca dengan keyboard', '33' in r, r); p.locator('#g1 summary').click(); cek('ada tabelnya', p.locator('#g1 tbody tr').count() == 30 and p.locator('#g1 tbody tr').last.is_visible())
                cek('nama balapan sama dengan di game', p.evaluate('NAMA') == nama and p.locator('#g4 li').first.inner_text().startswith(nama[0])); cek('angka ringkas', p.evaluate("[o0.textContent, r0.textContent, k2.textContent]") == ['5', '6menit', '600'], p.evaluate("[o0.textContent, r0.textContent, k2.textContent]"))
                p.unroute('**/visitors/data'); p.route('**/visitors/data', lambda q: q.abort()); p.evaluate('ambil()'); p.wait_for_timeout(200); cek('server putus: angka lama tetap ada, dan diberi tahu', p.evaluate("!galat.hidden && !isi.hidden"))
            c.close()
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

if __name__ == '__main__': jalankan(__file__, {'hitung': hitung, 'simpan': simpan, 'halaman': halaman_})
