"""Pengolah suara: rekaman mentah di tools/.suara/ menjadi public/suara/*.mp3 dan daftar.json.

    pip install numpy          sekali saja, perlu juga ffmpeg
    python tools/suara.py

Rekaman mentah dibuat di ElevenLabs (Sound Effects v3 dan Music v2.5) dengan prompt di bawah, lalu
disimpan sebagai tools/.suara/<nama>.mp3. Yang dikerjakan di sini: menyamakan keras suara, mencari titik
putar musik yang tidak terdengar, dan menambah bantalan TEPI di kedua ujung suara berulang. Bantalan itu
perlu karena MP3 bisa bergeser beberapa milidetik saat dibuka browser; game memutar dari TEPI sampai
TEPI + panjang di daftar.json.
"""
import json, pathlib, subprocess
import numpy as np

AKAR = pathlib.Path(__file__).resolve().parent.parent
MENTAH, HASIL = AKAR / 'tools/.suara', AKAR / 'public/suara'
SR, TEPI = 44100, .1

BILAH = ' Steady constant RPM, close microphone, dry, mono, no music, no wind, no doppler, seamless loop.'
MESIN = ' Constant speed, mono, dry, no horn, no music, no voices, seamless loop, 4 seconds.'
# nama: (jenis, detik, prompt)
SUARA = {
    'menu': ('musik', 96, 'Instrumental, moody late-night garage electronica, 100 BPM, A minor. Deep analog sub bass, dusty breakbeat, muted electric guitar licks, warm synth pads, subtle Indonesian gamelan and suling flute samples chopped as texture. Feeling: rainy Jakarta night, neon workshop, anticipation before a street race. Clean mix, restrained energy, no vocals, no big drop, seamless loop, no fade in or fade out.'),
    'kota': ('musik', 96, 'Instrumental, night-drive synthwave mixed with downtempo UK garage, 112 BPM, D minor. Rolling bassline, soft shuffled drums, airy arpeggios, distant kendang percussion and light angklung accents. Feeling: gliding above wet Jakarta streets between skyscrapers, free and calm but moving. Leave space in the mids for drone motor sounds. No vocals, no sudden changes, seamless loop, no fade in or fade out.'),
    # bilah0 sampai bilah4 mengikuti urutan baling-baling di SHOP
    'bilah0': ('putar', 6, 'Small quadcopter drone hovering, balanced mid-pitched electric motor buzz, smooth and neutral.' + BILAH),
    'bilah1': ('putar', 6, 'Racing drone with two-blade propellers, high-pitched sharp whine, thin and aggressive, slight raspy edge.' + BILAH),
    'bilah2': ('putar', 6, 'Agile FPV drone with five-blade propellers, dense tight buzz, fast flutter, crisp high mids.' + BILAH),
    'bilah3': ('putar', 6, 'Heavy drone with wide four-blade propellers, low deep hum, soft air chopping, calm and powerful.' + BILAH),
    'bilah4': ('putar', 6, 'Premium racing drone with six carbon-fiber propellers, smooth turbine-like whir, refined, faint electric harmonics.' + BILAH),
    'cas-mulai': ('sekali', 1, 'Electric charger plug connecting, solid magnetic click followed by a short rising electronic power-up tone, 1 second, dry.'),
    'cas': ('putar', 4, 'Electric vehicle fast charger running, soft 60 Hz hum with a gentle pulsing energy shimmer, steady, 4 seconds, seamless loop.'),
    'cas-penuh': ('sekali', 1, 'Battery fully charged notification, two bright clean ascending chimes, friendly, 1 second, dry.'),
    'mobil': ('putar', 4, 'Small petrol city car driving slowly, soft engine hum with light tyre noise on wet asphalt.' + MESIN),
    'suv': ('putar', 4, 'Diesel SUV cruising, low engine rumble, wide tyres on wet asphalt.' + MESIN),
    'angkot': ('putar', 4, 'Old Indonesian minivan, rattling worn petrol engine, loose body panels vibrating.' + MESIN),
    'bus': ('putar', 4, 'Large city bus cruising, deep diesel rumble, faint air system hiss.' + MESIN),
    'truk': ('putar', 4, 'Medium box truck, rough diesel clatter, cargo box vibrating.' + MESIN),
    'bajaj': ('putar', 4, 'Three-wheeled auto rickshaw, small single-cylinder engine, fast puttering, metallic rattle.' + MESIN),
    'motor': ('putar', 4, '110cc automatic scooter riding by at steady speed, light smooth four-stroke buzz.' + MESIN),
    'sport': ('putar', 4, '250cc sport motorcycle at steady mid RPM, tight throaty twin-cylinder growl.' + MESIN),
    'krl': ('putar', 4, 'Electric commuter train passing on an elevated track, motor whine, rhythmic rail joints clacking.' + MESIN),
    'klakson': ('sekali', .6, 'Short friendly double beep from a small Indonesian car horn, half a second, dry, outdoors.'),
}

