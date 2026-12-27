"""Membuat public/3d/rintangan.glb: benda-benda rintangan di balapan jalanan, dimodelkan di Blender 5.

    blender -b -P tools/rintangan.py                             buat ulang public/3d/rintangan.glb
    blender -b -P tools/rintangan.py -- gambar <folder> pilar    pratinjau, GLB tidak ditulis

Sumbu setempat: x ke kanan, y ke atas, pembalap datang dari +z dan terbang ke -z. Titik nol di jalan, di tengah benda.
Tabrakannya kotak dan batang yang ditulis di bagian "Rintangan" public/index.html (ADEGAN), jadi setelah mengubah ukuran di sini
ubah juga di sana. `python tests/solo.py jalanan` memeriksa bahwa keduanya cocok.
Benda yang melintang (rambu, tenda, gapura, portal) dibuat untuk setengah lebar tertentu (LEBAR), lalu ditarik selebar jalan. """
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bentuk
from bentuk import *

WARNA.update({'cat': ('#e9ebec', .3, 0), 'logam': ('#ffffff', .6, 0), 'kilap': ('#ffffff', .08, 0), 'nyala': ('#ffffff', .5, 0), 'polos': ('#ffffff', .95, 0)})
KODE = {'cat': 255, 'logam': 170, 'polos': 170, 'kilap': 85, 'nyala': 0}; TUMPUL[0] = .05
_celah = bentuk.celah; bentuk.celah = lambda me, w: _celah(me, w, 22, 1.2)
BETON, BETON2, BETON3 = '#a3a59f', '#979a93', '#adaea7'
BESI, GELAP, KACA, KROM, KUNING, ORANYE, PUTIH, MERAH = '#5a6568', '#1d2224', '~#16242a', '~#aab4b8', '#e2a51e', '#e0632a', '#e6e4dc', '#c23a28'
AMBER, LAMPU, HANGAT, REM = '!#ffb03a', '!#f4f8ff', '!#ffdf9a', '!#ff3a22'
KAYU, BAMBU, TERPAL, TANAH = '#8a6a44', '#b79a5c', '#2f6fb0', '#7a5c40'
TB = pi / 2; LEBAR = {'rambu': 7, 'tenda': 4, 'gapura': 4.2, 'portal': 6}

def tabung(M, a, b, r, m, n=8): selang(M, [a, b], [(r, r)] * 2, m, n, 2)
def prisma(M, P, a, b, m, arah='z'):
    """penampang P [(x, y)] ditarik dari a sampai b. arah 'x': penampangnya (z, y)"""
    n = len(P); f = (lambda p, t: (p[0], p[1], t)) if arah == 'z' else (lambda p, t: (t, p[1], p[0]))
    M.tambah([f(p, t) for t in (a, b) for p in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m)
def kain(M, f, nu, nv, m):
    """lembaran dari fungsi f(u, v), dua sisi"""
    M.tambah([f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)], [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)], m)
def roda(M, x, y, z, r, t, velg=KROM):
    putar(M, [(r * .6, -t), (r * .92, -t), (r, -t * .7), (r, t * .7), (r * .92, t), (r * .6, t)], '#15191b', (x, y, z), (0, 0, TB), 18, True); putar(M, [(.02, -t * .7), (r * .62, -t * .7), (r * .62, t * .7), (.02, t * .7)], velg, (x, y, z), (0, 0, TB), 10)

# ---------- proyek jalan layang ----------
KEPALA = [(-1, 5.3), (1, 5.3), (1.5, 6.15), (3.5, 7.35), (3.5, 8.8), (-3.5, 8.8), (-3.5, 7.35), (-1.5, 6.15)]
def batang(M, atas):
    balok(M, (0, .1, 0), (2.7, .2, 2.7), BETON2, .03); y = .2; k = 0
    for i in range(6): selang(M, [(0, .2 + i * .25, 0), (0, .45 + i * .25, 0)], [(1.012, .962)] * 2, (KUNING, GELAP)[i % 2], 20, 4)
    y = 1.7
    while y < atas - .01: h = min(1.8, atas - y); selang(M, [(0, y, 0), (0, y + h, 0)], [(1, .95)] * 2, (BETON, BETON3, BETON2)[k % 3], 20, 4); balok(M, (0, y, 0), (1.96, .03, 1.86), '#6f726c', 0); y += h; k += 1
    for s in (-1, 1):
        for y in np.arange(2.2, atas - .3, .9):
            for x in (-.5, .5): balok(M, (x, y, s * .95), (.07, .07, .02), '#4b4e4a', 0)
def pilar():
    M = Model(); batang(M, 5.35); prisma(M, KEPALA, -1.05, 1.05, BETON); balok(M, (0, 8.7, 0), (7.06, .1, 2.16), BETON2, .02)
    for x in (-2.6, -.9, .9, 2.6): balok(M, (x, 8.92, 0), (.62, .24, .8), BETON2, .02); balok(M, (x, 9.06, 0), (.5, .06, .6), GELAP, 0)
    for s in (-1, 1):
        for x in (-2.7, -1.6, -.5, .5, 1.6, 2.7): balok(M, (x, 7.95, s * 1.055), (.08, .08, .02), '#4b4e4a', 0)
        kain(M, lambda u, v, s=s: (s * (.7 + .25 * u) + 0, 7.3 - 1.7 * v, 1.06 - .1 * v), 1, 3, '#83867f')   # bekas air hujan
    selang(M, [(1.06, .3, .3), (1.06, 5.4, .3), (1.6, 6.05, .3), (3.1, 6.95, .3)], [(.075, .075)] * 4, '#c8cac6', 8, 2)
    for y in (1.9, 3.4, 4.9): balok(M, (1.05, y, .3), (.1, .06, .24), BESI, 0)
    return M
