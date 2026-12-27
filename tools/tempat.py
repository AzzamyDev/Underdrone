"""Membuat public/3d/tempat/<id>.glb: hiasan rinci tiap tempat rintangan, dimodelkan di Blender 5.

    blender -b -P tools/tempat.py                                buat ulang semua
    blender -b -P tools/tempat.py -- hanya gedung                satu tempat
    blender -b -P tools/tempat.py -- gambar <folder> gedung      pratinjau, GLB tidak ditulis

Dinding, lubang, dan tabrakan tetap dibuat public/index.html ("Tempat rintangan"). Di sini hanya hiasan tanpa tabrakan, jadi
semua diletakkan lewat Tata.bebas(), yang menolak titik di jalur balapan. Datanya dari tools/jalur-tempat.json; buat ulang
dengan tools/jalur_tempat.py setelah mengubah rute atau dinding. Koordinat setempat, depan lahan di -z. """
import os, sys, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bentuk
from bentuk import *

WARNA.update({'cat': ('#e9ebec', .3, 0), 'logam': ('#ffffff', .6, 0), 'kilap': ('#ffffff', .08, 0), 'nyala': ('#ffffff', .5, 0)})
KODE = {'cat': 255, 'logam': 170, 'kilap': 85, 'nyala': 0}; TUMPUL[0] = .45
_celah = bentuk.celah; bentuk.celah = lambda me, w: _celah(me, w, 18, .9)
DATA = json.load(open(os.path.join(AKAR, 'tools', 'jalur-tempat.json'))); TB = pi / 2
KARAT, BETON, BESI, KAYU, KUNING, GELAP = '#8a4f2e', '#9a958a', '#5a6265', '#9a7548', '#d0a023', '#1c2022'

class Tata(Model):
    def __init__(s, id, bibit=1): super().__init__(); d = DATA[id]; s.J, s.K, s.r, s.tolak = d['jalur'], d['kotak'], random.Random(bibit), 0
    def bebas(s, x, z, y0, y1, r):
        """benda berjari-jari r dari y0 sampai y1 tidak masuk ruang terbang. Benda serendah lutut di lantai boleh"""
        for lx, ly, lz, w, c in s.J:
            if y1 > ly + .32 and y0 < ly + c + .1 and math.hypot(x - lx, z - lz) < w + r + .25: s.tolak += 1; return False
        return True
    def isi(s, x, y, z):
        """titik ini di dalam benda padat"""
        return any(k[6] < y < k[7] and abs((x - k[0]) * k[2] + (z - k[1]) * k[3]) < k[4] and abs(-(x - k[0]) * k[3] + (z - k[1]) * k[2]) < k[5] for k in s.K)

def batang(M, a, b, r, m, n=6): selang(M, [a, b], [(r, r)] * 2, m, n, 2)
def sak(M, x, y, z, r, m='#b9b2a2', a=0):  # tumpukan sak semen
    for k in range(r.randint(2, 4)):
        for i in range(2): balok(M, (x + math.cos(a) * (i - .5) * .62 + r.uniform(-.04, .04), y + .09 + k * .17, z + math.sin(a) * (i - .5) * .62), (.58, .17, .4), m, .06, (0, -a + r.uniform(-.1, .1), 0))
def palet(M, x, y, z, isi, r, a=0):
    c, s = math.cos(a), math.sin(a)
    for k in range(5): d = -.5 + k * .25; balok(M, (x + d * c, y + .13, z + d * s), (.12, .03, 1), KAYU, 0, (0, -a, 0))
    for k in (-.4, 0, .4): balok(M, (x - k * s, y + .06, z + k * c), (1.1, .1, .09), KAYU, 0, (0, -a, 0))
    if isi == 'bata':
        for l in range(r.randint(3, 5)):
            for i in range(3): balok(M, (x + (-.35 + i * .35) * c, y + .21 + l * .12, z + (-.35 + i * .35) * s), (.33, .11, .92), r.choice(['#a5583e', '#96503a', '#b0654a']), .01, (0, -a + r.uniform(-.03, .03), 0))
    if isi == 'sak': sak(M, x, y + .15, z, r, a=a); sak(M, x - s * .3, y + .15, z + c * .3, r, a=a)
