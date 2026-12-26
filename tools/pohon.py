"""Membuat public/3d/pohon.glb: pohon tepi jalan dan taman Jakarta, dimodelkan di Blender 5.

    blender -b -P tools/pohon.py                                   buat ulang public/3d/pohon.glb
    blender -b -P tools/pohon.py -- gambar <folder> trembesi_0     pratinjau (daun tampil sebagai kartu utuh), GLB tidak ditulis

Tiap jenis punya tiga tingkat: _0 dekat, _1 sedang, _2 jauh. Tajuknya kumpulan kartu yang memakai gambar daun `daunT` di
public/index.html, jadi uv di sini mengikuti letak daun dan kayu pada gambar itu. Arah permukaan kartu dibuat membulat
mengikuti tajuk supaya cahayanya lembut, dan warnanya digelapkan ke arah dalam. """
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import bentuk
from bentuk import *

WARNA.update({'pohon': ('#ffffff', .9, 0)}); BERGAMBAR.add('pohon')
KAYU, DAUN = (.5, .045), (0, .112, 1, 1)   # titik kayu dan kotak daun di daunT

def polos(me, warna):
    A = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
    for l in me.loops: A.data[l.index].color = [*warna[l.vertex_index], 1]
bentuk.celah = polos

class Pohon(Model):
    def __init__(s, bibit): super().__init__(); s.N, s.r = {}, random.Random(bibit)
    def kayu(s, jalur, tebal, n=7, terang=1.0):
        c = '+#%02x%02x%02x' % tuple(int(255 * terang * k) for k in (.66, .68, .74)); selang(s, jalur, [(t, t) for t in tebal], c, n, 2); v, f, m, _ = s.P[-1]; s.P[-1] = (v, f, m, [KAYU] * len(v))
    def kartu(s, c, w, h, pusat, jari, putar=None, rebah=None, gelap=None):
        """satu kartu daun; pusat dan jari-jari tajuk menentukan arah cahaya dan gelapnya"""
        a = s.r.uniform(0, 2 * pi) if putar is None else putar; t = s.r.uniform(-.9, .9) if rebah is None else rebah
        X, Y = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a) * math.sin(t), math.cos(t), math.cos(a) * math.sin(t))); C = Vector(c); v = [C - X * w - Y * h, C + X * w - Y * h, C + X * w + Y * h, C - X * w + Y * h]
        d = (C - Vector(pusat)); q = min(1, d.length / jari); g = gelap or min(1, .5 + .34 * q + .2 * max(0, d.y) / jari); g = round(g * 16) / 16; k = int(255 * min(1, g))
        s.tambah(v, [(0, 1, 2, 3)], '+#%02x%02x%02x' % (k, k, k), [(DAUN[0], DAUN[1]), (DAUN[2], DAUN[1]), (DAUN[2], DAUN[3]), (DAUN[0], DAUN[3])]); s.N[len(s.P) - 1] = [((p - Vector(pusat)).normalized() * .8 + Vector((0, .55, 0))).normalized() for p in v]
    def gumpal(s, G, n, w, pusat, jari):
        """n kartu tersebar di permukaan tiap gumpalan G = [(x, y, z, jari-jari)]"""
        for x, y, z, r in G:
            for k in range(n): a = k * 2.39996 + s.r.random() * .5; u = 1 - 2 * (k + .5) / n; q = math.sqrt(1 - u * u); e = r * s.r.uniform(.62, .95); L = w * s.r.uniform(.8, 1.2); s.kartu((x + math.cos(a) * q * e, y + u * e * .72, z + math.sin(a) * q * e), L, L * .74, pusat, jari)

def lebar(bibit, tingkat, T, R, cabang, gumpalan, pangkal=.24):
    """pohon bertajuk lebar: batang, cabang ke tiap gumpalan, lalu daun. T = tinggi cabang pertama, R = jari-jari tajuk"""
    M = Pohon(bibit); r = random.Random(bibit); G = [(math.cos(a) * d * R, y, math.sin(a) * d * R, q) for a, d, y, q in gumpalan]; P = (0, sum(g[1] for g in G) / len(G) - .5, 0); J = R + .9
    if tingkat == 2: [M.kartu((0, P[1] + .45, 0), J * .98, (max(g[1] + g[3] for g in G) - min(g[1] - g[3] for g in G)) * .56, P, J, k * pi / 2, 0, .8) for k in (0, 1)]; M.kayu([(0, 0, 0), (0, T + .8, 0)], [.2, .14], 3); return M
    b = r.uniform(-.12, .12); n = 8 if tingkat == 0 else 5; M.kayu([(0, -.05, 0), (.02, .25, .01), (b * .5, T * .55, .03), (b, T, 0), (b, T + .5, 0)], [pangkal * 1.5, pangkal, pangkal * .82, pangkal * .74, pangkal * .4], n)
    for x, y, z, q in G if tingkat == 0 else G[:cabang]:
        t = T * r.uniform(.8, 1.02); m = (x * .45 + b, t + (y - t) * .62, z * .45); M.kayu([(b * .9, t - .1, 0), m, (x * .85, y - q * .1, z * .85)], [pangkal * .5, pangkal * .3, pangkal * .1], 5 if tingkat == 0 else 3, .92)
        if tingkat == 0:
            for k in range(2): a = r.uniform(0, 6.28); M.kayu([m, (m[0] + math.cos(a) * q * .75, y + q * .15, m[2] + math.sin(a) * q * .75)], [pangkal * .2, pangkal * .06], 4, .86)
    M.gumpal(G, 15 if tingkat == 0 else 4, .72 if tingkat == 0 else 1.22, P, J); return M