def pilar_muda():
    """tiang yang belum jadi: besi tulangan di puncak, perancah di sekelilingnya"""
    M = Model(); batang(M, 4.7)
    for k in range(16):
        a = 2 * pi * (k + .5) / 16; x, z = .82 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .6, .78 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .6; tabung(M, (x, 4.6, z), (x * (1 + .03 * (k % 3)), 6.7 + .35 * (k % 4) / 3, z), .028, '#7c4a2e', 5)
    for y in (5, 5.45, 5.9, 6.35): selang(M, [(.86 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .6, y, .82 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .6) for a in np.linspace(0, 2 * pi, 17)], [(.018, .018)] * 17, '#6d4129', 4, 2)
    R = 1.6
    for x in (-R, 0, R):
        for z in (-R, R): tabung(M, (x, 0, z), (x, 6.3, z), .035, '#b9a13a' if x else BESI, 6); balok(M, (x, .03, z), (.2, .05, .2), KAYU, 0)
    for z in (-R, R):
        for y in (1.1, 2.15, 3.2, 4.25, 5.3, 6.1): tabung(M, (-R, y, z), (R, y, z), .03, BESI, 6)
        for y in (.1, 2.2, 4.3): tabung(M, (-R, y, z), (0, y + 1.9, z), .022, KROM, 5); tabung(M, (R, y, z), (0, y + 1.9, z), .022, KROM, 5)
    for x in (-R, R):
        for y in (1.1, 2.15, 3.2, 4.25, 5.3, 6.1): tabung(M, (x, y, -R), (x, y, R), .03, BESI, 6)
    for y in (2.2, 4.3):
        for s in (-1, 1): balok(M, (0, y, s * 1.32), (3.3, .05, .5), KAYU, 0); balok(M, (s * 1.32, y, 0), (.5, .05, 2.2), '#7d5f3b', 0)
    kain(M, lambda u, v: (-R + 2 * R * u, 2.25 + 2 * v, R + .05 + .05 * math.sin(u * 19) * math.sin(v * 3)), 14, 3, '_#2f8a55')   # jaring pengaman
    return M
def gelagar():
    """dek kotak sepanjang 15 m di atas dua tiang"""
    M = Model(); P = [(-1.6, 9.1), (1.6, 9.1), (2.2, 10.3), (3.7, 10.7), (3.7, 11), (-3.7, 11), (-3.7, 10.7), (-2.2, 10.3)]
    for k in range(5): prisma(M, P, -7.5 + k * 3 + .02, -4.5 + k * 3 - .02, (BETON, BETON3)[k % 2])
    prisma(M, [(x * .97, 9.13 + (y - 9.13) * .98) for x, y in P], -7.49, 7.49, '#6c6f69')
    for s in (-1, 1):
        prisma(M, [(s * 3.7, 11), (s * 3.32, 11), (s * 3.42, 11.3), (s * 3.5, 11.9), (s * 3.7, 11.9)], -7.5, 7.5, BETON2)
        for z in (-5, 0, 5): balok(M, (s * 1, 9.05, z), (.9, .07, .16), LAMPU, 0)
    return M
def portal():
    """portal rel layang: dua tiang di tepi jalan dan balok melintang"""
    M = Model(); W = LEBAR['portal']
    for s in (-1, 1):
        balok(M, (s * (W - .55), .12, 0), (1.05, .24, 1.6), BETON2, .03)
        for i in range(5): selang(M, [(s * (W - .55), .24 + i * .25, 0), (s * (W - .55), .49 + i * .25, 0)], [(.462, .562)] * 2, (KUNING, GELAP)[i % 2], 14, 4)
        for k, (a, b) in enumerate(((1.49, 3.6), (3.6, 5.6), (5.6, 7))): selang(M, [(s * (W - .55), a, 0), (s * (W - .55), b, 0)], [(.45, .55)] * 2, (BETON, BETON3, BETON2)[k], 14, 4)
        prisma(M, [(s * (W - 1), 6.2), (s * (W - 1), 7), (s * (W - 2.4), 7)], -.5, .5, BETON)
    balok(M, (0, 7.75, 0), (2 * W, 1.6, 1.5), BETON, .06); balok(M, (0, 8.6, 0), (2 * W + .2, .12, 1.6), BETON2, .02)
    for x in np.linspace(-W + 1, W - 1, 9): balok(M, (x, 7.75, .755), (.08, .08, .02), '#4b4e4a', 0)
    for x in (-2.2, 2.2): balok(M, (x, 8.75, 0), (.9, .2, .9), BETON2, .02)
    return M
def gelagar_rel():
    """dua gelagar rel, panjang 16 m, duduk di atas portal"""
    M = Model()
    for x in (-2.2, 2.2):
        prisma(M, [(x - .55, 8.86), (x + .55, 8.86), (x + .55, 9.1), (x + .2, 9.3), (x + .2, 10.1), (x + .85, 10.35), (x + .85, 10.55), (x - .85, 10.55), (x - .85, 10.35), (x - .2, 10.1), (x - .2, 9.3), (x - .55, 9.1)], -7.98, 7.98, BETON)
        for s in (-.4, .4): balok(M, (x + s, 10.65, 0), (.09, .16, 15.9), KROM, 0)
    return M

