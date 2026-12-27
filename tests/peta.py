"""Uji peta besar, teleport, autopilot, dan cheat.

    python tests/peta.py              semua bagian bersamaan
    python tests/peta.py marker       satu bagian: marker, titik, autopilot, cheat
"""
from alat import buka, cek, halaman, jalankan

AWAL = '() => { const G = droneLiar; G.manual = true; G.setGQ(0); G.sv.bat = 100; G.sv.uang = 200; G.toCity(100, -640, 0) }'
LETAK = '''n => { const G = droneLiar, q = document.querySelector('#pc').getBoundingClientRect(), p = G.POI.find(p => p.n === n); return [q.left + q.width / 2 + (p.x - G.PV.x) * G.PV.k, q.top + q.height / 2 + (p.z - G.PV.z) * G.PV.k] }'''
N = 'SPKLU Monas Selatan'

def marker():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 1280, 800); pg.evaluate(AWAL); pilih = lambda: pg.evaluate('droneLiar.PM.s && droneLiar.PM.s.n'); terbuka = lambda: pg.evaluate("!document.querySelector('#peta').hidden")
        for geser, harap in ((0, N), (4, N), (9, N), (40, None)):
            pg.evaluate('droneLiar.openMap()'); x, y = pg.evaluate(LETAK, N); pg.mouse.move(x, y); pg.mouse.down()
            for k in (.5, 1): pg.mouse.move(x + geser * k, y)
            pg.mouse.up(); cek(f'klik dengan geseran {geser} px', pilih() == harap and terbuka(), pilih()); pg.evaluate('droneLiar.closeMap()')
        pg.evaluate('droneLiar.openMap()'); pg.click(f'#pl button:has-text("{N}")'); cek('daftar memilih marker yang sama', pilih() == N and pg.get_attribute('#pl [aria-pressed=true]', 'data-p') is not None)
        pg.click('#pt [data-m=tanda]'); a = pg.evaluate('droneLiar.target.n'); pg.click(f'#pl button:has-text("{N}")'); cek('memilih ulang tidak menghapus tanda', a == N and pg.evaluate('droneLiar.target?.n') == N)
        pg.click('#pt [data-m=tanda]'); cek('tanda bisa dihapus', pg.evaluate('droneLiar.target') is None)
        c = pg.evaluate('n => { const G = droneLiar, p = G.POI.find(p => p.n === n); return [G.tarif(p), 10 + 2 * Math.ceil(Math.hypot(p.x - G.me.X, p.z - G.me.Z) / 100)] }', N)
        pg.click('#pt [data-m=t]'); u = pg.evaluate('droneLiar.sv.uang'); pg.click('#pt [data-m=batal]'); cek('teleport bisa dibatalkan tanpa bayar', u == 200 and terbuka())
        pg.click('#pt [data-m=t]'); pg.dblclick('#pt [data-m=pindah]'); r = pg.evaluate('n => { const G = droneLiar, p = G.POI.find(p => p.n === n); return [G.sv.uang, Math.hypot(p.x - G.me.X, p.z - G.me.Z), G.mode, G.sv.bat] }', N)
        cek('teleport memotong uang satu kali dan tiba', c[0] == c[1] and r[0] == 200 - c[0] and r[1] < 3 and r[2] == 'roam' and not terbuka() and r[3] == 100, [c, r])
        buruk = pg.evaluate('''() => { const G = droneLiar, o = []; for (const p of G.POI) { G.sv.uang = 999; G.toCity(100, -640, 0); G.openMap(); document.querySelector(`#pl [data-p="${G.POI.indexOf(p)}"]`).click(); document.querySelector('#pt [data-m=t]').click(); document.querySelector('#pt [data-m=pindah]').click(); const m = G.me; if (G.near(m.X, m.Z).some(k => m.y < k.H && m.y > k.y0 && G.keB(k, m.X, m.Z) < .2)) o.push(p.n) } return o }'''); cek('teleport ke semua marker tidak masuk tembok', not buruk, buruk)
        pg.evaluate('droneLiar.toCity(100, -640, 0); droneLiar.sv.uang = 5; droneLiar.openMap()'); pg.click(f'#pl button:has-text("{N}")'); cek('uang kurang: teleport mati', pg.is_disabled('#pt [data-m=t]') and 'kurang' in pg.inner_text('#pt'))
        pg.keyboard.press('Escape'); cek('Escape menutup peta', not terbuka())
        for w, h in ((390, 844), (844, 390)):
            pg.set_viewport_size({'width': w, 'height': h}); pg.evaluate('droneLiar.openMap()'); pg.evaluate("document.querySelector('#pl button').click()"); r = pg.evaluate('''() => [...document.querySelectorAll('#pt button')].concat(document.querySelector('#px')).every(b => { const q = b.getBoundingClientRect(); return q.width >= 44 && q.height >= 44 && q.left >= 0 && q.right <= innerWidth && q.bottom <= innerHeight && b.contains(document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2)) }) && document.querySelector('#pc').getBoundingClientRect().height > 120'''); cek(f'panel muat di layar {w}x{h}', r); pg.evaluate('droneLiar.closeMap()')
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def autopilot():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL)
        r = pg.evaluate('''() => { const G = droneLiar, o = {gagal: [], tembus: [], n: 0, hemat: [], kencang: 0, bentur: 0}, A = [[100, -640], [-262, 700], [700, 1100], [-745, 900], [600, -1300]];
          G.POI.forEach((p, i) => { const [x, z] = A[i % A.length]; G.sv.uang = 500; G.toCity(x, z, i); G.sv.bat = 100; G.me.y = i % 3 ? 3 : 22; G.openMap(); document.querySelector(`#pl [data-p="${i}"]`).click(); document.querySelector('#pt [data-m=a]').click(); const L = G.PM.r?.L, kira = L && G.hematR(L), b = document.querySelector('#pt [data-m=mulai]'); if (!b) { o.gagal.push([p.n, 'rute']); return } b.click(); o.n++; let t = 0, inv = 0;
            for (; t < 60 * 400 && G.ap; t++) { G.sim(1/60); const m = G.me; o.kencang = Math.max(o.kencang, m.v); if (m.inv > .45 && inv <= .45) o.bentur++; inv = m.inv; if (G.sv.bat < 30 && p.k !== 'spklu') { o.hemat.push([kira, -1]); G.sv.bat = 100; o.isi = 1 } if (G.near(m.X, m.Z).some(b => m.y < b.H && m.y > b.y0 && G.keB(b, m.X, m.Z) < -.25)) { o.tembus.push(p.n); break } }
            const d = Math.hypot(p.x - G.me.X, p.z - G.me.Z); if (d > 6 || G.me.y > 9) o.gagal.push([p.n, Math.round(d), Math.round(G.me.y), Math.round(L), t]); else if (!o.isi && p.k !== 'spklu') o.hemat.push([+kira.toFixed(1), +(100 - G.sv.bat).toFixed(1)]); o.isi = 0 }); return o }''')
        cek('autopilot tiba di semua marker', not r['gagal'], r['gagal'] or r['n']); cek('autopilot tidak menembus bangunan', not r['tembus'], r['tembus']); cek('autopilot jarang membentur', r['bentur'] <= r['n'] * .25, r['bentur'])
        h = [a for a in r['hemat'] if a[1] > 0]; cek('perkiraan baterai mendekati', all(.5 < a / b < 2 for a, b in h if b > 3), h[:6])
        r = pg.evaluate('''() => { const G = droneLiar, o = []; let n = 0, lama = 0; for (let i = 0; i < 200; i++) { const x = -950 + i * 617 % 1900, z = -1690 + i * 911 % 3380; if (G.near(x, z).some(b => b.H > 20 && G.keB(b, x, z) < 1)) continue; n++; const t = performance.now(); if (!G.rute(x, z, G.POI[i % G.POI.length])) o.push([x, z]); lama = Math.max(lama, performance.now() - t) } return [n, o, lama] }'''); cek('rute ditemukan dari mana saja', len(r[1]) <= r[0] * .02 and r[2] < 150, r)
        for k, nama in (('g', 'W'), ('al', 'A'), ('u', 'E')):
            x = pg.evaluate('''k => { const G = droneLiar; G.toCity(-262, 700, 0); G.sv.bat = 100; G.openMap(); document.querySelector('#pl button').click(); document.querySelector('#pt [data-m=a]').click(); document.querySelector('#pt [data-m=mulai]').click(); for (let i = 0; i < 30; i++) G.sim(1/60); const a = !!G.ap; G.key[k] = 1; G.sim(1/60); G.key[k] = 0; return [a, !!G.ap] }''', k); cek(f'autopilot batal saat {nama} ditekan', x == [True, False], x)
        x = pg.evaluate('''() => { const G = droneLiar; G.toCity(-262, 700, 0); G.openMap(); document.querySelector('#pl button').click(); document.querySelector('#pt [data-m=a]').click(); document.querySelector('#pt [data-m=mulai]').click(); G.start(G.EV[1]); return !!G.ap }'''); cek('autopilot mati saat balapan mulai', not x)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def titik():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 1280, 800); pg.evaluate(AWAL); js = pg.evaluate
        js('droneLiar.openMap()'); xy = js('''() => { const G = droneLiar, q = document.querySelector('#pc').getBoundingClientRect(); return [q.left + q.width / 2 + (160 - G.PV.x) * G.PV.k, q.top + q.height / 2 + (-560 - G.PV.z) * G.PV.k] }'''); pg.mouse.click(*xy, button='right'); r = js('[droneLiar.PM.s?.n, droneLiar.TITIKM.x, droneLiar.TITIKM.z, droneLiar.sv.tt]')
        cek('klik kanan menaruh titik', r[0] == 'Titik saya' and abs(r[1] - 160) < 2 and abs(r[2] + 560) < 2 and r[3] == 1, r)
        pg.click('#pt [data-m=tanda]'); pg.click('#pt [data-m=t]'); pg.click('#pt [data-m=pindah]'); r = js('[Math.hypot(droneLiar.me.X - droneLiar.TITIKM.x, droneLiar.me.Z - droneLiar.TITIKM.z), droneLiar.sv.uang]'); cek('teleport ke titik', r[0] < 3 and r[1] < 200, r)
        pg.reload(); pg.wait_for_function('window.droneLiar'); cek('titik tersimpan', js('droneLiar.sv.tt') == 1 and abs(js('droneLiar.TITIKM.x') - 160) < 2); pg.evaluate(AWAL)
        js('droneLiar.openMap()'); js('''() => { const c = document.querySelector('#pc'), q = c.getBoundingClientRect(); c.setPointerCapture = () => {}; const e = t => c.dispatchEvent(new PointerEvent(t, {pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: q.left + 300, clientY: q.top + 200, bubbles: true})); window.x0 = droneLiar.TITIKM.x; e('pointerdown'); window.lepas = () => e('pointerup') }'''); pg.wait_for_timeout(700); js('lepas()'); cek('tahan di layar sentuh memindahkan titik', js('droneLiar.TITIKM.x !== x0 && droneLiar.PM.s === droneLiar.TITIKM'))
        js('''() => { let t = -1; navigator.getGamepads = () => [{connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({length: 17}, (_, i) => ({pressed: i === t, value: +(i === t)}))}]; const G = droneLiar; Object.assign(G.PV, {x: -200, z: 300}); G.readPad(.016); t = 2; G.readPad(.016); t = -1; G.readPad(.016) }'''); cek('controller: X menaruh titik di bidikan', abs(js('droneLiar.TITIKM.x') + 200) < 40, js('[droneLiar.TITIKM.x, droneLiar.TITIKM.z]'))
        pg.click('#pt [data-m=hapus]'); cek('titik bisa dihapus', js('droneLiar.sv.tt') == 0 and js('droneLiar.PM.s') is None); js('droneLiar.closeMap()')
        r = js('''() => { const G = droneLiar, o = {gagal: [], n: 0, atap: 0}; for (let i = 0; i < 26; i++) { G.sv.uang = 900; G.sv.bat = 100; G.toCity([100, -262, 700][i % 3], [-640, 700, 1100][i % 3], 0); const x = -900 + i * 617 % 1800, z = -1600 + i * 911 % 3200, p = G.TITIKM; G.openMap(); G.taruhTitik(x, z); if (p.y > 1) o.atap++; document.querySelector('#pt [data-m=a]').click(); const b = document.querySelector('#pt [data-m=mulai]'); if (!b) { o.gagal.push([x, z, 'rute']); continue } b.click(); o.n++; for (let t = 0; t < 60 * 300 && G.ap; t++) { G.sim(1/60); G.sv.bat = 100 } for (let t = 0; t < 600 && G.me.kd === 'turun'; t++) G.sim(1/60); const m = G.me; if (Math.hypot(p.x - m.X, p.z - m.Z) > 6 || Math.abs(m.y - p.y) > 5) o.gagal.push([x, z, Math.round(p.y), Math.round(m.y), Math.round(Math.hypot(p.x - m.X, p.z - m.Z)), m.kd]) } return o }''')
        cek('autopilot ke titik acak', len(r['gagal']) <= 1 and r['n'] > 22 and r['atap'] > 2, r); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def cheat():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL); uang = lambda: pg.evaluate('droneLiar.sv.uang'); nitro = lambda: pg.evaluate('droneLiar.nitro')
        jeda = lambda: pg.evaluate("droneLiar.mode !== 'menu' && document.querySelector('#over').hidden && document.querySelector('#pause').click()"); lanjut = lambda: pg.evaluate("document.querySelector('#over').hidden || document.querySelector('#o1').click()")
        c0 = pg.evaluate('droneLiar.sv.ctl'); jeda(); pg.keyboard.type('UANGKAGET'); cek('UANGKAGET menambah tepat Rp100 rb', uang() == 300 and pg.evaluate('droneLiar.sv.ctl') == c0 and 'Uang kaget' in pg.inner_text('#od'), uang())
        pg.keyboard.type('uangkaget'); cek('bisa diulang', uang() == 400); pg.keyboard.type('UANGKAGE'); pg.keyboard.type('X'); pg.keyboard.type('T'); cek('ketikan salah tidak berefek', uang() == 400)
        pg.keyboard.type('NITRO'); cek('NITRO menyala', nitro()); lanjut()
        r = pg.evaluate('''() => { const G = droneLiar; G.key.t = 1; let min = 1; for (let i = 0; i < 600; i++) { G.sim(1/60); G.sv.bat = 100; min = Math.min(min, G.me.turbo) } G.key.t = 0; return [min, G.me.on] }'''); cek('turbo tidak habis 10 detik di kota', r[0] > .9 and r[1], r)
        r = pg.evaluate('''() => { const G = droneLiar; G.sv.b1 = 0; G.start(G.EV[1]); G.me.auto = true; let min = 1, l = 1; for (let i = 0; i < 60 * 300 && G.mode !== 'end'; i++) { G.sim(1/60); if (G.mode === 'race') { min = Math.min(min, G.me.turbo); l = Math.min(l, ...G.racers().slice(1).map(r => r.turbo)) } } return [G.mode, min, l, G.sv.b1] }'''); cek('balapan: hanya drone pemain, rekor tidak dicatat', r[0] == 'end' and r[1] > .9 and r[2] < .7 and r[3] == 0, r)
        pg.evaluate(AWAL); u = uang(); pg.keyboard.type('UANGKAGET'); pg.evaluate("document.querySelector('#peta').hidden || droneLiar.closeMap()"); cek('mengetik saat terbang tidak berefek', uang() == u, uang()); pg.keyboard.press('Escape') if not pg.evaluate("document.querySelector('#net').hidden") else None
        jeda(); pg.keyboard.type('NITRO'); cek('NITRO lagi mematikan', not nitro())
        def pad(*urut):
            for t in urut: pg.evaluate('t => { window.__t = t; droneLiar.readPad(.016); window.__t = -1; droneLiar.readPad(.016) }', t)
        pg.evaluate('''() => { window.__t = -1; navigator.getGamepads = () => [{connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({length: 17}, (_, i) => ({pressed: i === window.__t, value: +(i === window.__t)}))}]; droneLiar.readPad(.016) }''')
        u = uang(); pad(12, 12, 13, 13, 14, 15, 2); cek('controller: uang', uang() == u + 100, uang() - u); pad(14, 15, 14, 15, 12, 12, 3); cek('controller: turbo', nitro()); pad(14, 15, 14, 15, 12, 12, 3); lanjut()
        cek('tidak ada galat halaman', not galat, galat[:2] or '')
        # usapan di layar sentuh
        hp = b.new_context(viewport={'width': 844, 'height': 390}, has_touch=True, is_mobile=True).new_page(); hp.goto(srv.url); hp.wait_for_function('window.droneLiar'); hp.evaluate(AWAL); cd = hp.context.new_cdp_session(hp)
        def usap(*arah, j=90):
            for d in arah:
                x, y = 640, 200; dx, dy = {'l': (-j, 0), 'r': (j, 0), 'u': (0, -j), 'd': (0, j)}[d]; cd.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x, 'y': y}]})
                for k in (.4, .8, 1): cd.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x + dx * k, 'y': y + dy * k}]})
                cd.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        hp.evaluate("document.querySelector('#pause').click()"); usap('l', 'u', 'l', 'r'); cek('usapan: uang', hp.evaluate('droneLiar.sv.uang') == 300, hp.evaluate('droneLiar.sv.uang')); usap('r', 'u', 'r', 'l'); cek('usapan: turbo', hp.evaluate('droneLiar.nitro')); usap('l', 'u', 'l', 'r', j=20); cek('ketukan pendek tidak terhitung', hp.evaluate('droneLiar.sv.uang') == 300)

if __name__ == '__main__': jalankan(__file__, {'marker': marker, 'titik': titik, 'autopilot': autopilot, 'cheat': cheat})
