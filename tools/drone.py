"""Membuat public/3d/drone.glb: enam bodi drone beserta suku cadangnya, dimodelkan di Blender 5.

    blender -b -P tools/drone.py                     buat ulang public/3d/drone.glb
    blender -b -P tools/drone.py -- gambar <folder> capung motor2   pratinjau model itu saja, GLB tidak ditulis

Alat pemodelannya ada di tools/bentuk.py.
Bodi, motor, baling-baling, dan baterai adalah model terpisah karena suku cadang bisa diganti di garasi. mkDrone() di
public/index.html yang menyusunnya, jadi letak rotor dan baterai di sana harus sama dengan bodi di sini.
Nama bahan (bodi, kain, polos, karbon, kaca, neon, lampu, ekor, aksen, logam) diganti dengan bahan milik game.
Warna titik berisi bayangan celah (ambient occlusion), dikali warna bagian untuk bahan "logam". """
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from bentuk import *

WARNA.update({'bodi': ('#dfe6dc', .35, 0), 'karbon': ('#1e2327', .5, 0), 'kaca': ('#0a1116', .06, 0), 'neon': ('#d6ff3f', .5, 0), 'lampu': ('#ffffff', .4, 0),
         'ekor': ('#c01a12', .4, 0), 'aksen': ('#d6ff3f', .3, .6), 'kain': ('#dfe6dc', .9, 0), 'polos': ('#ffffff', .9, 0), 'logam': ('#ffffff', .35, .5)})
CAT.update({'perak': '#c4ccc8', 'kargo': '#d9a021', 'kabel': '#a8261c'})  # bahan "logam": warnanya ikut titik

# ---------- bagian yang dipakai beberapa drone ----------
def cincinNeon(M, r, y0, y1, pos, rot, n): putar(M, [(r, y0), (r + .009, y0 + .006), (r + .009, y1 - .006), (r, y1)], 'neon', pos, rot, n); v, f, m, uv = M.P[-1]; M.P[-1] = (v, f[:-2], m, uv)

def cincin(M, x, y, z, R0, tz, tebal=True, tx=-.1, bhn='karbon'):
    """rumah baling-baling: cincin tebal (duct) atau cincin tipis, dengan palang penyangga motor di tengah"""
    rot = (tx, 0, tz)
    if tebal:
        putar(M, [(R0 + .012, -.13), (R0 + .06, -.135), (R0 + .1, -.09), (R0 + .118, -.01), (R0 + .1, .07), (R0 + .06, .115), (R0 + .025, .115), (R0, .085), (R0 - .004, 0)], 'karbon', (x, y, z), rot, 36, True)
        cincinNeon(M, R0 + .114, -.03, .012, (x, y, z), rot, 36); ys, k, w = -.085, 5, .016
    else:
        putar(M, [(R0 + .008, -.05), (R0 + .04, -.05), (R0 + .058, -.01), (R0 + .046, .035), (R0 + .02, .045), (R0, .02)], bhn, (x, y, z), rot, 30, True)
        cincinNeon(M, R0 + .052, -.02, .006, (x, y, z), rot, 30); ys, k, w = -.055, 4, .018
    R = Matrix.Rotation(tx, 3, 'X') @ Matrix.Rotation(tz, 3, 'Z')
    for i in range(k): a = 2 * pi * i / k + .3; p = [R @ Vector((r * math.cos(a + g), ys + h, r * math.sin(a + g))) + Vector((x, y, z)) for r, g, h in ((.07, 0, 0), (R0 * .55, .1, -.006), (R0 + .02, .16, .01))]; selang(M, p, [(w * 1.5, .022), (w, .018), (w * 1.3, .024)], 'karbon', 6)
    putar(M, [(.03, -.05), (.1, -.05), (.122, -.02), (.122, .015), (.1, .03)], 'karbon', R @ Vector((0, ys - .01, 0)) + Vector((x, y, z)), rot, 20)

def dudukan(M, x, y, z, tx=-.1, r=.12):
    """dudukan motor terbuka di ujung lengan"""
    R = Matrix.Rotation(tx, 3, 'X'); at = lambda h: R @ Vector((0, h, 0)) + Vector((x, y, z))
    putar(M, [(r * .55, -.1), (r * .9, -.085), (r, -.05), (r, .02), (r * .93, .035)], 'karbon', at(-.125), (tx, 0, 0), 22); cincinNeon(M, r * .985, 0, .026, at(-.15), (tx, 0, 0), 22)

def corong(M, x, y, z, r, m='karbon', n=18, miring=0):
    """knalpot: tabung bercincin dengan inti menyala"""
    rot = (pi / 2 + miring, 0, 0); putar(M, [(r * .8, -.17), (r * .98, -.12), (r * .98, -.03), (r * 1.1, -.015), (r * 1.1, .05), (r * .9, .06), (r * .82, .04), (r * .72, -.06)], m, (x, y, z), rot, n); putar(M, [(r * .2, .0), (r * .78, -.012), (r * .78, -.02), (r * .2, -.03)], 'neon', (x, y, z), rot, n)

def mata(M, x, y, z, r, rot=0, dalam=.1):
    """lensa kamera menghadap depan"""
    q = (-pi / 2 + rot, 0, 0); putar(M, [(r * .85, -dalam), (r, -dalam * .8), (r, r * .18), (r * .93, r * .3), (r * .8, r * .3), (r * .7, r * .1)], 'perak', (x, y, z), q, 22); d = Matrix.Rotation(q[0], 3, 'X') @ Vector((0, r * .08, 0))
    putar(M, [(r * .78, 0), (r * .62, r * .16), (r * .36, r * .25), (.002, r * .28)], 'kaca', Vector((x, y, z)) + d, q, 20)

def baut(M, x, y, z, r=.016, m='perak'): putar(M, [(r, 0), (r, .008), (r * .7, .013)], m, (x, y, z), n=6)

def rumahBaterai(M, y, z, w=.24, l=.23):
    """bingkai rendah tempat baterai duduk"""
    for s in (-1, 1): balok(M, (s * w, y, z), (.03, .05, l * 2 + .03), 'karbon', .008); balok(M, (0, y - .008, z + s * l), (w * 2, .034, .03), 'karbon', .008); balok(M, (s * w, y + .02, z), (.036, .03, .12), 'perak', .006)

