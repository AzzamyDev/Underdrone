"""Membuat public/3d/bangunan.glb: garasi, SPKLU, dan isi ruang garasi menu, dimodelkan di Blender 5.

    blender -b -P tools/bangunan.py                              buat ulang public/3d/bangunan.glb
    blender -b -P tools/bangunan.py -- gambar <folder> garasi    pratinjau, GLB tidak ditulis

Sumbu setempat: x ke samping, y ke atas, depan (menghadap jalan) di -z, titik nol = letak POI. Dinding, tiang, dan atap harus
sama dengan solidB() di bagian "garasi dan SPKLU" public/index.html, karena tabrakannya memakai kotak itu. Benda lain hanya
hiasan, jadi letakkan menempel di dinding atau di luar jalur terbang. Jenis permukaan disimpan di alpha seperti kendaraan. """
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bentuk
from bentuk import *

WARNA.update({'cat': ('#e9ebec', .3, 0), 'logam': ('#ffffff', .6, 0), 'kilap': ('#ffffff', .08, 0), 'nyala': ('#ffffff', .5, 0)})
KODE = {'cat': 255, 'logam': 170, 'kilap': 85, 'nyala': 0}; TUMPUL[0] = .05
_celah = bentuk.celah; bentuk.celah = lambda me, w: _celah(me, w, 26, 1.5)
LIME, CYAN, ORG, PUTIH = '!#d6ff3f', '!#38e8ff', '!#ff7a2f', '!#f2fff6'
BETON, BESI, GELAP, KACA, KROM = '#8d918c', '#5a6568', '#1d2527', '~#18262c', '~#aab4b8'
TB = pi / 2

