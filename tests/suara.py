"""Uji suara: berkas, musik, drone per baling-baling, kendaraan, mengisi daya, dan cadangan kalau rekaman hilang.

    python tests/suara.py            semua bagian bersamaan
    python tests/suara.py kota       satu bagian: berkas, kota, cadangan, pengaturan
"""
import json, urllib.error, urllib.request
from alat import ROOT, buka, cek, halaman, jalankan

NAMA = json.loads((ROOT / 'public/suara/daftar.json').read_text())
# keras: nilai puncak keluaran saat ini, bukan hanya nilai yang diminta
AWAL = '''() => { const G = droneLiar; G.manual = true; G.setGQ(0); G.sv.bat = 100; G.sv.uang = 200; window.tunggu = ms => new Promise(r => setTimeout(r, ms));
  window.putar = async (ms, f) => { const a = performance.now(); while (performance.now() - a < ms) { f && f(); G.bunyikan(); await tunggu(30) } }; window.v = s => s ? +s.g.gain.value.toFixed(3) : 0;
  window.ukur = async ms => { const ac = G.bunyi.ac, n = ac.createAnalyser(), b = new Float32Array(2048); n.fftSize = 2048; G.bunyi.mast.connect(n); let k = 0; const a = performance.now(); while (performance.now() - a < ms) { G.bunyikan(); await tunggu(20); n.getFloatTimeDomainData(b); for (const q of b) k = Math.max(k, Math.abs(q)) } G.bunyi.mast.disconnect(n); return +k.toFixed(3) } }'''
SIAP = 'Object.keys(droneLiar.SU.b).length >= %d' % (len(NAMA) - 2)  # musik dimuat saat diperlukan