# ---------- enam drone ----------
def capung():
    """drone kamera: badan bulat halus, lengan ramping, rotor terbuka"""
    M = Model(); B = Badan([[-.8, .05, -.05, 0, .05], [-.76, .15, -.1, 0, .095], [-.64, .25, -.15, .01, .15], [-.4, .325, -.18, .025, .2], [-.05, .36, -.19, .04, .228], [.35, .33, -.172, .05, .222], [.66, .235, -.11, .05, .17], [.8, .14, -.05, .05, .115], [.84, .06, 0, .05, .08]])
    badan(M, B)
    tempel(M, B, -.7, -.16, lambda t: 90 - 46 * math.sin(pi * (.16 + .6 * t)) ** .8, lambda t: 90 + 46 * math.sin(pi * (.16 + .6 * t)) ** .8, 'kaca', .008, 12, 10)
    for z in (-.1, .56): sabuk(M, B, z)
    i = len(M.P)
    tempel(M, B, -.735, -.585, 18, 48, 'karbon', .004, 5, 5); tempel(M, B, -.72, -.605, 23, 42, 'lampu', .009, 4, 4); pita(M, B, -.5, .5, 6, .022); tempel(M, B, -.74, -.66, -30, -8, 'kaca', .008, 3, 3)
    for k in range(4): tempel(M, B, .585 + k * .035, .6 + k * .035, 34, 62, 'karbon', .003, 1, 5)
    for k in range(3): tempel(M, B, .1 + k * .07, .14 + k * .07, -40, -16, 'karbon', .003, 1, 4)
    for z, y0 in ((-.78, .05), (.78, .05)):
        s = 1 if z > 0 else -1; selang(M, [(.2, .04, s * .24), (.4, .045, s * .4), (.7, .06, s * .6), (.98, .07, z)], [(.115, .06), (.075, .046), (.055, .036), (.07, .03)], 'perak', 10, 2.8, 9); dudukan(M, .98, .22, z)
        selang(M, [(.44, .092, s * .43), (.7, .098, s * .6), (.86, .1, s * .701)], [(.012, .004)] * 3, 'neon', 6); selang(M, [(.98, .03, z), (.98, -.06, z)], [(.03, .03), (.02, .02)], 'karbon', 8, 2)
        putar(M, [(.118, -.02), (.128, -.012), (.128, .012), (.118, .02)], 'perak', (.98, .055, z), n=22)
        selang(M, [(.25, -.1, s * .36), (.33, -.2, s * .4), (.4, -.34, s * .44), (.425, -.47, s * .46)], [(.034, .03), (.024, .02), (.02, .017), (.02, .017)], 'karbon', 8, 2, 7)
    selang(M, [(.425, -.44, -.66), (.425, -.475, -.6), (.425, -.48, 0), (.425, -.475, .6), (.425, -.44, .66)], [(.02, .016)] * 5, 'karbon', 8, 2); selang(M, [(.425, -.488, -.5), (.425, -.488, .5)], [(.024, .014)] * 2, 'perak', 8)
    M.cermin(i)
    balok(M, (0, -.18, -.47), (.24, .05, .26), 'karbon', .02); balok(M, (0, -.225, -.47), (.15, .05, .15), 'perak', .012)
    for s in (-1, 1): balok(M, (s * .135, -.32, -.48), (.022, .2, .085), 'perak', .009)
    balok(M, (0, -.235, -.48), (.29, .025, .085), 'perak', .009); balok(M, (0, -.325, -.475), (.215, .165, .17), 'karbon', .045, seg=2); mata(M, 0, -.325, -.565, .07, 0, .03); bola(M, (.075, -.275, -.56), .012, 'ekor', 8, 5)
    balok(M, (0, .062, .836), (.2, .034, .03), 'ekor', .01); rumahBaterai(M, .225, .28); mata(M, 0, -.04, -.785, .035, 0, .02); return M