def drum(M, x, y, z, m): putar(M, [(.27, 0), (.29, .02), (.29, .28), (.3, .3), (.29, .32), (.29, .58), (.3, .6), (.29, .62), (.29, .86), (.27, .88), (.25, .84)], m, (x, y, z), n=12)
def ember(M, x, y, z, m='#3a3f40'): putar(M, [(.12, 0), (.17, .3), (.18, .3), (.15, .27), (.11, .04)], m, (x, y, z), n=10)
def puing(M, x, y, z, R, r, n=14, m=BETON):
    """tumpukan puing rendah"""
    putar(M, [(R, 0), (R * .7, R * .16), (R * .3, R * .3), (.02, R * .34)], '#8a8478', (x, y, z), n=11)
    for _ in range(n): a = r.uniform(0, 6.28); d = R * math.sqrt(r.random()); t = r.uniform(.08, .24); balok(M, (x + math.cos(a) * d, y + max(.03, (1 - d / R) * R * .3), z + math.sin(a) * d), (t * 1.6, t, t * 1.2), r.choice([m, '#a59f92', '#a5583e', '#7f7a70']), .02, (r.uniform(-.5, .5), a, r.uniform(-.5, .5)))
def besiTulang(M, x, z, y, h, r, w=.27, bengkok=.25):
    """tulangan mencuat dari ujung kolom"""
    for a, b in ((-w, -w), (w, -w), (w, w), (-w, w), (0, w), (0, -w)): t = h * r.uniform(.7, 1.15); selang(M, [(x + a, y, z + b), (x + a, y + t * .6, z + b), (x + a + r.uniform(-bengkok, bengkok), y + t, z + b + r.uniform(-bengkok, bengkok))], [(.02, .02)] * 3, KARAT, 5, 2)
    for k in range(2): putar(M, [(w * 1.38, y + .16 + k * .26), (w * 1.44, y + .18 + k * .26), (w * 1.38, y + .2 + k * .26)], KARAT, (x, 0, z), (0, 0, 0), 4, True)
def tangga_(M, x, z, y0, y1, rot=0, m=KUNING):
    c, s = math.cos(rot), math.sin(rot)
    for d in (-.24, .24): batang(M, (x + d * c, y0, z + d * s), (x + d * c, y1, z + d * s), .025, m)
    for k in range(int((y1 - y0) / .32)): y = y0 + .2 + k * .32; batang(M, (x - .24 * c, y, z - .24 * s), (x + .24 * c, y, z + .24 * s), .016, m, 5)