def berkas():
    with buka() as (srv, b):
        buruk = []
        for n in NAMA:
            with urllib.request.urlopen(f'{srv.url}suara/{n}.mp3') as r:
                if r.headers['Content-Type'] != 'audio/mpeg' or len(r.read()) < 3000: buruk.append(n)
        cek('semua rekaman terkirim', len(NAMA) == 15 and not buruk, buruk or len(NAMA))
        try: urllib.request.urlopen(srv.url + 'suara/../../server.js'); luar = True
        except urllib.error.HTTPError: luar = False
        cek('berkas di luar public tidak terbuka', not luar)
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL); cek('tidak ada suara sebelum disentuh', pg.evaluate('!droneLiar.bunyi.ac'))
        pg.mouse.click(5, 200); pg.wait_for_function(SIAP, timeout=20000); pg.evaluate('droneLiar.bunyikan()'); pg.wait_for_function('droneLiar.SU.b.menu', timeout=20000)
        r = pg.evaluate('''async () => { await putar(1500); const B = droneLiar.bunyi; return [B.ac.state, v(B.vM.menu), v(B.eng), await ukur(600)] }'''); cek('musik garasi menyala, drone diam', r[0] == 'running' and r[1] > .8 and r[2] == 0 and r[3] > .02, r)
        # panjang rekaman setelah dibuka browser harus cukup untuk titik putar dan bantalannya
        r = pg.evaluate('''() => Object.entries(droneLiar.SU.L).filter(([n, l]) => l && droneLiar.SU.b[n] && droneLiar.SU.b[n].duration < l + .15).map(a => a[0])'''); cek('titik putar ada di dalam rekaman', not r, r)
        # sambungan putaran: lompatan di titik putar tidak boleh melebihi langkah gelombang biasa
        r = pg.evaluate('''() => { const o = []; for (const [n, l] of Object.entries(droneLiar.SU.L)) { const b = droneLiar.SU.b[n]; if (!l || !b) continue; const d = b.getChannelData(0), s = b.sampleRate, i = Math.round(.1 * s), j = Math.round((.1 + l) * s); let e = 0, k = 0; for (let q = 0; q < 1500; q++) { e += (d[i + q] - d[j + q]) ** 2; k += d[i + q] ** 2 } o.push([n, +Math.sqrt(e / k).toFixed(2)]) } return o }'''); cek('awal dan akhir putaran sama bunyinya', all(e < .35 for _, e in r), r)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def kota():
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat); pg.evaluate(AWAL); pg.mouse.click(5, 200); pg.wait_for_function(SIAP, timeout=20000)
        pg.evaluate('droneLiar.toCity(100, -640, 0); droneLiar.bunyikan()'); pg.wait_for_function('droneLiar.SU.b.kota', timeout=20000)
        r = pg.evaluate('''async () => { const o = []; for (let i = 0; i < 5; i++) { droneLiar.sv.ip = i; droneLiar.toCity(100, -640, 0); await putar(500); const e = droneLiar.bunyi.eng; o.push([v(e), Math.round(e.pk.frequency.value), Math.round(e.lp.frequency.value)]) } return o }'''); cek('tiap baling-baling terdengar dan beda tipis', all(x[0] > .2 for x in r) and len({x[1] for x in r}) == 5 and all(.8 < x[k] / r[0][k] < 1.2 for x in r for k in (1, 2)), r)
        r = pg.evaluate('''async () => { const B = droneLiar.bunyi; await putar(1500); return [v(B.vM.kota), B.vM.menu ? v(B.vM.menu) : 0, await ukur(500)] }'''); cek('musik kota menggantikan musik garasi', r[0] > .5 and r[1] < .1 and r[2] > .02, r)
        r = pg.evaluate('''() => { const G = droneLiar, m = G.me, l = m.gas; const a = []; for (const g of [0, 1]) { m.gas = g; G.bunyikan(); a.push(g) } m.gas = l; return a }'''); cek('perubahan gas tidak menggagalkan suara', r == [0, 1])
        r = pg.evaluate('''async () => { const G = droneLiar; G.me.pr = 0; await putar(500); const a = v(G.bunyi.eng); G.me.pr = 1; await putar(400); return [a, v(G.bunyi.eng)] }'''); cek('mesin mati: drone senyap, menyala lagi terdengar', r[0] < .02 and r[1] > .2, r)
        r = pg.evaluate('''async () => { const G = droneLiar, ac = G.bunyi.ac, asli = ac.createOscillator.bind(ac), e = G.bunyi.eng; let n = 0; ac.createOscillator = () => { n++; return asli() }; G.toCity(100, -640, 0); G.tombolMesin(); for (let i = 0; i < 900 && G.me.kd !== 'darat'; i++) G.sim(1/60); await putar(300);
          const rekam = async ms => { const o = []; let a = performance.now(); await putar(ms, () => { const b = performance.now(); G.sim(Math.min(.05, (b - a) / 1000)); a = b; o.push(v(e)) }); return o }, lompat = o => Math.max(...o.slice(1).map((x, i) => Math.abs(x - o[i]))); n = 0;
          G.tombolMesin(); const mati = await rekam(2300); G.tombolMesin(); const nyala = await rekam(1900); G.sv.bat = 100; G.key.t = 1; await rekam(500); G.key.t = 0; ac.createOscillator = asli; return [n, mati[0], mati.at(-1), lompat(mati), nyala.at(-1), lompat(nyala), G.me.tb] }'''); cek('mesin mati, menyala, dan turbo hanya dari motor, tanpa nada tambahan', r[0] == 0 and r[1] > .2 and r[2] < .02 and r[4] > .2 and max(r[3], r[5]) < .12 and r[6] > .2, r)
        # tiap jenis kendaraan didekati satu per satu
        r = pg.evaluate('''async () => { const G = droneLiar, o = {}; for (const t of G.VT) { let c = null; for (let k = 0; k < 40 && !c; k++) { G.toCity(...[[100, -640], [-262, 700], [700, 1100], [-745, 900], [600, -1300]][k % 5], 0); c = G.CARS.find(c => c.e && c.t === t) } if (!c) { o[t.m3] = 'tidak muncul'; continue } await putar(700, () => { G.me.X = c.x; G.me.Z = c.z; G.me.y = 5 }); const s = G.bunyi.vK.find(s => s.c === c); o[t.m3] = s ? [s.n, v(s)] : 'diam' } return o }''')
        harap = dict(mpv='mobil', sedan='mobil', taksi='mobil', suv='suv', hatch='mobil', angkot='angkot', bus='bus', truk='truk', bajaj='bajaj', ojol='motor', bebek='motor', sport='sport')
        cek('semua jenis kendaraan berbunyi sesuai jenisnya', all(isinstance(r.get(k), list) and r[k][0] == n and r[k][1] > .1 for k, n in harap.items()), r)
        r = pg.evaluate('''async () => { const G = droneLiar, b = G.KRT.r[0].b[3]; await putar(1200, () => { G.me.X = b.x + 6; G.me.Z = b.z; G.me.y = 16 }); const a = v(G.bunyi.vR[0]); await putar(1500, () => { G.me.X = 100; G.me.Z = -640; G.me.y = 60 }); return [a, v(G.bunyi.vR[0]), Math.max(...G.bunyi.vK.map(v))] }'''); cek('KRL terdengar dekat rel saja, mesin hilang dari ketinggian', r[0] > .05 and r[1] < .02 and r[2] < .02, r)
        r = pg.evaluate('''async () => { const G = droneLiar, p = G.POI.find(p => p.k === 'spklu'); G.toCity(p.x, p.z, 0); G.sv.bat = 70; await putar(900, () => { G.sv.bat = 70; G.sim(1/60) }); const a = v(G.bunyi.vC); G.sv.bat = 99.9; for (let i = 0; i < 20; i++) G.sim(1/60); await putar(900); return [a, v(G.bunyi.vC), G.sv.bat] }'''); cek('dengung mengisi menyala lalu berhenti saat penuh', r[0] > .3 and r[1] < .03 and r[2] == 100, r)
        r = pg.evaluate('''async () => { const G = droneLiar; G.toCity(100, -640, 0); await putar(600); G.hushDrone(); await tunggu(500); const B = G.bunyi; return [B.eng, ...B.vK, ...B.vR, B.vC, ...Object.values(B.vM)].map(v) }'''); cek('jeda mendiamkan semuanya', max(r) < .01, r)
        r = pg.evaluate('''async () => { const G = droneLiar; G.start(G.EV[1]); await putar(1500); const B = G.bunyi; return [v(B.vM.kota), Math.max(...B.vK.map(v)), v(B.eng), Math.max(...B.foes.map(v))] }'''); cek('balapan: irama lama, drone lawan bersuara', r[0] < .1 and r[1] < .02 and r[2] > .2 and r[3] > .02, r)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