# ---------- pekerjaan jalan ----------
def mcb():
    M = Model(); P = [(-.3, 0), (.3, 0), (.3, .08), (.17, .36), (.1, 1), (-.1, 1), (-.17, .36), (-.3, .08)]
    for k in range(4): prisma(M, P, -1.18 + k * .59, -.59 + k * .59, (MERAH, PUTIH)[k % 2])
    balok(M, (0, .75, 0), (.24, .06, 1.6), KUNING, 0); return M
def kerucut():
    M = Model(); balok(M, (0, .03, 0), (.42, .06, .42), '#23282a', .01)
    for a, b, m in ((.06, .28, ORANYE), (.28, .4, '~#f2f2ee'), (.4, .54, ORANYE), (.54, .64, '~#f2f2ee'), (.64, .75, ORANYE)): r = lambda y: .17 - .175 * y; putar(M, [(r(a), a), (r(b), b)], m, n=14)
    return M
def barikade():
    """papan pembatas dengan dua lampu kedip dan tempat tulisan"""
    M = Model()
    for s in (-1, 1):
        balok(M, (s * .85, .7, 0), (.07, 1.4, .07), '#c9ccc8', .01); balok(M, (s * .85, .04, 0), (.12, .08, .9), GELAP, .01); balok(M, (s * .85, 1.5, 0), (.16, .16, .16), GELAP, .02); putar(M, [(.1, 0), (.11, .06), (.09, .2), (.03, .24)], AMBER, (s * .85, 1.58, 0), n=10)
    for k in range(8): balok(M, (-.875 + k * .25, .42, .05), (.25, .22, .03), (MERAH, PUTIH)[k % 2], 0)
    balok(M, (0, 1, .03), (1.75, .74, .04), '#d98a1c', .01); return M
def ekskavator():
    """lengan ke arah -z: (y 1,8 z -0,9) - (5,5, -3,3) - (3,9, -5,9), ember di ujungnya"""
    M = Model(); K = '#dda01a'
    for s in (-1, 1):
        prisma(M, [(-1.95, .42), (-1.7, .1), (-1.4, 0), (1.4, 0), (1.7, .1), (1.95, .42), (1.75, .74), (1.45, .84), (-1.45, .84), (-1.75, .74)], s * .75, s * 1.27, '#22272a', 'x')
        for z in np.linspace(-1.5, 1.5, 11): balok(M, (s * 1.01, .845, z), (.56, .04, .14), '#30373a', 0); balok(M, (s * 1.01, .0, z), (.56, .03, .14), '#30373a', 0)
        for z in (-1.5, 1.5): putar(M, [(.02, 0), (.3, 0), (.3, .06), (.02, .06)], '#4a5356', (s * 1.27, .42, z), (0, 0, -s * TB), 12)
        for z in (-.8, 0, .8): putar(M, [(.02, 0), (.17, 0), (.17, .05), (.02, .05)], '#4a5356', (s * 1.27, .3, z), (0, 0, -s * TB), 10)
    balok(M, (0, .62, 0), (1.5, .5, 2), '#30373a', .05); putar(M, [(.8, 0), (.8, .22)], '#1f2426', (0, .84, 0), n=20)
    balok(M, (0, 1.24, .35), (2.42, .4, 3), K, .06); balok(M, (.25, 1.86, 1.1), (1.85, .95, 1.45), K, .1); balok(M, (0, 1.75, 1.95), (2.4, 1.05, .5), '#2a3033', .14, seg=2); balok(M, (.4, 2.36, 1), (1.1, .08, .9), '#2a3033', .02)
    for k in range(5): balok(M, (1.185, 1.65 + k * .12, 1.1), (.03, .05, 1), GELAP, 0)
    tabung(M, (.85, 2.3, .7), (.85, 2.85, .7), .07, GELAP, 8); balok(M, (-.75, 2.12, -.3), (.86, 1.5, 1.5), K, .07); balok(M, (-.75, 2.24, -.3), (.9, 1, 1.24), KACA, .03); balok(M, (-.75, 2.24, -.32), (.7, .98, 1.55), KACA, .03); balok(M, (-.75, 2.9, -.3), (.92, .08, 1.56), '#2a3033', .02)
    for x in (-1.05, -.45): balok(M, (x, 2.98, -.98), (.2, .12, .1), LAMPU, .01)
    putar(M, [(.07, 0), (.08, .05), (.06, .16)], AMBER, (-.75, 2.95, .2), n=10)
    # lengan dari penampang samping (z, y)
    prisma(M, [(-.7, 1.55), (-1.05, 1.5), (-1.95, 3.1), (-2.6, 4.45), (-3.35, 5.25), (-3.5, 5.55), (-3.3, 5.75), (-2.95, 5.72), (-2.1, 4.95), (-1.35, 3.6)], .15, .55, K, 'x')
    prisma(M, [(-2.7, 5.95), (-2.85, 5.6), (-3.3, 5.3), (-3.6, 5.15), (-5.7, 3.75), (-6, 3.8), (-6, 4.05), (-4.6, 5.2), (-3.5, 5.95)], .2, .5, K, 'x'); prisma(M, [(-3.42, 5.42), (-3.2, 5.42), (-3.2, 5.64), (-3.42, 5.64)], .1, .6, '#2a3033', 'x')
    for s in (-1, 1): selang(M, [(.35 + s * .3, 1.5, -1.25), (.35 + s * .3, 2.6, -1.75)], [(.085, .085)] * 2, '#2a3033', 8, 2); selang(M, [(.35 + s * .3, 2.6, -1.75), (.35 + s * .28, 3.7, -2.1)], [(.05, .05)] * 2, KROM, 8, 2)
    selang(M, [(.35, 4.6, -1.5), (.35, 5.5, -2.2)], [(.09, .09)] * 2, '#2a3033', 8, 2); selang(M, [(.35, 5.5, -2.2), (.35, 5.8, -2.8)], [(.05, .05)] * 2, KROM, 8, 2); selang(M, [(.35, 5.5, -3.75), (.35, 4.85, -5)], [(.075, .075)] * 2, '#2a3033', 8, 2); selang(M, [(.35, 4.85, -5), (.35, 4.35, -5.75)], [(.045, .045)] * 2, KROM, 8, 2)
    E = [(-5.75, 4), (-6.2, 3.95), (-6.5, 3.5), (-6.4, 2.95), (-5.95, 2.75), (-5.35, 2.95), (-5.2, 3.1), (-5.45, 3.15), (-5.95, 3), (-6.2, 3.2), (-6.2, 3.55), (-5.95, 3.75), (-5.7, 3.75)]; prisma(M, E, -.2, .9, '#4a4238', 'x'); [prisma(M, [(-5.75, 3.9), (-6.2, 3.9), (-6.45, 3.5), (-6.35, 3), (-5.95, 2.8), (-5.3, 3.02)], x, x + .05, '#5a5146', 'x') for x in (-.22, .87)]
    for x in (-.1, .15, .4, .65, .85): balok(M, (x, 3.06, -5.16), (.09, .07, .24), KROM, 0, (-.25, 0, 0))
    return M