def walet():
    """bodi jalanan rendah seperti mobil modifikasi"""
    M = Model(); B = Badan([[-1.5, .04, -.075, -.052, -.03, 2.6, 3], [-1.44, .13, -.1, -.05, -.012, 2.8, 3], [-1.14, .275, -.135, -.03, .05, 3, 3.6], [-.8, .345, -.16, .01, .115, 3, 4], [-.4, .4, -.17, .045, .185, 2.9, 4], [.15, .45, -.17, .08, .24, 2.9, 4], [.65, .435, -.14, .11, .25, 3, 4], [.98, .37, -.08, .12, .225, 3.2, 4], [1.14, .315, -.03, .12, .195, 3.4, 4], [1.17, .29, 0, .12, .175, 3.4, 4]])
    badan(M, B, nz=32, na=32)
    K = Badan([[-.8, .05, .06, .09, .125, 2.4, 3], [-.62, .15, .07, .12, .19, 2.4, 3], [-.36, .215, .1, .15, .3, 2.5, 3], [-.02, .235, .12, .17, .375, 2.7, 3], [.3, .215, .14, .18, .365, 2.7, 3], [.62, .13, .16, .2, .28, 2.5, 3], [.72, .05, .18, .21, .245, 2.4, 3]]); badan(M, K, 'kaca', 18, 22)
    tempel(M, K, -.02, .36, 62, 118, 'bodi', .012, 8, 10); tempel(M, K, -.34, -.3, 20, 160, 'karbon', .006, 1, 14); tempel(M, K, .36, .4, 20, 160, 'karbon', .006, 1, 14)
    for z in (-.86, .7): sabuk(M, B, z, .012, -30, 210)
    tempel(M, B, -1.12, -.72, lambda t: 76 - 5 * t, lambda t: 104 + 5 * t, 'karbon', .022, 6, 5)  # saluran udara kap depan
    for k in range(3): tempel(M, B, -1.05 + k * .1, -1.01 + k * .1, 79, 101, 'perak', .03, 1, 3)
    i = len(M.P)
    tempel(M, B, -1.4, -1.13, lambda t: 24 + 10 * t, lambda t: 46 + 14 * t, 'karbon', .006, 6, 4); tempel(M, B, -1.375, -1.16, lambda t: 29 + 9 * t, lambda t: 38 + 12 * t, 'lampu', .013, 6, 3)
    sayap(M, [(0, -.115, -1.6, .5, .03), (.3, -.12, -1.5, .5, .03), (.52, -.13, -1.3, .4, .028), (.55, -.13, -1.24, .3, .02)], 'karbon', 8); balok(M, (.535, -.085, -1.13), (.018, .12, .3), 'karbon', .006, (0, .1, 0)); selang(M, [(.04, -.118, -1.6), (.3, -.122, -1.505), (.52, -.13, -1.3)], [(.008, .009)] * 3, 'neon', 6)
    selang(M, [(.36, -.13, -.78), (.46, -.14, -.4), (.5, -.14, .15), (.48, -.13, .78), (.42, -.1, .94)], [(.035, .05), (.045, .055), (.05, .06), (.05, .055), (.03, .04)], 'karbon', 8, 4, 11); selang(M, [(.44, -.185, -.62), (.5, -.198, -.1), (.52, -.198, .3), (.47, -.18, .8)], [(.012, .01)] * 4, 'neon', 6, 3, 8)
    tempel(M, B, -.42, .1, lambda t: 6 + 6 * t, lambda t: 24 + 4 * t, 'karbon', .006, 6, 4); pita(M, B, -.38, .06, lambda t: 11 + 6 * t, .014, 'neon', .012, 6)
    for k in range(5): tempel(M, B, .74 + k * .045, .762 + k * .045, 46, 70, 'karbon', .004, 1, 4)
    sayap(M, [(.27, .18, .66, .5, .03), (.29, .34, .8, .4, .024), (.31, .5, .97, .27, .018)], 'karbon', 7, arah='y')
    sayap(M, [(0, .53, .99, .33, .05), (.45, .53, .985, .335, .05), (.76, .515, .96, .36, .045)], 'bodi', 8); balok(M, (.775, .5, 1.14), (.02, .24, .46), 'karbon', .007, (0, 0, -.06)); selang(M, [(.02, .545, 1.325), (.76, .53, 1.325)], [(.009, .009)] * 2, 'neon', 6); sayap(M, [(0, .46, 1.2, .14, .02), (.76, .45, 1.19, .15, .02)], 'karbon', 6)
    tempel(M, B, 1.142, 1.162, 14, 62, 'ekor', .012, 1, 6); corong(M, .15, .05, 1.2, .085, 'perak'); balok(M, (0.08, -.06, 1.1), (.014, .1, .26), 'karbon', .004, (.2, 0, 0)); balok(M, (.22, -.055, 1.08), (.014, .1, .24), 'karbon', .004, (.2, 0, 0))
    selang(M, [(.27, .0, -.46), (.42, .02, -.52), (.56, .02, -.6)], [(.2, .075), (.17, .06), (.17, .06)], 'bodi', 10, 3, 6); selang(M, [(.32, .02, .4), (.46, .03, .5), (.58, .03, .58)], [(.26, .09), (.21, .07), (.2, .07)], 'bodi', 10, 3, 6)
    cincin(M, .93, .05, -.72, .41, -.07); cincin(M, 1, .05, .68, .49, -.07); M.cermin(i)
    balok(M, (0, -.03, 1.13), (.56, .1, .08), 'karbon', .015); rumahBaterai(M, .238, .84, .24, .22); return M

def kumbang():
    """enam rotor, badan lapis baja, kotak kargo di perut"""
    M = Model(); B = Badan([[-.98, .06, -.04, .02, .07, 2.6, 3], [-.94, .2, -.11, .02, .11, 2.8, 3], [-.78, .37, -.2, .04, .2, 3, 3.6], [-.5, .5, -.25, .07, .31, 3.1, 4], [-.1, .56, -.28, .08, .378, 3.2, 4.4], [.5, .54, -.28, .1, .378, 3.2, 4.4], [.85, .42, -.21, .1, .31, 3, 4], [1.04, .27, -.1, .1, .21, 2.8, 3.4], [1.09, .16, -.02, .1, .16, 2.6, 3]])
    badan(M, B, nz=28, na=32)
    tempel(M, B, -.84, -.34, lambda t: 90 - 34 - 14 * math.sin(pi * t), lambda t: 90 + 34 + 14 * math.sin(pi * t), 'kaca', .01, 10, 12); pita(M, B, -.84, -.34, 90, .022, 'karbon', .018, 8); tempel(M, B, -.62, -.6, 44, 136, 'karbon', .018, 1, 14)
    for z in (-.3, .16, .74): sabuk(M, B, z, .016, -30, 210)
    pita(M, B, -.3, .84, 90, .018, 'karbon', .003, 10)  # belahan sayap kumbang
    i = len(M.P)
    tempel(M, B, -.9, -.78, 8, 40, 'karbon', .008, 4, 5); tempel(M, B, -.885, -.795, 13, 35, 'lampu', .016, 4, 5)
    tempel(M, B, -.24, .1, 20, 52, 'bodi', .03, 6, 5); tempel(M, B, .22, .68, 20, 48, 'bodi', .03, 6, 5); pita(M, B, -.56, .84, 3, .026)
    for k in range(5): tempel(M, B, .28 + k * .07, .315 + k * .07, 26, 42, 'karbon', .036, 1, 4)
    for z in (-.2, .06, .26, .64): p = B.titik(z, math.radians(24 if z < .2 else 24)); q = B.normal(z, math.radians(24)); bola(M, p + q * .032, .014, 'perak', 7, 4)
    for x, y, z, R0 in ((.57, .24, -.937, .39), (1.14, .24, .05, .39), (.57, .24, 1.037, .39)):
        L = math.hypot(x, z - .05); ux, uz = x / L, (z - .05) / L; selang(M, [(ux * .38, .1, uz * .38 + .05), (ux * .56, .12, uz * .56 + .05), (ux * .78, .2, uz * .78 + .05)], [(.13, .085), (.095, .06), (.085, .05)], 'karbon', 10, 3.4, 6); selang(M, [(ux * .55, .185, uz * .55 + .05), (ux * .72, .236, uz * .72 + .05)], [(.02, .008)] * 2, 'neon', 6); cincin(M, x, y, z, R0, 0, False)
    corong(M, .22, .02, 1.05, .12, 'karbon', 20)
    selang(M, [(.38, -.2, -.42), (.44, -.4, -.46), (.47, -.58, -.48)], [(.035, .035), (.026, .026), (.026, .026)], 'karbon', 8, 2.4); selang(M, [(.38, -.2, .6), (.44, -.4, .64), (.47, -.58, .66)], [(.035, .035), (.026, .026), (.026, .026)], 'karbon', 8, 2.4); selang(M, [(.47, -.56, -.78), (.47, -.6, -.68), (.47, -.605, .1), (.47, -.6, .86), (.47, -.56, .96)], [(.032, .024)] * 5, 'karbon', 8, 2.6); selang(M, [(.47, -.622, -.6), (.47, -.622, .78)], [(.036, .014)] * 2, 'perak', 8)
    for z in (-.27, .1, .47): balok(M, (.375, -.31, z), (.02, .1, .07), 'perak', .006)
    M.cermin(i)
    balok(M, (0, -.41, .1), (.7, .29, .96), 'kargo', .035, seg=2); balok(M, (0, -.27, .1), (.62, .06, .9), 'karbon', .012)
    for z in (-.27, .1, .47): balok(M, (0, -.41, z), (.725, .315, .055), 'karbon', .012)
    for s in (-1, 1):
        for z in (-.085, .285): balok(M, (s * .352, -.41, z), (.014, .2, .2), 'kargo', .006)
        balok(M, (0, -.41, .1 + s * .485), (.44, .16, .016), 'kargo', .006); balok(M, (s * .1, -.41, -.405), (.05, .05, .02), 'perak', .008)
    tempel(M, B, 1.05, 1.07, 30, 150, 'ekor', .01, 1, 10); rumahBaterai(M, .378, .5, .245, .23); selang(M, [(-.2, .37, .86), (-.17, .43, .85), (.17, .43, .85), (.2, .37, .86)], [(.016, .016)] * 4, 'perak', 8, 2); mata(M, 0, -.1, -.95, .05, 0, .04); return M

