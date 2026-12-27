"""Uji main bareng dengan tiga pemain di satu browser.

    python tests/online.py          semua bagian bersamaan
    python tests/online.py ruang    satu bagian: balapan, macet, server, ruang, rusak
"""
import time
from alat import buka, cek, halaman, jalankan

# waktu permainan dijalankan sendiri supaya tidak bergantung pada kecepatan gambar; cepat = langkah per detak
DETAK = '''() => { const G = droneLiar; G.manual = true; G.setGQ(0); G.sv.bat = 100; window.cepat = 1; window.jalan = true;
  setInterval(() => { if (!window.jalan) return; G.sv.bat = 100; for (let i = 0; i < window.cepat; i++) G.sim(1/60); G.netTick(performance.now()) }, 16) }'''

def pemain(b, url, galat, nama):
    pg = halaman(b, url, galat, 320, 240); pg.evaluate(DETAK); pg.wait_for_function('droneLiar.NT.on', timeout=9000)
    pg.evaluate('''n => { const i = document.querySelector('#nick'); i.value = n; i.oninput() }''', nama); return pg

ke = lambda pg, x, z: pg.evaluate('([x, z]) => droneLiar.toCity(x, z, 0)', [x, z])
lihat = '''n => { const r = droneLiar.racers().find(r => r.rem && r.n === n); return r && r.ready ? [r.X, r.Z] : null }'''

def bertemu(pg, nama, x, z):
    try: pg.wait_for_function(f'''() => {{ const r = droneLiar.racers().find(r => r.rem && r.n === {nama!r}); return r && r.ready && Math.hypot(r.X - {x}, r.Z - {z}) < 3 }}''', timeout=6000); return True
    except Exception: return False