def tabung(M, a, b, r, m, n=8): selang(M, [a, b], [(r, r)] * 2, m, n, 2)
def gelombang(M, x0, x1, y0, y1, z, m, arah='x', d=.035, jarak=.34):
    """lembaran seng bergelombang: papan tipis dengan rusuk tegak"""
    n = max(1, int((x1 - x0) / jarak)); k = lambda c, s: (c, s) if arah == 'x' else ((c[2], c[1], c[0]), (s[2], s[1], s[0])); c, s = k(((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0, y1 - y0, .05)); balok(M, c, s, m, 0)
    for i in range(n): c, s = k((x0 + (i + .5) * (x1 - x0) / n, (y0 + y1) / 2, z), (.1, y1 - y0, .05 + d * 2)); balok(M, c, s, m, 0)
def ban(M, x, y, z, r=.42, t=.13, tegak=False):
    putar(M, [(r * .62, -t * .8), (r * .85, -t), (r, -t * .55), (r, t * .55), (r * .85, t), (r * .62, t * .8)], '#14181a', (x, y, z), (0, 0, TB) if tegak else (0, 0, 0), 16, True)
def drum(M, x, z, m, y=0): putar(M, [(.3, 0), (.32, .02), (.32, .3), (.335, .32), (.32, .34), (.32, .62), (.335, .64), (.32, .66), (.32, .94), (.3, .96)], m, (x, y, z), n=16)
def rakBarang(M, x, z, w, h, r, dalam=.5, rot=0, lantai=4):
    c, s = math.cos(rot), math.sin(rot); P = lambda a, b: (x + a * c - b * s, z + a * s + b * c)
    for a in (-w / 2, w / 2):
        for b in (-dalam / 2, dalam / 2): p = P(a, b); balok(M, (p[0], h / 2, p[1]), (.06, h, .06), '#3d484b', 0)
    for k in range(lantai):
        y = .18 + k * (h - .3) / (lantai - 1); balok(M, (x, y, z), (w, .05, dalam), '#6f7b7d', .01, (0, -rot, 0)); a = -w / 2 + .2
        while a < w / 2 - .25 and k < lantai - 0:
            b = r.uniform(.22, .48); t = r.uniform(.2, .46); q = P(a + b / 2, 0); j = r.random()
            if j < .75: balok(M, (q[0], y + .03 + t / 2, q[1]), (b, t, dalam * .72), r.choice(['#a5452e', '#b8862a', '#2f6f7a', '#3f5f86', '#5a6a5c', '#8a8f8c', '#c9b48a']), .012, (0, -rot, 0))
            elif j < .92: putar(M, [(b * .38, 0), (b * .4, t * .9), (b * .3, t)], r.choice(['#c8452e', '#d9a021', '#38586a']), (q[0], y + .03, q[1]), n=10)
            a += b + .06
def pad(M, z, R, nyala, tanda='#c9d0cc'):
    """pad mendarat rata dengan tanah: cincin, garis putus, dan lampu tepi"""
    putar(M, [(R - .32, .015), (R - .3, .035), (R - .06, .035), (R, .012)], tanda, (0, 0, z), n=48, tutup=True)
    for k in range(16):
        a = 2 * pi * (k + .5) / 16
        if k % 2: balok(M, (math.cos(a) * (R + .2), .03, z + math.sin(a) * (R + .2)), (.2, .05, .2), nyala, .015, (0, -a, 0))
        balok(M, (math.cos(a) * (R - .75), .02, z + math.sin(a) * (R - .75)), (.09, .02, .62), tanda, 0, (0, -a, 0))
    for s in (-1, 1): balok(M, (s * .55, .02, z), (.2, .02, 1.7), tanda, 0)
    balok(M, (0, .02, z), (.95, .02, .2), tanda, 0)
def panelSurya(M, x, y, z, w=1.7, d=1.05, miring=.16):
    balok(M, (x, y + .12, z), (w, .05, d), '#aeb6b8', .01, (miring, 0, 0)); balok(M, (x, y + .15, z), (w - .08, .03, d - .08), '~#16273f', 0, (miring, 0, 0))
    for k in range(1, 4): balok(M, (x - w / 2 + k * w / 4, y + .168, z), (.015, .006, d - .1), '#8fa0aa', 0, (miring, 0, 0))

def garasi():
    M = Model(); r = random.Random(4)
    # dinding: bingkai baja, seng bergelombang di luar, panel di dalam
    balok(M, (0, 3.45, 10.05), (19.6, 6.9, 1.7), '#2e3a3c', .05); gelombang(M, -9.9, 9.9, .5, 6.8, 10.96, '#3f5154')
    for s in (-1, 1):
        balok(M, (s * 9.6, 3.45, 5), (.62, 6.9, 9.9), '#334144', .04); gelombang(M, .2, 9.8, .5, 6.8, s * 9.96, '#46595c', 'z')
        for z in (.3, 3.4, 6.6, 9.8): balok(M, (s * 9.98, 3.5, z), (.2, 7, .24), BESI, .03); balok(M, (s * 9.22, 3.5, z), (.14, 6.9, .22), BESI, .02)
        balok(M, (s * 9.6, .25, 5), (.86, .5, 10), BETON, .04); balok(M, (s * 9.6, 3.5, -.12), (.95, 7, .34), '#222b2d', .05); balok(M, (s * 9.6, 3.6, -.31), (.14, 6, .05), LIME, .01)
        for y in (1.5, 4.9): balok(M, (s * 9.6, y, -.32), (.6, .1, .05), LIME, .01)
        balok(M, (s * 10.1, 5.9, 5), (.3, .5, 1.1), '#c9d0cc', .04); [balok(M, (s * 10.26, 5.75 + k * .1, 5), (.02, .04, .9), GELAP, 0) for k in range(4)]
    # atap dan muka
    balok(M, (0, 7.3, 5), (20.5, .74, 11.3), '#26322f', .08); balok(M, (0, 7.3, -.8), (20.5, 1.2, .3), '#161e1f', .05); balok(M, (0, 7.82, -.97), (20.2, .1, .06), LIME, .01); balok(M, (0, 6.76, -.97), (20.2, .1, .06), LIME, .01)
    for k in range(-4, 5): balok(M, (k * 2.2, 7.3, -.97), (.06, .9, .04), '#38474a', 0)
    for z in (1.4, 4.2, 7): balok(M, (0, 6.72, z), (19, .3, .22), BESI, .02); [selang(M, [(x, 6.6, z), (x + 1.2, 6.86, z)], [(.03, .03)] * 2, BESI, 5) for x in range(-9, 9, 3)]
    for x in (-6.5, -2.2, 2.2, 6.5): [panelSurya(M, x, 7.68, z, 3.6, 1.8) for z in (2.6, 5.4)]
    balok(M, (7.4, 7.98, 8.6), (1.9, .7, 1.4), '#b4bab8', .05); putar(M, [(.5, 0), (.52, .06), (.42, .08)], GELAP, (7.4, 8.32, 8.6), n=16); balok(M, (-7.2, 7.95, 8.8), (1.2, .6, 1.2), '#7d8784', .05)
    # pintu gulung terbuka
    putar(M, [(.36, -9), (.36, 9)], '#8b979a', (0, 6.35, .05), (0, 0, TB), 14); [balok(M, (0, 5.95 - k * .16, -.12), (17.9, .13, .07), '#9aa5a8' if k % 2 else '#87939a', .01) for k in range(4)]; balok(M, (0, 5.3, -.12), (17.9, .1, .12), '#d9a021', .01)
    # isi bengkel, semua menempel di dinding belakang dan samping
    for x in (-7.4, -4.4): rakBarang(M, x, 8.85, 2.6, 3.1, r)
    balok(M, (0, 2.6, 9.14), (5, 2.7, .08), '#3a4a4d', .02); balok(M, (0, .95, 8.75), (5, .1, .9), '#8a6a44', .02); [balok(M, (x, .46, 8.75), (.1, .92, .8), BESI, .01) for x in (-2.4, 0, 2.4)]
    for k in range(13): x = -2.2 + k * .36; L = .28 + .3 * r.random(); balok(M, (x, 2.9 - L / 2, 9.07), (.06, L, .05), r.choice([KROM, '#c8452e', '#d9a021']), .01); balok(M, (x, 2.93, 9.07), (.13, .09, .06), KROM, .01)
    balok(M, (-1.2, 1.2, 8.8), (.5, .4, .3), '#c8452e', .03); balok(M, (.9, 1.32, 8.85), (.8, .55, .06), '#14181a', .02); balok(M, (.9, 1.34, 8.81), (.72, .44, .02), CYAN, .005); balok(M, (0, 4.25, 9.1), (5, .09, .12), PUTIH, .01)
    for k in range(4): balok(M, (4.3, .28 + k * .42, 8.8), (1.1, .38, .7), '#b8321f', .02); balok(M, (4.3, .28 + k * .42, 8.43), (.8, .05, .04), KROM, .01)
    for i, (x, n) in enumerate(((6.1, 5), (7.1, 4), (8.1, 5))): [ban(M, x, .14 + k * .27, 8.75) for k in range(n)]
    for x, z, m in ((-8.7, 6.7, '#2f6f7a'), (-8.7, 5.9, '#c8452e'), (8.7, 6.2, '#d9a021')): drum(M, x, z, m)
    putar(M, [(.26, 0), (.28, .05), (.28, 1.25), (.2, 1.38), (.06, 1.42), (.06, 1.52)], '#c8452e', (8.8, 0, 4.9), n=12); balok(M, (-9.1, 2.2, 3.5), (.12, 1.4, 1.1), '#d9d2b4', .02); balok(M, (-9.02, 2.5, 3.5), (.03, .5, .9), ORG, .005)
    for x in (-5, 0, 5):
        for z in (2.8, 5.8): balok(M, (x, 6.42, z), (2.6, .1, .34), '#222b2d', .02); balok(M, (x, 6.36, z), (2.4, .05, .22), PUTIH, .01)
    for s in (-1, 1): selang(M, [(s * 9.1, 5.6, .8), (s * 9.1, 5.6, 9)], [(.06, .06)] * 2, '#c9772a', 8, 2); selang(M, [(s * 9.1, 5.35, .8), (s * 9.1, 5.35, 9)], [(.04, .04)] * 2, KROM, 8, 2)
    # halaman: pad mendarat, garis masuk
    pad(M, -6.6, 3.1, LIME)
    for s in (-1, 1):
        for k in range(6): balok(M, (s * 9.4, .02, -1.6 - k * 1.7), (.16, .02, 1), '#d9a021', 0)
        putar(M, [(.13, 0), (.13, .7), (.09, .78)], '#d9a021', (s * 10.4, 0, -1.4), n=10); putar(M, [(.134, .4), (.134, .55)], GELAP, (s * 10.4, 0, -1.4), n=10)
    return M

def spklu():
    M = Model()
    # kanopi melengkung dengan lampu bawah dan panel surya
    balok(M, (0, 6.3, 4), (16.9, .5, 10.1), '#e6efec', .16, seg=3); balok(M, (0, 6.3, -1.03), (16.6, .3, .12), CYAN, .03); balok(M, (0, 6.3, 9.05), (16.6, .1, .06), CYAN, .02)
    for s in (-1, 1):
        balok(M, (s * 8.44, 6.3, 4), (.06, .1, 9.6), CYAN, .02); selang(M, [(s * 7, 0, 6), (s * 7, 4.4, 6), (s * 6.9, 5.4, 5.8), (s * 6.4, 6.1, 5.2)], [(.36, .36), (.3, .3), (.34, .3), (.6, .4)], '#d5dfdc', 12, 3, 10); putar(M, [(.62, 0), (.6, .16), (.42, .26)], BETON, (s * 7, 0, 6), n=20); balok(M, (s * 7, 2.6, 5.64), (.08, 3.4, .04), CYAN, .01)
        for z in (.8, 3.6, 6.4): balok(M, (s * 3.6, 6.03, z), (3.4, .05, .5), PUTIH, .01); balok(M, (s * 3.6, 6.05, z), (3.7, .05, .8), '#aab6b4', .01)
        # pilar pengisi berlayar
        x = s * 3.6; balok(M, (x, .12, 7), (1.9, .24, 1.5), BETON, .05); balok(M, (x, 1.42, 7), (1.3, 2.5, .8), '#eef5f2', .14, seg=3); balok(M, (x, 1.42, 7), (1.36, 2.1, .5), '#24464d', .1, seg=2); balok(M, (x, 1.95, 6.575), (.94, .72, .06), '#0d1417', .04); balok(M, (x, 1.98, 6.54), (.82, .56, .02), CYAN, .01)
        balok(M, (x, 1.36, 6.58), (.94, .1, .04), CYAN, .015); M.tambah([(x + a * .16, .98 + b * .16, 6.578) for a, b in ((.35, 1.3), (-.75, -.12), (-.05, -.12), (-.35, -1.3), (.75, .12), (.05, .12))], [(0, 1, 2), (3, 4, 5), (0, 2, 5), (3, 5, 2)], LIME)
        for d in (-1, 1): balok(M, (x + d * .72, 1.5, 6.85), (.12, .34, .2), GELAP, .04); selang(M, [(x + d * .74, 1.42, 6.8), (x + d * .95, .8, 6.55), (x + d * .9, .36, 6.6), (x + d * .72, .55, 6.9)], [(.035, .035)] * 4, '#14181a', 8, 2, 10); balok(M, (x + d * .74, 1.62, 6.72), (.09, .24, .12), '#c8d4d0', .03)
        putar(M, [(.12, 0), (.12, .8), (.08, .88)], '#e6efec', (s * 5.6, 0, 6.6), n=10); putar(M, [(.124, .5), (.124, .62)], CYAN, (s * 5.6, 0, 6.6), n=10)
        for k in range(5): balok(M, (s * 9.4, .02, -1.8 - k * 2), (.16, .02, 1.2), '#c9d0cc', 0)
    for x in (-6.3, -2.1, 2.1, 6.3): [panelSurya(M, x, 6.5, z, 3.5, 2.1, .1) for z in (1.4, 4.2, 7)]
    balok(M, (0, 1.2, 8.9), (4.4, 2.3, .16), KACA, .03); balok(M, (0, 2.42, 8.9), (4.6, .1, .22), '#d5dfdc', .02); balok(M, (0, .5, 8.45), (3.6, .1, .5), '#a97b4c', .02); [balok(M, (x, .24, 8.45), (.1, .48, .4), BESI, .01) for x in (-1.5, 1.5)]
    pad(M, 1.4, 2.7, CYAN); return M

def ruang():
    """isi ruang garasi menu: setengah lebar 11, tinggi 7. Drone melayang di tengah pada y = 1,45"""
    M = Model(); r = random.Random(12); A = 11
    putar(M, [(.01, .2), (2.15, .2), (2.3, .17), (2.36, .1), (2.4, 0)], '#2a3436', n=64); putar(M, [(2.02, .202), (2.03, .215), (2.12, .215), (2.13, .202)], LIME, n=64, tutup=True); putar(M, [(1.1, .202), (1.1, .21), (1.14, .21), (1.14, .202)], '#5a6568', n=48, tutup=True)
    for k in range(24): a = 2 * pi * k / 24; balok(M, (math.cos(a) * 2.75, .02, math.sin(a) * 2.75), (.12, .03, .4), '#d9a021' if k % 2 else '#1a2224', 0, (0, -a, 0))
    # langit-langit: balok baja, pipa, lampu gantung
    for k in range(-2, 3): balok(M, (k * 4, 6.75, 0), (.24, .4, 21.6), '#26343a', .02); balok(M, (0, 6.5, k * 4), (21.6, .14, .14), '#2c3b41', .01)
    for x in (-5, 0, 5):
        for z in (-4.5, 3.5): balok(M, (x, 6.02, z), (.42, .1, 4.3), '#1a2427', .03); balok(M, (x, 5.95, z), (.22, .05, 4), PUTIH, .01); [tabung(M, (x, 6.05, z + d), (x, 6.6, z + d), .015, KROM, 5) for d in (-1.6, 1.6)]
    for z, m, t in ((-10.3, '#c9772a', .1), (-9.95, KROM, .06)): selang(M, [(-10.8, 6.2, z), (10.8, 6.2, z)], [(t, t)] * 2, m, 8, 2)
    # pintu gulung di kiri belakang
    for k in range(16): balok(M, (-4.6, .15 + k * .26, -A + .14), (6, .22, .1), '#50646a' if k % 2 else '#455860', .02)
    for s in (-1, 1): balok(M, (-4.6 + s * 3.15, 2.2, -A + .2), (.24, 4.5, .3), '#d9a021', .03); [balok(M, (-4.6 + s * 3.15, .4 + k * .8, -A + .36), (.25, .3, .02), '#1a2022', 0) for k in range(5)]
    balok(M, (-4.6, 4.5, -A + .3), (6.6, .5, .5), '#26343a', .05); balok(M, (-4.6, 4.5, -A + .57), (5.6, .08, .04), LIME, .01)
    for x in (2.6, 5.6, 8.6): rakBarang(M, x, -A + .62, 2.7, 3.9, r, .7, 0, 5)
    # meja kerja kanan dengan papan alat dan layar
    balok(M, (A - 1, 1, -3), (1.4, .12, 6), '#8a6a44', .03); [balok(M, (A - 1, .47, z), (1.2, .94, .14), '#37464a', .02) for z in (-5.8, -3, -.2)]; balok(M, (A - .16, 2.65, -3), (.1, 2.3, 5.8), '#33464b', .03)
    for k in range(20): z = -5.6 + k * .28; L = .25 + .4 * r.random(); balok(M, (A - .26, 3.45 - L / 2, z), (.05, L, .07), r.choice([KROM, KROM, '#c8452e', '#d9a021']), .01); balok(M, (A - .26, 3.5, z), (.06, .1, .15), KROM, .01)
    balok(M, (A - .75, 1.62, -1.4), (.08, .8, 1.3), '#12181a', .03, (0, .2, 0)); balok(M, (A - .8, 1.62, -1.41), (.02, .68, 1.18), CYAN, .005, (0, .2, 0)); balok(M, (A - .9, 1.3, -4.6), (.5, .46, .5), '#c8452e', .05); putar(M, [(.05, 0), (.05, .5), (.2, .56), (.2, .6)], KROM, (A - 1.2, 1.06, -3.4), n=12)
    for k in range(3): z = -4.9 + k * .8; putar(M, [(.02, 0), (.16, .02), (.16, .05), (.02, .07)], '#e0503c', (A - 1.1, 1.08, z + 1.8), n=12)
    # lemari alat kiri, tumpukan ban, drum, kompresor
    for i in range(2):
        z = 2.6 + i * 1.8; balok(M, (-A + .75, 1.12, z), (1.2, 2.1, 1.7), '#a82f1d', .05); [balok(M, (-A + 1.37, .34 + k * .4, z), (.03, .34, 1.5), '#c23a24', .015) for k in range(5)]; [balok(M, (-A + 1.41, .44 + k * .4, z), (.04, .05, 1.1), KROM, .01) for k in range(5)]
    balok(M, (-A + .75, 2.24, 3.5), (1.25, .1, 3.6), '#2a3436', .02)
    for x, z, n in ((-9.4, -6.2, 5), (-9.2, -4.8, 4), (9.4, 6.4, 5), (8.2, 7.3, 3)): [ban(M, x, .17 + k * .34, z, .6, .165) for k in range(n)]
    for x, z, m in ((9.8, 4.2, '#2f6f7a'), (9.9, 3.3, '#d9a021'), (-9.9, .4, '#4f6a3f')): drum(M, x, z, m)
    putar(M, [(.05, -1), (.42, -.92), (.46, -.7), (.46, .7), (.42, .92), (.05, 1)], '#2f6f9a', (-9.6, .75, 7.4), (TB, 0, 0), 18); balok(M, (-9.6, 1.42, 7.4), (.5, .45, .9), '#26343a', .06); [balok(M, (-9.6, .15, 7.4 + d), (.7, .3, .1), GELAP, .02) for d in (-.6, .6)]
    # rangka drone setengah jadi di dinding belakang kamera, poster, garis neon keliling
    for s in (-1, 1): balok(M, (s * (A - .1), 4.35, 0), (.08, .1, 20), ORG if s > 0 else CYAN, .02); balok(M, (0, 4.35, s * (A - .1)), (20, .1, .08), CYAN if s > 0 else LIME, .02); balok(M, (s * (A - .12), .16, 0), (.12, .32, 21.6), '#1a2427', .02); balok(M, (0, .16, s * (A - .12)), (21.6, .32, .12), '#1a2427', .02)
    for x in (-6, 0, 6): balok(M, (x, 2.4, A - .2), (3.6, 3, .12), '#2c3b41', .04); balok(M, (x, 2.4, A - .28), (3.2, 2.6, .04), '#1a2427', .02); selang(M, [(x - .9, 1.7, A - .36), (x + .9, 3.1, A - .36)], [(.07, .04)] * 2, '#5a6568', 6); selang(M, [(x + .9, 1.7, A - .36), (x - .9, 3.1, A - .36)], [(.07, .04)] * 2, '#5a6568', 6); [putar(M, [(.34, -.03), (.38, 0), (.34, .03)], '#d9a021', (x + a * .9, 2.4 + b * .7, A - .38), (TB, 0, 0), 18, True) for a in (-1, 1) for b in (-1, 1)]
    return M

MODEL = {'garasi': garasi, 'spklu': spklu, 'ruang': ruang}
if __name__ == '__main__': bentuk.utama(MODEL, 'bangunan.glb', KODE)