def elang():
    """rangka FPV karbon terbuka"""
    M = Model(); pelat(M, [(-.12, -.8), (.12, -.8), (.2, -.7), (.215, -.42), (.27, -.26), (.27, -.12), (.185, 0), (.27, .12), (.27, .26), (.2, .42), (.215, .74), (.15, .82), (-.15, .82), (-.215, .74), (-.2, .42), (-.27, .26), (-.27, .12), (-.185, 0), (-.27, -.12), (-.27, -.26), (-.215, -.42), (-.2, -.7)], -.075, .035, 'karbon')
    pelat(M, [(-.13, -.6), (.13, -.6), (.175, -.52), (.175, -.3), (.12, -.2), (.12, 0), (.175, .08), (.175, .62), (.12, .7), (-.12, .7), (-.175, .62), (-.175, .08), (-.12, 0), (-.12, -.2), (-.175, -.3), (-.175, -.52)], .155, .032, 'karbon')
    B = Badan([[-1.0, .05, -.04, .02, .07, 2.6, 3], [-.93, .13, -.06, .05, .15, 2.6, 3], [-.76, .195, -.05, .1, .25, 2.7, 3], [-.52, .195, .02, .14, .3, 2.7, 3], [-.26, .15, .13, .19, .285, 2.5, 3], [-.08, .08, .18, .2, .235, 2.4, 3]]); badan(M, B, nz=20, na=26)
    tempel(M, B, -.64, -.22, 70, 110, 'kaca', .008, 8, 6); sabuk(M, B, -.7, .012, -20, 200)
    # kamera miring di hidung
    balok(M, (0, .1, -.95), (.2, .19, .15), 'karbon', .025, (.42, 0, 0)); mata(M, 0, .135, -1.03, .078, .42, .05)
    # susunan papan rangkaian di antara pelat
    for k, (y, m) in enumerate(((-.02, 'perak'), (.03, 'karbon'), (.075, 'perak'))): balok(M, (0, y, .02), (.2, .012, .22), m, .003); balok(M, (.03, y + .014, .03), (.07, .018, .07), 'karbon', .003)
    balok(M, (0, .04, .52), (.17, .08, .2), 'karbon', .01); balok(M, (0, .085, .52), (.12, .014, .12), 'aksen', .003)
    i = len(M.P)
    for z in (-.5, -.27, .14, .56): putar(M, [(.02, -.045), (.024, -.04), (.024, .15), (.02, .156)], 'aksen', (.145 if z != -.27 else .15, 0, z), n=8); baut(M, .145 if z != -.27 else .15, .187, z)
    pita(M, B, -.86, -.34, 20, .03, 'aksen', .007, 8)
    for s in (-1, 1):
        L = [(.1, s * .06), (.17, s * .27), (.86, s * .8), (.93, s * .97), (1.02, s * 1.0), (1.12, s * .95), (1.155, s * .86), (1.12, s * .765), (1.03, s * .725), (.95, s * .72), (.28, s * .1)]; pelat(M, L if s > 0 else L[::-1], -.055, .042, 'karbon', .009)
        dx, dz = 1.02 - .2, s * (.86 - .19); l = math.hypot(dx, dz); ux, uz = dx / l, dz / l; at = lambda t, y: (.2 + ux * t, y, s * .19 + uz * t)
        balok(M, at(.42, .0), (.1, .03, .24), 'perak', .008, (0, math.atan2(ux, uz), 0)); balok(M, at(.42, .017), (.07, .012, .15), 'karbon', .004, (0, math.atan2(ux, uz), 0))
        for d in (-.014, .014): selang(M, [Vector(at(.56, .0)) + Vector((-uz * d, 0, ux * d)), Vector(at(.75, .012)) + Vector((-uz * d, 0, ux * d)), Vector(at(.95, .0)) + Vector((-uz * d, 0, ux * d))], [(.0055, .0055)] * 3, 'kabel' if d > 0 else '#2b2f31', 6, 2)
        selang(M, [Vector(at(.16, -.062)), Vector(at(.98, -.062))], [(.02, .008)] * 2, 'neon', 6); selang(M, [Vector(at(.14, -.006)), Vector(at(.28, -.006))], [(.02, .007)] * 2, 'neon', 6)
        R = Matrix.Rotation(-.18, 3, 'X'); c = R @ Vector((0, -.11, 0)) + Vector((1.02, .1, s * .86)); putar(M, [(.06, -.035), (.115, -.03), (.125, -.01), (.118, .012), (.09, .02)], 'perak', c, (-.18, 0, 0), 20); selang(M, [(1.02, -.055, s * .86), (1.02, -.16, s * .86)], [(.035, .035), (.022, .022)], 'karbon', 8, 2)
        for a in (.8, 2.4, 4.0, 5.5): baut(M, 1.02 + math.cos(a) * .075, -.013, s * .86 + math.sin(a) * .075, .012)
    # antena V
    selang(M, [(.11, .17, .68), (.15, .25, .74), (.235, .5, .88)], [(.018, .018), (.013, .013), (.011, .011)], 'karbon', 8, 2); selang(M, [(.225, .475, .866), (.262, .585, .928)], [(.028, .028), (.026, .026)], 'karbon', 10, 2); putar(M, [(.02, -.012), (.032, 0), (.032, .02), (.016, .035)], 'neon', (.265, .59, .932), (.5, 0, -.32), 10)
    balok(M, (.2, .02, .78), (.028, .13, .03), 'neon', .008)
    M.cermin(i); balok(M, (0, .005, .835), (.3, .05, .028), 'ekor', .01); balok(M, (0, -.052, -.8), (.2, .026, .026), 'lampu', .008)
    for z in (.05, .35): balok(M, (0, .19, z), (.37, .01, .04), 'aksen', .003)
    return M