def gedung():
    M = Tata('gedung', 5); r = M.r; KX, KZ = [-24, -16, -8, 0, 8, 16, 24], [-12, -5, 2, 9, 16]
    # kolom: kepala miring, pelat kaki, sisa bekisting, tulangan di atap
    for l in range(4):
        for x in KX:
            for z in KZ:
                y = l * 6
                for w, a, b in ((.5, 5.14, 5.32), (.6, 5.32, 5.5)): balok(M, (x, y + (a + b) / 2, z), (w * 2, b - a, w * 2), BETON, .02)
                balok(M, (x, y + .07, z), (.96, .14, .96), '#8b867b', .03)
                if r.random() < .3: a = r.choice([(1, 0), (-1, 0), (0, 1), (0, -1)]); h = r.uniform(1.1, 2.3); M.bebas(x + a[0] * .45, z + a[1] * .45, y, y + h, .2) and [balok(M, (x + a[0] * .43 + a[1] * d, y + h / 2, z + a[1] * .43 + a[0] * d), (.05 if a[0] else .34, h, .05 if a[1] else .34), KAYU, .008) for d in (-.18, .18)]
    for x in KX:
        for z in KZ:
            if M.bebas(x, z, 24, 25.6, .4): besiTulang(M, x, z, 24, 1.35, r)
    # balok lantai di bawah pelat, dari kolom ke kolom
    for l in range(1, 5):
        y = l * 6 - .5
        for z in KZ:
            for i in range(6):
                a, b = KX[i] + .4, KX[i + 1] - .4
                if not any(M.bebas((a + b) / 2 + d, z, y - .24, y, .2) for d in (0,)) and l < 4 and z == 2 : continue
                balok(M, ((a + b) / 2, y - .1, z), (b - a, .22, .42), '#918c81', .02)
        for x in KX:
            for i in range(4):
                a, b = KZ[i] + .4, KZ[i + 1] - .4
                if l < 4 and i in (2,) and -6 < x < 2: continue
                balok(M, (x, y - .1, (a + b) / 2), (.42, .22, b - a), '#918c81', .02)
    # tepi pelat: tulangan putus, papan pengaman, kabel menjuntai
    for l in range(1, 5):
        y = l * 6
        for z0, s in ((-12.62, -1), (16.62, 1)):
            for k in range(30):
                x = -24 + k * 1.6 + r.uniform(-.2, .2)
                if r.random() < .55 and M.bebas(x, z0 + s * .3, y - .4, y, .1): e = r.uniform(.2, .75); selang(M, [(x, y - .25, z0), (x, y - .25, z0 + s * e * .6), (x + r.uniform(-.1, .1), y - .25 - r.uniform(-.1, .3), z0 + s * e)], [(.014, .014)] * 3, KARAT, 4, 2)
            for k in range(8):
                x = -21 + k * 6
                if l < 4 and M.bebas(x, z0, y, y + 1.2, 1.5) and r.random() < .6: [batang(M, (x + d, y, z0 + -s * .2), (x + d, y + 1.1, z0 - s * .2), .025, KUNING, 5) for d in (-1.4, 0, 1.4)]; [balok(M, (x, y + h, z0 - s * .2), (3, .14, .035), KUNING if k % 2 else '#c8452e', .008) for h in (.55, 1.02)]
    # jaring pengaman hijau di muka gedung, di luar jendela jalur
    for l in range(4):
        for k in range(8):
            for z0, s in ((-13.05, -1), (17.05, 1)):
                x = -21 + k * 6; y = l * 6 + 3
                if r.random() < .42 and M.bebas(x, z0, y - 2.7, y + 2.6, 2.8):
                    n = 7; v = [(x - 2.8 + i * 5.6 / n, y + (2.6 if j == 0 else 2.6 - 5.2 * j / 4) , z0 + s * (.1 + .16 * math.sin(i * 1.3 + j * 1.9 + k))) for j in range(5) for i in range(n + 1)]; M.tambah(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(4) for i in range(n)], r.choice(['#2f6a4a', '#35705a', '#2c5f74']))
    # isi tiap lantai: menempel ke kolom dan dinding, di luar jalur
    jml = 0
    for l in range(5):
        y = l * 6
        for _ in range(230):
            x, z = r.uniform(-23.4, 23.4), r.uniform(-11.6, 15.6); k = r.random()
            if -6.6 < x < 2.6 and 2.6 < z < 9.2 and l: continue
            if M.isi(x, y + .5, z) or any(math.hypot(x - a, z - b) < 1.1 for a in KX for b in KZ) or r.random() < .3 or not M.bebas(x, z, y, y + 1.4, .85): continue
            if jml > 62: break
            jml += 1; a = r.uniform(0, 3.14)
            if k < .2: palet(M, x, y, z, 'bata', r, a)
            elif k < .36: palet(M, x, y, z, 'sak', r, a)
            elif k < .5: drum(M, x, y, z, r.choice(['#2f6f7a', KARAT, '#c8452e', KUNING])); drum(M, x + .62, y, z + .1, r.choice(['#2f6f7a', KARAT, '#5a6265']))
            elif k < .72: puing(M, x, y, z, r.uniform(.6, 1.1), r)
            elif k < .84:
                for i in range(9): batang(M, (x - 1.4 * math.cos(a) + r.uniform(-.05, .05) - i * .05 * math.sin(a), y + .05 + (i % 3) * .04, z - 1.4 * math.sin(a) + i * .05 * math.cos(a)), (x + 1.4 * math.cos(a) - i * .05 * math.sin(a), y + .05 + (i % 3) * .04, z + 1.4 * math.sin(a) + i * .05 * math.cos(a)), .02, KARAT, 4)
            else: ember(M, x, y, z); ember(M, x + .4, y, z + .25, KUNING); balok(M, (x - .5, y + .04, z), (.9, .05, .3), KAYU, .01, (0, a, 0))
    # pipa dan kabel di langit-langit
    for l in range(4):
        y = l * 6 + 5.2
        for z in (-10.9, 14.9): selang(M, [(-23.6, y + .12, z), (23.6, y + .12, z)], [(.07, .07)] * 2, '#c2662e', 8, 2); [balok(M, (x, y + .2, z), (.05, .22, .2), BESI, 0) for x in range(-22, 24, 4)]
        for i in range(6): a, b = KX[i], KX[i + 1]; selang(M, [(a + .5, y + .22, -5.3), ((a + b) / 2, y - .02, -5.3), (b - .5, y + .22, -5.3)], [(.02, .02)] * 3, GELAP, 5, 2, 7)
    # lahan: kontainer kantor, tumpukan pipa beton, mesin molen, toilet, papan bekisting
    for x, z, w, d, m in ((-38.25, 20, 2.5, 6, '#c8622a'), (29, -17.25, 6, 2.5, '#2f6f9a')):
        for k in range(int(max(w, d) / .3)):
            t = -max(w, d) / 2 + .15 + k * .3
            for s in (-1, 1): balok(M, (x + (s * (w / 2 + .03) if d > w else t), 1.28, z + (t if d > w else s * (d / 2 + .03))), ((.07, 2.2, .14) if d > w else (.14, 2.2, .07)), m, 0)
        balok(M, (x, 2.53, z), (w, .1, d), GELAP, .02); [balok(M, (x + sx * (w / 2 - .08), 1.25, z + sz * (d / 2 - .08)), (.15, 2.5, .15), '#2a3032', .02) for sx in (-1, 1) for sz in (-1, 1)]
        if d > w: balok(M, (x + 1.33, 1.5, z - 1), (.05, .8, 1.3), '~#22343c', .01); balok(M, (x + 1.33, 1.05, z + 1.5), (.05, 2, .9), '#e6e2d6', .02)
        else: balok(M, (x - 1, 1.5, z - 1.33), (1.3, .8, .05), '~#22343c', .01); balok(M, (x + 1.6, 1.05, z - 1.33), (.9, 2, .05), '#e6e2d6', .02)
    for i, (x, y) in enumerate(((0, .55), (1.12, .55), (2.24, .55), (.56, 1.5), (1.68, 1.5))): putar(M, [(.4, -1.3), (.54, -1.3), (.54, 1.3), (.4, 1.3)], '#a19c90', (-34 + x, y, -20), (TB, 0, 0), 18, True) if M.bebas(-33, -20, 0, 2, 2.4) else None
    if M.bebas(22, 22.5, 0, 2.2, 1.6):
        x, z = 22, 22.5; putar(M, [(.28, -.75), (.62, -.35), (.7, .1), (.5, .55), (.36, .62), (.3, .5)], '#d8741e', (x, 1.35, z), (.5, 0, .5), 18); [batang(M, (x + a * .6, .1, z + b * .5), (x + a * .3, 1.2, z + b * .2), .04, BESI) for a in (-1, 1) for b in (-1, 1)]; [putar(M, [(.12, -.06), (.27, -.06), (.27, .06), (.12, .06)], GELAP, (x + s * .72, .27, z + .4), (0, 0, TB), 14) for s in (-1, 1)]; balok(M, (x - .9, .75, z), (.55, .6, .7), '#2f6f7a', .06)
    for k in range(2): x, z = 35.5 + k * 1.6, 23; balok(M, (x, 1.15, z), (1.2, 2.3, 1.2), '#2f7fb0', .05); balok(M, (x, 2.38, z), (1.3, .14, 1.3), '#e6e8e8', .05); balok(M, (x, 1.05, z - .62), (.86, 1.95, .05), '#3a93c8', .02); balok(M, (x + .32, 1.1, z - .66), (.06, .16, .05), GELAP, 0)
    for x, z in ((-36, 2), (-36, 5), (37, 8), (37, 11), (-20, 24), (8, 24.5)):
        if M.bebas(x, z, 0, 1.4, 1): palet(M, x, 0, z, r.choice(['bata', 'sak']), r, r.uniform(0, 3))
    for x, z in ((-37, -10), (38, -4), (20, 26), (-8, 25.5)):
        if M.bebas(x, z, 0, 1, 1.8): puing(M, x, 0, z, 1.7, r, 26)
    # crane: kabin, bobot, kait
    x, z = 29, 22; balok(M, (x + 1.3, 40.2, z + .4), (1.3, 1.9, 1.5), '#e6e2d0', .08); balok(M, (x + 1.3, 40.5, z - .36), (1.14, 1, .06), '~#1c3038', .03); balok(M, (x, 41.4, z), (2.3, .5, 2.3), KUNING, .06); [balok(M, (x + 6.5 + k * 1.05, 41, z + 2.05 + k * .33), (.9, 1.9, 1.3), BETON, .05, (0, -.31, 0)) for k in range(3)]
    for y in range(0, 40, 8): putar(M, [(1.25, -.08), (1.4, 0), (1.25, .08)], BESI, (x, y + 4, z), n=4, tutup=True)
    tangga_(M, x - .5, z - .55, .3, 39.5, 0, '#b0891c'); balok(M, (x, .3, z), (3.4, .6, 3.4), BETON, .06)
    # terpal dan tangga di fasad
    for x, l in ((-20.5, 0), (13, 1), (20.5, 2)):
        if M.bebas(x, -12.9, l * 6, l * 6 + 6, .5): tangga_(M, x, -12.95, l * 6, l * 6 + 6.6)
    return M

MODEL = {'gedung': gedung}
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; os.makedirs(os.path.join(AKAR, 'public', '3d', 'tempat'), exist_ok=True)
    if arg[:1] == ['gambar']: bentuk.utama(MODEL, '')
    else:
        for n, f in MODEL.items():
            if arg[:1] == ['hanya'] and n not in arg[1:]: continue
            sys.argv = sys.argv[:1]; bentuk.utama({n: f}, f'tempat/{n}.glb', KODE)
