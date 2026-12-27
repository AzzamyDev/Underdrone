"""Uji cuaca, angin, salju, dan debu.

    python tests/cuaca.py            semua bagian bersamaan
    python tests/cuaca.py angin      satu bagian: tampil, angin, balapan
"""
from alat import buka, cek, halaman, jalankan

def tampil():
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 640, 400); pg.on('console', lambda m: m.type == 'error' and 'Shader' in m.text and galat.append(m.text[:300])); js = pg.evaluate
        r = js('''() => { const G = droneLiar, o = []; G.manual = true; for (const q of [2, 1, 0]) { G.setGQ(q); for (let i = 0; i < 7; i++) { G.cuaca = i; G.toCity(-262, 1100, 0); for (let k = 0; k < 6; k++) { G.sim(1/60); G.draw(1/60) } o.push([q, i, G.rain.visible, G.SALJU.visible, G.DEBU.visible, Math.round(G.S.fog.far), G.U.uSl.value, G.hud() || 0]) } } return [o, G.R.info.programs.filter(p => p.diagnostics && !p.diagnostics.runnable).length] }''')
        c = {(a[0], a[1]): a for a in r[0]}; cek('7 cuaca di 3 tingkat grafis tanpa galat shader', r[1] == 0 and len(c) == 21)
        cek('hujan, salju, dan debu muncul sesuai cuaca', all([c[2, i][2] for i in (3, 4, 5)] + [not c[2, i][2] for i in (0, 1, 2, 6)] + [c[2, 6][3], not c[2, 4][3], c[2, 0][4], not c[2, 4][4], not c[2, 6][4]]), [c[2, i][2:5] for i in range(7)]); cek('kabut memendekkan jarak pandang', c[2, 2][5] < c[2, 0][5] * .6, [c[2, 0][5], c[2, 2][5]])
        r = js('''() => { const G = droneLiar, n = {}; for (let i = 0; i < 6000; i++) { const k = G.cuacaJam(1.79e12 + i * 6e4); n[k] = (n[k] || 0) + 1 } return n }'''); cek('salju jarang, semua cuaca pernah muncul', len(r) == 7 and .005 < r['6'] / 6000 < .08, r)
        r = js('''() => { const G = droneLiar; G.cuaca = 5; G.toCity(100, -640, 0); G.sim(1/60); const a = G.AO.clone(); G.me.y = 28; for (let i = 0; i < 60; i++) { G.me.y = 28; G.draw(1/60) } const d = G.AO.clone().sub(a), w = G.AG; return [d.x, d.z, w.x, w.z] }'''); cek('debu dan salju terbawa searah angin', (r[0] * r[2] + r[1] * r[3]) > .7 * ((r[0]**2 + r[1]**2) * (r[2]**2 + r[3]**2)) ** .5, r)
        pg2 = halaman(b, srv.url, galat, 320, 240); pg.evaluate('droneLiar.cuaca = null'); cek('dua pemain mendapat cuaca yang sama', js('droneLiar.cuacaJam(Date.now())') == pg2.evaluate('droneLiar.cuacaJam(Date.now())')); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def angin():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); js = pg.evaluate; js("droneLiar.manual = true; droneLiar.setGQ(0); droneLiar.cuaca = 5")
        r = js('''() => { const G = droneLiar, asli = Date.now, o = []; for (const y of [3, 12, 30, 60]) { let s = 0, m = 0; for (let i = 0; i < 400; i++) { Date.now = () => 1.79e12 + i * 2300; const v = G.angin(100, y, -640).v; s += v; m = Math.max(m, v) } o.push([y, s / 400, m]) } Date.now = asli; return o }'''); cek('angin makin kuat di atas dan lemah di bawah 15 m', r[1][1] < .7 and r[1][1] < r[2][1] / 5 < r[3][1], r)
        r = js('''() => { const G = droneLiar, asli = Date.now, o = []; for (let id = 0; id < 6; id++) { Object.assign(G.sv, {id, im: 0, ib: 0, ip: 0, od: 63}); G.setPF(); G.showroom('shop'); G.toCity(100, -640, 0); const c = G.PF.ceil, t0 = 1.79e12; let geser = 0, maju = 0, k = 0; for (const [gas, y] of [[0, 3], [0, c - 2], [1, c - 2]]) { G.toCity(100, -640, 0); G.me.y = y; G.AG.v = 0; let X = G.me.X, Z = G.me.Z; Date.now = () => t0 + k++ * 16.7; let jauh = 0; for (let i = 0; i < 600; i++) { G.angin(G.me.X, G.me.y, G.me.Z, G.AG); G.me.y = y; if (gas) { G.key.g = 1; G.me.yw = Math.atan2(G.AG.x, G.AG.z) } G.sv.bat = 100; G.sim(1/60); if (i === 599) jauh = Math.hypot(G.me.X - X, G.me.Z - Z) } G.key.g = 0; o.push([id, gas, y, +jauh.toFixed(1)]) } } Date.now = asli; return o }''')
        rendah = [a[3] for a in r if a[2] == 3]; tinggi = {a[0]: a[3] for a in r if not a[1] and a[2] != 3}; lawan = [a[3] for a in r if a[1]]
        cek('hover rendah hampir tidak bergeser saat badai (10 detik)', max(rendah) < 2.5, rendah); cek('di atas terdorong, Kumbang lebih tahan daripada Capung dan Layangan', tinggi[2] < tinggi[0] and tinggi[2] < tinggi[5] and max(tinggi.values()) > 3, tinggi); cek('semua drone bisa maju melawan angin terkuat', min(lawan) > 60, lawan)
        r = js('''() => { const G = droneLiar; G.sv.id = 0; G.setPF(); G.showroom('shop'); const o = []; for (const [n, x, z] of [['SPKLU Jaksa', -262, 700], ['Garasi Menteng', 100, -640]]) { const p = G.POI.find(p => p.n === n); G.toCity(x, z, 0); G.openMap(); document.querySelector(`#pl [data-p="${G.POI.indexOf(p)}"]`).click(); document.querySelector('#pt [data-m=a]').click(); document.querySelector('#pt [data-m=mulai]').click(); for (let i = 0; i < 60 * 300 && G.ap; i++) { G.angin(G.me.X, G.me.y, G.me.Z, G.AG); G.sim(1/60); G.sv.bat = 100 } o.push(Math.round(Math.hypot(p.x - G.me.X, p.z - G.me.Z))) } return o }'''); cek('autopilot tetap tiba saat badai', max(r) < 7, r); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def balapan():
    with buka() as (srv, b):
        galat, r = [], []
        for c in (0, 5):
            pg = halaman(b, srv.url + '?c', galat); pg.evaluate('droneLiar.manual = true'); pg.wait_for_function('droneLiar.DKP.length === 4', timeout=20000); pg.wait_for_timeout(800); r.append(pg.evaluate('''c => { const G = droneLiar; G.manual = true; G.setGQ(0); let R = 1; Math.random = () => (R = R * 16807 % 2147483647) / 2147483647; G.cuaca = c; G.start(G.EV[1]); G.me.auto = true; for (let i = 0; i < 60 * 300 && G.mode !== 'end'; i++) G.sim(1/60); return [G.clock, ...G.s.all.map(a => a[1])] }''', c)); pg.close()
        cek('badai tidak mengubah hasil balapan', r[0] == r[1], r); cek('tidak ada galat halaman', not galat, galat[:2] or '')

if __name__ == '__main__': jalankan(__file__, {'tampil': tampil, 'angin': angin, 'balapan': balapan})
