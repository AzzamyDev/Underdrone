"""Alat bersama untuk uji: menyalakan server, membuka browser, mencatat hasil, menjalankan bagian bersamaan."""
import contextlib, os, pathlib, socket, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding='utf-8')
gagal = 0

def cek(nama, ok, info=''):
    global gagal
    gagal += not ok
    print(('LOLOS ' if ok else 'GAGAL ') + nama + (f'  [{info}]' if info != '' else ''), flush=True)

class Server:
    """Statistik kunjungan dimatikan supaya uji tidak mencemari data/statistik.json milik pemilik."""
    def __init__(self, env=None):
        self.env = env
        with socket.socket() as s:
            s.bind(('127.0.0.1', 0)); self.port = s.getsockname()[1]
        self.url = f'http://localhost:{self.port}/'; self.nyala()
    def nyala(self):
        self.p = subprocess.Popen(['node', 'server.js'], cwd=ROOT, env={'STATISTIK': 'mati', **os.environ, 'PORT': str(self.port), **(self.env or {})}, stdout=subprocess.DEVNULL)
        for _ in range(80):
            try: urllib.request.urlopen(self.url + 'status', timeout=1); return
            except OSError: time.sleep(.1)
        raise RuntimeError('server tidak menyala')
    def mati(self):
        self.p.terminate(); self.p.wait()

@contextlib.contextmanager
def buka(*argumen):
    """Server dan browser. Memakai Chromium Playwright, atau Chrome yang terpasang kalau belum ada."""
    srv = Server()
    try:
        with sync_playwright() as p:
            try: b = p.chromium.launch(args=list(argumen))
            except Exception: b = p.chromium.launch(channel='chrome', args=list(argumen))
            yield srv, b
            b.close()
    finally: srv.mati()

def halaman(b, url, galat, w=640, h=400):
    pg = b.new_page(viewport={'width': w, 'height': h}); pg.on('pageerror', lambda e: galat.append(str(e))); pg.goto(url)
    pg.wait_for_function('window.droneLiar', timeout=30000); return pg

def jalankan(berkas, bagian):
    """Tanpa argumen: semua bagian bersamaan. Dengan argumen: satu bagian saja."""
    if len(sys.argv) > 1:
        bagian[sys.argv[1]](); sys.exit(bool(gagal))
    ps = {n: subprocess.Popen([sys.executable, berkas, n], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8') for n in bagian}
    buruk = []
    for n, p in ps.items():
        out, _ = p.communicate(timeout=300); print(f'== {n}\n{out}', end='')
        if p.returncode: buruk.append(n)
    print('SEMUA LOLOS' if not buruk else 'GAGAL: ' + ', '.join(buruk)); sys.exit(bool(buruk))