def garuda():
    """balap murni: hidung jarum, sayap delta dengan rotor tertanam"""
    M = Model(); B = Badan([[-2.0, .008, -.045, -.038, -.03, 2, 2], [-1.86, .05, -.07, -.03, .0, 2.2, 2.4], [-1.5, .135, -.11, -.01, .062, 2.4, 3], [-1.05, .225, -.15, .02, .14, 2.5, 3.2], [-.6, .3, -.17, .045, .21, 2.6, 3.4], [-.05, .345, -.18, .07, .27, 2.6, 3.6], [.45, .355, -.17, .09, .292, 2.7, 3.6], [.95, .325, -.13, .1, .278, 2.8, 3.4], [1.25, .27, -.08, .1, .235, 2.9, 3.2], [1.36, .235, -.04, .1, .205, 3, 3]])
    badan(M, B, nz=34, na=30)
    K = Badan([[-1.12, .02, .09, .11, .125, 2.2, 3], [-.95, .09, .1, .14, .19, 2.2, 3], [-.66, .15, .12, .19, .31, 2.3, 3], [-.3, .172, .15, .22, .395, 2.3, 3], [.05, .16, .19, .25, .39, 2.3, 3], [.36, .1, .23, .27, .335, 2.3, 3], [.5, .04, .26, .28, .3, 2.2, 3]]); badan(M, K, 'kaca', 20, 22)
    tempel(M, K, -.34, -.3, 10, 170, 'karbon', .006, 1, 14); tempel(M, K, .04, .47, 74, 106, 'bodi', .012, 7, 6); sabuk(M, B, -1.3, .012); sabuk(M, B, .56, .012, -20, 200); tempel(M, B, -1.8, -1.2, 86, 94, 'neon', .006, 8, 2)
    i = len(M.P)
    sayap(M, [(.18, .035, -.82, 2.02, .075), (.42, .035, -.56, 1.72, .062), (.8, .037, -.16, 1.2, .05), (1.2, .04, .24, .78, .04), (1.56, .044, .6, .46, .03), (1.64, .046, .72, .32, .02)], 'bodi', 12, [(.98, .52, .47)])
    selang(M, [(.4, .04, -.585), (.8, .042, -.168), (.93, .043, -.035)], [(.016, .016)] * 3, 'karbon', 8); selang(M, [(.44, .056, -.545), (.8, .057, -.17), (.91, .057, -.056)], [(.008, .006)] * 3, 'neon', 6)
    sayap(M, [(1.6, -.06, .74, .34, .02), (1.62, .06, .62, .5, .03), (1.7, .3, .92, .26, .016)], 'karbon', 7, arah='y'); selang(M, [(1.625, .07, 1.11), (1.7, .29, 1.175)], [(.008, .01)] * 2, 'neon', 6)
    cincin(M, .98, .07, .52, .4, -.05); cincin(M, .68, .02, -.82, .31, -.05)
    sayap(M, [(.1, .0, -1.02, .5, .06), (.36, .005, -.92, .3, .05)], 'karbon', 8)
    tempel(M, B, -.52, -.02, lambda t: -6, lambda t: 26 - 4 * t, 'karbon', .012, 7, 5); selang(M, [(.3, .06, -.5), (.4, .08, -.2), (.4, .1, .3), (.34, .1, .8)], [(.03, .06), (.075, .085), (.07, .08), (.02, .04)], 'bodi', 12, 3, 10); balok(M, (.372, .072, -.38), (.09, .1, .03), 'kaca', .02, (0, .25, 0))
    sayap(M, [(.27, .2, .5, .72, .036), (.33, .38, .74, .52, .028), (.4, .62, 1.0, .28, .016)], 'karbon', 8, arah='y'); selang(M, [(.285, .22, 1.225), (.402, .615, 1.285)], [(.009, .009)] * 2, 'neon', 6)
    tempel(M, B, -1.65, -1.31, lambda t: 12 + 4 * t, lambda t: 38 + 10 * t, 'karbon', .003, 6, 4); tempel(M, B, -1.6, -1.35, lambda t: 19 + 4 * t, lambda t: 30 + 9 * t, 'lampu', .008, 6, 3); corong(M, .13, .08, 1.4, .115, 'perak', 24)
    for k in range(4): tempel(M, B, .64 + k * .07, .675 + k * .07, 52, 74, 'karbon', .004, 1, 4)
    tempel(M, B, .2, .5, 40, 60, 'karbon', .004, 3, 3)
    sayap(M, [(.3, .06, 1.04, .22, .03), (.62, .045, 1.02, .16, .02)], 'karbon', 7); M.cermin(i)
    balok(M, (0, .19, 1.36), (.36, .03, .03), 'ekor', .01); balok(M, (0, -.09, 1.28), (.42, .04, .2), 'karbon', .012); rumahBaterai(M, .285, .78, .24, .22); mata(M, 0, -.12, -1.36, .04, .5, .05); return M

