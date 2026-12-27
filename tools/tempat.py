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
    def __init__(s, id, bibit=1): super().__init__(); d = DATA[id]; s.J, s.K, s.r, s.tolak, s.isian = d['jalur'], d['kotak'], random.Random(bibit), 0, []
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

# ---------- alat bersama empat tempat lain ----------
def putarkan(M, n, x, y, z, a):
    """pindahkan bagian sejak nomor n: putar a terhadap sumbu tegak, lalu geser"""
    c, s = math.cos(a), math.sin(a); M.P[n:] = [([(p * c + q * s + x, h + y, -p * s + q * c + z) for p, h, q in v], f, m, uv) for v, f, m, uv in M.P[n:]]
def taruh(M, f, x, y, z, a=0, jari=.6, tinggi=1.4, *isi):
    """buat benda f(M, r, ...) di titik ini kalau tidak masuk jalur, benda padat, atau hiasan lain"""
    if not M.bebas(x, z, y, y + tinggi, jari) or any(M.isi(x + d * jari * .8, y + tinggi * .4, z + e * jari * .8) for d, e in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))) or any(abs(y - q[1]) < 3 and math.hypot(x - q[0], z - q[2]) < jari + q[3] for q in M.isian): return False
    M.isian.append((x, y, z, jari)); n = len(M.P); f(M, M.r, *isi); putarkan(M, n, x, y, z, a); return True
def sebar(M, y, x0, x1, z0, z1, n, daftar, coba=400, sudut=None):
    """tebar n benda acak dari daftar (fungsi, jari-jari, tinggi)"""
    for _ in range(coba):
        if n <= 0: break
        f, j, t = M.r.choice(daftar); n -= taruh(M, f, M.r.uniform(x0, x1), y, M.r.uniform(z0, z1), M.r.uniform(0, 6.28) if sudut is None else sudut + M.r.uniform(-.12, .12), j, t)
def papanTipis(M, x, y, z, w, h, m, nx=0, nz=1, t=.05): balok(M, (x, y, z), (t if nx else w, h, t if nz else w), m, 0)
def poster(M, x, y, z, nx, nz, r, w=1.1, h=1.6):
    """poster pudar berbingkai, menghadap (nx, nz)"""
    a, b = r.sample(['#b8503f', '#3f7f8a', '#c9a04a', '#5a5f8a', '#a35a7a', '#5f8a5a'], 2); papanTipis(M, x, y, z, w + .12, h + .12, '#3a4044', nx, nz, .04); papanTipis(M, x + nx * .03, y, z + nz * .03, w, h, '#d9d2c0', nx, nz, .03)
    papanTipis(M, x + nx * .045, y + h * .14, z + nz * .045, w * .84, h * .5, a, nx, nz, .02); papanTipis(M, x + nx * .045, y - h * .24, z + nz * .045, w * .84, h * .1, b, nx, nz, .02); papanTipis(M, x + nx * .045, y - h * .38, z + nz * .045, w * .6, h * .06, '#6a6a66', nx, nz, .02)
def rangka(M, a, b, tinggi, n, m, r=.035):
    """rangka batang zigzag dari a ke b, tebal ke bawah"""
    q = lambda t, d: tuple(a[i] + (b[i] - a[i]) * t - (d if i == 1 else 0) for i in range(3)); batang(M, a, b, r * 1.4, m, 4); batang(M, q(0, tinggi), q(1, tinggi), r * 1.4, m, 4)
    for k in range(n): batang(M, q(k / n, 0 if k % 2 else tinggi), q((k + 1) / n, tinggi if k % 2 else 0), r, m, 4)
def pipa(M, J, r, m, tiap=4.0):
    """pipa lurus antar titik dengan flensa di sambungan"""
    for a, b in zip(J, J[1:]):
        batang(M, a, b, r, m, 8); d = Vector(b) - Vector(a); e = d.to_track_quat('Y', 'Z').to_euler('XYZ'); k = max(1, int(d.length / tiap)); R = d.normalized()
        for i in range(k + 1): p = Vector(a) + d * (i / k); batang(M, tuple(p - R * .05), tuple(p + R * .05), r * 1.45, m, 8)
def bangku(M, r, m='#8a5f38', w=1.7):
    for k in range(3): balok(M, (0, .45, -.18 + k * .18), (w, .05, .15), m, 0)
    for k in range(2): balok(M, (0, .68 + k * .2, .3 + k * .04), (w, .14, .04), m, 0)
    for s in (-1, 1): balok(M, (s * w * .4, .22, 0), (.06, .44, .46), BESI, 0); balok(M, (s * w * .4, .66, .33), (.05, .5, .05), BESI, 0)
def sampah(M, r):
    m = r.choice(['#2f6f5a', '#5a6265', '#8a4f2e']); putar(M, [(.24, 0), (.3, .06), (.32, .8), (.34, .82), (.3, .86), (.02, 1.04)], m, n=9); balok(M, (0, .78, -.31), (.3, .16, .05), GELAP, 0)
    for _ in range(4): balok(M, (r.uniform(-.6, .6), .04, r.uniform(-.6, .6)), (.12, .06, .1), r.choice(['#c9c2b0', '#b8503f', '#3f7f8a']), 0, (0, r.random() * 3, 0))
def daun(M, a, x, y, z, h, d, m, w=.07):
    """sehelai daun melengkung"""
    c, s = math.cos(a), math.sin(a); P = lambda t, y1, e: (x + c * d * t - s * e, y + y1, z + s * d * t + c * e); M.tambah([P(0, 0, 0), P(.4, h, w), P(.4, h, -w), P(1, h * .75, 0)], [(0, 1, 2), (1, 3, 2)], m)
def pot(M, r, mati=True):
    putar(M, [(.3, 0), (.42, .5), (.46, .52), (.46, .6), (.38, .58), (.05, .54)], r.choice(['#a5684a', '#b9b2a2', '#5a6a6a']), n=9)
    for k in range(14): daun(M, k * .9 + r.random(), 0, .55, 0, r.uniform(.5, 1.1), r.uniform(.3, .7), r.choice(['#6f6a34', '#7d6a3a', '#56643a'] if mati else ['#3f6a34', '#4a7a3a', '#35602f']))
def peti(M, r):
    s = r.uniform(.7, 1.05); balok(M, (0, s / 2, 0), (s, s, s), KAYU, .02)
    for d in (-1, 1):
        for e in (.06, s - .06): balok(M, (0, e, d * (s / 2 + .02)), (s + .06, .1, .04), '#7f5c34', 0); balok(M, (d * (s / 2 + .02), e, 0), (.04, .1, s + .06), '#7f5c34', 0)
        balok(M, (0, s / 2, d * (s / 2 + .015)), (.1, s * 1.15, .03), '#7f5c34', 0, (0, 0, .7))
    if r.random() < .5: balok(M, (.1, s + .25, 0), (.5, .5, .5), '#a5835a', .02, (0, .4, 0))
def dus(M, r):
    for k in range(r.randint(3, 5)): s = r.uniform(.32, .52); x, z = r.uniform(-.4, .4), r.uniform(-.3, .3); y = s * .4 if k < 3 else .62; balok(M, (x, y, z), (s * 1.2, s * .8, s), r.choice(['#b08a5a', '#a37c4e', '#bf9a68']), 0, (0, r.uniform(-.5, .5), 0)); balok(M, (x, y + s * .405, z), (s * .2, .01, s), '#d8c79a', 0)
def lemari(M, r, m=None):
    m = m or r.choice(['#6f7f86', '#5a6a6a', '#7f7a5a']); balok(M, (0, .95, 0), (1.1, 1.9, .5), m, .03); balok(M, (0, 1, -.26), (.03, 1.7, .03), GELAP, 0)
    for s in (-1, 1): balok(M, (s * .1, 1, -.275), (.04, .2, .04), '#c9ced0', 0); [balok(M, (s * .3, 1.55 + k * .07, -.262), (.3, .025, .02), GELAP, 0) for k in range(3)]
def rak(M, w, r, isi, h=2.1, t=.42):
    """rak dagangan setengah kosong"""
    for s in (-1, 1): balok(M, (s * w / 2, h / 2, 0), (.05, h, t), '#8f8a94', 0)
    balok(M, (0, h / 2, t / 2), (w, h, .03), '#77717d', 0)
    for k in range(3):
        y = .12 + k * h / 3; balok(M, (0, y, 0), (w, .04, t), '#a49fa8', 0); x = -w / 2 + .15
        while x < w / 2 - .15: s = r.uniform(.16, .32); r.random() < .33 and balok(M, (x + s / 2, y + .02 + s * .6, 0), (s, s * 1.2, .24), r.choice(isi), 0, (0, r.uniform(-.2, .2), 0)); x += s + r.uniform(.03, .2)
def manekin(M, r):
    b, k = r.choice(['#b8503f', '#3f7f8a', '#c9a04a', '#6a5f8a', '#d9d2c0']), '#d8c8b8'; putar(M, [(.24, 0), (.26, .03), (.05, .05), (.03, .3)], GELAP, n=10)
    for s in (-1, 1): selang(M, [(s * .09, .1, 0), (s * .1, .5, .02), (s * .09, .9, 0)], [(.045, .05), (.06, .065), (.09, .09)], '#3a4458', 5, 2.2); selang(M, [(s * .2, 1.42, 0), (s * .29, 1.16, .03), (s * r.uniform(.2, .34), .92, -.12)], [(.05, .05), (.045, .045), (.03, .03)], k, 5, 2)
    selang(M, [(0, .86, 0), (0, 1.05, 0), (0, 1.3, 0), (0, 1.48, 0)], [(.17, .11), (.14, .1), (.2, .12), (.12, .07)], b, 8, 2.3)
    if r.random() < .75: batang(M, (0, 1.46, 0), (0, 1.58, 0), .045, k); bola(M, (0, 1.68, 0), .11, k, 7, 5, (.85, 1.15, 1))
def troli(M, r):
    m = '#9aa2a6'; P = [(-.24, .5, -.4), (.24, .5, -.4), (.24, .5, .32), (-.24, .5, .32)]; A = [(-.28, .95, -.48), (.28, .95, -.48), (.28, .95, .42), (-.28, .95, .42)]
    for t in (0, .5, 1): q = [tuple(a[i] + (b[i] - a[i]) * t for i in range(3)) for a, b in zip(P, A)]; [batang(M, q[k], q[(k + 1) % 4], .012, m, 4) for k in range(4)]
    for k in range(4):
        for t in (0, .33, .66): g = lambda Q: tuple(Q[k][i] + (Q[(k + 1) % 4][i] - Q[k][i]) * t for i in range(3)); batang(M, g(P), g(A), .008, m, 3)
    for k in range(4): batang(M, (-.2 + k * .13, .5, -.4), (-.2 + k * .13, .5, .32), .008, m, 3)
    for s in (-1, 1): batang(M, (s * .22, .14, -.36), (s * .22, .5, .3), .018, m, 4); batang(M, (s * .22, .14, -.36), (s * .22, .14, .36), .018, m, 4); [putar(M, [(.06, -.02), (.06, .02)], GELAP, (s * .22, .06, z), (0, 0, TB), 8) for z in (-.34, .34)]
    batang(M, (-.3, 1.02, .5), (.3, 1.02, .5), .025, '#c2281a', 6)
def meja(M, r, m='#c9c2b0'):
    putar(M, [(.28, 0), (.26, .04), (.05, .06), (.04, .7), (.42, .72), (.44, .75), (.42, .77)], m, n=12)
    for k in range(3): a = k * 2.1 + r.random(); x, z = math.cos(a) * .8, math.sin(a) * .8; n = len(M.P); balok(M, (0, .44, 0), (.4, .04, .4), '#c8622a', 0); balok(M, (0, .68, .19), (.4, .34, .04), '#c8622a', 0); [batang(M, (i * .16, 0, j * .16), (i * .16, .43, j * .16), .014, BESI, 4) for i in (-1, 1) for j in (-1, 1)]; putarkan(M, n, x, 0, z, -a + TB + r.uniform(-.5, .5))