def trembesi(t): return lebar(3, t, 2.5, 2.55, 4, [(.3, .95, 4.3, 1.05), (1.35, .9, 4.5, 1.1), (2.4, 1, 4.25, 1.0), (3.5, .92, 4.55, 1.1), (4.6, .98, 4.3, 1.05), (5.6, .9, 4.5, 1.0), (.9, .35, 5.15, 1.2), (3.9, .38, 5.1, 1.2)], .3)
def angsana(t): return lebar(8, t, 2.4, 1.75, 3, [(.2, .8, 3.9, 1.0), (1.8, .85, 4.2, 1.05), (3.3, .8, 3.8, 1.0), (4.8, .85, 4.3, 1.0), (.9, .35, 5.3, 1.05), (3.9, .4, 5.0, 1.05), (2.4, .1, 6.1, .85)], .22)

def glodokan(t):
    """tiang ramping, daun menjuntai"""
    M = Pohon(5); P = lambda y: (0, y - .4, 0)
    if t == 2: [M.kartu((0, 4.1, 0), .95, 3.3, (0, 3.6, 0), 2.4, k * pi / 2, 0, .74) for k in (0, 1)]; M.kayu([(0, 0, 0), (0, 1.4, 0)], [.12, .1], 3); return M
    M.kayu([(0, -.05, 0), (0, .3, 0), (.03, 3.5, .02), (0, 7.1, 0)], [.2, .13, .1, .03], 7 if t == 0 else 4); n, k0 = (17, 5) if t == 0 else (8, 2)
    for i in range(n):
        y = 1.35 + 5.75 * i / (n - 1); R = (.62 - .4 * (i / (n - 1)) ** 1.6) * (1 if i else .8)
        for k in range(k0): a = i * 1.9 + k * 2 * pi / k0; L = (.5 if t == 0 else .86) * (.6 + R); M.kartu((math.cos(a) * R * .62, y, math.sin(a) * R * .62), L, L * (.95 if t == 0 else 1.05), P(y), 1.1, a + pi / 2, -.5)
    return M

def palem(t):
    """palem raja: batang mulus dan pelepah melengkung"""
    M = Pohon(9); H = 5.6
    if t == 2: [M.kartu((0, H + .35, 0), 2.0, 1.0, (0, H - .6, 0), 2, k * pi / 2, 0, .8) for k in (0, 1)]; M.kayu([(0, 0, 0), (0, H, 0)], [.17, .13], 3); return M
    M.kayu([(0, -.05, 0), (0, .2, 0), (.02, 1.6, 0), (.04, 3.6, .02), (0, H - .7, 0), (0, H, 0)], [.27, .2, .22, .17, .15, .08], 9 if t == 0 else 5, 1); n = 14 if t == 0 else 8; ruas = 5 if t == 0 else 2
    for i in range(n):
        a = i * 2.39996; naik = 1.05 - .95 * (i / n); L = 2.1 + .3 * M.r.random(); X, Z = math.cos(a), math.sin(a); kiri = (-Z, X); J = []
        for k in range(ruas + 1): u = k / ruas; J.append((X * L * u * (1 - .14 * u), H + naik * L * .55 * u - 1.35 * u * u * (1.2 - .35 * naik), Z * L * u * (1 - .14 * u)))
        for s in (-1, 1):  # dua sisi pelepah terlipat ke bawah
            v = []
            for k, p in enumerate(J): u = k / ruas; w = .46 * math.sin(pi * (.12 + .84 * u)) ** .7; v += [p, (p[0] + kiri[0] * s * w, p[1] - w * .42, p[2] + kiri[1] * s * w)]
            f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(ruas)]; g = min(255, int(255 * (.72 + .28 * naik))); M.tambah(v, f, '+#%02x%02x%02x' % (g, g, g), [(.16 + .68 * (k // 2) / ruas, .56 + s * .3 * (k % 2)) for k in range(len(v))]); M.N[len(M.P) - 1] = [(Vector((X * .3 + kiri[0] * s * .35, .85, Z * .3 + kiri[1] * s * .35))).normalized()] * len(v)
    return M

def bulat(o, M):
    """pasang arah permukaan buatan pada titik daun"""
    me = o.data; N = [None] * len(me.vertices); i = 0
    for k, (v, *_) in enumerate(M.P):
        for j in range(len(v)): N[i + j] = M.N[k][j] if k in M.N else None
        i += len(v)
    me.normals_split_custom_set([Vector(G2B(N[l.vertex_index])) if N[l.vertex_index] else n.vector.copy() for l, n in zip(me.loops, me.corner_normals)])

asli = bentuk.mesh
def mesh_(nama, M): o = asli(nama, M); bulat(o, M); return o
bentuk.mesh = mesh_
JENIS = {'trembesi': trembesi, 'angsana': angsana, 'glodokan': glodokan, 'palem': palem}
if __name__ == '__main__': bentuk.utama({f'{n}_{t}': (lambda f=f, t=t: f(t)) for n, f in JENIS.items() for t in range(3)}, 'pohon.glb')