BAMBU, MERAH, HITAM = '#b88a4c', '#c8202c', '#15171b'
def layangan():
    """layangan tradisional: layar daun berhias, busur dengung di depan, ekor sabit merah dan kipas hitam. Rumbainya model terpisah"""
    M = Model(); W, C, ZC = 1.36, .66, -.3; y0 = lambda x, z: .045 + .1 * (x / W) ** 2 - .05 * ((z - ZC) / C) ** 2; daun = lambda x: C * max(0, 1 - (abs(x) / W) ** 2.1)
    # layar: lembaran tipis melengkung, dilubangi untuk dua kipas
    n, r = 30, 8; v, f = [], []; X = [W * .996 * math.sin(pi / 2 * (-1 + 2 * i / n)) for i in range(n + 1)]
    for s in (1, -1):
        for x in X: v += [(x, y0(x, z) + s * .009, z) for z in (ZC + daun(x) * (-1 + 2 * k / r) for k in range(r + 1))]
    q, L = r + 1, (n + 1) * (r + 1)
    for i in range(n):
        for k in range(r): a = i * q + k; f += [(a, a + 1, a + q + 1, a + q), (L + a, L + a + q, L + a + q + 1, L + a + 1)]
        for k in (0, r): a = i * q + k; f.append((a, a + q, L + a + q, L + a) if k == 0 else (a, L + a, L + a + q, a + q))
    f += [tuple(range(q)) + tuple(L + k for k in range(q))[::-1], tuple(n * q + k for k in range(q))[::-1] + tuple(L + n * q + k for k in range(q))]; v, f = lubangi(v, f, [(s * .85, -.29, .335) for s in (-1, 1)]); M.tambah(v, f, 'kain', uvDatar(v))
    # hiasan tengah: cakram, cincin putus-putus, kelopak, dan empat ujung runcing
    def hias(P, m='_' + HITAM, t=.012): M.tambah([(x, y0(x, z + ZC) + t, z + ZC) for x, z in P], [tuple(range(len(P)))], m)
    busurP = lambda r0, r1, a, b, k=5: [(r1 * math.cos(a + (b - a) * i / k), r1 * math.sin(a + (b - a) * i / k)) for i in range(k + 1)] + [(r0 * math.cos(b + (a - b) * i / k), r0 * math.sin(b + (a - b) * i / k)) for i in range(k + 1)]
    pol = lambda r, a, d=0: (r * math.cos(a) - d * math.sin(a), r * math.sin(a) + d * math.cos(a)); hias([pol(.075, 2 * pi * k / 18) for k in range(18)])
    for k in range(8): a = pi / 4 * k; hias(busurP(.1, .142, a + .08, a + pi / 4 - .08)); hias(busurP(.158, .172, a, a + pi / 4))
    for k in range(16):
        a = pi / 8 * k; R = .3 if k % 4 == 0 else .225 if k % 2 == 0 else .235; w = .034
        hias([pol(.178, a, -w * .7), pol(.19 + (R - .19) * .45, a, -w), pol(R - .012, a, -w * .45), pol(R, a), pol(R - .012, a, w * .45), pol(.19 + (R - .19) * .45, a, w), pol(.178, a, w * .7)])
        if k % 4: hias([pol(R * .9 + .014 * math.cos(b), a, .014 * math.sin(b)) for b in np.arange(8) * pi / 4], '_#e9e6da', .014)
    for k in range(4):  # ujung runcing menghadap depan, samping, belakang
        a = pi / 2 * k; hias([pol(.29, a, -.055), pol(.345, a, -.04), pol(.42, a), pol(.345, a, .04), pol(.29, a, .055)]); hias([pol(.315, a), pol(.345, a, -.016), pol(.38, a), pol(.345, a, .016)], '_#e9e6da', .014)
        for s in (-1, 1): hias([pol(.245, a, s * .075), pol(.3, a, s * .09), pol(.335, a, s * .072), pol(.3, a, s * .058)])
    # rangka bambu: tepi layar, tulang tengah, dan palang
    i = len(M.P); tepi = lambda s, a, b, k=12: [(x, y0(x, ZC + s * daun(x)), ZC + s * daun(x)) for x in np.linspace(a, b, k)]
    for s in (-1, 1): selang(M, tepi(s, 0, W * .998, 14), [(.013, .013)] * 14, BAMBU, 6, 2)
    selang(M, [(x, y + .016, z + (.012)) for x, y, z in tepi(-1, .16, W * .97, 12)], [(.008, .006)] * 12, 'neon', 6)
    selang(M, [(x, y0(x, ZC) - .018, ZC + .03) for x in (0, .5)], [(.013, .011)] * 2, BAMBU, 6, 2); selang(M, [(x, y0(x, ZC) - .014, ZC + .02) for x in (1.2, 1.27, 1.34)], [(.012, .01)] * 3, BAMBU, 6, 2)
    # busur dengung dan pitanya
    B = [(0, .15, -1.2), (.4, .152, -1.185), (.8, .16, -1.135), (1.15, .172, -1.055), (1.42, .186, -.965)]; selang(M, B, [(.02, .016), (.019, .015), (.016, .013), (.013, .011), (.009, .008)], BAMBU, 7, 2, 12); bola(M, (1.425, .186, -.963), .02, HITAM, 8, 5)
    M.tambah([(0, .15, -1.03), (1.4, .184, -.955), (1.4, .184, -.975), (0, .15, -1.055)], [(0, 1, 2, 3)], '#e9e6da'); selang(M, [(.02, .153, -1.19), (.17, .09, -.93)], [(.01, .01)] * 2, BAMBU, 6, 2); [putar(M, [(.022, -.012), (.022, .012)], MERAH, (x, .152 + x * .012, z), (0, 0, pi / 2), 8) for x, z in ((.4, -1.185), (.9, -1.115))]
    # kipas tertanam di layar dan kipas kecil di ujung ekor
    cincin(M, .85, .095, -.29, .3, 0, False, bhn=BAMBU); cincin(M, .96, .075, 1.12, .27, 0, False, bhn=BAMBU); selang(M, [(0, .0, 1.12), (.35, .02, 1.14), (.68, .04, 1.13)], [(.034, .018), (.026, .016), (.03, .02)], 'karbon', 8, 3)
    for z in (-.72, .5): selang(M, [(.09, -.02, z), (.24, -.12, z), (.3, -.24, z)], [(.02, .016), (.015, .013), (.014, .012)], 'karbon', 7, 2)
    selang(M, [(.3, -.235, -.86), (.3, -.255, -.76), (.3, -.258, .2), (.3, -.255, .72), (.3, -.235, .84)], [(.016, .013)] * 5, BAMBU, 7, 2)
    # sabit merah (setengah), kipas hitam (setengah)
    zs, rs = 1.16, .68; P = [(rs * math.sin(a), zs - rs * math.cos(a)) for a in np.linspace(0, pi / 2, 9)]; K = [(rs * .9 * math.sin(a), zs - .0 - rs * .16 * math.cos(a)) for a in np.linspace(pi / 2, 0, 6)]
    M.cermin(i); penuh = [(-x, z) for x, z in P[::-1]] + P[1:] + K[1:] + [(-x, z) for x, z in K[::-1][1:-1]]; pelat(M, penuh, .03, .014, '_' + MERAH, .004)
    pelat(M, [(-.4, 1.6), (0, 1.16), (.4, 1.6), (.22, 1.69), (0, 1.725), (-.22, 1.69)], .03, .014, '_' + HITAM, .004)
    for s in (-1, 1): selang(M, [(s * x, .042, z) for x, z in P], [(.009, .009)] * 9, BAMBU, 6, 2); selang(M, [(0, .042, 1.16), (s * .4, .042, 1.6)], [(.009, .009)] * 2, BAMBU, 6, 2); selang(M, [(s * x, .055, z) for x, z in P[1:-1]], [(.006, .005)] * 7, 'neon', 5)
    # badan ramping di bawah tulang tengah: kamera, lampu, dudukan baterai
    B = Badan([[-1.02, .03, -.03, 0, .025, 2.4, 2.6], [-.96, .075, -.075, -.01, .045, 2.6, 3], [-.7, .11, -.11, -.02, .035, 2.8, 3.4], [-.2, .115, -.115, -.03, .0, 3, 3.6], [.12, .12, -.1, -.01, .03, 3, 3.6], [.26, .15, -.08, .02, .1, 3.2, 3.6], [.6, .14, -.06, .03, .1, 3.2, 3.4], [.86, .06, -.02, .02, .055, 2.8, 3]]); badan(M, B, 'karbon', 18, 18); selang(M, [(0, .03, .8), (0, .035, 1.74)], [(.022, .016)] * 2, BAMBU, 6, 2)
    mata(M, 0, -.02, -1.0, .042, .15, .04); i = len(M.P); tempel(M, B, -.93, -.78, 8, 48, 'lampu', .006, 4, 3); pita(M, B, -.6, .25, -14, .016); M.cermin(i); balok(M, (0, .062, 1.7), (.26, .02, .024), 'ekor', .006); rumahBaterai(M, .115, .44, .235, .22); return M