def balapan():
    with buka() as (srv, b):
        galat = []; A, B, C = (pemain(b, srv.url, galat, n) for n in ('Ani', 'Budi', 'Cici'))
        # ujung-ujung kota: posisi tidak boleh terpotong oleh batas lama
        ke(A, -262, 1500); ke(B, 700, -1600); ke(C, 100, -640)
        cek('pemain terlihat di ujung selatan', bertemu(B, 'Ani', -262, 1500), B.evaluate(lihat, 'Ani'))
        cek('pemain terlihat di ujung timur laut', bertemu(A, 'Budi', 700, -1600), A.evaluate(lihat, 'Budi'))
        ev = A.evaluate('(() => { const e = droneLiar.EV[1]; return [e.x, e.z] })()')
        for pg in (A, B): ke(pg, *ev)
        A.keyboard.press('g'); A.wait_for_function("!document.querySelector('#lob').hidden")
        B.wait_for_function("[...droneLiar.NT.P.values()].some(p => p.rc && p.rc.h)"); B.keyboard.press('g')
        A.wait_for_function("!document.querySelector('#lg').hidden", timeout=5000); A.evaluate("document.querySelector('#lg').click()")
        for pg in (A, B): pg.wait_for_function("droneLiar.mode === 'count' || droneLiar.mode === 'race'", timeout=5000)
        cek('balapan bersama dimulai', True)
        for pg in (A, B): pg.evaluate('droneLiar.me.auto = true; window.cepat = 6')
        for pg in (A, B): pg.wait_for_function("droneLiar.mode === 'end'", timeout=60000)
        A.wait_for_timeout(600); t = A.evaluate("document.querySelector('#od').innerText")
        cek('hasil memuat kedua pemain', 'Ani (Anda)' in t and 'Budi' in t and 'masih' not in t, ' '.join(t.split())[-90:])
        # balapan kedua di Gedung Mangkrak: kaca ikut pecah untuk semua, lalu satu pemain keluar
        ev = A.evaluate('(() => { const e = droneLiar.EV[5]; return [e.x, e.z] })()')
        for pg in (A, B): pg.evaluate('window.cepat = 1'); ke(pg, *ev)
        A.wait_for_timeout(400); A.keyboard.press('g'); B.wait_for_function("[...droneLiar.NT.P.values()].some(p => p.rc && p.rc.h && p.rc.s === 'w')", timeout=5000); B.keyboard.press('g')
        A.wait_for_function("!document.querySelector('#lg').hidden", timeout=5000); A.evaluate("document.querySelector('#lg').click()"); A.wait_for_function("droneLiar.mode === 'race'", timeout=9000)
        cek('kedua pemain di gedung yang sama', B.evaluate("droneLiar.mode !== 'roam' && droneLiar.OB === droneLiar.EV[5].v.t.OB") and A.evaluate('droneLiar.OB === droneLiar.EV[5].v.t.OB'))
        B.evaluate('droneLiar.me.auto = true; window.cepat = 3'); A.wait_for_function('droneLiar.PECAH.some(p => p.hancur)', timeout=20000)
        cek('kaca yang ditembus teman ikut pecah', A.evaluate('droneLiar.me.p') < 60, A.evaluate("droneLiar.PECAH.filter(p => p.hancur).map(p => p.n)"))
        B.close(); A.wait_for_function("droneLiar.racers().length === 1", timeout=5000)
        cek('pemain keluar langsung hilang dari balapan', 'keluar' in A.evaluate("document.querySelector('#pop').textContent"), A.evaluate("document.querySelector('#pop').textContent"))
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def macet():
    with buka() as (srv, b):
        galat = []; A, B = (pemain(b, srv.url, galat, n) for n in ('Ani', 'Budi')); ke(A, 100, -640); ke(B, 110, -650); cek('saling terlihat', bertemu(A, 'Budi', 110, -650))
        B.evaluate('window.jalan = false'); A.wait_for_timeout(5600)
        cek('tanpa kabar 5 detik: disembunyikan', A.evaluate(lihat, 'Budi') is None)
        B.evaluate('window.jalan = true'); cek('kembali: muncul lagi', bertemu(A, 'Budi', 110, -650)); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def server():
    with buka() as (srv, b):
        galat = []; A, B = (pemain(b, srv.url, galat, n) for n in ('Ani', 'Budi')); ke(A, 100, -640); ke(B, 110, -650); bertemu(A, 'Budi', 110, -650)
        srv.mati(); A.wait_for_function('!droneLiar.NT.on', timeout=9000); cek('server mati: diberi tahu, permainan tetap jalan', 'Terputus' in A.evaluate('droneLiar.NT.why') and A.evaluate('droneLiar.mode') == 'roam')
        srv.nyala()
        for pg in (A, B): pg.wait_for_function('droneLiar.NT.on', timeout=15000)
        cek('server hidup: tersambung lagi', bertemu(A, 'Budi', 110, -650)); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def ruang():
    with buka() as (srv, b):
        galat = []; A, B, C = pemain(b, srv.url, galat, 'Ani'), pemain(b, srv.url + '#ruang-uji1234', galat, 'Budi'), pemain(b, srv.url + '#ruang-uji1234', galat, 'Cici')
        for pg, x in ((A, 100), (B, 110), (C, 120)): ke(pg, x, -640)
        cek('satu ruang pribadi saling terlihat', bertemu(B, 'Cici', 120, -640)); A.wait_for_timeout(500)
        B.evaluate('droneLiar.openMap()'); r = B.evaluate('''() => { const G = droneLiar, b = document.querySelector('#pl [data-o]'); if (!b) return null; b.click(); return [b.textContent, G.PM.s.n, Math.round(G.PM.s.x), document.querySelectorAll('#pl [data-o]').length] }'''); B.evaluate('droneLiar.closeMap()')
        cek('pemain lain tampil dan bisa dipilih di peta', r and 'Cici' in r[0] and r[1] == 'Cici' and abs(r[2] - 120) < 3 and r[3] == 1, r)
        r = B.evaluate("""() => { const G = droneLiar, p = [...G.NT.P.values()].find(p => p.n === 'Cici'), l = p.buf, n = performance.now(), q = x => [1, x, 2, -640, 0, 0, 0, 0]; p.buf = [{t: n - 180, q: q(100)}, {t: n - 80, q: q(110)}]; const x = G.orangKota().find(o => o.n === 'Cici').x; p.buf = l; return x }"""); cek('tanda pemain di peta dihaluskan antar kiriman', 104 < r < 107, r)
        cek('ruang umum tidak melihat ruang pribadi', A.evaluate('droneLiar.NT.P.size') == 0 and B.evaluate('droneLiar.NT.P.size') == 1)
        # data palsu dari pemain lain dibatasi sesuai kota
        B.evaluate('''() => { window.jalan = false; droneLiar.NT.room.presence({q: [1, 1e9, 1e9, -1e9, 0, 1e9, 9, 1e9, 1], look: {n: '<b>x</b>', l: [99, 99, 99, 99, 99, 99]}}) }'''); C.wait_for_timeout(500)
        r = C.evaluate('(() => { const p = [...droneLiar.NT.P.values()][0], q = p.buf[p.buf.length - 1].q, B = droneLiar.B0; return [q[1] <= B[1] + 10, q[2] <= 90, q[3] >= B[2] - 10, !/[<>]/.test(p.n)] })()')
        cek('data palsu dibatasi', all(r), r); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def rusak():
    with buka() as (srv, b):
        galat = []; A = pemain(b, srv.url, galat, 'Ani')
        # sid atau room yang bukan teks pernah mematikan server
        kode = A.evaluate('''async () => { const s = 'a'.repeat(20), o = []; for (const [sid, room] of [[[s], 'umum'], [s, ['umum']], [12345678901234567890, 'umum'], [{}, 'umum'], [null, null]]) o.push(await new Promise(r => { const w = new WebSocket(`ws://${location.host}/ws`); w.onopen = () => w.send(JSON.stringify({k: 'hi', sid, room})); w.onclose = e => r(e.code); setTimeout(() => r(0), 3000) })); return o }''')
        cek('sid atau room yang salah ditolak', kode == [1008] * 5, kode)
        cek('server tetap hidup', srv.p.poll() is None and A.evaluate('droneLiar.NT.on')); cek('tidak ada galat halaman', not galat, galat[:2] or '')

if __name__ == '__main__': jalankan(__file__, {'balapan': balapan, 'macet': macet, 'server': server, 'ruang': ruang, 'rusak': rusak})