def gundukan(r=None, W=1.5, H=1.5, P=2.6, m=TANAH):
    M = Model(); r = random.Random(5); na, nk = 18, 6; v, f = [], []
    for j in range(nk + 1):
        q = j / nk
        for i in range(na): a = 2 * pi * i / na; g = 1 + .16 * r.uniform(-1, 1) * (j > 0); v.append((math.cos(a) * W * (1 - q) * g, H * (1 - (1 - q) ** 1.35) * (1 if j else 0) * (.9 + .1 * g), math.sin(a) * P * (1 - q) * g))
    for j in range(nk):
        for i in range(na): a, b = j * na + i, j * na + (i + 1) % na; f.append((a, a + na, b + na, b))
    M.tambah(v, f, m)
    for k in range(9): a = r.uniform(0, 2 * pi); q = r.uniform(.72, .98); s = r.uniform(.12, .3); balok(M, (math.cos(a) * W * q * .92, s * .35 + (1 - q) * .8, math.sin(a) * P * q * .92), (s, s * .8, s * 1.2), r.choice(['#8d8a80', '#6a4e35', '#9a968a']), s * .2, (r.random(), r.random(), r.random()))
    return M
def pipa():
    """tiga gorong-gorong beton bertumpuk, panjang 2,4 m"""
    M = Model()
    for x, y, m in ((-.64, .63, BETON), (.64, .63, BETON3), (0, 1.73, BETON2)): putar(M, [(.5, -1.2), (.62, -1.2), (.62, 1), (.68, 1.02), (.68, 1.2), (.54, 1.2), (.5, 1)], m, (x, y, 0), (TB, 0, 0), 22, True)
    for s in (-1, 1): prisma(M, [(s * 1.42, 0), (s * 1.12, 0), (s * 1.2, .3)], -.9, -.7, KAYU); prisma(M, [(s * 1.42, 0), (s * 1.12, 0), (s * 1.2, .3)], .7, .9, KAYU)
    return M
def menara_lampu():
    M = Model(); balok(M, (0, .75, 0), (1, .8, 1.5), KUNING, .06); balok(M, (0, .3, 0), (.9, .12, 1.7), GELAP, .02); [roda(M, s * .56, .28, .1, .28, .09, BESI) for s in (-1, 1)]
    for k in range(5): balok(M, (.505, .55 + k * .1, 0), (.02, .04, 1), GELAP, 0)
    for a, b, t in ((.4, 3, .09), (2.6, 5, .07), (4.6, 6.2, .05)): balok(M, (0, (a + b) / 2, -.45), (t * 2, b - a, t * 2), '#c9ccc8', .01)
    balok(M, (0, 6.2, -.45), (1.9, .08, .08), '#c9ccc8', 0)
    for x in (-.75, -.25, .25, .75): balok(M, (x, 6.42, -.42), (.4, .34, .14), GELAP, .02, (.35, 0, 0)); balok(M, (x, 6.4, -.34), (.34, .28, .03), LAMPU, 0, (.35, 0, 0))
    return M