def rumbai():
    """rumbai ekor: titik nol di ikatannya, menjulur ke belakang"""
    M = Model(); putar(M, [(.018, -.03), (.022, 0), (.018, .03)], '#d9b23a', (0, 0, .02), (pi / 2, 0, 0), 8)
    for k in range(11): a = k * 2.4; r = .02 + .085 * ((k * 7) % 11) / 11; L = .42 + .16 * ((k * 5) % 7) / 7; p = [(math.cos(a) * r * t ** 1.3 + .012 * math.sin(k + t * 5), math.sin(a) * r * .7 * t ** 1.3 - .03 * t * t, .03 + L * t) for t in (0, .35, .7, 1)]; selang(M, p, [(.006, .0025), (.011, .003), (.009, .003), (.004, .002)], '_' + [MERAH, HITAM, '#1f6b3f', MERAH, '#e9e6da', HITAM][k % 6], 4, 2)
    return M

# ---------- suku cadang: titik nol = pusat rotor, atau tengah baterai ----------
def lonceng(M, r, y0, y1, c, n=20, sela=8, gelap='#22282a'):
    """rumah motor: silinder bertepi tumpul dengan celah pendingin"""
    t = min(.018, (y1 - y0) * .3); putar(M, [(r * .82, y0), (r, y0 + t), (r, y1 - t), (r * .84, y1), (r * .45, y1 + .006)], c, n=n)
    for k in range(sela): a = 2 * pi * k / sela; balok(M, (math.cos(a) * r, (y0 + y1) / 2, math.sin(a) * r), (.012, (y1 - y0) * .5, r * .34), gelap, .003, (0, -a, 0))

def alasMotor(M, r=.1): putar(M, [(r * .7, -.12), (r, -.112), (r, -.09), (r * .8, -.082)], '#2a2f31', n=18)
def mur(M, y, r=.03, m='neon'): putar(M, [(r, y), (r, y + .018), (r * .7, y + .04), (.004, y + .05)], m, n=10)

def motor(k):
    M = Model(); alasMotor(M, [.1, .13, .1, .11, .13][k])
    if k == 0: lonceng(M, .094, -.085, .035, '#6d7a75'); putar(M, [(.045, .035), (.045, .075), (.03, .085)], '#b9c2be', n=12); mur(M, .083)
    if k == 1:
        putar(M, [(.085, -.085), (.085, .045)], '#22282a', n=16)
        for i in range(9): a = 2 * pi * i / 9; balok(M, (math.cos(a) * .108, -.022, math.sin(a) * .108), (.05, .1, .052), '#d9742c' if i % 3 else '#a8481a', .014, (0, -a, 0), 1)
        putar(M, [(.1, .036), (.14, .042), (.14, .06), (.1, .07), (.04, .078)], '#c9d0cc', n=20); putar(M, [(.13, -.09), (.14, -.084), (.14, -.075), (.13, -.07)], '#c9d0cc', n=20); mur(M, .078)
    if k == 2: lonceng(M, .084, -.085, .04, '#2f86e0', 20, 10, '#123a66'); putar(M, [(.09, -.03), (.096, -.026), (.096, -.012), (.09, -.008)], '#e6eef2', n=20); putar(M, [(.066, .066), (.07, .078), (.058, .13), (.036, .185), (.012, .225), (.002, .232)], '#e6eef2', n=16)
    if k == 3: lonceng(M, .1, .068, .132, '#9aa5ab', 20, 8); lonceng(M, .1, -.105, -.06, '#9aa5ab', 20, 8); putar(M, [(.036, -.09), (.036, .16)], '#d8452e', n=12); putar(M, [(.05, .134), (.05, .15), (.036, .16)], '#d8452e', n=12); mur(M, .158)
    if k == 4:
        lonceng(M, .1, -.09, .03, '#e8b030', 22, 0)
        for i in range(5): y = -.082 + i * .025; putar(M, [(.09, y), (.142, y + .002), (.142, y + .009), (.09, y + .011)], '#ffd35a' if i % 2 else '#c98a18', n=22)
        putar(M, [(.06, .07), (.066, .08), (.05, .1), (.03, .108)], '#fff0b8', n=16); bola(M, (0, .115, 0), .03, 'neon', 12, 7)
    return M

