"""Membuat ikon dan gambar promosi: public/ikon/*.png dari ikon.svg, dan public/promo/*.jpg dari adegan asli di dalam game.

    python tools/promosi.py            semua
    python tools/promosi.py ikon       hanya ikon
    python tools/promosi.py banner     satu gambar: banner, og, header, kotak, cerita

Perlu Playwright dan Pillow, serta internet untuk hurufnya. Letak drone memakai koordinat layar: x dan y dari -1 (kiri, bawah)
sampai 1 (kanan, atas), lalu jarak dari kamera dalam meter. """
import base64, io, math, os, sys
from PIL import Image
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(AKAR, 'tests')); sys.dont_write_bytecode = True
from alat import buka
pi = math.pi
# ukuran, kamera [posisi, tujuan, sudut pandang], drone utama dan lawan [x, y, jarak, arah, angguk, miring], letak tulisan
KIRI = dict(kam=[[192, 15.4, -688], [181, 21.5, -720], 52], utama=[.50, -.08, 1.35, -.62, .16, .30], lawan=[[.03, .70, 6.2, -.5, .2, .25], [.86, .44, 5.2, -.7, .2, .4], [.10, -.34, 9, -.4, .2, -.2]])
TEGAK = dict(kam=[[187, 15.4, -688], [185.6, 19.6, -720], 66], utama=[.10, .26, 1.5, -.55, .16, .30], lawan=[[-.60, .46, 6.0, -.4, .2, .3], [.68, .56, 5.5, -.7, .2, .4], [-.62, .06, 8, -.4, .2, -.2]])
GAMBAR = {'banner': (1920, 1080, 'kiri', KIRI), 'og': (1200, 630, 'kiri', KIRI), 'header': (1500, 500, 'kiri', {**KIRI, 'kam': [[192, 15.4, -688], [181, 21.9, -720], 47], 'utama': [.56, -.12, 1.35, -.62, .16, .30]}),
          'kotak': (1080, 1080, 'tegak', TEGAK), 'cerita': (1080, 1920, 'tegak', {**TEGAK, 'kam': [[187, 15.4, -688], [185.6, 21, -720], 72], 'utama': [.08, .06, 1.6, -.55, .16, .30]})}
DRONE = dict(menang=1, id=1, motif=0, neon=3, ip=4, im=3, ib=1)

SIAP = '''drone => { const G = droneLiar; G.manual = true; Object.assign(G.sv, drone); G.setPF(); G.setGQ(2); G.cuaca = 0; document.querySelectorAll('body *').forEach(e => { if (e.id !== 'c') e.style.visibility = 'hidden' }); document.querySelector('#c').style.visibility = 'visible';
  G.start(G.EV[3]); for (let i = 0; i < 30; i++) G.sim(1/60); G.draw(1/60); window.LW = G.racers().slice(1).map(r => r.d.g.clone(true)); G.toCity(185, -700, Math.PI); LW.forEach(g => { G.S.add(g); g.visible = true }) }'''
# titik layar diubah menjadi titik dunia; arah 0 = menghadap kamera
AMBIL = '''({kam, utama, lawan}) => { const G = droneLiar, m = G.me, c = G.cam, T = THREE, asli = T.PerspectiveCamera.prototype.lookAt, V = a => new T.Vector3(...a);
  c.lookAt = () => { c.position.set(...kam[0]); c.fov = kam[2]; c.aspect = innerWidth / innerHeight; c.up.set(0, 1, 0); c.updateProjectionMatrix(); asli.call(c, V(kam[1])) };
  const u = T.PerspectiveCamera.prototype.updateMatrixWorld; c.updateMatrixWorld = f => { c.lookAt(); u.call(c, f) }; c.updateMatrixWorld(true);
  const di = ([x, y, d]) => V([x, y, .5]).unproject(c).sub(c.position).normalize().multiplyScalar(d).add(c.position), hadap = Math.atan2(kam[1][0] - kam[0][0], kam[1][2] - kam[0][2]);
  lawan.forEach((q, i) => { LW[i].position.copy(di(q)); LW[i].rotation.set(-q[4], hadap + q[3], q[5]); LW[i].scale.setScalar(.23) });
  const p = di(utama); for (let i = 0; i < 30; i++) { Object.assign(m, {X: p.x, y: p.y, Z: p.z, yw: hadap + utama[3], kd: 'terbang', pr: 1, tb: 0, v: 0, gas: 0, vx: 0, vy: 0, inv: 0, pit: -utama[4], bank: utama[5]}); G.draw(1/60) } }'''