# ---------- crane ----------
def crane():
    """truk crane menghadap -z. Lengannya menyamping ke -x: (0, 3,1) sampai (-5, 10,6) di z = 1"""
    M = Model(); K, P = '#e3a81f', '#e4e6e4'
    balok(M, (0, 1.05, .4), (2.3, .5, 10.2), '#30373a', .06); balok(M, (0, 1.38, 1.6), (2.44, .22, 7.6), K, .04)
    balok(M, (0, 1.72, -4.6), (2.44, 1.9, 1.7), K, .16, seg=2); balok(M, (0, 2.08, -4.72), (2.3, .8, 1.62), KACA, .06); balok(M, (0, 2.08, -4.6), (2.47, .7, 1.1), KACA, .04); balok(M, (0, 2.68, -4.6), (2.3, .1, 1.6), P, .03); balok(M, (0, .85, -5.44), (2.4, .4, .16), GELAP, .03); [balok(M, (s * .9, 1.12, -5.47), (.34, .2, .06), LAMPU, .01) for s in (-1, 1)]
    for s in (-1, 1):
        for z in (-4.2, -2.6, 2.4, 3.7): roda(M, s * 1.03, .52, z, .52, .2)
        balok(M, (s * 1.0, .95, 5.5), (.3, .16, .05), REM, 0)
        for z in (-1.1, 4.75): balok(M, (s * 1.25, .95, z), (.9, .2, .24), K, .02); balok(M, (s * 1.62, .52, z), (.16, .9, .16), KROM, .01); balok(M, (s * 1.62, .05, z), (.5, .1, .5), GELAP, .02)
    for k in range(10): balok(M, (-1.125 + k * .25, .72, 5.52), (.25, .2, .03), (MERAH, PUTIH)[k % 2], 0)
    putar(M, [(.95, 0), (.95, .3)], '#2a3033', (0, 1.48, 1), n=22); balok(M, (.55, 2.35, 1), (2.2, 1.15, 1.9), K, .1); balok(M, (1.35, 2.35, 1), (.6, 1.25, 2.1), '#2a3033', .1); balok(M, (-.15, 2.5, -.35), (1.3, 1.5, .95), P, .08); balok(M, (-.15, 2.62, -.36), (1.34, .9, .98), KACA, .04)
    a, b = np.array([.3, 2.9, 1]), np.array([-5, 10.6, 1])
    for t0, t1, w, m in ((0, .5, .34, K), (.42, .76, .27, P), (.7, 1, .2, K)): p, q = a + (b - a) * t0, a + (b - a) * t1; selang(M, [p, q], [(w * .8, w)] * 2, m, 8, 6)
    selang(M, [(-.3, 2, 1), (-2, 5.6, 1)], [(.12, .12)] * 2, KROM, 8, 2); balok(M, (-5.05, 10.6, 1), (.5, .4, .5), GELAP, .04); putar(M, [(.06, 0), (.07, .05), (.05, .14)], AMBER, (.7, 2.95, 1), n=10); return M
def balok_gantung():
    """balok beton 6,4 m melintang, tertambat ke kait di y = 2,5"""
    M = Model(); P = [(-.4, -.6), (.4, -.6), (.4, -.38), (.14, -.2), (.14, .22), (.32, .38), (.32, .6), (-.32, .6), (-.32, .38), (-.14, .22), (-.14, -.2), (-.4, -.38)]
    prisma(M, P, -3.2, 3.2, BETON3, 'x'); [prisma(M, [(-.4, -.6), (.4, -.6), (.32, .6), (-.32, .6)], x - .12, x + .12, BETON2, 'x') for x in (-3.06, 0, 3.06)]
    for s in (-1, 1):
        for z in (-.16, .16): tabung(M, (s * 2.1, .58, z), (0, 2.45, 0), .028, GELAP, 5)
        balok(M, (s * 2.1, 0, 0), (.16, 1.26, .86), ORANYE, 0); balok(M, (s * 3.21, 0, 0), (.02, .7, .5), MERAH, 0)
    balok(M, (0, 2.62, 0), (.3, .4, .26), KUNING, .05); putar(M, [(.2, -.08), (.24, 0), (.2, .08)], GELAP, (0, 2.9, 0), (TB, 0, 0), 12); return M

# ---------- rambu, tiang, spanduk ----------
def rambu():
    """portal rambu petunjuk jalan. Dua papan hijau dipasang di permukaan z = 0,3; tulisannya dari game"""
    M = Model(); W = LEBAR['rambu'] + .35
    for s in (-1, 1):
        balok(M, (s * W, .2, 0), (.7, .4, .7), BETON2, .03); balok(M, (s * W, .43, 0), (.56, .05, .56), BESI, 0)
        for z in (-.22, .22): tabung(M, (s * W, .4, z), (s * W, 7.35, z), .085, '#b9bfbf', 10)
        for k in range(8): tabung(M, (s * W, .8 + k * .8, -.22 if k % 2 else .22), (s * W, 1.6 + k * .8, .22 if k % 2 else -.22), .03, '#a5abab', 5)
    n = 14; Y = (5.45, 7.2)
    for y in Y:
        for z in (-.22, .22): tabung(M, (-W, y, z), (W, y, z), .065, '#b9bfbf', 8)
    for k in range(n):
        a, b = -W + 2 * W * k / n, -W + 2 * W * (k + 1) / n
        for z in (-.22, .22): tabung(M, (a, Y[k % 2], z), (b, Y[1 - k % 2], z), .028, '#a5abab', 5)
        tabung(M, (b, Y[1], -.22), (b, Y[1], .22), .025, '#a5abab', 5); tabung(M, (b, Y[0], -.22), (b, Y[0], .22), .025, '#a5abab', 5)
    for x in (-3.3, 3.3):
        balok(M, (x, 6.05, .27), (5.3, 2.3, .06), '#8f9696', .01); balok(M, (x, 4.72, .75), (4.6, .06, .06), BESI, 0)
        for d in (-1.7, 0, 1.7): balok(M, (x + d, 4.9, .52), (.05, .05, .6), BESI, 0); balok(M, (x + d, 4.78, .78), (.5, .1, .16), LAMPU, .01)
    return M