def cadangan():
    with buka() as (srv, b):
        galat = []; pg = b.new_page(viewport={'width': 640, 'height': 400}); pg.on('pageerror', lambda e: galat.append(str(e))); pg.route('**/suara/**', lambda r: r.abort()); pg.goto(srv.url); pg.wait_for_function('window.droneLiar', timeout=30000)
        pg.evaluate(AWAL); pg.mouse.click(5, 200); pg.wait_for_function('droneLiar.SU.x.menu', timeout=5000)
        r = pg.evaluate('''async () => { const G = droneLiar; G.toCity(100, -640, 0); await putar(800); return [v({g: G.bunyi.eng.g}), await ukur(500)] }'''); cek('tanpa rekaman, drone dan irama tetap jalan', r[0] > .2 and r[1] > .02, r); cek('tidak ada galat halaman', not galat, galat[:2] or '')

def pengaturan():
    """panel Suara di menu Jeda"""
    with buka() as (srv, b):
        galat = []; pg = halaman(b, srv.url, galat, 1000, 640); js = pg.evaluate; js(AWAL); pg.mouse.click(5, 200); pg.wait_for_function(SIAP, timeout=20000)
        js('droneLiar.toCity(100, -640, 0); droneLiar.bunyikan()'); pg.wait_for_function('droneLiar.SU.b.kota', timeout=20000); js('() => putar(700)')
        js("window.jalur = async () => { await tunggu(250); const B = droneLiar.bunyi; return ['mast', 'mus', 'jD', 'jK', 'jE'].map(k => +B[k].gain.value.toFixed(2)) }; window.lihat = i => !document.getElementById(i).hidden; 0")
        r = js('jalur()'); cek('keras bawaan sama seperti sebelumnya', r == [.5, .6, 1, 1, 1], r)
        pg.keyboard.press('p'); pg.click('#o5'); cek('panel suara terbuka dari Jeda', js("lihat('aud') && lihat('over')"))
        js("droneLiar.manual = false"); pg.wait_for_timeout(1500); r = js('[v(droneLiar.bunyi.vM.kota), v(droneLiar.bunyi.eng)]'); cek('musik terdengar selama panel terbuka, drone tetap diam', r[0] > .4 and r[1] < .02, r)
        for k in ('aM', 'aK', 'aE'): pg.fill(f'#r{k}', '0')
        pg.click('[data-au=aD][data-d="-10"]'); r = js('[v(droneLiar.bunyi.eng)]'); pg.wait_for_timeout(200); r += js('[v(droneLiar.bunyi.eng)]'); cek('menggeser volume drone membunyikan contoh', r[1] > .1, r)
        r = js('jalur()'); cek('tiap geseran hanya mengubah jalurnya', r[0] == .5 and r[1] == 0 and .7 < r[2] < .8 and r[3:] == [0, 0], r); cek('angka ikut berubah', js("document.getElementById('naD').textContent") == '70%')
        pg.click('[data-sm="2"]'); a = js('jalur()'); pg.click('[data-au=aV][data-d="10"]'); r = js('jalur()'); cek('senyap mematikan semua, menggeser menyalakan lagi', a[0] == 0 and r[0] > .6, [a, r])
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500); r = js("[lihat('aud'), lihat('over'), Math.max(...Object.values(droneLiar.bunyi.vM).map(v))]"); cek('Esc kembali ke Jeda dan musik berhenti', r[:2] == [False, True] and r[2] < .02, r)
        pg.reload(); pg.wait_for_function('window.droneLiar'); r = js("['aV', 'aM', 'aD', 'aK', 'aE'].map(k => droneLiar.sv[k])"); cek('pengaturan tersimpan', r == [90, 0, 70, 0, 0], r)
        js(AWAL); js('droneLiar.toCity(100, -640, 0)'); pg.keyboard.press('p'); pg.click('#o5'); pg.click('[data-aw]'); r = js("['aV', 'aM', 'aD', 'aK', 'aE'].map(k => droneLiar.sv[k])"); cek('kembalikan ke awal', r == [80] * 5, r)
        # dari garasi: Kontrol & audio, lalu Suara
        pg.keyboard.press('Escape'); js("window.lihat = i => !document.getElementById(i).hidden; droneLiar.showroom('home'); droneLiar.manual = false"); pg.click('#gk'); pg.click('#kau'); pg.wait_for_function('droneLiar.SU.b.menu', timeout=20000); pg.wait_for_timeout(1500); a = js("[lihat('aud'), lihat('ktl'), v(droneLiar.bunyi.vM.menu)]"); pg.click('[data-au=aD][data-d="10"]'); pg.wait_for_timeout(350); a.append(js('v(droneLiar.bunyi.eng)')); pg.wait_for_timeout(1500); a.append(js('v(droneLiar.bunyi.eng)')); pg.keyboard.press('Escape'); a += js("[lihat('aud'), lihat('ktl')]"); pg.keyboard.press('Escape'); a.append(js("lihat('ktl')"))
        cek('dari garasi: panel terbuka, contoh drone berbunyi lalu diam, Esc mundur satu langkah', a[:2] == [True, True] and a[2] > .5 and a[3] > .2 and a[4] < .02 and a[5:] == [False, True, False], a); js(AWAL); js('droneLiar.sv.aD = 80; droneLiar.toCity(100, -640, 0)'); pg.keyboard.press('p'); pg.click('#o5')
        # controller: arah pindah tombol, A menekan, B menutup panel saja
        r = js("""() => { const G = droneLiar, b = Array.from({length: 17}, () => ({pressed: false, value: 0})), gp = {connected: true, mapping: 'standard', id: 'uji', axes: [0, 0, 0, 0], buttons: b}; navigator.getGamepads = () => [gp]; const tekan = i => { b[i] = {pressed: true, value: 1}; G.readPad(.3); b[i] = {pressed: false, value: 0}; G.readPad(.3) }, o = []; G.readPad(.3); document.querySelector('[data-au=aV][data-d="-10"]').focus(); tekan(0); o.push(G.sv.aV); tekan(15); tekan(0); o.push(G.sv.aV); tekan(13); o.push(document.activeElement.dataset.au); tekan(1); o.push(document.getElementById('aud').hidden, document.getElementById('over').hidden); return o }"""); cek('controller: kecilkan, keraskan, turun, dan tutup', r == [70, 80, 'aM', True, False], r)
        r = js("() => { const G = droneLiar, u = G.sv.uang; document.getElementById('o5').click(); for (const c of 'UANGKAGET') dispatchEvent(new KeyboardEvent('keydown', {code: 'Key' + c})); return [G.sv.uang - u, document.getElementById('aud').hidden] }"); cek('mengetik di panel tidak menjalankan pintasan', r == [0, False], r)
        cek('tidak ada galat halaman', not galat, galat[:2] or '')

if __name__ == '__main__': jalankan(__file__, {'berkas': berkas, 'kota': kota, 'cadangan': cadangan, 'pengaturan': pengaturan})