def baca(p, kanal):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', str(kanal), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, kanal).astype(float)

def tulis(nama, x, laju):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-map_metadata', '-1', '-c:a', 'libmp3lame', '-b:a', laju, str(HASIL / f'{nama}.mp3')], input=x.astype(np.float32).tobytes(), check=True)

def ratakan(x, rms):
    x = x * 10 ** (rms / 20) / np.sqrt(np.mean(x ** 2)); return x * min(1, .89 / np.abs(x).max())

def spektrum(m, langkah=512, n=2048):
    """Spektrogram kasar 40 pita, tiap bingkai dinormalkan."""
    k = (len(m) - n) // langkah; f = np.fft.rfftfreq(n, 1 / SR); batas = np.geomspace(40, 12000, 41); pita = np.digitize(f, batas); w = np.hanning(n); S = np.empty((k, 40))
    for i in range(k):
        s = np.abs(np.fft.rfft(m[i * langkah:i * langkah + n] * w)) ** 2; S[i] = np.bincount(pita, s, 42)[1:41]
    S = np.log10(S + 1e-3); S -= S.mean(0); return S / (S.std() + 1e-9)

def titik_putar(x, bar):
    """Dua titik berjarak bulat dalam bar yang bunyinya paling mirip, digeser sampai gelombangnya berimpit."""
    m, H = x.mean(1), 512; S = spektrum(m); w = int(2 * bar * SR / H); terbaik = None
    for nb in range(int(len(m) / SR / bar) - 3, 23, -1):
        if nb % 4: continue
        d = round(nb * bar * SR / H); beda = ((S[d:] - S[:-d]) ** 2).mean(1); halus = np.convolve(beda, np.ones(w) / w, 'valid')
        for i in range(int(.5 * SR / H), len(halus), 8):
            if terbaik is None or halus[i] < terbaik[0]: terbaik = (halus[i], (i + w // 2) * H, nb)
    skor, a, nb = terbaik; d0 = round(nb * bar * SR); n = SR; q = m[a:a + n]; r = 2000
    kor = [q @ m[a + d0 + g:a + d0 + g + n] for g in range(-r, r + 1)]; d = d0 + int(np.argmax(kor)) - r
    return a, d, nb, skor, max(kor) / (q @ q)

def main():
    HASIL.mkdir(exist_ok=True); daftar = {}
    for nama, (jenis, _, _) in SUARA.items():
        p = MENTAH / f'{nama}.mp3'
        if not p.exists(): raise SystemExit(f'tidak ada {p}')
        t = round(TEPI * SR); info = ''
        if jenis == 'sekali':
            x = ratakan(baca(p, 1), -18); tulis(nama, x, '96k'); daftar[nama] = 0
        elif jenis == 'putar':
            x = ratakan(baca(p, 1), -20); daftar[nama] = round(len(x) / SR, 5); info = f'sambungan {abs(x[0, 0] - x[-1, 0]):.3f}, langkah wajar {np.percentile(np.abs(np.diff(x[:, 0])), 99):.3f}'
            tulis(nama, np.concatenate([x[-t:], x, x[:t]]), '80k')
        else:
            x = ratakan(baca(p, 2), -17); a, d, nb, skor, kor = titik_putar(x, 240 / {'menu': 100, 'kota': 112}[nama]); f = round(.06 * SR); k = np.linspace(0, 1, f)[:, None]
            # ujung akhir dilebur ke bunyi tepat sebelum titik awal
            y = x[a:a + d].copy(); y[-f:] = y[-f:] * (1 - k) + x[a - f:a] * k; daftar[nama] = round(d / SR, 5); info = f'mulai {a / SR:.2f}, {nb} bar, beda {skor:.2f}, kemiripan gelombang {kor:.2f}'
            tulis(nama, np.concatenate([y[-t:], y, y[:t]]), '128k')
        print(f'{nama:10} {daftar[nama]:8.3f} dtk {(HASIL / (nama + ".mp3")).stat().st_size // 1024:5} KB  {info}')
    (HASIL / 'daftar.json').write_text(json.dumps(daftar, separators=(',', ':')) + '\n')

if __name__ == '__main__': main()