def tiang_listrik():
    """tiang beton 9 m dengan palang, trafo, dan gulungan kabel"""
    M = Model(); putar(M, [(.17, 0), (.1, 9)], BETON, n=12)
    for y, w in ((8.5, 1.9), (7.6, 1.5)): balok(M, (0, y, .1), (w, .1, .1), BESI, 0); [putar(M, [(.05, 0), (.07, .05), (.04, .1), (.07, .15), (.03, .2)], '#7a3b2a', (x, y + .05, .1), n=8) for x in (-w / 2 + .1, 0, w / 2 - .1)]
    balok(M, (0, 6.5, .42), (.75, .95, .55), '#8b9594', .05); [balok(M, (x, 6.5, .72), (.06, .8, .08), '#79827f', 0) for x in (-.27, -.09, .09, .27)]; [putar(M, [(.05, 0), (.06, .08), (.03, .22)], '#7a3b2a', (x, 6.96, .42), n=8) for x in (-.22, 0, .22)]
    for k, (y, r) in enumerate(((5.1, .34), (4.75, .27), (5.4, .24))): putar(M, [(r - .035, -.03), (r, -.05), (r + .035, 0), (r, .05)], '#101314', (.04 * k, y, .2 + .03 * k), (TB, 0, .1 * k), 16, True)
    balok(M, (0, 1.6, .2), (.34, .5, .16), '#c9ccc8', .02); [balok(M, (0, y, 0), (.36, .1, .36), BESI, 0) for y in (4.9, 6.2)]
    for i in range(4): putar(M, [(.176 - i * .002, .6 + i * .25), (.174 - i * .002, .85 + i * .25)], (GELAP, KUNING)[i % 2], n=12)
    return M
def tiang_spanduk():
    M = Model(); putar(M, [(.055, 0), (.045, 7)], '#d8dad6', n=8); balok(M, (0, .18, 0), (.42, .36, .42), BETON2, .03); [putar(M, [(.058, .4 + i * .3), (.057, .7 + i * .3)], (MERAH, PUTIH)[i % 2], n=8) for i in range(6)]; bola(M, (0, 7.02, 0), .08, KUNING, 8, 5); return M