def konter(M, r, w=2.4):
    balok(M, (0, .5, 0), (w, 1, .6), '#6a5f7a', .02); balok(M, (0, 1.03, 0), (w + .12, .07, .72), '#d9d2c0', .02); balok(M, (0, .55, -.31), (w * .92, .6, .03), '#8a7f9a', 0); balok(M, (w * .3, 1.24, 0), (.42, .34, .3), '#3a4044', .03); balok(M, (w * .3, 1.45, .08), (.36, .28, .05), '~#1c2a30', .02, (.25, 0, 0))
def ac(M, r):
    balok(M, (0, .4, 0), (1.1, .8, .5), '#b9beba', .04); putar(M, [(.3, -.02), (.33, 0), (.3, .02)], GELAP, (-.15, .4, -.27), (TB, 0, 0), 14, True); [batang(M, (-.15 - .3 * math.cos(a), .4 - .3 * math.sin(a), -.28), (-.15 + .3 * math.cos(a), .4 + .3 * math.sin(a), -.28), .012, GELAP, 4) for a in (0, .8, 1.6, 2.4)]
def kerucut(M, r): balok(M, (0, .03, 0), (.42, .05, .42), '#d8641e', 0); putar(M, [(.16, .05), (.025, .7)], '#d8641e', n=9); putar(M, [(.125, .25), (.09, .43)], '#ece6d6', n=9)
def rantaiPagar(M, J, m='#c9a227', t=.95, ujung='#d9d2c0'):
    """tiang antrean dan tali melengkung"""
    for x, y, z in J: putar(M, [(.17, 0), (.16, .04), (.03, .07), (.03, t - .06), (.05, t - .03), (.03, t)], m, (x, y, z), n=8)
    for a, b in zip(J, J[1:]): selang(M, [(a[0], a[1] + t - .1, a[2]), ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + t - .32, (a[2] + b[2]) / 2), (b[0], b[1] + t - .1, b[2])], [(.022, .022)] * 3, ujung, 5, 2, 6)
def tiangLampu(M, x, y, z, m=BESI): batang(M, (x, y, z), (x, y + 3.4, z), .05, m, 8); putar(M, [(.2, 0), (.1, .5), (.06, .55)], m, (x, y, z), n=8); bola(M, (x, y + 3.6, z), .22, '!#ffe9b8', 10, 7)

