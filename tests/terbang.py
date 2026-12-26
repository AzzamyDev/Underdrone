"""Uji mesin, mendarat, hover, dan mode akro.

    python tests/terbang.py            semua bagian bersamaan
    python tests/terbang.py mesin      satu bagian: mesin
"""
from alat import buka, cek, halaman, jalankan

AWAL = '''() => { const G = droneLiar; G.manual = true; G.setGQ(0); G.sv.bat = 100; G.sv.uang = 200; window.lari = (n, f) => { for (let i = 0; i < n; i++) { G.sim(1/60); if (f && f(G.me)) return i } return n }; G.toCity(100, -640, 0) }'''

def mesin():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL); js = pg.evaluate
        r = js('''() => { const G = droneLiar; G.me.y = 9; G.key.g = 1; lari(120); G.key.g = 0; const v0 = G.me.v; const t = lari(60 * 12, m => m.v === 0) / 60, X = G.me.X, Z = G.me.Z, y = G.me.y; lari(300); return {v0, t, geser: Math.hypot(G.me.X - X, G.me.Z - Z), tinggi: Math.abs(G.me.y - y)} }''')
        cek('hover: berhenti sendiri lalu diam', r['v0'] > 20 and r['t'] < 7 and r['geser'] < .6 and r['tinggi'] < .4, r)
        r = js('''() => { const G = droneLiar, o = []; G.toCity(100, -640, 0); G.me.y = 12; G.tombolMesin(); o.push(G.me.kd); lari(900, m => m.kd === 'darat'); o.push(G.me.kd, +G.me.y.toFixed(2)); G.tombolMesin(); o.push(G.me.kd); lari(150); const bat = G.sv.bat, y = G.me.y; lari(600); o.push(bat === G.sv.bat && y === G.me.y, G.me.pr); G.key.g = 1; lari(60); o.push(G.me.kd, G.me.v > .5); G.key.g = 0; G.tombolMesin(); lari(300, m => m.kd === 'terbang'); o.push(G.me.kd, G.me.y > 1.5, G.me.pr); return o }''')
        cek('mendarat di tanah, mesin mati, lalu lepas landas', r[:4] == ['turun', 'darat', r[2], 'mati'] and .1 < r[2] < .2 and r[8:] == ['terbang', True, 1], r)
        cek('mesin mati: baterai tetap dan drone diam', r[4] is True and r[5] == 0)
        cek('mesin mati: gas biasa langsung menyalakan lagi atau diam', r[6] in ('mati', 'naik') and not r[7], r[6:8])
        r = js('''() => { const G = droneLiar; G.toCity(100, -640, 0); G.me.y = 20; G.tombolMesin(); const a = G.me.kd; lari(3); G.tombolMesin(); return [a, G.me.kd, G.me.pr] }'''); cek('di udara mesin tidak bisa mati', r == ['turun', 'terbang', 1], r)
        r = js('''() => { const G = droneLiar; let a = null; for (const t of G.TL.values()) for (const b of t.b) if (!a && b.r.length === 4 && b.H > 8 && b.H < 22 && b.A > 200 && !b.y0 && Math.abs(b.cx) < 900 && Math.abs(b.cz) < 1600) a = b; G.toCity(a.cx, a.cz, 0); G.me.y = a.H + 5; lari(5); G.tombolMesin(); lari(900, m => m.kd === 'darat'); return [G.me.kd, G.me.y - a.H] }'''); cek('mendarat di atap', r[0] == 'darat' and 0 < r[1] < 1, r)
        r = js('''() => { const G = droneLiar, p = G.POI.find(p => p.k === 'spklu'); G.toCity(p.x, p.z, 0); G.sv.bat = 40; G.tombolMesin(); lari(400, m => m.kd === 'darat'); G.tombolMesin(); lari(300); return [G.me.kd, G.sv.bat] }'''); cek('mengisi baterai sambil mendarat dengan mesin mati', r[0] == 'mati' and r[1] > 60, r)
        r = js('''() => { const G = droneLiar, a = window.KOTA.monas.kolam[0]; let x = 0, z = 0, X = 0, Z = 0, n = 0; for (let i = 0; i < a.length; i += 2) { x += a[i]; z += a[i + 1]; X += x; Z += z; n++ } G.toCity(X / n / 10, Z / n / 10, 0); G.tombolMesin(); return [G.diAir(X / n / 10, Z / n / 10), G.me.kd] }'''); cek('tidak bisa mendarat di air', r == [True, 'terbang'], r)
        r = js('''() => { const G = droneLiar; G.toCity(100, -640, 0); G.key.d = 1; lari(240, m => m.kd === 'darat'); const a = G.me.kd; lari(120); const b = G.me.kd; G.key.d = 0; G.key.u = 1; lari(120); G.key.u = 0; return [a, b, G.me.kd, G.me.y > 1] }'''); cek('tahan turun: mendarat, lalu naik lagi', r == ['darat', 'darat', 'terbang', True], r)
        r = js('''() => { const G = droneLiar; G.toCity(100, -640, 0); G.tombolMesin(); lari(400, m => m.kd === 'darat'); G.tombolMesin(); lari(120); const p = G.POI.find(p => p.n === 'SPKLU Monas Selatan'); G.openMap(); document.querySelector(`#pl [data-p="${G.POI.indexOf(p)}"]`).click(); document.querySelector('#pt [data-m=a]').click(); document.querySelector('#pt [data-m=mulai]').click(); G.sv.bat = 100; lari(60 * 200, m => !G.ap && m.kd === 'darat'); return [G.me.kd, Math.hypot(p.x - G.me.X, p.z - G.me.Z)] }'''); cek('autopilot menyalakan mesin dan berakhir mendarat', r[0] == 'darat' and r[1] < 7, r)
        pg.evaluate('droneLiar.toCity(100, -640, 0)'); pg.keyboard.press('x'); cek('tombol X mendaratkan', js('droneLiar.me.kd') == 'turun')
        js('''() => { const G = droneLiar; for (const k of ['terbang', 'mati']) { G.me.kd = k; G.me.pr = k === 'mati' ? 0 : 1; G.draw(1/60); G.hud(); G.hud(); G.hud() } }'''); cek('tidak ada galat halaman', not galat, galat[:2] or '')

if __name__ == '__main__': jalankan(__file__, {'mesin': mesin})
