"""Ukur beban gambar: waktu per bingkai, segitiga, panggilan gambar, memori geometri, dan tangkapan layar.

    python tests/kinerja.py              ukur semua tingkat grafik
    python tests/kinerja.py acuan        simpan hasil ke tests/.kinerja/acuan.json dan tangkapan layar
    python tests/kinerja.py banding      ukur lagi, bandingkan dengan acuan.json
"""
import json, pathlib, sys, time
from alat import buka, halaman

AKAR = pathlib.Path(__file__).resolve().parent
KELUAR = AKAR / '.kinerja'
LOKASI = [(-300, 700), (-300, 1150), (-745, 900), (100, -620), (600, 900)]
ARAH = (0, 1.57, 3.14, 4.71)
TINGGI = (100, -640, 42)  # lapangan Monas, terbang tinggi

UKUR = r'''async (o) => {
  const G = droneLiar, R = G.R, gl = R.getContext(), buf = new Uint8Array(4);
  G.manual = true; G.setGQ(o.q); R.info.autoReset = false;
  const siap = () => G.MD.capung && G.VT[0].dk && Object.keys(G.RTM).length;
  for (let i = 0; i < 80 && !siap(); i++) await new Promise(r => setTimeout(r, 50));
  const memori = () => {
    let geo = 0, n = 0;
    G.S.traverse(m => {
      if (!m.geometry) return; n++;
      for (const a of Object.values(m.geometry.attributes)) geo += a.array.byteLength;
      if (m.geometry.index) geo += m.geometry.index.array.byteLength;
    });
    return {geo, mesh: n, tex: R.info.memory.textures, prog: R.info.programs.length};
  };
  const paksa = () => { gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, buf); };
  const satu = async (pasang) => {
    pasang();
    for (let i = 0; i < 10; i++) { G.sim(1/60); G.draw(1/60); if (i % 4 === 0) await new Promise(r => setTimeout(r)); }
    const t = [];
    for (let i = 0; i < 8; i++) {
      const a = performance.now(); G.draw(1/60); paksa(); t.push(performance.now() - a);
    }
    t.sort((x, y) => x - y);
    R.info.reset(); G.draw(1/60); paksa();
    return {ms: +t[t.length >> 1].toFixed(2), tri: R.info.render.triangles, call: R.info.render.calls};
  };
  const hasil = {q: o.q, rasio: R.getPixelRatio(), kota: [], tinggi: null, balapan: null, kecil: null, memori: null};
  for (const [x, z] of o.lokasi) for (const w of o.arah) {
    const r = await satu(() => { G.toCity(x, z, w); Object.assign(G.me, {X: x, Z: z, y: 6, yw: w, v: 0}); });
    hasil.kota.push({x, z, w, ...r});
  }
  hasil.tinggi = await satu(() => { G.toCity(o.tinggi[0], o.tinggi[1], 0); Object.assign(G.me, {X: o.tinggi[0], Z: o.tinggi[1], y: o.tinggi[2], yw: 0, v: 0}); });
  hasil.balapan = await satu(() => { G.start(G.EV[1]); G.me.p = G.TR[G.EV[1].t].L * .35; for (let i = 0; i < 8; i++) G.sim(1/60); });
  hasil.memori = memori();
  /* beban piksel: resolusi setengah. Kalau waktu turun jauh, yang mahal adalah piksel, bukan segitiga */
  const rasio = R.getPixelRatio();
  R.setPixelRatio(rasio * .5); R.setSize(innerWidth, innerHeight, false);
  hasil.kecil = await satu(() => { G.toCity(-300, 700, 0); Object.assign(G.me, {X: -300, Z: 700, y: 6, yw: 0, v: 0}); });
  R.setPixelRatio(rasio); R.setSize(innerWidth, innerHeight, false);
  const ms = hasil.kota.map(k => k.ms), tri = hasil.kota.map(k => k.tri), call = hasil.kota.map(k => k.call);
  const med = a => { const b = [...a].sort((x, y) => x - y); return b[b.length >> 1]; };
  hasil.ringkas = {ms: med(ms), msMax: Math.max(...ms), tri: med(tri), triMax: Math.max(...tri), call: med(call), callMax: Math.max(...call),
    tinggi: hasil.tinggi.ms, balapan: hasil.balapan.ms, kecil: hasil.kecil.ms, piksel: +(hasil.kecil.ms / Math.max(.01, hasil.kota.find(k => k.x === -300 && k.z === 700 && k.w === 0).ms)).toFixed(2)};
  return hasil;
}'''


def ukur(simpan=False, banding=False):
    KELUAR.mkdir(exist_ok=True)
    acuan = json.loads((KELUAR / 'acuan.json').read_text(encoding='utf-8')) if banding and (KELUAR / 'acuan.json').exists() else None
    semua = {}
    with buka('--enable-gpu', '--ignore-gpu-blocklist') as (srv, b):
        galat = []
        pg = halaman(b, srv.url, galat, 960, 540)
        pg.wait_for_function('droneLiar.MD.capung && droneLiar.VT[0].dk', timeout=30000)
        for q in (0, 1, 2):
            r = pg.evaluate(UKUR, {'q': q, 'lokasi': LOKASI, 'arah': ARAH, 'tinggi': TINGGI})
            semua[str(q)] = r
            s = r['ringkas']
            print(f"GQ {q}: kota {s['ms']:.1f} ms (maks {s['msMax']:.1f}), {s['tri']} segitiga, {s['call']} panggilan, "
                  f"tinggi {s['tinggi']:.1f} ms, balapan {s['balapan']:.1f} ms, "
                  f"setengah resolusi {s['kecil']:.1f} ms (rasio {s['piksel']:.2f}), "
                  f"geometri {r['memori']['geo'] / 1e6:.1f} MB", flush=True)
            if acuan and str(q) in acuan:
                a = acuan[str(q)]['ringkas']
                print(f"  vs acuan: {s['ms'] - a['ms']:+.1f} ms, {s['tri'] - a['tri']:+d} segitiga, {s['call'] - a['call']:+d} panggilan", flush=True)
            if simpan:
                pg.evaluate(f"() => {{ const G = droneLiar; G.setGQ({q}); G.toCity(-300, 700, 0); Object.assign(G.me, {{X: -300, Z: 700, y: 6, yw: 0, v: 0}}); G.draw(1/60) }}")
                pg.screenshot(path=str(KELUAR / f'gq{q}.png'))
                pg.evaluate("() => { const G = droneLiar; G.toCity(100, -640, 0); Object.assign(G.me, {X: 100, Z: -640, y: 42, yw: 0, v: 0}); G.draw(1/60) }")
                pg.screenshot(path=str(KELUAR / f'gq{q}-tinggi.png'))
        if galat:
            print('GALAT', galat[:4], flush=True)
            sys.exit(1)
    if simpan:
        (KELUAR / 'acuan.json').write_text(json.dumps(semua, indent=2), encoding='utf-8')
        print('acuan disimpan di tests/.kinerja/', flush=True)
    elif not banding:
        (KELUAR / 'terakhir.json').write_text(json.dumps(semua, indent=2), encoding='utf-8')
    return semua


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    t0 = time.time()
    ukur(simpan=arg == 'acuan', banding=arg == 'banding')
    print(f'selesai {time.time() - t0:.0f} dtk', flush=True)