def warung():
    """warung tenda kaki lima: 2,6 x 2,7 x 4,4 m, terbuka ke arah -x"""
    M = Model(); r = random.Random(2)
    for x in (-1.25, 1.25):
        for z in (-2.1, 0, 2.1): tabung(M, (x, 0, z), (x, 2.62 if x > 0 else 2.3, z), .03, KROM, 6)
    for k in range(6): a, b = -2.2 + k * 4.4 / 6, -2.2 + (k + 1) * 4.4 / 6; kain(M, lambda u, v, a=a, b=b: (-1.3 + 2.6 * u, 2.32 + .33 * u - .1 * math.sin(pi * u) * (.5 + .5 * math.sin(v * pi)), a + (b - a) * v), 5, 3, '_' + (TERPAL, '#e8e4d6')[k % 2])
    kain(M, lambda u, v: (1.27 + .04 * math.sin(u * 22), .1 + 2.5 * v, -2.15 + 4.3 * u), 16, 2, '_#d2762a')
    for s in (-1, 1): balok(M, (0, 1.75, s * 2.16), (2.5, .9, .03), '_#f0ead6', 0)
    balok(M, (.75, .55, -.9), (.8, .9, 1.6), '#3f7f9a', .03); balok(M, (.75, 1.3, -.9), (.7, .55, 1.5), KACA, .02); balok(M, (.75, 1.62, -.9), (.86, .06, 1.7), '#dfe3e0', .01)
    balok(M, (.1, .72, .95), (.65, .05, 1.8), '#d8c79c', .01); [balok(M, (x, .36, z), (.05, .7, .05), KAYU, 0) for x in (-.15, .35) for z in (.15, 1.75)]
    for k in range(4): x, z = (-.55, .7)[k % 2], .4 + (k // 2) * .9; putar(M, [(.16, 0), (.13, .42), (.17, .44), (.02, .45)], (MERAH, '#2f6f9a')[k // 2], (x, 0, z), n=8)
    for k in range(5): putar(M, [(.03, 0), (.03, .16), (.012, .24)], r.choice(['#7a2a18', '#2f5f2a', '#c8a23a']), (.02 + .05 * (k % 2), .75, .4 + k * .25), n=6)
    putar(M, [(.17, 0), (.18, .1), (.18, .5), (.07, .6)], '#3a8a4a', (.95, 0, .35), n=10)
    for z in (-1.1, 1.1): tabung(M, (0, 2.45, z), (0, 2.15, z), .012, GELAP, 4); bola(M, (0, 2.08, z), .09, HANGAT, 8, 6)
    return M

# ---------- gang ----------
def tenda():
    """tenda hajatan sepanjang 6 m. Tepi kain di y = 2,75, puncak 4,3"""
    M = Model(); W = LEBAR['tenda']; A = ('_#f2ede0', '_#2f63a8'); y = lambda u: 3.15 + 1.1 * (1 - abs(2 * u - 1)) ** .85
    for s in (-1, 1):
        for z in (-2.95, 0, 2.95): tabung(M, (s * (W - .12), 0, z), (s * (W - .12), 3.2, z), .04, KROM, 8); balok(M, (s * (W - .12), .04, z), (.24, .06, .24), GELAP, 0)
        kain(M, lambda u, v, s=s: (s * (W - .06 + .03 * math.sin(u * 40)), 3.2 - .42 * v * (.72 + .28 * abs(math.sin(u * pi * 8))), -3 + 6 * u), 32, 1, '_#d9b04a')
    for k in range(8):
        a, b = -3 + k * .75, -3 + (k + 1) * .75; kain(M, lambda u, v, a=a, b=b: (-W + 2 * W * u, y(u) - .07 * math.sin(pi * v), a + (b - a) * v), 14, 3, A[k % 2])
    for z in (-3, 3):
        kain(M, lambda u, v, z=z: (-W + 2 * W * u, y(u) - v * (.35 + .16 * abs(math.sin(u * pi * 9))), z * (1 + .004 * math.sin(u * 60))), 54, 1, '_#d9b04a'); tabung(M, (-W, 3.18, z * .98), (W, 3.18, z * .98), .03, KROM, 6)
    for z in (-1.5, 1.5):
        kain(M, lambda u, v, z=z: (-W + .25 + (2 * W - .5) * u, y(u) - .14 - (.1 + .45 * (1 - abs(2 * u - 1))) * (1 - abs(2 * ((u * 4) % 1) - 1) ** 1.6), z - .55 + 1.1 * v), 40, 1, '_#f6e9ee'); tabung(M, (0, 4.2, z), (0, 3.45, z), .015, '#d9b04a', 4); bola(M, (0, 3.35, z), .16, HANGAT, 10, 7)
    for x in np.linspace(-W + .5, W - .5, 9): bola(M, (x, 3.12, 3.02), .05, HANGAT, 6, 5)
    return M
def kursi():
    """deret kursi plastik sepanjang 5 m, lebar 0,5 m"""
    M = Model()
    for k in range(8):
        z = -2.3 + k * .66; m = (MERAH, '#2f8a55')[k % 2]; balok(M, (0, .44, z), (.42, .04, .42), m, .01); balok(M, (.2, .7, z), (.04, .46, .4), m, .015, (0, 0, -.12)); [balok(M, (a * .17, .22, z + b * .17), (.035, .44, .035), m, 0) for a in (-1, 1) for b in (-1, 1)]
    return M
def gapura():
    """gapura kampung. Bawah balok y = 4, papan nama di z = 0,36 setinggi 4,35 sampai 5,25"""
    M = Model(); W = LEBAR['gapura']
    for s in (-1, 1):
        x = s * (W - .45); balok(M, (x, .3, 0), (.9, .6, .9), '#8a8d88', .03); balok(M, (x, 2.3, 0), (.68, 3.6, .68), PUTIH, .03); [balok(M, (x, .75 + k * .8, 0), (.72, .28, .72), MERAH, .01) for k in range(5)]
        balok(M, (x, 4.15, 0), (.92, .2, .92), '#d9b04a', .03); balok(M, (x, 4.8, 0), (.74, 1.2, .7), PUTIH, .03); balok(M, (x, 5.45, 0), (.92, .14, .9), '#d9b04a', .03); prisma(M, [(x - .4, 5.5), (x + .4, 5.5), (x + .12, 6), (x - .12, 6)], -.32, .32, MERAH); bola(M, (x, 6.12, 0), .17, '~#e6bd4a', 10, 7); bola(M, (x, 3.45, .5), .13, HANGAT, 8, 6)
        tabung(M, (x + s * .1, 5.9, -.2), (x + s * .75, 7.1, -.2), .025, KROM, 5); kain(M, lambda u, v, x=x, s=s: (x + s * (.7 - .0 * v) - s * .75 * u, 7.02 - .24 * v - .5 * u * .4 + .05 * math.sin(u * 7), -.2 + .07 * math.sin(u * 8)), 6, 1, '_#d0301f'); kain(M, lambda u, v, x=x, s=s: (x + s * .58 - s * .75 * u, 6.78 - .24 * v - .2 * u + .05 * math.sin(u * 7), -.2 + .07 * math.sin(u * 8)), 6, 1, '_#f4f2ec')
    balok(M, (0, 4.8, 0), (2 * W - 1.5, 1.25, .5), '#a02c1e', .04); balok(M, (0, 4.8, 0), (2 * W - 1.8, .98, .66), '#efe9d8', .02)
    P = [(-W + 1, 5.42)] + [(x, 5.42 + .75 * math.cos(x / (W - 1) * TB) ** .8) for x in np.linspace(-W + 1, W - 1, 15)[1:-1]] + [(W - 1, 5.42)]; prisma(M, P, -.2, .2, '#d9b04a'); prisma(M, [(x * .86, 5.42 + (y - 5.42) * .74) for x, y in P], -.24, .24, MERAH); return M
def gerobak():
    """gerobak dorong 0,9 x 2,1 x 1,9 m"""
    M = Model(); r = random.Random(7); balok(M, (0, .72, 0), (.8, .62, 1.7), '#2f7f9a', .02); balok(M, (0, .42, 0), (.84, .06, 1.74), KAYU, .01); balok(M, (0, 1.05, 0), (.86, .05, 1.8), '#dfe3e0', .01); balok(M, (.06, 1.36, .25), (.62, .56, 1.1), KACA, .02)
    for a in (-.38, .38):
        for z in (-.84, .84): balok(M, (a, 1.5, z), (.04, .95, .04), KAYU, 0)
    balok(M, (0, 2, 0), (1.02, .06, 1.98), '#d2762a', .01, (0, 0, .07)); [balok(M, (s * .5, 1.88, 0), (.02, .2, 1.96), '_#f0ead6', 0) for s in (-1, 1)]
    for s in (-1, 1): roda(M, s * .47, .33, .3, .33, .04, BESI)
    for z in (-.95,): tabung(M, (-.32, .82, z + .1), (-.32, .9, z - .3), .025, KAYU, 6); tabung(M, (.32, .82, z + .1), (.32, .9, z - .3), .025, KAYU, 6); tabung(M, (-.34, .9, z - .28), (.34, .9, z - .28), .025, KAYU, 6)
    putar(M, [(.2, 0), (.24, .1), (.22, .2), (.05, .22)], KROM, (0, 1.08, -.55), n=14); [putar(M, [(.035, 0), (.035, .14), (.015, .2)], r.choice(['#7a2a18', '#c8a23a', '#2f5f2a']), (-.32, 1.08, -.2 + k * .12), n=6) for k in range(3)]; tabung(M, (0, 1.96, -.4), (0, 1.8, -.4), .01, GELAP, 4); bola(M, (0, 1.75, -.4), .075, HANGAT, 8, 6); return M
def bangku():
    M = Model(); [putar(M, [(.16, 0), (.13, .4), (.17, .43), (.02, .44)], m, (x, 0, z), n=9) for x, z, m in ((0, -.5, MERAH), (.1, .1, '#2f6f9a'), (-.05, .7, MERAH))]; return M
def pasir():
    M = gundukan(None, 1.15, .95, 1.5, '#a9925f'); r = random.Random(3)
    for i in range(5):
        for j in range(6 - (i > 3)):
            for k in range(3): balok(M, (-.42 + k * .42, .07 + i * .13, 1.9 + j * .16), (.39, .115, .14), r.choice(['#a8502f', '#b55a36', '#97452a']), 0)
    balok(M, (.3, .32, -1.7), (.7, .5, .5), '#c9c5b4', .06); balok(M, (.28, .7, -1.7), (.66, .26, .46), '#b9b5a4', .07); return M
def molen():
    M = Model(); putar(M, [(.02, -.62), (.3, -.6), (.46, -.25), (.48, .1), (.3, .55), (.27, .57), (.42, .1)], '#d2622a', (0, 1.02, 0), (.75, 0, 0), 18)
    for s in (-1, 1): selang(M, [(s * .55, .1, .6), (s * .55, 1, 0), (s * .55, .1, -.6)], [(.035, .035)] * 3, BESI, 6, 2); roda(M, s * .6, .24, .55, .24, .05, BESI)
    tabung(M, (-.55, 1, 0), (.55, 1, 0), .04, BESI, 6); balok(M, (.55, .6, -.35), (.34, .4, .45), '#2f6f9a', .03); putar(M, [(.2, 0), (.24, .3), (.25, .32)], '#30373a', (-.15, 0, -1), n=12); return M
def steger():
    """perancah bambu 1,3 x 6,4 x 4,6 m"""
    M = Model(); r = random.Random(8); X, Z = (-.6, .6), (-2.2, -.75, .75, 2.2); j = lambda: r.uniform(-.05, .05)
    for x in X:
        for z in Z: tabung(M, (x + j(), 0, z + j()), (x + j(), 6.2 + r.uniform(0, .4), z + j()), .045, BAMBU, 6)
        for y in (1.7, 3.4, 5.1): tabung(M, (x, y + j(), -2.5), (x, y + j(), 2.5), .04, '#a88a4e', 6)
        tabung(M, (x, .2, -2.2), (x, 3.4, .75), .035, BAMBU, 5); tabung(M, (x, 3.4, 2.2), (x, 5.9, -.75), .035, BAMBU, 5)
    for y in (1.7, 3.4, 5.1):
        for z in Z: tabung(M, (-.75, y + .06, z), (.75, y + .06, z), .038, BAMBU, 5)
        for k in range(3): balok(M, (-.36 + k * .36, y + .13, j() * 3), (.3, .04, 4.4), r.choice([KAYU, '#7d5f3b', '#94754c']), 0)
    kain(M, lambda u, v: (.66 + .05 * math.sin(u * 14), 3.5 + 2.6 * v, -2.3 + 4.6 * u), 12, 3, '_' + TERPAL); balok(M, (0, 3.72, 1.2), (.4, .4, .4), '#30373a', .03); balok(M, (.1, 5.42, -1), (.5, .4, .7), '#c9c5b4', .05); return M

MODEL = {f.__name__: f for f in (pilar, pilar_muda, gelagar, portal, gelagar_rel, mcb, kerucut, barikade, ekskavator, gundukan, pipa, menara_lampu, crane, balok_gantung, rambu, tiang_listrik, tiang_spanduk, warung, tenda, kursi, gapura, gerobak, bangku, pasir, molen, steger)}
MODEL.update({n + '_jauh': MODEL[n] for n in list(MODEL) if n not in ('mcb', 'kerucut', 'kursi', 'bangku', 'barikade', 'gelagar', 'gelagar_rel', 'tenda')})
if __name__ == '__main__': bentuk.utama(MODEL, 'rintangan.glb', KODE)