def mal():
    M = Tata('mal', 11); r = M.r; A = (-13, 13, -1.5, 9.5); isi = ['#b8503f', '#3f7f8a', '#c9a04a', '#6a5f8a', '#d9d2c0', '#5f8a5a', '#a35a7a']
    # kolom berlapis: kaki batu, sabuk, kepala
    for l in range(3):
        for x in (-26, -14.2, 14.2, 26):
            for z in (-11.8, -2.6, 10.6, 21.8):
                if abs(x) < 15 and z in (-11.8, 21.8): continue
                y = l * 6; balok(M, (x, y + .16, z), (.94, .32, .94), '#5a5560', .03); balok(M, (x, y + 4.9, z), (.92, .12, .92), '#c98aa6', .02); balok(M, (x, y + 5.25, z), (1.1, .5, 1.1), '#a8a2ac', .05)
                if r.random() < .6 and M.bebas(x, z, y + 1, y + 3, .1): d = r.choice((-1, 1)); poster(M, x, y + 2, z + d * .42, 0, d, r, .6, .9)
    # plafon gantung: rangka, panel yang tersisa, panel miring, saluran udara
    for l in range(3):
        y = l * 6 + 5.18
        for x in range(-27, 28, 3):
            for z0, z1 in ((-12.6, -1.8), (9.8, 22.6)): r.random() < .8 and M.bebas(x, (z0 + z1) / 2, y + .3, y + .4, .1) and balok(M, (x, y + .1, (z0 + z1) / 2), (.05, .05, z1 - z0), '#c9c6cc', 0)
            for z in (-12, -9, -6, -3, 11, 14, 17, 20):
                if r.random() < .30 and M.bebas(x + 1.5, z + 1, y + .3, y + .4, .3): balok(M, (x + 1.5, y + .13, z + 1), (2.9, .03, 1.9), r.choice(['#bdb8c0', '#aaa5ae', '#c9c4c2']), 0, (0, 0, r.choice([0, 0, 0, .07, -.09])))
                elif r.random() < .16 and M.bebas(x + 1.5, z + 1, y - .9, y, .4): balok(M, (x + 1.5, y - .3, z + 1), (.03, 1.1, .9), '#b0abb4', 0, (.12, r.random(), .1)); selang(M, [(x + 1.2, y + .3, z + .6), (x + 1.3, y - .5, z + .7), (x + 1.1, y - .9, z + .5)], [(.014, .014)] * 3, GELAP, 4, 2, 5)
        for z in (-12.3, 22.2): [pipa(M, [(a, y - .1, z), (b, y - .1, z)], .2, '#8f969a', 5) for a, b in (((-27.6, -23.4), (-16.6, 27.6)) if z < 0 and l == 0 else ((-27.6, 27.6),))]; [M.bebas(x, z, y - .4, y, .1) and balok(M, (x, y - .34, z), (.5, .08, .34), GELAP, 0) for x in range(-24, 27, 8)]
        for x in (-27.5, 27.5): pipa(M, [(x, y - .15, -12), (x, y - .15, 22)], .09, '#b8503f', 6)
    # toko: bingkai etalase, pintu gulung setengah turun, rak, manekin, kasir
    for l in range(3):
        for i, x in enumerate((-9, 0, 9)):
            for z, nz in ((-11.6, 1), (20.6, -1)):
                y = l * 6; dalam = z - nz * (.75 if nz > 0 else 1.5)
                turun = r.choice((.5, .9, 1.5, 2.6)); n = int(turun / .14)
                if M.bebas(x, z, y + 3.6 - turun, y + 3.6, -.4) or M.bebas(x, z - nz * .3, y + 3.1, y + 3.6, -.4):
                    for k in range(n // 2 if M.bebas(x, z, y + 3.6 - turun, y + 3.6, -.4) else 2): balok(M, (x, y + 3.55 - k * .28, z - nz * .2), (7, .25, .05), '#9a95a2' if k % 2 else '#878290', 0)
                putar(M, [(.2, -3.5), (.2, 3.5)], '#77717d', (x, y + 3.85, z - nz * .28), (0, 0, TB), 10)
                for s in (-1.2, 1.2): M.bebas(x + s, z, y + .5, y + 3.6, -.3) and balok(M, (x + s, y + 1.85, z - nz * .02), (.07, 3.7, .07), '#a9a4ae', 0)
                M.bebas(x, z, y + .1, y + .5, -.3) and [balok(M, (x + s * 2.4, y + .22, z), (2.3, .44, .16), '#6a6472', 0) for s in (-1, 1)]
                for s in (-2.3, 0, 2.3):
                    if M.bebas(x + s, dalam, y + .5, y + 2.1, -.25): n0 = len(M.P); rak(M, 2.1, r, isi); putarkan(M, n0, x + s, y, dalam, pi if nz < 0 else 0) if nz < 0 else putarkan(M, n0, x + s, y, dalam - .3, pi)
                for s in (-3, -1.9, 1.9, 3):
                    if r.random() < .3: taruh(M, manekin, x + s, y, z - nz * .5, 0 if nz < 0 else pi, .0, 1.8)
                nz < 0 and r.random() < .7 and taruh(M, konter, x + r.choice((-1.6, 1.6)), y, z + .75, 0, .1, 1.3)
    # eskalator: pagar, ban pegangan, rangka bawah, pelat pijak
    lp = lambda f: f + (f * f * (3 - 2 * f) - f) * .5
    for y0, s in ((0, -1), (6, -1), (12, 1)):
        T = lambda f, d, h: (s * (-13 + 26 * f), y0 + (6.2 if y0 == 12 else 6) * lp(f) - .28 + h, 4 + d)
        for d in (-1.36, 1.36):
            for k in range(13):
                a, b = T(k / 13, d, .56), T((k + 1) / 13, d, .56)
                if M.bebas((a[0] + b[0]) / 2, a[2], min(a[1], b[1]) - .2, max(a[1], b[1]) - .15, -.4): batang(M, a, b, .045, GELAP, 6)
                a, b = T(k / 13, d * .92, -.62), T((k + 1) / 13, d * .92, -.62)
                if M.bebas((a[0] + b[0]) / 2, 4, min(a[1], b[1]) - .8, min(a[1], b[1]), -.2): batang(M, a, b, .06, BESI, 5); c = T((k + .5) / 13, d * .92, -1.15); batang(M, a, c, .035, BESI, 4); batang(M, c, b, .035, BESI, 4)
    # atrium: air mancur kering, bangku, pot, panggung maskot
    def mancur(M, r):
        putar(M, [(1.9, 0), (1.95, .42), (1.7, .46), (1.62, .12), (.4, .1), (.36, .9), (.85, 1.05), (.8, 1.12), (.2, 1.0), (.16, 1.5), (.4, 1.6), (.05, 1.62)], '#b9b2b6', n=24)
        for _ in range(12): a = r.uniform(0, 6.3); balok(M, (math.cos(a) * 1.1, .15, math.sin(a) * 1.1), (.2, .06, .15), r.choice(isi), 0, (0, a, 0))
    def maskot(M, r):
        putar(M, [(1.0, 0), (1.0, .25), (.9, .3), (.02, .3)], '#6a5f7a', n=18); bola(M, (0, 1.15, 0), .62, '#d88aa8', 16, 11, (1, 1.15, .85)); bola(M, (0, 2.1, 0), .5, '#e0a0b8', 16, 11); bola(M, (0, 1.1, -.2), .48, '#f0dcd8', 14, 9, (1, 1.1, .8))
        for s in (-1, 1): selang(M, [(s * .2, 2.45, 0), (s * .3, 2.9, .02), (s * (.34 if s > 0 else .6), 3.2 if s > 0 else 2.95, 0)], [(.1, .06), (.13, .07), (.05, .03)], '#e0a0b8', 8, 2, 6); bola(M, (s * .18, 2.2, -.44), .09, '~#1c2024', 8, 6); selang(M, [(s * .5, 1.5, 0), (s * .85, 1.3, -.15), (s * .9, 1.7 if s > 0 else .95, -.3)], [(.14, .14), (.12, .12), (.1, .1)], '#d88aa8', 8, 2, 6); bola(M, (s * .3, .5, -.1), .26, '#d88aa8', 10, 7, (.9, .7, 1.3))
        bola(M, (0, 2.05, -.5), .07, '#b8503f', 8, 5)
    taruh(M, mancur, -3, 0, 5, 0, 1.9, 1.7) or taruh(M, mancur, -1, 0, -6, 0, 1.9, 1.7); taruh(M, maskot, -9, 0, -8, .4, 1, 3.3)
    for l in range(3): sebar(M, l * 6, -27, 27, -10.6, -2.6, 11 if l != 1 else 7, [(bangku, .95, 1), (pot, .6, 1.6), (sampah, .7, 1.1), (dus, .8, 1), (troli, .7, 1.1), (kerucut, .3, .7)]); sebar(M, l * 6, -27, 27, 10.4, 19.6, 13, [(meja, 1.2, 1.1)] * (4 if l == 1 else 1) + [(bangku, .95, 1), (pot, .6, 1.6), (sampah, .7, 1.1), (dus, .8, 1), (ac, .7, .9)]); sebar(M, l * 6, -27.3, 27.3, -2, 10, 7, [(pot, .6, 1.6), (bangku, .95, 1), (lemari, .7, 2), (dus, .8, 1)])
    # spanduk obral menjuntai dan tali bendera di atrium
    for x in (-11.5, 11.5):
        for z in (-.8, 8.8):
            if M.bebas(x, z, 9, 17, .3): balok(M, (x, 13.6, z), (.04, 5.6, 1), r.choice(['#c2281a', '#c9a04a']), 0, (0, 0, .015)); balok(M, (x, 12.6, z), (.05, .9, .7), '#f4e6c0', 0); batang(M, (x, 16.4, z - .6), (x, 16.4, z + .6), .03, BESI, 5); batang(M, (x, 16.4, z), (x, 18, z), .012, GELAP, 4)
    # fasad: rusuk panel, kanopi pintu, talang, poster raksasa pudar
    for k in range(29):
        x = -28 + k * 2
        for y in (0, 6, 12): M.bebas(x, -13.3, y, y + 5.9, .05) and not (y == 0 and -22.8 < x < -17.2) and not (y and (3 < abs(x) < 9)) and balok(M, (x, y + 2.8, -13.24), (.16, 5.5, .14), '#8f889c', 0)
    for y in (5.75, 11.75, 17.75): balok(M, (0, y, -13.55), (57.4, .5, .34), '#77717d', 0); [M.bebas(x, -13.8, y - .2, y + .3, .1) and balok(M, (x, y, -13.75), (1.9, .12, .06), '!#ff6fa8' if r.random() < .4 else '#5a3a4a', 0) for x in range(-27, 28, 3)]
    for x, y in ((-15, 9), (15.5, 8.6), (22, 14.6), (-22, 14.8)): poster(M, x, y, -13.4, 0, -1, r, 3.4, 4.2)
    if M.bebas(-20, -14.5, 4.4, 5.1, 1): balok(M, (-20, 4.75, -14.7), (6.4, .22, 2.4), '#5a5560', .04); balok(M, (-20, 4.75, -15.93), (6.4, .34, .06), '#c98aa6', 0); [batang(M, (-20 + s * 2.9, 4.85, -15.7), (-20 + s * 2.9, 6.6, -13.3), .035, BESI, 5) for s in (-1, 1)]
    for x in range(9, 28, 6): n = len(M.P); balok(M, (0, 1.4, 0), (4.6, 2.6, .1), '~#2a3440', .02); [balok(M, (s * 1.5, 1.4, -.07), (.08, 2.6, .06), '#a9a4ae', 0) for s in (-1, 0, 1)]; balok(M, (0, 2.85, -.4), (4.9, .1, .9), r.choice(['#b8503f', '#3f7f8a', '#c9a04a']), 0, (.25, 0, 0)); putarkan(M, n, x, 0, -13.35, 0)
    # atap: saluran udara, baling kondensor, tandon, antena, rangka papan nama
    for x, z in ((-22, -8), (-18, 16), (4, 17), (18, -9), (23, 18)):
        for k in range(4): batang(M, (x - .85 * math.cos(k * .785), 20.42, z - .85 * math.sin(k * .785)), (x + .85 * math.cos(k * .785), 20.42, z + .85 * math.sin(k * .785)), .02, GELAP, 4)
        for d in (-1, 1): [balok(M, (x - 1.2 + k * .4, 19.1, z + d * 1.22), (.28, 1.7, .05), '#8f9698', 0) for k in range(7)]
        batang(M, (x, 18.2, z + 1.4), (x, 18.2, z + 4), .16, '#a9aeb0', 8) if M.bebas(x, z + 2.7, 18, 18.4, .5) else None
    for x, z in ((-26, 5), (-25, 20.5)):
        if M.bebas(x, z, 18, 21.4, 1.1): putar(M, [(.95, 0), (1, .1), (1, 1.6), (.95, 1.7), (.3, 2.1), (.28, 2.2), (.05, 2.2)], '#c8622a', (x, 18.9, z), n=16); [batang(M, (x + a * .7, 18, z + b * .7), (x + a * .7, 18.95, z + b * .7), .06, BESI, 5) for a in (-1, 1) for b in (-1, 1)]
    for k in range(7): x = -2 + k * 2; batang(M, (x, 18, -11.6), (x, 21.8, -13.1), .05, BESI, 5); batang(M, (x, 20, -13.1), (x, 18, -12.2), .04, BESI, 5)
    if M.bebas(27, -11.5, 18, 27, .5): batang(M, (27, 18, -11.5), (27, 27, -11.5), .05, '#c8452e', 6); [batang(M, (27 - .7 + k * .1, 24 + k * .7, -11.5), (27.7 - k * .1, 24 + k * .7, -11.5), .02, BESI, 4) for k in range(4)]
    # halaman: garis parkir, palang, troli, pohon palem kering dalam pot besar
    for k in range(15): x = -38 + k * 5.4; balok(M, (x, .035, 26), (.12, .02, 4.4), '#c9c4b8', 0)
    sebar(M, 0, -40, 40, 24.4, 27.6, 11, [(troli, .7, 1.1), (kerucut, .3, .7), (dus, .8, 1), (ac, .7, .9), (sampah, .7, 1.1), (peti, .8, 1.3)]); sebar(M, 0, -40, -30, -12, 22, 9, [(troli, .7, 1.1), (pot, .6, 1.6), (bangku, .95, 1), (kerucut, .3, .7), (peti, .8, 1.3)]); sebar(M, 0, 30, 40, -12, 22, 9, [(troli, .7, 1.1), (pot, .6, 1.6), (bangku, .95, 1), (ac, .7, .9), (peti, .8, 1.3)])
    def palang(M, r): balok(M, (0, .55, 0), (.5, 1.1, .4), '#d0a023', .04); batang(M, (.3, .95, 0), (3.6, 1.9, 0), .05, '#ece6d6', 6); [batang(M, (.5 + k * .8, 1.008 + k * .23, 0), (.9 + k * .8, 1.123 + k * .23, 0), .056, '#c2281a', 6) for k in range(4)]
    for x, z in ((-35, -14), (37, 24), (-30, -20)): taruh(M, palang, x, 0, z, 0, 1, 2)
    return M

def pabrik():
    M = Tata('pabrik', 21); r = M.r; BM = '#6d6257'; BR_ = '#4a5054'
    # kolom baja: sayap, pelat kaki berbaut, siku ke balok atap
    for x in (-24, -12, 0, 12, 24):
        for z in (-5.4, 7.6, 17.4):
            if x == -12 and z > 7: continue
            balok(M, (x, .06, z), (1, .1, 1), BR_, 0); [putar(M, [(.05, .1), (.05, .17), (.01, .18)], KARAT, (x + a * .4, 0, z + b * .4), n=6) for a in (-1, 1) for b in (-1, 1)]
            for s in (-1, 1): balok(M, (x + s * .32, 5.8, z), (.05, 11.4, .74), BR_, 0) if M.bebas(x, z, 0, 11, .3) else None
            for s in (-1, 1): M.bebas(x, z + s, 10.6, 11.5, .3) and batang(M, (x, 10.3, z), (x, 11.6, z + s * 1.4), .07, BR_, 5)
            if M.bebas(x, z, .6, 1.6, .45): balok(M, (x, 1.1, z), (.7, 1, .8), KUNING, 0); [balok(M, (x, .75 + k * .34, z), (.72, .14, .82), GELAP, 0) for k in range(3)]
    # rangka atap gergaji dan kisi kaca
    for i in range(5):
        x0 = -30 + i * 12; x1 = x0 + 12
        for z in (-5.8, 0, 6, 12, 17.8):
            for k in range(6):
                a, b = x0 + k * 2, x0 + k * 2 + 2
                if not M.bebas(a + 1, z, 11.5, 14, .8) or (i == 1 and z < 6 and a > x0 + 1): continue
                batang(M, (a, 11.7, z), (b, 11.7, z), .06, BR_, 4); batang(M, (a, 11.95 + k / 3, z), (b, 11.95 + (k + 1) / 3, z), .05, BR_, 4); batang(M, (b, 11.7, z), (b, 11.95 + (k + 1) / 3, z), .035, BR_, 3); batang(M, (a, 11.7, z), (b, 11.95 + (k + 1) / 3, z), .035, BR_, 3)
        for z in range(-5, 18, 2):
            if (i == 1 and z < 6) or not M.bebas(x1, z, 11.8, 14, .3): continue
            balok(M, (x1 + .05, 13, z), (.07, 2, .07), GELAP, 0)
        for y in (12.65, 13.35): (i != 1) and balok(M, (x1 + .05, y, 6), (.06, .06, 23.8), GELAP, 0)
        balok(M, (x1, 14.05, 6 if i != 1 else 12), (.3, .1, 24 if i != 1 else 12), KARAT, 0)
        if i != 1: [putar(M, [(.34, 0), (.34, .5), (.6, .55), (.3, .95), (.02, 1)], '#8d8478', (x0 + 7, 13.1, z), n=12) for z in (-1, 13)]
    # derek atas berjalan dengan kait
    for x in (15,):
        rangka(M, (x, 11.35, -5.3), (x, 11.35, 9.3), .75, 14, KUNING); rangka(M, (x + .9, 11.35, -5.3), (x + .9, 11.35, 9.3), .75, 14, KUNING); [balok(M, (x + .45, 11.0, z), (1.5, .5, .5), GELAP, .03) for z in (-5.2, 9.2)]; [batang(M, (x + d, 11.3, 9.2), (x + d, 12.6, 9.2), .05, BR_, 4) for d in (0, .9)]; z = 5.4; balok(M, (x + .45, 11.6, z), (1.5, .45, 1.4), '#c8452e', .05)
        if M.bebas(x + .45, z, 7.6, 11, .3): [batang(M, (x + .45 + s, 11.4, z), (x + .45 + s, 8.6, z), .018, GELAP, 4) for s in (-.12, .12)]; balok(M, (x + .45, 8.4, z), (.42, .5, .3), KUNING, .05); selang(M, [(x + .45, 8.15, z), (x + .45, 7.8, z), (x + .65, 7.6, z), (x + .5, 7.42, z), (x + .28, 7.55, z)], [(.05, .05)] * 4 + [(.02, .02)], GELAP, 7, 2, 12)
    # ketel: sabuk keling, pintu api, pengukur, pipa, alas bata
    for x, z, R, h in ((-1, -4, 1.1, 6), (12, 8.4, 1.7, 5), (4, 8.2, 1.5, 4.4)):
        putar(M, [(R + .25, 0), (R + .25, .4), (R + .02, .42)], '#7d5344', (x, 0, z), n=14)
        for k in range(4): y = .9 + k * (h - 1.2) / 3; putar(M, [(R, y - .07), (R + .05, y - .07), (R + .05, y + .07), (R, y + .07)], '#54483e', (x, 0, z), n=18); [balok(M, (x + (R + .05) * math.cos(a * .5236), y, z + (R + .05) * math.sin(a * .5236)), (.07, .07, .07), KARAT, 0) for a in range(12)]
        s = 1 if z < 0 else -1; q = z + s * R * 1.0
        if M.bebas(x, q, .7, 2.6, .05): putar(M, [(.42, -.1), (.46, -.08), (.46, .08), (.1, .1)], GELAP, (x, 1.35, q), (TB, 0, 0), 16); balok(M, (x, 1.3, q + s * .12), (.5, .1, .03), '!#ff8a3a', 0); putar(M, [(.17, -.05), (.19, .05), (.02, .05)], '#d9d2c0', (x + .5, 2.5, q - s * .1), (TB * s, 0, 0), 12)
        if M.bebas(x, z, h, 9.3, .5): pipa(M, [(x, h + .6, z), (x, 9.3, z)], .2, '#a5672f', 2)
        M.bebas(x + R + .2, z, .6, h, .3) and tangga_(M, x + R + .2, z, .1, h, TB)
    # tungku: lengkung bata, kisi, cerobong ke atap
    for x in (-25, 24):
        for k in range(9): a = pi * k / 8; balok(M, (x - 1.45 * math.cos(a), 1.7 + 1.0 * math.sin(a), -3.12), (.42, .3, .2), '#8a4a34', 0, (0, 0, (TB - a) * -1))
        [batang(M, (x - 1 + k * .4, .7, -3.05), (x - 1 + k * .4, 2.3, -3.05), .03, GELAP, 5) for k in range(6)]; balok(M, (x, .5, -3.0), (3.2, .25, .5), '#6a4a3c', 0)
        M.bebas(x, -4.6, 4.2, 11.6, .6) and putar(M, [(.75, 4.2), (.5, 5.4), (.46, 11.6)], '#5a4a40', (x, 0, -4.6), n=12)
        for _ in range(16): balok(M, (x + r.uniform(-1.6, 1.6), .1, -2.75 + r.uniform(-.2, .25)), (.2, .16, .18), r.choice([GELAP, '#2a2624', '#3a3230']), 0, (r.random(), r.random(), 0))
    # pipa dinding: flensa dan katup
    for y, z, m, R in ((9.4, -5, '#a5672f', .23), (10, -4.4, '#6f8791', .23), (8.7, 17.3, '#a5672f', .23), (9.3, 16.9, '#8d959a', .23)):
        for x in range(-28, 29, 8): M.bebas(x, z, y - .4, y + .4, .2) and batang(M, (x - .06, y, z), (x + .06, y, z), R * 1.2, m, 10)
        for x in (-18, 4, 18): M.bebas(x, z, y, y + .9, .3) and [batang(M, (x, y, z), (x, y + .55, z), .05, BR_, 5), putar(M, [(.2, -.025), (.24, 0), (.2, .025)], '#c2281a', (x, y + .55, z), n=12, tutup=True)]
        for x in range(-26, 29, 8): zz = -5.8 if z < 0 else 17.8; M.bebas(x, z, y - .5, y - .2, .2) and batang(M, (x, y - .22, zz), (x, y - .22, z + (.3 if z < 0 else -.3)), .04, BR_, 4)
    for x in (-20, -6, 8, 26): pipa(M, [(x, .2, 17.55), (x, 8.7, 17.55)], .1, r.choice(['#a5672f', '#8d959a']), 2.4) if M.bebas(x, 17.55, .5, 5, .2) else None
    # jembatan: balok pinggir, kisi, siku penopang
    for x0, x1, z in ((-8.4, 16.4, 10.8), (-8.4, 23.4, 17.2), (-28.6, -15.6, 17.2)):
        balok(M, ((x0 + x1) / 2, 5.72, z), (x1 - x0, .34, .1), KUNING, 0); k = x0
        while k < x1 - .8: balok(M, (k + .4, 5.72, z - .06 if z < 12 else z + .06), (.35, .34, .02), GELAP, 0, (0, 0, 0)); k += 1.4
    for x in (-26, -18, -2, 6, 14, 22): [M.bebas(x, z + s, 4.2, 5.6, .2) and batang(M, (x, 4.3, z), (x, 5.7, z + s * 1.4), .06, BR_, 5) for z, s in ((11, 1), (17, -1))]
    # benda pabrik: mesin bubut, meja kerja, cetakan gigi, gigi raksasa, ban berjalan
    def bubut(M, r):
        c = r.choice(['#3f6a5a', '#4a6a7a', '#6a6a4a']); balok(M, (0, .35, 0), (2.4, .7, .6), c, .04); balok(M, (0, .78, 0), (2.5, .16, .5), '#7f888a', .02); balok(M, (-.85, 1.15, 0), (.7, .65, .62), c, .06); putar(M, [(.05, -.2), (.24, -.18), (.24, .02), (.08, .05)], '#9aa2a6', (-.42, 1.15, 0), (0, 0, -TB), 14); batang(M, (-.4, 1.15, 0), (.7, 1.15, 0), .06, '#b9c0c2', 8); balok(M, (.85, 1.05, 0), (.4, .42, .4), c, .04); putar(M, [(.13, -.02), (.16, 0), (.13, .02)], '#c9ced0', (1.1, 1.1, 0), (0, 0, TB), 12, True); balok(M, (.2, .95, -.1), (.4, .2, .5), BESI, .02); batang(M, (-1.1, 1.4, .2), (-1.1, 2, .2), .02, GELAP, 5); putar(M, [(.03, .1), (.16, 0)], GELAP, (-1.1, 1.95, .1), n=10)
    def kerja(M, r):
        balok(M, (0, .85, 0), (1.9, .08, .75), KAYU, 0); [balok(M, (a * .85, .4, b * .3), (.09, .82, .09), '#7f5c34', 0) for a in (-1, 1) for b in (-1, 1)]; balok(M, (0, .2, 0), (1.7, .04, .6), '#7f5c34', 0); balok(M, (-.6, 1.0, 0), (.3, .22, .22), '#3f6a7a', .03); balok(M, (-.6, 1.13, -.16), (.24, .1, .08), BESI, 0)
        for _ in range(5): balok(M, (r.uniform(-.2, .8), .92, r.uniform(-.28, .28)), (r.uniform(.12, .4), .05, .06), r.choice([BESI, '#c8452e', KARAT]), 0, (0, r.random() * 3, 0))
    def rahang(M, r):
        n = len(M.P); palet(M, 0, 0, 0, '', r)
        for l in range(r.randint(1, 3)):
            y = .24 + l * .36
            for k in range(11): a = pi * k / 10; x, z = .42 * math.cos(a), .42 * math.sin(a) - .2; balok(M, (x, y + .06, z), (.15, .13, .15), '#c4606a', 0, (0, -a, 0)); balok(M, (x, y + .18, z), (.1, .14, .1), '#e9e4d2', 0, (0, -a, 0))
    def gigi(M, r, s=1):
        if s < .5:  # gigi kecil: cukup mahkota dan dua akar
            balok(M, (0, 1.75 * s, 0), (1.5 * s, .9 * s, 1.3 * s), '#e9e4d2', 0, (0, 0, 0), 1, (.8, .8)); [balok(M, (a * .4 * s, .75 * s, 0), (.5 * s, 1.3 * s, .8 * s), '#ddd4ba', 0, (0, 0, a * .16)) for a in (-1, 1)]; return
        n = len(M.P); bola(M, (0, 1.7, 0), .8, '~#e9e4d2', 18, 12, (1, .85, .9)); [bola(M, (a * .38, 2.15, b * .34), .4, '~#e9e4d2', 12, 8, (1, .7, 1)) for a in (-1, 1) for b in (-1, 1)]; [selang(M, [(a * .4, 1.5, b * .3), (a * .5, .8, b * .34), (a * .42, .15, b * .3)], [(.36, .32), (.24, .22), (.07, .07)], '#ddd4ba', 10, 2, 7) for a in (-1, 1) for b in (-1, 1)]; M.P[n:] = [([(x * s, y * s, z * s) for x, y, z in v], f, m, u) for v, f, m, u in M.P[n:]]
    def roda(M, r):
        R = r.uniform(.4, .75); putar(M, [(R * .3, -.1), (R, -.1), (R, .1), (R * .3, .1)], r.choice([KARAT, BESI, '#a08a5a']), (0, .12, 0), n=18, tutup=True); [balok(M, (math.cos(k * .524) * (R + .05), .12, math.sin(k * .524) * (R + .05)), (.14, .2, .14), BESI, 0, (0, -k * .524, 0)) for k in range(12)]
    def jalanBan(M, r):
        for s in (-1, 1): balok(M, (0, .8, s * .45), (4.4, .16, .06), '#4a5054', 0); [batang(M, (x, 0, s * .45), (x, .8, s * .45), .04, BESI, 5) for x in (-2, 0, 2)]
        balok(M, (0, .84, 0), (4.4, .04, .8), GELAP, 0); [putar(M, [(.12, -.42), (.12, .42)], '#8d959a', (x, .76, 0), (TB, 0, 0), 10) for x in (-2.2, 2.2)]
        for k in range(5): n = len(M.P); gigi(M, r, .16); putarkan(M, n, -1.7 + k * .8, .84, r.uniform(-.15, .15), r.random() * 6)
    def gerobak(M, r): balok(M, (0, .62, 0), (.9, .5, 1.3), KARAT, 0, (0, 0, 0), 1, (1.3, 1.15)); balok(M, (0, .88, 0), (.98, .06, 1.3), GELAP, 0); [putar(M, [(.05, -.04), (.2, -.04), (.2, .04), (.05, .04)], GELAP, (a * .4, .2, b * .42), (0, 0, TB), 10) for a in (-1, 1) for b in (-1, 1)]; puing(M, 0, .8, 0, .4, r, 6, '#2a2624')
    def drumx(M, r): [putar(M, [(.28, 0), (.29, .3), (.31, .31), (.29, .33), (.29, .86), (.25, .84)], r.choice(['#2f6f7a', KARAT, '#c8452e', '#5a6265']), (x, 0, z), n=9) for x, z in ((-.32, 0), (.32, .05), (0, .55))[:r.randint(2, 3)]]
    def gunungGigi(M, r):
        putar(M, [(1.3, 0), (.8, .35), (.3, .6), (.02, .65)], '#b8b09a', n=12)
        for _ in range(16): a, d = r.uniform(0, 6.3), r.uniform(0, 1.2); n = len(M.P); gigi(M, r, .17); putarkan(M, n, math.cos(a) * d, max(.02, .6 - d * .5), math.sin(a) * d, a)
    for x, z, a in ((8, 14, 0), (17.5, 14.5, 0), (-24, 14.5, 0)): taruh(M, jalanBan, x, 0, z, a, 1.6, 1.2)
    for x, z in ((20.5, 12), (0, 13), (24, 15)): taruh(M, gunungGigi, x, 0, z, 0, 1.2, .9)
    sebar(M, 0, -28, 28, 6.8, 16.6, 30, [(bubut, 1.25, 1.6), (kerja, 1, 1.2), (rahang, .8, 1.5), (roda, .8, .4), (drumx, .7, 1), (peti, .8, 1.3), (gerobak, .8, 1.2), (lemari, .7, 2)], 900); sebar(M, 0, -28, 28, -5.2, -3.6, 14, [(drumx, .55, 1), (peti, .6, 1.3), (roda, .6, .4), (lemari, .55, 2)])
    sebar(M, 6, -28, 23, 11, 17, 10, [(peti, .5, 1.1), (roda, .6, .4), (ember_, .3, .4)])
    # cerobong: sabuk besi, tangga, penangkal petir
    for x, z, R, h in ((5, -12.2, 1.5, 30), (-24, -13, 1.3, 25)):
        f = lambda y: R * (1.25 - .3 * y / h) + .03
        for k in range(1, 12):
            y = h * k / 12
            if M.bebas(x, z, y - .2, y + .2, R * .6): putar(M, [(f(y), y - .09), (f(y) + .06, y - .09), (f(y) + .06, y + .09), (f(y), y + .09)], BR_, (x, 0, z), n=14)
        putar(M, [(R * 1.55, 0), (R * 1.55, .5), (R * 1.4, .8), (R * 1.25, .9)], '#7d5344', (x, 0, z), n=14); putar(M, [(R * 1.1, h + .1), (R * 1.32, h + .3), (R * 1.32, h + .6), (R * 1.05, h + .62)], '#3a3a3c', (x, 0, z), n=14)
        s = 1 if M.bebas(x, z + f(4) + .4, 1, h, .1) else -1
        for d in (-.22, .22): batang(M, (x + d, .5, z + s * (f(0) + .16)), (x + d, h, z + s * (f(h) + .16)), .022, KARAT, 5)
        for k in range(int(h / .45)): y = .6 + k * .45; batang(M, (x - .22, y, z + s * (f(y) + .16)), (x + .22, y, z + s * (f(y) + .16)), .015, KARAT, 4)
        batang(M, (x, h, z), (x, h + 2.4, z), .03, BESI, 5)
    # fasad: ambang jendela, pilar bata, talang
    for k in range(11):
        x = -30 + k * 6
        for z, s in ((-6.2, -1), (18.2, 1)):
            if M.bebas(x, z + s * .2, 0, 12, .3) : balok(M, (x, 6, z + s * .12), (.7, 12, .3), '#b0806a', 0); balok(M, (x, 12.15, z + s * .12), (.95, .35, .55), '#b0a898', .03)
            if k < 10 and M.bebas(x + 3, z + s * .2, 6.6, 11, 1.8): balok(M, (x + 3, 6.9, z + s * .12), (4.1, .16, .35), '#b0a898', 0); [balok(M, (x + 3 + (i - 3) * .62, 10.55 + .22 * (1 - ((i - 3) / 3) ** 2), z + s * .04), (.5, .36, .2), '#a06048', 0, (0, 0, -(i - 3) * .07)) for i in range(7)]
    # halaman: gigi raksasa di atas alas, rel lori, tumpukan peti
    def tugu(M, r): balok(M, (0, .5, 0), (2.8, 1, 2.8), '#7d5344', .05); balok(M, (0, 1.06, 0), (3.1, .16, 3.1), '#b0a898', .04); n = len(M.P); gigi(M, r, 1.35); putarkan(M, n, 0, 1.05, 0, .3); balok(M, (0, .55, -1.43), (1.5, .5, .06), '#c9a227', .02)
    taruh(M, tugu, -8, 0, -11.5, 0, 1.9, 4.8) or taruh(M, tugu, -12, 0, -11, 0, 1.9, 4.8)
    for z in (22.2, 23.2): batang(M, (0, .1, z), (34, .1, z), .05, KARAT, 4)
    for k in range(34): balok(M, (.5 + k, .04, 22.7), (.24, .08, 1.7), '#5a4a3c', 0)
    for x in (8, 10.2, 26): taruh(M, gerobak, x, .1, 22.7, TB, .9, 1.2)
    sebar(M, 0, -30, 34, -13.5, -7.5, 24, [(peti, .8, 1.3), (drumx, .7, 1), (rahang, .8, 1.5), (roda, .8, .4), (dus, .8, 1), (gerobak, .8, 1.2)]); sebar(M, 0, 2, 38, 19.6, 27.4, 18, [(peti, .8, 1.3), (drumx, .7, 1), (roda, .8, .4), (rahang, .8, 1.5), (gunungGigi, 1.2, .9)])
    return M

def ember_(M, r): ember(M, 0, 0, 0, r.choice(['#3a3f40', KUNING]))

def taman():
    M = Tata('taman', 31); r = M.r; MR, KR, TS, KN, KY = '#c8382c', '#e9e2cc', '#2f8f9e', '#d8a21e', '#7a5a3a'; T1 = 1.3
    def kanopi(M, R, y, h, n=12, a=MR, b=KR):
        """atap kerucut belang dengan renda"""
        for k in range(n):
            p, q = 2 * pi * k / n, 2 * pi * (k + 1) / n; c = a if k % 2 else b; P = lambda t, R, y: (R * math.cos(t), y, R * math.sin(t)); M.tambah([P(p, R, y), P(q, R, y), (0, y + h, 0)], [(0, 1, 2)], c); m = (p + q) / 2
            M.tambah([P(p, R, y), P(q, R, y), P(q, R, y - .22), P(m, R, y - .42), P(p, R, y - .22)], [(0, 1, 2, 3, 4)], b if k % 2 else a); bola(M, P(p, R + .04, y), .07, '!#ffe08a', 6, 4)
        putar(M, [(.1, 0), (.14, .15), (.05, .3), (.02, .8)], KN, (0, y + h - .05, 0), n=8); M.tambah([(0, y + h + .75, 0), (0, y + h + .4, 0), (.6, y + h + .58, .1)], [(0, 1, 2)], a)
    def bola_(x, y, z, c='!#ffe08a', R=.09): bola(M, (x, y, z), R, c, 6, 4)
    LP = ['!#ffe08a', '!#ff5a48', '!#38e8d0', '!#d6ff3f']
    # bianglala: pondasi, palang silang, peron, kabin operator
    for s in (-1, 1):
        for d in (-1, 1): balok(M, (12 + s * 1.4, .3, 12 + d * 7.5), (1.2, .6, 1.2), BETON, .06)
        for y in (3, 6, 9.4, 12):
            w = 7.5 * (1 - y / 15); q = 12 + s * (1.4 - .3 * y / 15)
            if all(M.bebas(q, 12 + t * w, y - .2, y + .2, .1) for t in (-1, -.5, 0, .5, 1)): batang(M, (q, y, 12 - w), (q, y, 12 + w), .1, '#c9c4b4', 6)
        for y0, y1 in ((.6, 3), (9.4, 12)):
            a, b = 7.5 * (1 - y0 / 15), 7.5 * (1 - y1 / 15); q = 12 + s * 1.35
            for d in (-1, 1): M.bebas(q, 12, y0, y1, a * .6) and batang(M, (q, y0, 12 - d * a), (q, y1, 12 + d * b), .06, '#c9c4b4', 5)
        putar(M, [(.6, -.12), (.7, 0), (.6, .12), (.1, .2)], MR, (12 + s * 1.35, 15, 12), (0, 0, TB), 16); [bola_(12 + s * 1.55, 15 + .5 * math.sin(k * .785), 12 + .5 * math.cos(k * .785), LP[k % 4], .07) for k in range(8)]
    # gapura badut: topi, rambut, tangan, lampu tepi, penopang belakang
    putar(M, [(1.9, 0), (1.95, .12), (1.1, .2), (.95, 1.6), (.02, 2.9)], TS, (1.1, 10.4, 12), n=20); bola(M, (1.1, 13.3, 12), .36, '!#ffe08a', 12, 8); [putar(M, [(1.12 - k * .14, .5 + k * .5), (1.1 - k * .14, .62 + k * .5)], KR, (1.1, 10.4, 12), n=20) for k in range(3)]
    for z in (7.6, 16.4):
        s = -1 if z < 12 else 1
        for k in range(5): bola(M, (1.1, 5.6 + k * .85, z + s * (.35 + .3 * math.sin(k * .9))), .62, r.choice(['#d8641e', '#e0782a', '#c8561a']), 12, 8)
        bola(M, (1.35, 2.2, z + s * .3), .62, KR, 14, 9, (.6, 1, 1)); [selang(M, [(1.4, 2.5, z + s * .3 + (k - 1.5) * .28), (1.5, 3.05, z + s * .3 + (k - 1.5) * .36)], [(.14, .14), (.1, .1)], KR, 7, 2) for k in range(4)]; putar(M, [(.5, -.1), (.62, 0), (.5, .1)], MR, (1.3, 1.5, z + s * .3), n=12, tutup=True)
        batang(M, (.9, 8.5, z), (-2.6, .1, z), .11, '#8d8478', 5); batang(M, (.9, 4.5, z), (-1, 2.6, z), .08, '#8d8478', 5)
    for k in range(11): z = 7.7 + k * .86; bola_(1.32, 10.3, z, LP[k % 4]); M.bebas(1.3, z, 0, .5, 0) and bola_(1.32, .25, z, LP[k % 4])
    # rumah hantu: papan miring, jendela ditambal, menara kecil, cerobong, pagar, nisan
    hg = '#4a3c52'
    for z, s in ((-10.7, -1), (.7, 1)):
        for k in range(24): x = -13.6 + k * 1.02; balok(M, (x, 2.9, z), (.09, 5.7, .05), '#3f3346', 0, (0, 0, r.uniform(-.012, .012)))
        for x in (-10.5, -5.5, 2, 7):
            balok(M, (x, 3.1, z + s * .05), (1.7, 2.3, .1), '#2a2230', 0); balok(M, (x, 3.1, z + s * .1), (1.4, 2, .06), r.choice(['!#ffb03a', '~#1a1c2a', '~#1a1c2a']), 0); [balok(M, (x + r.uniform(-.1, .1), 2.4 + k * .62, z + s * .17), (2.1, .2, .05), KY, 0, (0, 0, r.uniform(-.25, .25))) for k in range(3)]; balok(M, (x, 4.4, z + s * .16), (2.1, .16, .3), hg, 0); [balok(M, (x + d * 1.15, 3.1, z + s * .12), (.5, 2.3, .05), '#3a5a50', 0, (0, 0, d * r.uniform(0, .12))) for d in (-1, 1)]
    if M.bebas(-2, -5, 9.5, 14, 1.2):
        balok(M, (-2, 10.6, -5), (2, 2.4, 2), hg, .04); putar(M, [(1.75, 0), (1.2, .5), (.6, 1.6), (.04, 3)], '#2f2636', (-2, 11.8, -5), (0, pi / 4, 0), 4); [balok(M, (-2 + a * 1.02, 10.7, -5 + b * 1.02), (.9 if b else .06, 1.2, .9 if a else .06), '!#ffb03a', 0) for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0))]; batang(M, (-2, 14.7, -5), (-2, 15.8, -5), .03, GELAP, 5); balok(M, (-2, 15.4, -5), (.7, .05, .05), GELAP, 0)
    for x, z in ((-8, -8.2), (3.4, -2)): balok(M, (x, 8.9, z), (.9, 2.6, .9), '#7d5344', .03); balok(M, (x, 10.25, z), (1.15, .25, 1.15), '#5a4a40', .03)
    for k in range(26):  # genting lepas di atap
        t = r.random(); x = r.uniform(-11, 7); s = r.choice((-1, 1)); z = -5 + s * (6.4 * (1 - t)) ; y = 6 + 4 * t; abs(x + 2) < 12.6 - 4 * t and balok(M, (x, y + .06, z), (.7, .05, .5), r.choice(['#4a3a52', '#332a3a', '#5a4a62']), 0, (s * .56, 0, 0))
    def nisan(M, r): h = r.uniform(.7, 1.1); a = r.uniform(-.12, .12); balok(M, (0, h / 2, 0), (.6, h, .14), '#8a8a84', 0, (a, 0, a)); putar(M, [(.3, -.07), (.3, .07)], '#8a8a84', (a * -h, h, a * h), (TB, 0, 0), 12); balok(M, (0, .06, -.5), (.8, .1, 1), '#4a4232', 0)
    def labu(M, r):
        R = r.uniform(.22, .38); [bola(M, (math.cos(k * .9) * R * .3, R * .8, math.sin(k * .9) * R * .3), R, '#d8741e', 8, 6, (.8, .85, .8)) for k in range(7)]; batang(M, (0, R * 1.5, 0), (.05, R * 2, 0), .04, '#4a6a34', 5); [balok(M, (d * R * .4, R, -R * 1.02), (.1, .08, .05), '!#ffb03a', 0) for d in (-1, 1)]; balok(M, (0, R * .6, -R * 1.0), (R * .8, .06, .05), '!#ffb03a', 0)
    def pohonMati(M, r):
        selang(M, [(0, 0, 0), (.1, 1.4, .05), (-.1, 2.8, 0), (.1, 4, .1)], [(.26, .26), (.18, .18), (.13, .13), (.04, .04)], '#4a4038', 7, 2, 7)
        for k in range(9): a = k * 2.4; y = 1.7 + k * .24; L_ = r.uniform(.8, 1.5); p = (math.cos(a) * L_ * .6, y + .5, math.sin(a) * L_ * .6); selang(M, [(0, y, 0), p, (math.cos(a) * L_, y + r.uniform(.6, 1.2), math.sin(a) * L_)], [(.07, .07), (.045, .045), (.012, .012)], '#4a4038', 5, 2, 5); batang(M, p, (p[0] + r.uniform(-.4, .4), p[1] + .6, p[2] + r.uniform(-.4, .4)), .02, '#4a4038', 4)
    for x, z in ((-13, 3), (8, 3), (-16.5, -12.5), (11.5, -13)): taruh(M, pohonMati, x, 0, z, r.random() * 6, .8, 4.2 + T1)
    sebar(M, 0, -13.5, 9, 1.8, 4.2, 9, [(nisan, .6, 1.1)], sudut=pi); sebar(M, 0, -15, 11, -13.4, -11.6, 10, [(nisan, .6, 1.1), (labu, .45, .7)], sudut=0)
    # komidi putar: renda, cermin tengah, lampu
    n = len(M.P); kanopi(M, 4.0, 4.75, 2.1, 16); putarkan(M, n, 9.6, 0, 23, 0)
    for k in range(8): a = k * .785; M.bebas(9.6, 23, 3.8, 4.4, 0) and balok(M, (9.6 + .42 * math.cos(a), 3.9, 23 + .42 * math.sin(a)), (.05, .9, .3), '~#9ab4c0', 0, (0, -a, 0))
    # kapal ayun: pagar, tangga, papan
    for x0, z0, x1, z1 in ((16.3, 1.2, 27.7, 1.2), (16.3, 8.6, 27.7, 8.6)):
        for k in range(12): x = x0 + (x1 - x0) * k / 11; M.bebas(x, z0, 0, 1.2, .05) and [batang(M, (x, 0, z0), (x, 1, z0), .035, TS, 5), k < 11 and M.bebas(x + 1, z0, 0, 1.2, .05) and [batang(M, (x, y, z0), (x + 1.036, y, z0), .025, KR, 4) for y in (.5, 1)]]
    for s in (-1, 1): [bola_(22 + s * (4.6 - .34 * k), .9 + k * .97, 4.6 - 1.62 + k * .165, LP[k % 4]) for k in range(1, 9) if M.bebas(22 + s * (4.6 - .34 * k), 3.1, .5 + k * .97, 1.3 + k * .97, .05)]
    # tenda sirkus: tiang, tali, bendera
    for a, b in ((-30, 19), (-23, 19), (-23, 27), (-30, 27)):
        batang(M, (a, 0, b), (a, 5, b), .07, KR, 6) if M.bebas(a, b, 0, 5, .1) else None
        for k in range(8): c = {(-30, 19): (-23, 19), (-23, 19): (-23, 27), (-23, 27): (-30, 27), (-30, 27): (-30, 19)}[(a, b)]; t, u = k / 8, (k + 1) / 8; P = lambda t, y: (a + (c[0] - a) * t, y, b + (c[1] - b) * t); M.bebas(*P((t + u) / 2, 0)[::2], 4.5, 5, .1) and M.tambah([P(t, 5), P(u, 5), P((t + u) / 2, 4.55)], [(0, 1, 2)], MR if k % 2 else KR)
    putar(M, [(.09, 7.8), (.05, 10)], KR, (-26.5, 0, 23), n=6); M.tambah([(-26.5, 10, 23), (-26.5, 9.3, 23), (-25.2, 9.65, 23.2)], [(0, 1, 2)], MR)
    # kios bundar, loket, gerobak
    for x, z in ((-22, -14), (15, -14)):
        n = len(M.P); kanopi(M, 1.85, 2.7, 1.2, 10, r.choice([MR, TS, KN])); putar(M, [(1.6, .88), (1.62, .98), (1.2, 1)], KR, n=14); [balok(M, (math.cos(k * .628) * 1.51, .45, math.sin(k * .628) * 1.51), (.05, .8, .45), KR if k % 2 else KN, 0, (0, -k * .628, 0)) for k in range(10)]; [putar(M, [(.05, 1), (.06, 1.2), (.02, 1.32)], r.choice(['~#c8452e', '~#4a8a5a', '~#d8a21e']), (math.cos(k) * 1.38, 0, math.sin(k) * 1.38), n=6) for k in range(6)]; balok(M, (.5, 1.35, .4), (.6, .7, .5), MR, .04); balok(M, (.5, 1.5, .13), (.45, .4, .04), '!#ffd98a', 0); putarkan(M, n, x, 0, z, 0)
    for x, z, c in ((-37.4, 8, TS), (-34.5, -2.5, MR)):
        for k in range(6): M.bebas(x, z, 2.8, 3.4, -.5) and balok(M, (x - 1.15 + k * .46, 2.75, z), (.46, .1, 2.6), KR if k % 2 else c, 0)
        balok(M, (x + 1.03, 1.5, z), (.06, .9, 1.2), '~#1c2a30', 0); balok(M, (x + 1.06, 1, z), (.2, .06, 1.4), KY, 0); balok(M, (x + 1.04, 2.3, z), (.06, .34, 1.7), KN, 0)
    # arena bom-bom car
    def bomcar(M, r):
        c = r.choice([MR, TS, KN, '#6a5f9a', '#4a8a5a']); putar(M, [(.62, .08), (.7, .14), (.7, .28), (.62, .34)], GELAP, n=16, tutup=False); bola(M, (0, .42, -.12), .55, '~' + c, 14, 9, (1, .55, 1.1)); balok(M, (0, .62, .25), (.7, .5, .14), '#3a3230', .03, (.15, 0, 0)); balok(M, (0, .42, .05), (.6, .14, .4), '#3a3230', 0); putar(M, [(.13, -.015), (.15, 0), (.13, .015)], GELAP, (0, .82, -.2), (.6, 0, 0), 10, True); batang(M, (0, .5, .42), (0, 2.7, .48), .018, BESI, 5); [bola(M, (s * .25, .5, -.66), .07, '!#ffe9b8', 6, 4) for s in (-1, 1)]
    def arena(M, r):
        balok(M, (0, .08, 0), (11, .16, 7), '#4a5054', .03); [balok(M, (0, .26, s * 3.45), (11, .24, .16), KN if s > 0 else MR, 0) for s in (-1, 1)]; [balok(M, (s * 5.45, .26, 0), (.16, .24, 7), TS, 0) for s in (-1, 1)]
        for x in (-5.3, 0, 5.3):
            for z in (-3.3, 3.3): batang(M, (x, .1, z), (x, 3.2, z), .08, KR, 6); [bola(M, (x + .1, .6 + k * .5, z), .05, LP[k % 4], 5, 3) for k in range(5)]
        for x in range(-5, 6): batang(M, (x, 3.05, -3.3), (x, 3.05, 3.3), .014, BESI, 4)
        for z in (-3, -1.5, 0, 1.5, 3): batang(M, (-5.3, 3.05, z), (5.3, 3.05, z), .014, BESI, 4)
        for z in (-3.45, 3.45): balok(M, (0, 3.3, z), (11, .5, .12), MR, 0); [bola(M, (-5.2 + k * .8, 3.3, z + (.1 if z > 0 else -.1)), .08, LP[k % 4], 6, 4) for k in range(14)]
        for x, z in ((-4, -1.8), (-2.2, 1.6), (.4, -1.2), (2.3, 1.9), (3.9, -1.5), (-.9, .6)): n = len(M.P); bomcar(M, r); putarkan(M, n, x, .16, z, r.random() * 6)
    n = len(M.P); arena(M, r); putarkan(M, n, -14, 0, 14, 0); M.isian.append((-14, 0, 14, 5.6))  # persegi, tempatnya sudah diperiksa bebas dari jalur
    # cangkir putar
    def cangkir(M, r):
        putar(M, [(3.1, 0), (3.1, .18), (.02, .2)], '#6a5f9a', n=24); [bola(M, (math.cos(k * .3927) * 3, .24, math.sin(k * .3927) * 3), .07, LP[k % 4], 5, 3) for k in range(16)]
        for k in range(4): a = k * TB + .3; x, z = math.cos(a) * 1.75, math.sin(a) * 1.75; c = (MR, TS, KN, '#4a8a5a')[k]; putar(M, [(.9, .2), (.95, .26), (.4, .3), (.5, .4), (.85, .85), (.92, 1.15), (.87, 1.15), (.78, .85), (.4, .5), (.02, .48)], KR, (x, 0, z), n=16); putar(M, [(.9, .92), (.95, .92), (.97, 1.05), (.92, 1.05)], c, (x, 0, z), n=16); selang(M, [(x + .85, 1, z), (x + 1.25, .95, z), (x + 1.2, .6, z), (x + .78, .6, z)], [(.06, .06)] * 4, c, 6, 2, 8)
        putar(M, [(.4, .2), (.55, .7), (.5, 1.2), (.25, 1.5), (.28, 1.6), (.02, 1.8)], TS, n=16); bola(M, (0, 1.9, 0), .1, KN, 8, 5)
    any(taruh(M, cangkir, x, 0, z, 0, 3, 1.9 + T1) for x, z in ((-7.5, 6), (-5, 8), (-4.5, 9), (-4, 10), (-5, 14), (-22, 7), (-24, 9)))
    # gerobak popcorn, balon, kereta tua, bangku, tempat sampah
    def popcorn(M, r):
        balok(M, (0, .75, 0), (1.1, .6, .7), MR, .03); [balok(M, (a * .5, 1.45, b * .3), (.05, .85, .05), KN, 0) for a in (-1, 1) for b in (-1, 1)]; balok(M, (0, 1.22, 0), (.9, .34, .55), '#e8d28a', .1); balok(M, (0, 1.93, 0), (1.25, .12, .85), MR, .03); balok(M, (0, 1.8, 0), (.6, .08, .1), '!#ffe9b8', 0); [putar(M, [(.05, -.03), (.36, -.03), (.36, .03), (.05, .03)], KN, (a * .62, .38, .1), (0, 0, TB), 14) for a in (-1, 1)]; [balok(M, (-.44 + k * .22, .75, -.36), (.1, .56, .02), KR, 0) for k in range(5)]; batang(M, (-.5, .95, .4), (-.5, 1, .9), .03, GELAP, 5)
    def balon(M, r):
        balok(M, (0, .1, 0), (.35, .2, .35), BESI, .03)
        for k in range(9): a = k * 2.4; p = (math.cos(a) * .15 * k ** .5 * 1.3, 2.1 + r.uniform(0, .7), math.sin(a) * .15 * k ** .5 * 1.3); bola(M, p, .2, '~' + r.choice([MR, TS, KN, '#a35a9a', '#4a8a5a']), 9, 6, (1, 1.2, 1)); batang(M, (0, .2, 0), (p[0], p[1] - .23, p[2]), .006, KR, 3)
    def keretaTua(M, r):
        for k in range(3):
            z = -2.2 + k * 2.2; c = (MR, KN, TS)[k]; balok(M, (0, .62, z), (1.2, .6, 1.8), '~' + c, .12, (0, 0, 0), 2); balok(M, (0, .98, z + .5), (1, .5, .14), '#3a3230', .03); balok(M, (0, .94, z), (.9, .06, .9), '#2a2624', 0); [putar(M, [(.05, -.05), (.2, -.05), (.2, .05), (.05, .05)], GELAP, (a * .55, .24, z + b * .6), (0, 0, TB), 10) for a in (-1, 1) for b in (-1, 1)]; batang(M, (-.45, 1.15, z - .2), (.45, 1.15, z - .2), .035, KR, 6)
        bola(M, (0, .7, -3.1), .42, '~' + MR, 12, 8, (1.3, .7, .8)); [bola(M, (s * .28, .75, -3.4), .09, '!#ffe9b8', 7, 5) for s in (-1, 1)]; [batang(M, (s * .55, .05, -3.4), (s * .55, .05, 3.4), .05, KARAT, 4) for s in (-1, 1)]; [balok(M, (0, .03, -3.2 + k * .8), (1.6, .06, .18), KY, 0) for k in range(9)]
    for x, z, a in ((-4, 17, TB), (4, -12.5, TB), (28, 13.5, 0), (32, 14, 0)): taruh(M, keretaTua, x, 0, z, a, 2.2, 1.3 + T1)
    def loket(M, r): balok(M, (0, 1.2, 0), (1.7, 2.4, 1.5), TS, .04); balok(M, (0, 1.5, -.77), (1.1, .8, .05), '~#1c2a30', 0); balok(M, (0, 1.05, -.9), (1.4, .06, .35), KY, 0); balok(M, (0, 2.75, -.76), (1.5, .4, .08), KN, 0); [balok(M, (-.75 + k * .3, 2.42, -1), (.3, .05, .7), KR if k % 2 else MR, 0, (-.3, 0, 0)) for k in range(6)]; [bola(M, (-.7 + k * .28, 3, -.76), .06, LP[k % 4], 5, 3) for k in range(6)]
    for x, z in ((-12, -15.5), (6, -15), (30, 3), (18, 17.6), (-26, 3)): taruh(M, loket, x, 0, z, 0, 1.1, 3 + T1)
    BD = [(popcorn, .9, 2 + T1), (balon, .6, 3 + T1), (bangku, .95, 1 + T1), (bangku, .95, 1 + T1), (sampah, .6, 1.1 + T1), (pot, .6, 1.6 + T1), (kerucut, .3, .7 + T1)]
    sebar(M, 0, -30, 18, 3, 19, 24, BD); sebar(M, 0, 27, 41, -8, 27, 16, BD); sebar(M, 0, -30, 30, -15, -11.5, 12, BD); sebar(M, 0, -14, -4, 20, 27.5, 6, BD); sebar(M, 0, -20, 40, 27, 28, 8, BD)
    # antrean dan gerbang
    J = [(x, 0, z) for x, z in ((3.4, 18), (5.2, 18), (7, 18), (8.8, 18), (10.6, 18))]; all(M.bebas(x, z, 0, 1 + T1, .1) for x, _, z in J) and rantaiPagar(M, J, KN, .95, MR)
    for s in (-1, 1):
        [balok(M, (s * 7, .7 + k * 1.4, -28.4), (1.32, .22, 1.12), KN, 0) for k in range(5)]; [bola_(s * 7 + a * .62, .9 + k * .68, -28.95, LP[k % 4]) for k in range(9) for a in (-1, 1)]; bola(M, (s * 7, 9.2, -28.4), .22, '!#ffe08a', 10, 7)
        for k in range(3): x = s * (1.4 + k * 1.7); M.bebas(x, -28.2, 0, 1.2, .2) and [balok(M, (x, .5, -28.2), (.24, 1, .9), TS, .03), batang(M, (x, .85, -28.2), (x + .8, .85, -28.2), .03, '#c9ced0', 5), batang(M, (x, .85, -28.2), (x + .5, .5, -28.2), .03, '#c9ced0', 5)]
    # untaian lampu antar tiang
    for a, b in (((-29, 5), (-21, 9.5)), ((-12, 4), (-1, 6)), ((28, -2), (40, 10)), ((28, 24), (40, 14)), ((-20, -12), (-4, -14.5)), ((14, -11.6), (30, -14.5))):
        if not all(M.bebas(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8, 2.7, 4.2 + T1, .1) for t in range(9)) or not all(M.bebas(*p, 0, 4, .1) for p in (a, b)): continue
        P = [(a[0] + (b[0] - a[0]) * t, 3.9 - .8 * math.sin(pi * t), a[1] + (b[1] - a[1]) * t) for t in [k / 14 for k in range(15)]]; [batang(M, p, q, .012, GELAP, 3) for p, q in zip(P, P[1:])]; [bola(M, (p[0], p[1] - .1, p[2]), .09, LP[k % 4], 6, 4) for k, p in enumerate(P)]; [batang(M, (*p[:1], 0, p[1]), (p[0], 4, p[1]), .05, BESI, 6) for p in (a, b)]
    return M