BILAH = [(3, .24, 0, 0, '#c9d6cc', None), (2, .25, .06, 0, '#f4f1e2', '#ff6a3a'), (5, .21, .2, 0, '#e0503c', None), (4, .36, .1, 0, '#5b6f6c', None), (6, .22, .26, 0, '#28312f', 'neon')]
def baling(k):
    """satu set bilah dengan jari-jari 1; lebar ikut diskalakan, tebal tidak"""
    n, lebar, sapu, _, c, ujung = BILAH[k]; M = Model(); R = [.1, .26, .5, .74, .9, 1.0]; L = [.42, .82, 1, .84, .62, .3]; H = [.052, .046, .034, .024, .018, .012]; P = [(-.5, 0), (-.22, .5), (.2, .42), (.5, 0), (.16, -.28), (-.24, -.3)]
    for i in range(n):
        A = 2 * pi * i / n; v, f = [], []; bg = [(0, 6)] if not ujung else [(0, 5), (4, 6)]
        for j, r in enumerate(R):
            for x, y in P: w = lebar * L[j]; s = x * w + sapu * r * r * .5; v.append((r * math.cos(A) - s * math.sin(A), y * .024 + x * H[j] * 1.5, r * math.sin(A) + s * math.cos(A)))
        for (a, b), m in zip(bg, (c, ujung)):
            q = [(6 * j + t, 6 * j + (t + 1) % 6, 6 * j + 6 + (t + 1) % 6, 6 * j + 6 + t) for j in range(a, b - 1) for t in range(6)]; M.tambah(v[a * 6:b * 6], [[p - a * 6 for p in e] for e in q] + [tuple(range(6)), tuple(6 * (b - a - 1) + t for t in range(6))[::-1]], m)
    putar(M, [(.1, -.016), (.125, -.01), (.125, .012), (.1, .018)], c, n=14); return M

def baterai(k):
    M = Model()
    if k == 0: balok(M, (0, -.012, 0), (.34, .1, .34), '#4a5552', .018, seg=2); balok(M, (0, -.01, .01), (.346, .104, .13), '#2f8fd0', .018, seg=2); balok(M, (.07, .0, -.18), (.09, .045, .04), '#d9b23a', .006)
    if k == 1:
        balok(M, (0, -.03, 0), (.3, .062, .38), 'karbon', .014, seg=2)
        for z in (-.09, .09): balok(M, (0, -.028, z), (.306, .064, .024), 'neon', .012)
        balok(M, (0, .003, 0), (.12, .006, .1), 'aksen', .002)
    if k == 2:
        for s in (-1, 1): balok(M, (s * .113, .035, 0), (.21, .2, .4), '#3f7d52', .028, seg=2); balok(M, (s * .113, .05, .06), (.216, .206, .07), '#e9e2cc', .028, seg=2)
        balok(M, (0, .03, -.13), (.45, .17, .03), 'karbon', .01); balok(M, (0, .14, 0), (.05, .02, .24), 'karbon', .006)
    if k == 3:
        balok(M, (0, -.015, 0), (.42, .1, .38), '#c23020', .018, seg=2)
        for i in range(3): z = -.115 + i * .115; putar(M, [(.03, -.19), (.05, -.182), (.05, .182), (.03, .19)], '#f0c040', (0, .07, z), (0, 0, pi / 2), 14); putar(M, [(.0515, -.05), (.0515, .05)], '#8a1c12', (0, .07, z), (0, 0, pi / 2), 14)
        for s in (-1, 1): balok(M, (s * .195, .06, 0), (.025, .05, .36), '#2a2f31', .006)
    if k == 4:
        balok(M, (0, .0, 0), (.4, .13, .36), 'kaca', .02, seg=2)
        for i in range(4): balok(M, (0, .012, -.126 + i * .084), (.34, .13, .034), 'neon', .012)
        for s in (-1, 1): balok(M, (s * .205, .005, 0), (.05, .16, .4), '#e8b030', .016, seg=2); balok(M, (0, .005, s * .19), (.4, .1, .03), '#e8b030', .008)
    return M
def bateraiSamping(): M = Model(); balok(M, (0, 0, 0), (.12, .15, .5), '#3f7d52', .03, seg=2); balok(M, (0, .0, .08), (.126, .156, .08), '#e9e2cc', .03, seg=2); balok(M, (0, 0, -.19), (.126, .156, .03), 'karbon', .03, seg=2); return M
def knalpot(c): M = Model(); corong(M, 0, 0, 0, 1, c, 18); M.P = [([(a * .1, b * .1, d) for a, b, d in v], f, m, uv) for v, f, m, uv in M.P]; return M
SUKU = {**{f'motor{k}': (lambda k=k: motor(k)) for k in range(5)}, **{f'baling{k}': (lambda k=k: baling(k)) for k in range(5)}, **{f'baterai{k}': (lambda k=k: baterai(k)) for k in range(5)}, 'baterai2s': bateraiSamping, 'knalpot3': lambda: knalpot('#8f9aa0'), 'knalpot4': lambda: knalpot('#e8b030')}

DRONE = {'capung': capung, 'walet': walet, 'kumbang': kumbang, 'elang': elang, 'garuda': garuda, 'layangan': layangan, 'rumbai': rumbai}

if __name__ == '__main__': utama({**DRONE, **SUKU}, 'drone.glb')
