"""Uji remote DJI (RC-N1/N2/N3) memakai port serial tiruan, tanpa remote sungguhan.

    pip install playwright
    playwright install chromium     # atau pakai Chrome yang sudah terpasang
    python tests/remote.py
"""
import os, pathlib, socket, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding='utf-8')

# Port tiruan: CRC dihitung sendiri, paket dipotong acak, diselingi sampah dan paket rusak.
FAKE = r"""
(() => {
  const crc = (b, n, c, poly) => { for (let i = 0; i < n; i++) { c ^= b[i]; for (let k = 0; k < 8; k++) c = c & 1 ? (c >> 1) ^ poly : c >> 1 } return c };
  const F = window.fake = { ax: { 13: 0, 16: 0, 19: 0, 22: 0, 25: 0 }, btn: 0, mute: false, bad: 0, asked: 0, sim: 0, polls: 0, forgot: 0, granted: false, opts: null, port: null };
  const frame = (id, len) => {
    const b = new Uint8Array(len); b.set([0x55, len, 4]); b[3] = crc(b, 3, 0x77, 0x8c); b.set([6, 10, 1, 0, 0x80, 6, id], 4);
    if (id === 1) for (const o in F.ax) { const v = Math.round(1024 + F.ax[o] * 660); b[+o] = v & 255; b[+o + 1] = v >> 8 }
    if (id === 0x27) { b[28] = 0x10; b[29] = F.btn }
    const c = crc(b, len - 2, 0x3692, 0x8408); b[len - 2] = c & 255; b[len - 1] = c >> 8; return b };
  const mk = () => {
    let ctl, port = { readable: null, writable: null, getInfo: () => ({ usbVendorId: 0x2ca3 }),
      async open(o) { F.opts = o; port.readable = new ReadableStream({ start(c) { ctl = c } }); port.writable = new WritableStream({ write(b) {
        if (crc(b, 3, 0x77, 0x8c) !== b[3] || crc(b, b.length - 2, 0x3692, 0x8408) !== (b[b.length - 2] | b[b.length - 1] << 8)) { F.bad++; return }
        if (b[10] === 0x24 && b[11] === 1) F.sim++;
        if (F.mute || (b[10] !== 1 && b[10] !== 0x27)) return;
        F.polls++; const good = frame(b[10], b[10] === 1 ? 38 : 58), junk = frame(1, 38); junk[16] ^= 0xff;
        const all = new Uint8Array([0x00, 0x55, 0x13, ...junk, ...good]), cut = 1 + Math.floor(Math.random() * (all.length - 1));
        ctl.enqueue(all.slice(0, cut)); ctl.enqueue(all.slice(cut)) } }) },
      async setSignals() {}, async close() { port.readable = port.writable = null; F.closed = true }, async forget() { F.forgot++; F.granted = false },
      cut() { const c = ctl; port.readable = port.writable = null; c.error(new DOMException('hilang', 'NetworkError')) } };
    return port };
  const ev = new EventTarget();
  Object.defineProperty(navigator, 'serial', { value: Object.assign(ev, {
    async requestPort(o) { F.asked++; F.filter = o; F.granted = true; return F.port = mk() },
    async getPorts() { return F.granted ? [F.port = mk()] : [] } }) });
})();
"""

def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0)); return s.getsockname()[1]

fails = 0
def check(name, ok, info=''):
    global fails
    fails += not ok
    print(('LOLOS ' if ok else 'GAGAL ') + name + (f'  [{info}]' if info != '' else ''), flush=True)