HTML = '''<!DOCTYPE html><html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Kanit:ital,wght@1,700;1,800"><style>
*{margin:0;box-sizing:border-box}body{width:%(w)dpx;height:%(h)dpx;background:url(%(img)s) center/cover;color:#f6f4ee;font:600 var(--u)/1.3 "Barlow Condensed";position:relative;overflow:hidden;--u:%(u).1fpx}
body::before{content:"";position:absolute;inset:0;background:%(bayang)s}.t{position:absolute;%(letak)s}h1{font:italic 800 calc(var(--u)*%(judul)s)/.9 Kanit;letter-spacing:-.03em;margin-left:-.03em}
p{font-size:calc(var(--u)*1.12);margin:calc(var(--u)*.7) 0 calc(var(--u)*1.1);color:#e6e3da}b{display:inline-block;font:italic 800 calc(var(--u)*1.12)/1 Kanit;background:#ff5a1f;color:#170600;padding:.62em 1.7em .66em 1em;clip-path:polygon(0 0,100%% 0,calc(100%% - 1em) 100%%,0 100%%)}
small{position:absolute;right:calc(var(--u)*.7);bottom:calc(var(--u)*.45);font-size:calc(var(--u)*.5);color:#f6f4eeb0}</style>
<div class="t"><h1>Underdrone</h1><p>Balap drone di Jakarta malam hari.<br>15 balapan, main bareng tanpa login.</p><b>Main langsung di browser</b></div><small>Peta © OpenStreetMap contributors</small></html>'''

def ikon(b):
    svg = open(os.path.join(AKAR, 'public', 'ikon', 'ikon.svg'), encoding='utf-8').read(); pg = b.new_page()
    for nama, n, penuh in (('ikon-512', 512, 0), ('ikon-192', 192, 0), ('ikon-32', 32, 0), ('ikon-penuh-512', 512, 1), ('apple-touch-icon', 180, 1)):  # penuh: tanpa sudut bulat, sistem yang memotongnya
        s = svg.replace(' rx="112"', '') if penuh else svg
        if penuh: s = s.replace('translate(256 256) rotate(-18)', 'translate(256 256) rotate(-18) scale(.86)')
        pg.set_viewport_size({'width': n, 'height': n}); pg.set_content(f'<style>*{{margin:0}}svg{{display:block;width:{n}px;height:{n}px}}</style>{s}'); pg.screenshot(path=os.path.join(AKAR, 'public', 'ikon', nama + '.png'), omit_background=True)
    pg.close()

def gambar(b, url, nama):
    w, h, gaya, a = GAMBAR[nama]; pg = b.new_page(viewport={'width': w, 'height': h}); galat = []; pg.on('pageerror', lambda e: galat.append(str(e))); pg.goto(url); pg.wait_for_function('window.droneLiar && droneLiar.DKP.length === 4', timeout=30000); pg.wait_for_timeout(2500)
    pg.evaluate(SIAP, DRONE); pg.wait_for_timeout(300); pg.evaluate(AMBIL, {k: a[k] for k in ('kam', 'utama', 'lawan')}); foto = base64.b64encode(pg.screenshot()).decode(); pg.close(); assert not galat, galat
    kiri = gaya == 'kiri'; u = h / (21 if h / w > .5 else 15) if kiri else w / 23
    pg = b.new_page(viewport={'width': w, 'height': h}); pg.set_content(HTML % dict(w=w, h=h, u=u, img='data:image/png;base64,' + foto, judul=4.1 if kiri else 3.6,
        bayang='linear-gradient(90deg,#07080cf0,#07080ca8 34%,#07080c00 60%)' if kiri else 'linear-gradient(0deg,#07080cf5,#07080cc0 26%,#07080c00 48%)', letak=f'left:{w * .055:.0f}px;top:50%;transform:translateY(-50%)' if kiri else f'left:{w * .07:.0f}px;bottom:{h * (.07 if h == w else .13):.0f}px')); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(600)
    p = os.path.join(AKAR, 'public', 'promo', nama + '.jpg'); Image.open(io.BytesIO(pg.screenshot())).convert('RGB').save(p, quality=88, optimize=True, progressive=True); pg.close(); print(nama, w, h, os.path.getsize(p) // 1024, 'KB')

if __name__ == '__main__':
    mau = sys.argv[1:] or ['ikon', *GAMBAR]
    with buka('--enable-gpu') as (srv, b):
        for n in mau: ikon(b) if n == 'ikon' else gambar(b, srv.url, n)