def stasiun():
    M = Tata('stasiun', 41); r = M.r; F = -11; LG = -5.5; BR_, PU, ST = '#38a8c8', '#c9ced0', '#8d959a'
    RG = [(-55.5, 55.5, 8, 20.5), (-71.5, 55.5, 25.5, 34.5), (-55.5, -2, -6.5, 2.5), (-71.5, -60.5, -24.5, 25.5), (-60.5, -42, -24.5, -15.5)]
    atas = lambda x, z, y0, j=.1: M.bebas(x, z, y0 + .32, LG, j)
    # rel: penambat, balas, rel ketiga
    for z in (10.2, 17.8):
        for k in range(68):
            x = -54 + k * 1.6
            for d in (-.72, .72): balok(M, (x, F + .1, z + d), (.16, .05, .3), KARAT, 0)
        for d in (-1.35, 1.35):
            for k in range(50): balok(M, (r.uniform(-54, 54), F + .05, z + d + r.uniform(-.28, .28)), (.15, .1, .13), r.choice(['#6a6862', '#7a766c', '#56544f']), 0, (0, r.random() * 3, 0))
        s = -1 if z < 14 else 1; balok(M, (0, F + .2, z + s * 1.15), (106, .1, .1), '#8a5a3a', 0); [balok(M, (x, F + .1, z + s * 1.15), (.2, .16, .2), '#d9d2c0', 0) for x in range(-52, 53, 4)]
    # tiang peron: kaki, sabuk biru, kepala, nomor
    for x in range(-40, 41, 10):
        for z in (8.5, 20):
            balok(M, (x, F + .15, z), (.95, .3, .95), '#4a565a', .03); balok(M, (x, F + 2.4, z), (.78, .4, .78), BR_, 0); balok(M, (x, LG - .2, z), (1.05, .4, 1.05), '#5f6e74', .05); s = 1 if z < 14 else -1; balok(M, (x, F + 2.4, z + s * .4), (.4, .28, .03), '#f4fbff', 0)
    for x in range(30, -60, -9):
        if abs(x - 10) <= 3: continue
        for d in (-3.6, 3.6): balok(M, (x, F + .15, 30 + d), (.8, .3, .8), '#4a565a', .03); balok(M, (x, F + 2.4, 30 + d), (.66, .3, .66), BR_, 0); balok(M, (x, LG - .2, 30 + d), (.9, .4, .9), '#5f6e74', .05)
    # rusuk terowongan, baki kabel, pipa, dan lampu gantung di langit-langit
    for x0, x1, z0, z1 in RG:
        panjang = (x1 - x0) > (z1 - z0)
        for z in (z0 + .22, z1 - .22) if panjang else (x0 + .22, x1 - .22):
            P = (lambda t, y, d=0: (t, y, z + d)) if panjang else (lambda t, y, d=0: (z + d, y, t)); a, b = (x0, x1) if panjang else (z0, z1); s = 1 if z < ((z0 + z1) / 2 if panjang else (x0 + x1) / 2) else -1; t = a + 1.2
            while t < b - 2:
                q = P(t + 1, 0); buka = any(k[0] + .4 < q[0] < k[1] - .4 and k[2] + .4 < q[2] - (s * .7 if panjang else 0) < k[3] - .4 for k in RG if k != (x0, x1, z0, z1)) or (-13 > q[0] > -28 and z0 < -20) or any(k[0] < q[0] - (0 if panjang else s * .7) < k[1] and k[2] < q[2] < k[3] for k in RG if k != (x0, x1, z0, z1) and not panjang)
                if not buka:
                    if atas(q[0], q[2], LG - .9): balok(M, P(t + 1, LG - .62, s * .1), (2, .05, .34) if panjang else (.34, .05, 2), BESI, 0); batang(M, P(t, LG - .55, s * .06), P(t + 2, LG - .55, s * .06), .05, '#8a4f2e', 3); batang(M, P(t, LG - .28, s * .02), P(t + 2, LG - .28, s * .02), .1, '#b8503f', 4)
                    if int((t - a) / 2) % 3 == 0 and M.bebas(q[0], q[2], F + .5, LG, -.35): balok(M, P(t, (F + LG) / 2, -s * .08), (.3, 5.5, .22) if panjang else (.22, 5.5, .3), '#6f7c80', 0)
                t += 2
        n = int((x1 - x0) * (z1 - z0) / 26)
        for _ in range(n):
            x, z = r.uniform(x0 + 1, x1 - 1), r.uniform(z0 + 1, z1 - 1)
            if atas(x, z, LG - .85, .3) and r.random() < .5: selang(M, [(x, LG, z), (x + .2, LG - r.uniform(.4, .8), z + .1), (x + .5, LG - .1, z + .2)], [(.016, .016)] * 3, GELAP, 4, 2, 6)
            elif atas(x, z, LG - .25, .3): balok(M, (x, LG - .06, z), (1.4, .1, 1), r.choice(['#4a5256', '#6a5a4a', '#56625f']), 0)
        for k in range(int(max(x1 - x0, z1 - z0) / 12)):
            c = (x0 + 6 + k * 12, (z0 + z1) / 2) if panjang else ((x0 + x1) / 2, z0 + 6 + k * 12)
            if atas(c[0], c[1], LG - .45, .6): putar(M, [(.36, 0), (.42, .1), (.42, .3), (.2, .36)], ST, (c[0], LG - .4, c[1]), n=14); [balok(M, (c[0], LG - .41, c[1]), (.78 if a else .06, .03, .06 if a else .78), GELAP, 0) for a in (0, 1)]
    # benda peron
    def otomat(M, r):
        c = r.choice(['#b8503f', '#2f6f9a', '#3f7f5a']); balok(M, (0, .95, 0), (1, 1.9, .7), c, .05); balok(M, (-.12, 1.1, -.36), (.62, 1.2, .04), '~#16222a', 0); [balok(M, (-.36 + i * .16, .72 + k * .28, -.385), (.09, .18, .02), r.choice(['#d8a21e', '#c8452e', '#4a8a5a', '#d9d2c0']), 0) for k in range(4) for i in range(4) if r.random() < .55]; balok(M, (.36, 1.2, -.37), (.16, .4, .04), '#d9d2c0', 0); balok(M, (-.12, .3, -.37), (.6, .2, .04), GELAP, 0); balok(M, (0, 1.78, -.36), (.9, .14, .03), '!#bfeaf4' if r.random() < .5 else '#5a6a6e', 0)
    def tiket(M, r): balok(M, (0, .8, 0), (.8, 1.6, .55), '#5f6e74', .05); balok(M, (0, 1.72, .02), (.8, .34, .5), BR_, .04); balok(M, (-.1, 1.2, -.29), (.44, .34, .04), '~#16222a', 0); balok(M, (.26, 1.15, -.29), (.12, .3, .04), '#d9d2c0', 0); balok(M, (0, .7, -.29), (.5, .14, .04), GELAP, 0)
    def panel(M, r): balok(M, (0, 1, 0), (1.3, 2, .45), '#5a6a5f', .03); [balok(M, (s * .32, 1.05, -.235), (.58, 1.75, .03), '#6a7a6f', 0) for s in (-1, 1)]; balok(M, (.32, 1.5, -.26), (.3, .26, .02), KUNING, 0); [batang(M, (-.4 + k * .2, 2, 0), (-.4 + k * .2, 2.7, .1), .03, GELAP, 5) for k in range(4)]
    def kursiPeron(M, r): [(balok(M, (-.9 + k * .6, .46, 0), (.5, .06, .46), BR_, 0), balok(M, (-.9 + k * .6, .76, .24), (.5, .5, .05), BR_, 0, (.12, 0, 0))) for k in range(4) if r.random() < .85]; balok(M, (0, .36, .02), (2.4, .08, .08), BESI, 0); [balok(M, (s * .8, .18, .02), (.08, .36, .4), BESI, 0) for s in (-1, 1)]
    def koper(M, r): c = r.choice(['#7a4a34', '#3f5a6a', '#6a6a4a']); balok(M, (0, .3, 0), (.7, .5, .26), c, .03); [balok(M, (s * .22, .3, 0), (.05, .52, .28), '#c9a04a', 0) for s in (-1, 1)]; batang(M, (-.12, .6, 0), (.12, .6, 0), .02, GELAP, 5)
    def genangan(M, r): putar(M, [(r.uniform(.5, .9), 0), (.02, .012)], '~#26343a', n=14)
    def pohonPot(M, r): pot(M, r, False)
    for x in range(-52, 53, 5):
        for z, a, nz in ((8.62, pi, 1), (19.88, 0, -1)):
            x_ = x + 2.5; f, j, t = r.choice([(kursiPeron, .55, 1.1), (kursiPeron, .55, 1.1), (otomat, .4, 1.9), (tiket, .4, 1.9), (panel, .4, 2.1), (sampah, .4, 1.1), (koper, .4, .7)])
            if abs(x_ % 10 - 0) < 1.2 or abs(x_ % 10 - 10) < 1.2: continue
            if M.bebas(x_, z, F, F + t, .15): n = len(M.P); f(M, r); putarkan(M, n, x_, F, z, a)
            zd = 8.06 if nz > 0 else 20.44; (z < 12 and -55 < x_ < -44) or (z > 12 and x_ > 44) or (r.random() < .75 and poster(M, x_ - 1.9, F + 3.1, zd, 0, nz, r, 1.3, 1.7))
    for x in range(-58, 54, 7):
        for z, a, nz in ((26.1, pi, 1), (33.9, 0, -1)):
            if x < -60 or (z < 30 and x > 44): continue
            f, t = r.choice([(kursiPeron, 1.1), (otomat, 1.9), (tiket, 1.9), (panel, 2.1), (koper, .7), (pohonPot, 1.6)])
            if M.bebas(x, z, F, F + t, .1) and not M.isi(x, F + .5, z): n = len(M.P); f(M, r); putarkan(M, n, x, F, z, a)
            M.bebas(x + 2.6, z, F + 2, F + 4, -.3) and poster(M, x + 2.6, F + 3.1, 25.56 if nz > 0 else 34.44, 0, nz, r, 1.3, 1.7)
    for z in range(-20, 24, 6):
        for x, nx in ((-71.44, 1), (-60.56, -1)): (x > -65 and z < -15) or poster(M, x, F + 3.1, z + 1.5, nx, 0, r, 1.3, 1.7)
    for x in range(-52, -5, 7): poster(M, x, F + 3.1, -6.44, 0, 1, r, 1.3, 1.7); x > -43 and poster(M, x + 1, F + 3.1, 2.44, 0, -1, r, 1.3, 1.7)
    IS = [(otomat, .6, 1.9), (tiket, .5, 1.9), (koper, .5, .7), (sampah, .6, 1.1), (dus, .7, 1), (kerucut, .3, .7), (pohonPot, .6, 1.6)]
    for q in ((-55, -45, 3, 7.5), (45, 55, 21, 25), (-60, -43, -24, -16), (-71, -61, -24, 25), (-55, -4, -6, 2), (-71, 55, 26, 34)): sebar(M, F, *q, 9, IS, 300)
    for _ in range(26): q = r.choice(RG); x, z = r.uniform(q[0] + 1.2, q[1] - 1.2), r.uniform(q[2] + 1.2, q[3] - 1.2); M.isi(x, F + .3, z) or (abs(z - 10.2) < 1.6 or abs(z - 17.8) < 1.6) or taruh(M, genangan, x, F + .01, z, 0, .3, .02)
    # gerbang tiket: badan mesin, panah menyala
    for z in (-5.4, -3.6, -1.8, 0, 1.6): balok(M, (-19, F + 1.13, z), (1.3, .06, .46), '#4a565a', 0); balok(M, (-18.38, F + .8, z), (.03, .16, .22), '!#6aff9a' if z in (-3.6, 0) else '!#ff5a48', 0); balok(M, (-19.62, F + .8, z), (.03, .16, .22), '!#ff5a48', 0)
    # mulut terowongan: rangka kanopi, pegangan, kaca samping, anak tangga di tepi
    for x0, x1, z0, z1, s in ((10, 24, -6.5, 2.5, 1), (-27, -13, -24.5, -15.5, -1)):
        tp = lambda x: 5.05 + 1.2 * ((x - x0 + 1) / (x1 - x0 + 2) if s > 0 else (x1 + 1 - x) / (x1 - x0 + 2))
        for x in range(x0 + 1, x1, 4): M.bebas(x, (z0 + z1) / 2, 4.9, 6, -.2) and rangka(M, (x, tp(x), z0 - .8), (x, tp(x), z1 + .8), .32, 12, ST, .025); [balok(M, (x, 1.25, z), (.42, .3, .42), '#5f6e74', .03) for z in (z0, z1)]
        for z in (z0 - .9, z1 + .9): balok(M, ((x0 + x1) / 2, 5.82, z), (x1 - x0 + 2.2, .3, .1), BR_, 0, (0, 0, .076 * s))
        for z in (z0, z1):
            batang(M, (x0 - .5, 2.1, z), (x1 + .5, 2.1, z), .045, PU, 6)
            for x in range(x0, x1 + 1, 2): batang(M, (x, 1.1, z), (x, 2.1, z), .03, PU, 5)
            for k in range((x1 - x0) // 2): r.random() < .7 and balok(M, (x0 + 1 + k * 2, 1.6, z), (1.8, .8, .03), '~#5f8a96', 0)
    # alun-alun: totem, halte sepeda, bangku, taman, gerobak kaki lima, rumah ventilasi
    def totem(M, r): balok(M, (0, 2.6, 0), (1.5, 5.2, .45), '#0c2430', .05); [balok(M, (0, 4.2, s * .24), (1.2, 1.2, .04), '!#38c8e8', 0) for s in (-1, 1)]; [balok(M, (d, 4.2, s * .27), (.14, .8, .03), '#f4fbff', 0) for s in (-1, 1) for d in (-.32, .32)]; [balok(M, (0, 4.2, s * .27), (.5, .14, .03), '#f4fbff', 0, (0, 0, .0)) for s in (-1, 1)]; balok(M, (0, .15, 0), (2, .3, .9), BETON, .04)
    def sepeda(M, r):
        for k in range(5): batang(M, (-2 + k, 0, .4), (-2 + k, .8, .4), .03, ST, 5); batang(M, (-2 + k, .8, .4), (-2 + k, .8, -.1), .03, ST, 5)
        for k in range(3):
            x = -1.7 + k * 1.3; c = r.choice(['#b8503f', '#2f6f9a', '#d8a21e'])
            for z in (-.5, .5): putar(M, [(.32, -.02), (.35, 0), (.32, .02)], GELAP, (x, .35, z), (0, 0, TB), 14, True)
            for p, q in (((x, .35, .5), (x, .85, .28)), ((x, .85, .28), (x, .8, -.36)), ((x, .35, .02), (x, .85, .28)), ((x, .35, .02), (x, .8, -.36)), ((x, .35, .5), (x, .35, .02)), ((x, .35, -.5), (x, .98, -.36))): batang(M, p, q, .022, c, 5)
            batang(M, (x - .25, 1, -.38), (x + .25, 1, -.38), .018, GELAP, 5); balok(M, (x, .92, .3), (.14, .06, .26), GELAP, 0)
    def ventilasi(M, r): balok(M, (0, .9, 0), (3.4, 1.8, 2.4), BETON, .05); balok(M, (0, 1.9, 0), (3.8, .2, 2.8), '#5f6e74', .04); [balok(M, (0, .45 + k * .2, s * 1.22), (2.8, .06, .1), GELAP, 0, (s * .5, 0, 0)) for s in (-1, 1) for k in range(6)]; putar(M, [(.4, 0), (.4, .5), (.7, .55), (.3, .9), (.02, .95)], ST, (.8, 2, 0), n=12)
    def kaki5(M, r):
        c = r.choice(['#b8503f', '#2f6f9a', '#3f7f5a']); balok(M, (0, .85, 0), (1.7, .7, .8), c, .03); balok(M, (0, 1.24, 0), (1.85, .06, .95), KAYU, 0); [batang(M, (a * .8, 1.2, b * .36), (a * .8, 2.2, b * .36), .025, BESI, 5) for a in (-1, 1) for b in (-1, 1)]; balok(M, (0, 2.26, 0), (2.2, .07, 1.5), r.choice(['#d8a21e', '#c8452e', '#3f6a9a']), 0, (.08, 0, 0)); [putar(M, [(.05, -.03), (.34, -.03), (.34, .03), (.05, .03)], GELAP, (a * .9, .34, .1), (0, 0, TB), 12) for a in (-1, 1)]; putar(M, [(.2, 0), (.24, .3), (.2, .36), (.02, .4)], '#c9ced0', (-.45, 1.27, 0), n=12); balok(M, (.4, 1.5, 0), (.7, .45, .5), '~#5f8a96', .02); balok(M, (.4, 2.1, 0), (.2, .1, .1), '!#ffe9b8', 0)
    def pulau(M, r):
        putar(M, [(1.9, 0), (1.9, .45), (1.65, .5), (1.6, .4), (.02, .42)], BETON, n=20)
        for k in range(11): a, d = k * 2.4, .45 * k ** .5; n = len(M.P); [daun(M, b + r.random(), 0, .4, 0, r.uniform(.4, 1), r.uniform(.4, .8), r.choice(['#3f6a34', '#4a7a3a', '#35602f']), .09) for b in range(7)]; putarkan(M, n, math.cos(a) * d, 0, math.sin(a) * d, r.random())
    for f, x, z, j, t in ((totem, 6, -9.5, .9, 5), (totem, -11, -13, .9, 5), (sepeda, -4, 6, 1.6, 1.2), (sepeda, 3, 6, 1.6, 1.2), (ventilasi, -30, 4, 1.9, 3), (ventilasi, 20, 20, 1.9, 3), (pulau, -20, 6, 1.8, 1.4), (pulau, -8, 16, 1.8, 1.4), (pulau, 10, 14, 1.8, 1.4), (pulau, 30, 12, 1.8, 1.4), (pulau, -28, 20, 1.8, 1.4), (pulau, -15, -6, 1.8, 1.4), (kaki5, -14, 24, 1, 2.3), (kaki5, -10.5, 24.4, 1, 2.3), (kaki5, 6, 24, 1, 2.3), (kaki5, 26, 7, 1, 2.3), (kaki5, -34, -6, 1, 2.3)): taruh(M, f, x, 0, z, r.uniform(-.2, .2), j, t)
    sebar(M, 0, -39, 39, 4, 27, 34, [(bangku, .95, 1), (bangku, .95, 1), (sampah, .6, 1.1), (pohonPot, .6, 1.6), (kerucut, .3, .7), (meja, 1.2, 1.1)]); sebar(M, 0, -39, 5, -13, 3, 14, [(bangku, .95, 1), (pohonPot, .6, 1.6), (sampah, .6, 1.1), (kerucut, .3, .7)])
    for x, z in ((-24, 12), (0, 20), (16, 8), (34, 22), (-36, 12)): M.bebas(x, z, 0, 4, .3) and tiangLampu(M, x, 0, z, '#3a4a50')
    return M

MODEL = {'gedung': gedung, 'mal': mal, 'pabrik': pabrik, 'taman': taman, 'stasiun': stasiun}
if __name__ == '__main__':
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; os.makedirs(os.path.join(AKAR, 'public', '3d', 'tempat'), exist_ok=True)
    if arg[:1] == ['gambar']: bentuk.utama(MODEL, '')
    else:
        for n, f in MODEL.items():
            if arg[:1] == ['hanya'] and n not in arg[1:]: continue
            sys.argv = sys.argv[:1]; bentuk.utama({n: f}, f'tempat/{n}.glb', KODE)
