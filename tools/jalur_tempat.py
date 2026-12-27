"""Menyalin jalur balapan dan kotak tabrakan tiap tempat rintangan dari game ke tools/jalur-tempat.json.

    python tools/jalur_tempat.py      perlu Playwright, jalankan setelah mengubah rute atau dinding di "Tempat rintangan"

Dipakai tools/tempat.py supaya hiasan tidak menghalangi lintasan. Koordinat setempat, meter. """
import json, os, sys
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(AKAR, 'tests')); sys.dont_write_bytecode = True
from alat import buka, halaman
with buka() as (srv, b):
    d = halaman(b, srv.url, []).evaluate('''() => { const G = droneLiar, o = {}, f = v => Math.round(v * 100) / 100; for (const v of G.TMP) { const t = G.TR[v.tr], K = new Set(); for (let x = -90; x <= 90; x += 6) for (let z = -60; z <= 60; z += 6) for (const k of G.near(v.x + x, v.z + z)) if (!k.r && Math.hypot(k.cx - v.x, k.cz - v.z) < 90) K.add(k);
      o[v.id] = {jalur: t.px.map((x, i) => [f(x - v.x), f(t.py[i]), f(t.pz[i] - v.z), f(t.ww[i]), f(t.tt[i])]), kotak: [...K].map(k => [f(k.cx - v.x), f(k.cz - v.z), f(k.ux), f(k.uz), f(k.a), f(k.b), f(k.y0), f(k.H)])} } return o }''')
json.dump(d, open(os.path.join(AKAR, 'tools', 'jalur-tempat.json'), 'w'), separators=(',', ':')); print({k: (len(v['jalur']), len(v['kotak'])) for k, v in d.items()})
