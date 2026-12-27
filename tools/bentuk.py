"""Alat pemodelan Blender yang dipakai tools/drone.py dan tools/kendaraan.py: bentuk dasar, bayangan celah, penulis GLB, pratinjau.
Sumbu game: x ke kanan, y ke atas, z ke belakang (depan di -z). Satuan meter."""
import bpy, bmesh, json, math, os, struct, sys
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# diisi skrip pemakai. WARNA: bahan -> (warna, kasar, logam). CAT: nama lain untuk warna bagian.
# Bagian boleh memakai warna langsung: '#rrggbb' = bahan logam, '~#rrggbb' = kilap, '!#rrggbb' = nyala, '_#rrggbb' = polos (kain), '+#rrggbb' = pohon
WARNA, CAT = {}, {}
KASAR = [0]   # 1 = bentuk jauh: irisan lebih sedikit dan bagian kecil dibuang, garis besarnya tetap sama
TUMPUL = [0]  # balok yang lebih tipis dari ini tidak ditumpulkan tepinya, untuk menghemat segitiga
lin = lambda c: [((int(c[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(c[i:i + 2], 16) > 10 else int(c[i:i + 2], 16) / 3294.6 for i in (1, 3, 5)]
pi = math.pi

# ---------- bentuk dasar: tiap bagian = (titik, sisi, bahan, uv per titik atau None) ----------
class Model:
    def __init__(s): s.P, s.roda = [], []
    def putaran(s, dari, z, q):
        """tandai bagian sejak nomor `dari` sebagai roda berporos di (y = q, z). Tandanya dititipkan di uv"""
        if (z, q) not in s.roda: s.roda.append((z, q))
        k = 2 + s.roda.index((z, q)); s.P[dari:] = [(v, f, m, [(k, 0)] * len(v)) for v, f, m, _ in s.P[dari:]]
    def tambah(s, v, f, m, uv=None): s.P.append(([tuple(map(float, p)) for p in v], [tuple(q) for q in f], m, uv)); return s.P[-1]
    def cermin(s, dari=0):
        """salin bagian sejak nomor `dari` ke sisi kiri"""
        for v, f, m, uv in s.P[dari:]: s.P.append(([(-x, y, z) for x, y, z in v], [q[::-1] for q in f], m, uv and [(1 - a, b) for a, b in uv]))

def pchip(x, y, q):
    """kurva halus tanpa gelombang melalui titik-titik potongan"""
    x, y = np.asarray(x, float), np.asarray(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]
    return (2*t**3 - 3*t**2 + 1) * y[i] + (t**3 - 2*t**2 + t) * h[i] * m[i] + (-2*t**3 + 3*t**2) * y[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]

class Badan:
    """badan dari potongan [z, setengah lebar, bawah, bahu, atas, siku atas, siku bawah]; siku 2 = bulat, 4 = kotak"""
    def __init__(s, S): s.S = np.array([list(a) + [2.6, 3][len(a) - 5:] if len(a) < 7 else a for a in S], float); s.z0, s.z1 = s.S[0, 0], s.S[-1, 0]
    def potong(s, z): return [pchip(s.S[:, 0], s.S[:, k], np.clip(z, s.z0, s.z1)) for k in range(1, 7)]
    def titik(s, z, a):
        w, b, sh, t, nu, nl = s.potong(z); c, i = math.cos(a), math.sin(a); n = nu if i >= 0 else nl
        return np.array([w * np.sign(c) * abs(c) ** (2 / n), sh + ((t - sh) if i >= 0 else -(sh - b)) * abs(i) ** (2 / n) * (1 if i >= 0 else 1), z])
    def normal(s, z, a):
        e = .004; du = s.titik(z, a + e) - s.titik(z, a - e); dv = s.titik(min(z + e, s.z1), a) - s.titik(max(z - e, s.z0), a); n = np.cross(du, dv); l = np.linalg.norm(n); return n / l if l > 1e-12 else np.array([0, 1, 0])
    def atas(s, z): return float(s.potong(z)[3])

def uvDatar(v): return [(.5 + .62 * x, .5 + .42 * z) for x, y, z in v]

def badan(M, B, m='bodi', nz=26, na=28):
    """kulit badan utuh, titik lebih rapat di ujung"""
    q = np.linspace(0, 1, nz); zs = np.unique(np.concatenate([B.S[:, 0], B.z0 + (B.z1 - B.z0) * (.5 * q + .5 * (1 - np.cos(q * pi)) / 2)])); keep = [zs[0]]
    for z in zs[1:]:
        if z - keep[-1] > .022 or z == zs[-1]: keep.append(z)
    v, uv, f = [], [], []
    for z in keep:
        r = [B.titik(z, pi / 2 + 2 * pi * k / na) for k in range(na)]; s = [0]
        for k in range(1, na): s.append(s[-1] + np.linalg.norm(r[k] - r[k - 1]))
        T = s[-1] + np.linalg.norm(r[0] - r[-1])
        for k in range(na): v.append(r[k]); g = s[k] if k <= na / 2 else s[k] - T; uv.append((.5 - .62 * g, .5 + .42 * z))
    n = len(keep)
    for i in range(n - 1):
        for k in range(na): a, b = i * na + k, i * na + (k + 1) % na; f.append((a, b, b + na, a + na))
    f.append(tuple(range(na))[::-1]); f.append(tuple((n - 1) * na + k for k in range(na))); return M.tambah(v, f, m, uv)

def tempel(M, B, z0, z1, a0, a1, m, tebal=.012, nz=10, na=8, dalam=.02):
    """lembaran yang mengikuti kulit badan: kaca, lampu, garis panel. a0/a1 derajat (90 = puncak), boleh fungsi t 0..1"""
    nz, na = (max(1, nz // 3), max(2, na // 2)) if KASAR[0] else (nz, na); A0, A1 = (a0 if callable(a0) else (lambda t: a0)), (a1 if callable(a1) else (lambda t: a1)); v, f = [], []; W = na + 3; ts = sorted({*np.linspace(0, 1, nz + 1), *((z - z0) / (z1 - z0) for z in getattr(B, 'zs', B.S[:, 0]) if z0 + .01 < z < z1 - .01)}); ts = [q for i, q in enumerate(ts) if i in (0, len(ts) - 1) or min(q - ts[i - 1], ts[-1] - q) * (z1 - z0) > .006]; nz = len(ts) - 1
    for i in range(nz + 3):
        t = ts[min(max(i - 1, 0), nz)]; z = z0 + (z1 - z0) * t; tepi = i in (0, nz + 2)
        for k in range(W): u = min(max((k - 1) / na, 0), 1); a = math.radians(A0(t) + (A1(t) - A0(t)) * u); d = -dalam if tepi or k in (0, W - 1) else tebal; v.append(B.titik(z, a) + B.normal(z, a) * d)
    for i in range(nz + 2):
        for k in range(W - 1): a = i * W + k; f.append((a, a + 1, a + W + 1, a + W))
    return M.tambah(v, f, m, uvDatar(v))

def pita(M, B, z0, z1, a, w, m='neon', tebal=.008, nz=14):
    """garis memanjang di badan dengan lebar tetap w meter di sudut a"""
    a = a if callable(a) else (lambda t, a=a: a)
    def tepi(t, s):
        z = z0 + (z1 - z0) * t; p = B.titik(z, math.radians(a(t))); lo, hi = 0, 40
        for _ in range(22): c = (lo + hi) / 2; lo, hi = (lo, c) if np.linalg.norm(B.titik(z, math.radians(a(t) + s * c)) - p) > w / 2 else (c, hi)
        return a(t) + s * lo
    return tempel(M, B, z0, z1, lambda t: tepi(t, -1), lambda t: tepi(t, 1), m, tebal, nz, 2, .01)

def sabuk(M, B, z, lebar=.012, a0=-60, a1=240, m='karbon', n=30): return tempel(M, B, z - lebar / 2, z + lebar / 2, a0, a1, m, .002, 1, n, .012)

def putar(M, prof, m, pos=(0, 0, 0), rot=(0, 0, 0), n=32, tutup=False):
    """benda bubut dari [jari-jari, y]; tutup = profil melingkar penuh (cincin)"""
    if KASAR[0]: n = max(6, n // 2)
    R = Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z'); v, f = [], []; k = len(prof)
    for r, y in prof:
        for j in range(n): a = 2 * pi * j / n; v.append(R @ Vector((r * math.cos(a), y, r * math.sin(a))) + Vector(pos))
    for i in range(k if tutup else k - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; c = (i + 1) % k * n; f.append((a, c + j, c + (j + 1) % n, b))
    if not tutup: f.append(tuple(range(n))); f.append(tuple((k - 1) * n + j for j in range(n))[::-1])
    return M.tambah(v, f, m)

def bola(M, c, r, m, n=16, k=9, s=(1, 1, 1)):
    if KASAR[0]: k = max(5, k // 2)
    p = [(max(r * math.cos(a), .001), r * math.sin(a)) for a in np.linspace(-pi / 2, pi / 2, k)]; v, f, *_ = putar(M, p, m, (0, 0, 0), (0, 0, 0), n); i = len(M.P) - 1; M.P[i] = ([(a * s[0] + c[0], b * s[1] + c[1], d * s[2] + c[2]) for a, b, d in v], f, m, None)

def balok(M, c, s, m, r=.015, rot=(0, 0, 0), seg=1, lancip=None):
    """balok bertepi tumpul; lancip = (skala x, skala z) sisi atas"""
    b = bmesh.new(); bmesh.ops.create_cube(b, size=1)
    for v in b.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2])) * 1.0; v.co = Vector((v.co.x * lancip[0], v.co.y, v.co.z * lancip[1])) if lancip and v.co.y > 0 else v.co
    if r and min(s) >= TUMPUL[0] and not KASAR[0]: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(r, min(s) * .45), segments=seg, profile=.5, affect='EDGES')
    R = Matrix.Rotation(rot[0], 3, 'X') @ Matrix.Rotation(rot[1], 3, 'Y') @ Matrix.Rotation(rot[2], 3, 'Z'); b.verts.index_update()
    v = [R @ p.co + Vector(c) for p in b.verts]; f = [[p.index for p in q.verts] for q in b.faces]; b.free(); return M.tambah(v, f, m, uvDatar(v) if m == 'bodi' else None)

def selang(M, jalur, ukuran, m, n=10, siku=3.2, halus=0):
    """batang mengikuti jalur; ukuran [(setengah lebar, setengah tebal)] per titik"""
    J, U = np.array(jalur, float), np.array(ukuran, float); n = max(4, n // 2) if KASAR[0] else n
    if halus: t = np.linspace(0, len(J) - 1, halus); k = np.arange(len(J)); J = np.stack([pchip(k, J[:, i], t) for i in range(3)], 1); U = np.stack([pchip(k, U[:, i], t) for i in range(2)], 1)
    v, f = [], []; K = len(J)
    for i in range(K):
        T = J[min(i + 1, K - 1)] - J[max(i - 1, 0)]; T /= np.linalg.norm(T); up = np.array([0, 1, 0]) if abs(T[1]) < .9 else np.array([0, 0, -1]); S = np.cross(T, up); S /= np.linalg.norm(S); Y = np.cross(S, T)
        for j in range(n): a = 2 * pi * (j + .5) / n; c, d = math.cos(a), math.sin(a); v.append(J[i] + S * U[i, 0] * np.sign(c) * abs(c) ** (2 / siku) + Y * U[i, 1] * np.sign(d) * abs(d) ** (2 / siku))
    for i in range(K - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; f.append((a, a + n, b + n, b))
    f.append(tuple(range(n))); f.append(tuple((K - 1) * n + j for j in range(n))[::-1]); return M.tambah(v, f, m)

def sayap(M, S, m, n=9, lubang=(), arah='x'):
    """sayap dari potongan [x, y, z depan, panjang, tebal]; lubang = [(x, z, jari-jari)] tembus ke bawah. arah 'y' = sirip tegak"""
    c = (1 - np.cos(np.linspace(0, pi, n))) / 2; T = 5 * (.2969 * np.sqrt(c) - .126 * c - .3516 * c**2 + .2843 * c**3 - .1036 * c**4); v, f = [], []; K = 2 * n - 2
    for x, y, z, L, t in S:
        for i, s in [(i, 1) for i in range(n)] + [(i, -1) for i in range(n - 2, 0, -1)]: h = s * T[i] * t; v.append((x, y + h, z + c[i] * L) if arah == 'x' else (x + h, y, z + c[i] * L))
    for i in range(len(S) - 1):
        for j in range(K): a, b = i * K + j, i * K + (j + 1) % K; f.append((a, b, b + K, a + K))
    f.append(tuple(range(K))[::-1]); f.append(tuple((len(S) - 1) * K + j for j in range(K)))
    if lubang: v, f = lubangi(v, f, lubang)
    return M.tambah(v, f, m, uvDatar(v))

def pelat(M, P, y, t, m, r=.008):
    """pelat datar dari garis tepi [(x, z)]"""
    b = bmesh.new(); q = b.faces.new([b.verts.new((x, y, z)) for x, z in P]); g = bmesh.ops.extrude_face_region(b, geom=[q]); bmesh.ops.translate(b, verts=[e for e in g['geom'] if isinstance(e, bmesh.types.BMVert)], vec=(0, t, 0))
    if r: bmesh.ops.bevel(b, geom=[e for e in b.edges if abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6], offset=r, segments=1, affect='EDGES')
    b.verts.index_update(); v = [p.co[:] for p in b.verts]; f = [[p.index for p in q.verts] for q in b.faces]; b.free(); return M.tambah(v, f, m, uvDatar(v))

def lubangi(v, f, L):
    def ob(n, v, f): me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, p)) for p in v], [], [list(q) for q in f]); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); return o
    A = ob('sayap', v, f)
    for x, z, r in L:
        T = Model(); putar(T, [(r, -1), (r, 1)], '', (x, 0, z), n=40); B = ob('bor', *T.P[0][:2]); q = A.modifiers.new('b', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.solver = 'EXACT'; q.object = B
        me = bpy.data.meshes.new_from_object(A.evaluated_get(bpy.context.evaluated_depsgraph_get())); A.modifiers.clear(); A.data = me; bpy.data.objects.remove(B)
    v = [p.co[:] for p in A.data.vertices]; f = [list(p.vertices) for p in A.data.polygons]; bpy.data.objects.remove(A); return v, f

# ---------- jadikan mesh Blender, hitung bayangan celah, ekspor ----------
BERGAMBAR = {'bodi', 'kain'}  # hanya bahan ini yang memakai uv
MENYALA = {'neon', 'lampu', 'ekor', 'nyala'}
G2B = lambda p: (p[0], -p[2], p[1])
def bahan(n):
    m = bpy.data.materials.get(n)
    if m: return m
    c, kasar, logam = WARNA[n]; m = bpy.data.materials.new(n); m.use_nodes = True; q = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); rgb = lin(c) + [1]
    q.inputs['Base Color'].default_value = rgb; q.inputs['Roughness'].default_value = kasar; q.inputs['Metallic'].default_value = logam
    if n in MENYALA: q.inputs['Emission Color'].default_value = rgb; q.inputs['Emission Strength'].default_value = 1.5
    return m

def celah(me, warna, sinar=40, jauh=.55):
    """gelapkan titik yang terkurung supaya sambungan antar bagian terbaca"""
    V = [v.co.copy() for v in me.vertices]; T = BVHTree.FromPolygons(V, [p.vertices[:] for p in me.polygons]); g = pi * (3 - math.sqrt(5)); D = []
    for i in range(sinar): z = 1 - (i + .5) / sinar; r = math.sqrt(1 - z * z); D.append(Vector((r * math.cos(g * i), r * math.sin(g * i), z)))
    A = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER'); ingat = {}
    for l, n in zip(me.loops, me.corner_normals):
        N = n.vector; k = (l.vertex_index, round(N.x, 1), round(N.y, 1), round(N.z, 1))
        if k not in ingat:
            q = N.to_track_quat('Z', 'Y'); o = V[l.vertex_index] + N * .006; s = b = 0
            for d in D: h = T.ray_cast(o, q @ d, jauh); b += d.z; s += d.z * (0 if h[0] is None else 1 - h[3] / jauh)
            ingat[k] = max(.22, 1 - 1.05 * s / b)
        A.data[l.index].color = [*(ingat[k] * x for x in warna[l.vertex_index]), 1]

def mesh(nama, M):
    v, f, bh, uv, nm, wr = [], [], [], [], [], []
    besar = lambda P: np.linalg.norm(np.ptp(np.array(P[0]), 0)) > (.12 if P[2][0] == "!" else .45)
    for pv, pf, m, pu in [p for p in M.P if not KASAR[0] or besar(p)]:
        o = len(v); c = CAT.get(m, m); wr += [lin(c[-7:]) if '#' in c else (1, 1, 1)] * len(pv); m = {'#': 'logam', '!': 'nyala', '~': 'kilap', '_': 'polos', '+': 'pohon'}.get(c[0], m); v += [G2B(p) for p in pv]; uv += pu or [(.5, .5)] * len(pv); nm.append(m) if m not in nm else None; f += [[a + o for a in q] for q in pf]; bh += [nm.index(m)] * len(pf)
    me = bpy.data.meshes.new(nama); me.from_pydata(v, [], f); me.materials.clear(); [me.materials.append(bahan(n)) for n in nm]; me.polygons.foreach_set('material_index', bh)
    b = bmesh.new(); b.from_mesh(me); U = b.loops.layers.uv.new('UV'); bmesh.ops.recalc_face_normals(b, faces=[q for q in b.faces])
    for q in b.faces:
        for l in q.loops: a, c = uv[l.vert.index]; l[U].uv = (a, 1 - c)
    bmesh.ops.triangulate(b, faces=b.faces[:]); b.to_mesh(me); b.free()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38)); celah(me, wr); o = bpy.data.objects.new(nama, me); o['roda'] = json.dumps(M.roda); bpy.context.collection.objects.link(o); return o