def main():
    port = free_port(); url = f'http://localhost:{port}/'
    srv = subprocess.Popen(['node', 'server.js'], cwd=ROOT, env={**os.environ, 'PORT': str(port), 'STATISTIK': 'mati'}, stdout=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try: urllib.request.urlopen(url + 'status', timeout=1); break
            except OSError: time.sleep(.1)
        with sync_playwright() as p:
            try: br = p.chromium.launch()
            except Exception: br = p.chromium.launch(channel='chrome')
            pg = br.new_page(viewport={'width': 1100, 'height': 700}); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.add_init_script(FAKE); pg.goto(url)
            pg.wait_for_function('window.droneLiar'); js = pg.evaluate
            js('''() => { const G = droneLiar; G.manual = true; G.setGQ(0);
              window.run = (sec, dt = 1/60) => { for (let i = 0; i < sec / dt; i++) { G.RC.gap = 0; G.readPad(dt); G.sim(dt) } };
              window.wait = ms => new Promise(r => setTimeout(r, ms));
              window.stick = async o => { Object.assign(fake.ax, { 13: 0, 16: 0, 19: 0, 22: 0, 25: 0 }, o); await wait(90) };
              window.press = async b => { fake.btn = b; const R = G.RC, sama = () => !!R.raw.rec === !!(b & 0x60) && !!R.raw.pv === !!(b & 4) && !!R.raw.fn === !!(b & 2) && !!R.raw.rth === !!(b & 0x80); for (let i = 0; i < 100 && !sama(); i++) await wait(10); await wait(30); R.gap = 0; G.readPad(1/60) };
              window.city = () => { G.toCity(100, -640, 0); G.me.y = 20 } }''')

            check('paket sama dengan contoh yang dikenal', js('''() => { droneLiar.RC.seq = 0x34eb;
              return [...droneLiar.duml(1)].map(v => v.toString(16).padStart(2, '0')).join(' ') }''') == '55 0d 04 33 0a 06 eb 34 40 06 01 74 24')

            # sambung lewat layar Kontrol
            pg.click('#gk'); pg.click('[data-kt=rc]'); pg.click('#rcb')
            pg.wait_for_function("document.querySelector('#rcs').textContent === 'Tersambung.'", timeout=5000)
            check('tersambung', js('fake.sim > 0 && fake.bad === 0 && fake.opts.baudRate === 115200'), js('fake.polls'))
            check('hanya menawarkan perangkat DJI', js('fake.filter.filters[0].usbVendorId') == 0x2ca3)
            js("stick({22: -1, 16: 1})"); pg.wait_for_timeout(120); js('droneLiar.readPad(1/60)')
            check('gambar stik mengikuti remote', js("+rcl.getAttribute('cx') < 70 && +rcr.getAttribute('cy') < 80"))
            if os.environ.get('SHOT'): pg.screenshot(path=os.environ['SHOT'])
            pg.click('#kx')

            # kota: tiap stik satu gerakan
            r = js('''async o => { city(); await stick({16: 1}); run(1.5); const m = droneLiar.me, a = {v: m.v, dz: m.Z + 640};
              await stick({}); run(2.5); a.stop = m.v; await stick({16: -1}); run(1.5); a.back = m.v; return a }''')
            check('stik kanan ke depan: maju', r['v'] > 15 and r['dz'] < -5, r)
            check('stik dilepas: berhenti', abs(r['stop']) < 1.5)
            check('stik kanan ke belakang: mundur', r['back'] < -5)
            r = js('''async () => { city(); const m = droneLiar.me, x = m.X; await stick({13: 1}); run(1); return {dx: m.X - x, yaw: m.yw, v: m.v} }''')
            check('stik kanan ke kanan: geser tanpa berputar', r['dx'] > 2 and abs(r['yaw']) < .02 and abs(r['v']) < 1, r)
            r = js('''async () => { city(); const m = droneLiar.me, x = m.X; await stick({22: 1}); run(1); const a = {yaw: m.yw, dx: m.X - x};
              city(); await stick({22: 1, 16: -1}); run(1.5); a.back = droneLiar.me.yw; return a }''')
            check('stik kiri ke kanan: putar di tempat', r['yaw'] < -.8 and abs(r['dx']) < 1.5, r)
            check('arah putar tetap saat mundur', r['back'] < -.8)
            r = js('''async () => { city(); await stick({19: 1}); run(.6); const up = droneLiar.me.y; city(); await stick({19: -1}); run(.6);
              const dn = droneLiar.me.y; city(); await stick({19: .03, 16: .03}); run(1); return {up, dn, still: droneLiar.me.y, v: droneLiar.me.v} }''')
            check('stik kiri: naik dan turun', r['up'] > 22 and r['dn'] < 18, r)
            check('stik hampir di tengah: diam', abs(r['still'] - 20) < .3 and abs(r['v']) < .5)
            r = js('''async () => { city(); await stick({16: .5}); run(3); const h = droneLiar.me.v; city(); await stick({16: 1}); run(3); return [h, droneLiar.me.v] }''')
            check('setengah stik lebih pelan dari penuh', .2 * r[1] < r[0] < .75 * r[1], r)

            # tombol
            r = js('''async () => { city(); await stick({}); fake.btn = 0x20; await wait(130); run(.5); const on = droneLiar.me.on; fake.btn = 0; await wait(130); run(.1); return [on, droneLiar.me.on] }''')
            check('rekam ditahan: turbo', r == [True, False], r)
            r = js('''async () => { city(); const c = () => droneLiar.sv.cam, a = c(); await press(2); await press(0); return [(c() - a + 3) % 3, document.querySelector('#peta').hidden] }''')
            check('Fn ditekan: ganti kamera', r == [1, True], r)
            r = js('''async () => { city(); const a = droneLiar.sv.cam; await press(2); await wait(500); droneLiar.readPad(1/60); const o = !document.querySelector('#peta').hidden;
              droneLiar.readPad(1/60); await press(0); const s = !document.querySelector('#peta').hidden, same = a === droneLiar.sv.cam; await press(0x80); await press(0); return [o, s, same, document.querySelector('#peta').hidden] }''')
            check('Fn ditahan: peta terbuka, RTH menutup', r == [True, True, True, True], r)
            r = js('''async () => { city(); const v = () => !document.querySelector('#over').hidden, a = []; await press(0x80); a.push(v()); for (let i = 0; i < 5; i++) droneLiar.readPad(1/60); a.push(v());
              await press(0); a.push(v()); await press(0x80); a.push(v()); await press(0); a.push(v()); return a }''')
            check('RTH: jeda sekali, tekan lagi untuk lanjut', r == [True, True, True, False, False], r)
            r = js('''async () => { const p = droneLiar.POI.find(p => p.ev && p.ev.i === 1); droneLiar.toCity(p.x, p.z, 0); droneLiar.hud(); await press(4); await press(0); return droneLiar.mode }''')
            check('Foto ditekan: mulai balapan', r == 'count', r)

            # balapan
            r = js('''async () => { const G = droneLiar; await stick({}); run(3.5); const m = G.me, a = {mode: G.mode}; m.x = 0; await stick({13: 1}); run(.4); a.right = m.x; m.x = 0; m.vx = 0; await stick({13: -1}); run(.4); a.left = m.x;
              await stick({16: 1}); run(2); a.v = m.v; const y = m.y = 3; await stick({19: 1}); run(.3); a.up = m.y - y; return a }''')
            check('balapan: geser, maju, naik', r['mode'] == 'race' and r['right'] > .3 and r['left'] < -.3 and r['v'] > 20 and r['up'] > .5, r)

            # putus, sambung lagi, port salah
            r = js('''async () => { city(); await stick({16: 1}); run(.5); const was = droneLiar.pad.g; fake.port.cut(); await wait(80); droneLiar.readPad(1/60);
              return {was, g: droneLiar.pad.g, s: droneLiar.pad.s, paused: !document.querySelector('#over').hidden, st: droneLiar.RC.st, port: droneLiar.RC.port} }''')
            check('kabel dicabut: gas nol dan jeda', r['was'] > .9 and r['g'] == 0 and r['paused'] and r['st'] == 'Remote terputus.' and r['port'] is None, r)
            js("navigator.serial.dispatchEvent(new Event('connect'))")
            pg.wait_for_function("droneLiar.RC.st === 'Tersambung.'", timeout=5000)
            check('dicolok lagi: tersambung sendiri', js('fake.asked') == 1)
            js("fake.port.cut()"); pg.wait_for_function('!droneLiar.RC.port')
            js("() => { fake.mute = true; droneLiar.showroom() }"); pg.click('#gk'); pg.click('[data-kt=rc]'); pg.click('#rcb')
            pg.wait_for_function("droneLiar.RC.st.startsWith('Port ini tidak menjawab')", timeout=12000)
            check('port salah: diberi tahu dan dilupakan', js('fake.forgot') == 1 and js('!droneLiar.RC.port'))
            pg.click('#kx')

            # keyboard dan gamepad lama tetap seperti semula
            r = js('''async () => { const G = droneLiar; city(); G.key.g = 1; run(1.5); const v = G.me.v; G.key.g = 0; run(1); return [v, G.me.v] }''')
            check('keyboard: masih meluncur setelah W dilepas', r[1] > r[0] * .4, r)
            r = js('''() => { const b = Array.from({length: 17}, () => ({value: 0, pressed: false})), g = {mapping: 'standard', connected: true, axes: [.1, 0, 0, 0], buttons: b};
              navigator.getGamepads = () => [g]; const G = droneLiar; city(); b[7] = {value: 1, pressed: true}; run(1); const a = [G.pad.x, G.pad.g, G.pad.s, G.pad.rc]; g.axes[0] = 1; run(.5); return [...a, G.pad.x, G.me.v > 10] }''')
            check('gamepad biasa tidak berubah', r == [0, 1, 0, 0, 1, True], r)
            check('tidak ada galat halaman', not errs, errs[:3] or '')
            br.close()
    finally:
        srv.terminate(); srv.wait()
    print('SEMUA LOLOS' if not fails else f'{fails} GAGAL'); sys.exit(bool(fails))

main()