def tulis(O, berkas, satu=None):
    """satu = {bahan: kode}: semua bahan digabung menjadi satu, kodenya masuk ke alpha warna titik dan warnanya ditulis sRGB.
    Angka keempat posisi = nomor roda (0 = bukan roda), porosnya [z, jari-jari] di extras.roda.
    GLB ringkas (KHR_mesh_quantization): posisi 16 bit, arah dan warna 8 bit, uv hanya untuk BERGAMBAR.
    Nilainya dibulatkan lebih kasar dari itu supaya hasil gzip kecil"""
    J = {'asset': {'version': '2.0', 'generator': 'Underdrone tools/bentuk.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'], 'scene': 0, 'scenes': [{'nodes': list(range(len(O)))}], 'nodes': [], 'meshes': [], 'materials': [], 'accessors': [], 'bufferViews': []}; data = bytearray(); bh = []
    for n, (c, kasar, logam) in WARNA.items(): bh.append(n); J['materials'].append({'name': n, 'pbrMetallicRoughness': {'baseColorFactor': lin(c) + [1], 'metallicFactor': logam, 'roughnessFactor': kasar}, **({'emissiveFactor': lin(c)} if n in MENYALA else {})})
    def isi(a, jenis, tipe, sasaran, langkah=0, **x):
        while len(data) % 4: data.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(data), 'byteLength': a.nbytes, 'target': sasaran, **({'byteStride': langkah} if langkah else {})}); data.extend(a.tobytes()); J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, 'componentType': jenis, 'count': len(a), 'type': tipe, **x}); return len(J['accessors']) - 1
    for o in O:
        me = o.data; n = len(me.loops); vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); uv = np.empty(n * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        wr = np.empty(n * 4, np.float32); me.color_attributes['Color'].data.foreach_get('color', wr); wr = wr.reshape(-1, 4); mt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mt); mt = np.repeat(mt, 3); co = co[:, [0, 2, 1]] * [1, 1, -1]; nr = nr[:, [0, 2, 1]] * [1, 1, -1]; k = float(np.abs(co).max()); prim = []
        if satu: kode = np.array([satu[b.name] / 255 for b in me.materials], np.float32); wr = np.clip(wr, 0, 1) ** (1 / 2.2); wr[:, 3] = kode[mt]; mt[:] = 0
        for i, b in enumerate(me.materials):
            q = np.where(mt == i)[0]
            if not len(q): continue
            r = np.zeros(len(q), [('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('u', '<f4', 2)]); r['p'][:, :3] = np.round(co[q] / k * 8191) * 4; r['p'][:, 3] = np.where(uv[q, 0] > 1.5, np.round(uv[q, 0] - 1), 0) if satu else 0; r['n'][:, :3] = np.round(nr[q] * 31) * 4; r['c'] = np.round(np.clip(wr[q], 0, 1) * 63) / 63 * 255 if satu else np.where(wr[q] > .996, 255, np.round(np.sqrt(np.clip(wr[q], 0, 1)) * 36) ** 2 / 36 ** 2 * 255); r['c'][:, 3] = np.round(wr[q, 3] * 255); r['u'] = np.stack([uv[q, 0], 1 - uv[q, 1]], 1) if b.name in BERGAMBAR else 0
            r, ix = np.unique(r, return_inverse=True); ix = ix.reshape(-1); _, d = np.unique(ix, return_index=True); u = np.argsort(d); b2 = np.empty(len(u), int); b2[u] = np.arange(len(u)); r = r[u]; ix = b2[ix]  # titik diurutkan menurut pemakaian: indeksnya jadi berurutan dan gzip jauh lebih kecil
            p = r['p'][:, :3]; A = {'POSITION': isi(r['p'].copy(), 5122, 'VEC3', 34962, 8, normalized=True, min=p.min(0).tolist(), max=p.max(0).tolist()), 'NORMAL': isi(r['n'].copy(), 5120, 'VEC3', 34962, 4, normalized=True), 'COLOR_0': isi(r['c'].copy(), 5121, 'VEC4', 34962, 4, normalized=True)}
            if b.name in BERGAMBAR: A['TEXCOORD_0'] = isi(r['u'].copy(), 5126, 'VEC2', 34962)
            prim.append({'attributes': A, 'indices': isi(ix.reshape(-1).astype('<u2' if len(r) < 65535 else '<u4'), 5123 if len(r) < 65535 else 5125, 'SCALAR', 34963), 'material': 0 if satu else bh.index(b.name)})
        J['nodes'].append({'name': o.name, 'mesh': len(J['meshes']), 'scale': [k] * 3, **({'extras': {'roda': json.loads(o['roda'])}} if json.loads(o['roda']) else {})}); J['meshes'].append({'name': o.name, 'primitives': prim})
    while len(data) % 4: data.append(0)
    J['buffers'] = [{'byteLength': len(data)}]; t = json.dumps(J, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(berkas, 'wb').write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(t) + len(data), len(t), 0x4E4F534A) + t + struct.pack('<II', len(data), 0x004E4942) + data)

def gambar(O, folder):
    """pratinjau: tiap drone dari depan samping dan belakang atas"""
    s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.12, .16, .17, 1); s.render.resolution_x, s.render.resolution_y = 900, 620; s.view_settings.view_transform = 'Standard'
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT', 'CYCLES'):
        try: s.render.engine = e; break
        except TypeError: pass
    for p, e, z in (((3, 4, 5), 420, 3), ((-4, 1, 3), 160, 2), ((1, -5, 3), 200, 3)): L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.size = z; q = bpy.data.objects.new('l', L); q.location = p; q.rotation_euler = (-Vector(p)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(q)
    for n in WARNA:
        m = bpy.data.materials.get(n)
        if m: t = m.node_tree; q = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Color'; x = t.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = q.inputs['Base Color'].default_value[:3]; t.links.new(a.outputs[0], x.inputs[0]); t.links.new(x.outputs[0], q.inputs['Emission Color' if n in MENYALA else 'Base Color'])
    c = bpy.data.objects.new('k', bpy.data.cameras.new('k')); c.data.lens = 60; bpy.context.collection.objects.link(c); s.camera = c; os.makedirs(folder, exist_ok=True)
    for o in O:
        for q in O: q.hide_render = q is not o
        j = max(o.dimensions) * 2.05
        for n, d in (('depan', (.75, 1, .5)), ('belakang', (-.7, -1, .75)), ('atas', (0, -.25, 1))): d = Vector(d).normalized(); P0 = sum((Vector(p) for p in o.bound_box), Vector()) / 8; c.location = P0 + d * j; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); s.render.filepath = os.path.join(folder, f'{o.name}-{n}.png'); bpy.ops.render.render(write_still=True)

def utama(MODEL, nama, satu=None):
    """tanpa argumen: tulis public/3d/<nama>. `-- gambar <folder> [model ...]`: hanya pratinjau"""
    arg = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bpy.ops.wm.read_factory_settings(use_empty=True); O = []; keluar = os.path.join(AKAR, 'public', '3d', nama)
    for n, buat in MODEL.items():
        if arg[2:] and n not in arg[2:]: continue
        KASAR[0] = int(n.endswith('_jauh')); o = mesh(n, buat()); o.data.calc_loop_triangles(); O.append(o); print(f'  {n}: {len(o.data.loop_triangles)} segitiga, {[round(x, 2) for x in o.dimensions]}')
    if arg[:1] == ['gambar']: return gambar(O, arg[1])
    os.makedirs(os.path.dirname(keluar), exist_ok=True); tulis(O, keluar, satu); print(f'{keluar} {os.path.getsize(keluar) / 1024:.0f} KB')
