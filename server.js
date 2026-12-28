'use strict';
/* Underdrone - server online. Pemain dikenali dari sesi browser, tanpa login.
   Server hanya meneruskan keadaan antar pemain dalam satu ruang. Yang disimpan ke disk hanya angka statistik kunjungan, lihat statistik.js. */
const http = require('http'), fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto');
const { WebSocketServer } = require('ws');

const PORT = +process.env.PORT || 3000;
const MAX_PER_ROOM = +process.env.MAX_PER_ROOM || 16;   // pemain per ruang
const MAX_TOTAL = +process.env.MAX_TOTAL || 200;        // pemain di seluruh server
const MAX_MSG = 4096, RATE = 40, BURST = 80;            // ukuran dan laju pesan
const KEYS = new Set(['look', 'q', 'rc']);              // hanya data yang dipakai game
/* STATISTIK: letak berkas statistik, atau "mati" untuk mencatat di memori saja */
const BERKAS = process.env.STATISTIK || path.join(__dirname, 'data', 'statistik.json'), stat = require('./statistik')(BERKAS === 'mati' ? '' : path.resolve(BERKAS));

/* berkas statis */
const files = {};
for (const [url, name, type] of [['/', 'index.html', 'text/html; charset=utf-8'], ['/three.min.js', 'three.min.js', 'text/javascript; charset=utf-8'], ['/kota.js', 'kota.js', 'text/javascript; charset=utf-8'], ['/visitors', 'visitors.html', 'text/html; charset=utf-8'], ['/3d/drone.glb', '3d/drone.glb', 'model/gltf-binary'], ['/3d/kendaraan.glb', '3d/kendaraan.glb', 'model/gltf-binary'], ['/3d/pohon.glb', '3d/pohon.glb', 'model/gltf-binary'], ['/3d/bangunan.glb', '3d/bangunan.glb', 'model/gltf-binary'], ['/3d/rintangan.glb', '3d/rintangan.glb', 'model/gltf-binary'], ...['gedung', 'mal', 'pabrik', 'taman', 'stasiun'].map(n => [`/3d/tempat/${n}.glb`, `3d/tempat/${n}.glb`, 'model/gltf-binary']),
  ...fs.readdirSync(path.join(__dirname, 'public/suara')).map(n => ['/suara/' + n, 'suara/' + n, n.endsWith('.mp3') ? 'audio/mpeg' : 'application/json']),
  ...['ikon', 'promo', 'ui'].flatMap(d => fs.readdirSync(path.join(__dirname, 'public', d)).map(n => [`/${d}/${n}`, `${d}/${n}`, { '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp' }[path.extname(n)]])).filter(f => f[2])]) {
  const raw = fs.readFileSync(path.join(__dirname, 'public', name));
  files[url] = { type, raw, gz: /mpeg|png|jpeg|webp/.test(type) ? null : zlib.gzipSync(raw), tag: '"' + crypto.createHash('sha1').update(raw).digest('hex').slice(0, 16) + '"' };
}
files['/index.html'] = files['/']; files['/visitors/'] = files['/visitors'];

const server = http.createServer((req, res) => {
  const url = (req.url || '/').split('?')[0];
  if (url === '/status') { res.writeHead(200, { 'Content-Type': 'application/json' }); return res.end(JSON.stringify({ ok: true, pemain: total, ruang: rooms.size })); }
  if (url === '/visitors/data') { const isi = stat.ringkas([...rooms.values()].flatMap(r => [...r.values()])); res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff' }); return res.end(req.method === 'HEAD' ? undefined : isi); }
  const f = files[url];
  if (!f || (req.method !== 'GET' && req.method !== 'HEAD')) { res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }); return res.end('Tidak ditemukan'); }
  const h = { 'Content-Type': f.type, ETag: f.tag, 'Cache-Control': 'no-cache', 'X-Content-Type-Options': 'nosniff', Vary: 'Accept-Encoding' };
  if (req.headers['if-none-match'] === f.tag) { res.writeHead(304, h); return res.end(); }
  const gz = f.gz && /\bgzip\b/.test(req.headers['accept-encoding'] || '');
  if (gz) h['Content-Encoding'] = 'gzip';
  res.writeHead(200, h); res.end(req.method === 'HEAD' ? undefined : gz ? f.gz : f.raw);
});

/* ruang: nama -> Map(peer -> pemain) */
const rooms = new Map(); let total = 0;
const send = (c, o) => { if (c.ws.readyState === 1 && c.ws.bufferedAmount < 262144) c.ws.send(typeof o === 'string' ? o : JSON.stringify(o)); };
const cast = (room, o, not) => { const s = JSON.stringify(o); for (const c of room.values()) if (c !== not) send(c, s); };
const leave = c => {
  const room = rooms.get(c.room);
  if (!room || room.get(c.peer) !== c) return;
  room.delete(c.peer); total--; cast(room, { k: 'bye', peer: c.peer });
  if (!room.size) rooms.delete(c.room);
};

const wss = new WebSocketServer({
  server, path: '/ws', maxPayload: MAX_MSG,
  /* hanya halaman dari alamat yang sama yang boleh menyambung */
  verifyClient: ({ origin, req }) => { try { return !origin || new URL(origin).host === (req.headers['x-forwarded-host'] || req.headers.host); } catch { return false; } }
});
wss.on('connection', ws => {
  const c = { ws, peer: '', room: '', p: {}, alive: true, tok: BURST, at: Date.now() };
  const hello = setTimeout(() => ws.terminate(), 8000);
  ws.on('error', () => {});
  ws.on('pong', () => { c.alive = true; });
  ws.on('close', () => { clearTimeout(hello); stat.detak(c); leave(c); });
  ws.on('message', (buf, bin) => {
    if (bin) return;
    const now = Date.now(); c.tok = Math.min(BURST, c.tok + (now - c.at) * RATE / 1000); c.at = now;
    if (c.tok < 1) return; c.tok--;
    let m; try { m = JSON.parse(buf); } catch { return; }
    if (!m || typeof m !== 'object') return;
    stat.detak(c);
    if (m.k === 'hi' && !c.peer) {
      if (typeof m.sid !== 'string' || typeof m.room !== 'string' || !/^[a-z0-9]{16,40}$/.test(m.sid) || !/^[a-z0-9-]{1,24}$/.test(m.room)) return ws.close(1008, 'data salah');
      /* vid: kode acak tetap milik browser, hanya untuk statistik. Seperti sid, tidak pernah dikirim ke pemain lain */
      if (!c.st) stat.hadir(c, typeof m.vid === 'string' && /^[a-z0-9]{16,40}$/.test(m.vid) ? m.vid : m.sid);
      /* sesi rahasia milik browser tidak pernah dikirim ke pemain lain */
      const peer = crypto.createHash('sha256').update(m.sid).digest('hex').slice(0, 16);
      let room = rooms.get(m.room); const old = room && room.get(peer);
      if (old) { leave(old); old.ws.close(4001, 'diganti'); room = rooms.get(m.room); }
      if (total >= MAX_TOTAL || (room && room.size >= MAX_PER_ROOM)) return ws.close(4002, 'penuh');
      if (!room) rooms.set(m.room, room = new Map());
      clearTimeout(hello); c.peer = peer; c.room = m.room; room.set(peer, c); total++; stat.ramai(total);
      send(c, { k: 'all', me: peer, peers: [...room.values()].filter(o => o !== c).map(o => [o.peer, o.p]) });
      return cast(room, { k: 'u', peer, p: {} }, c);
    }
    if (m.k === 'st' && c.peer) return stat.keadaan(c, m.m, m.b);
    if (m.k === 'p' && c.peer && m.p && typeof m.p === 'object') {
      const out = {}; for (const k of Object.keys(m.p)) if (KEYS.has(k)) { if (m.p[k] === null) delete c.p[k]; else c.p[k] = m.p[k]; out[k] = m.p[k]; }
      const room = rooms.get(c.room); if (room && Object.keys(out).length) cast(room, { k: 'u', peer: c.peer, p: out }, c);
    }
  });
});
setInterval(() => { for (const room of rooms.values()) for (const c of [...room.values()]) { if (!c.alive) { c.ws.terminate(); continue; } c.alive = false; try { c.ws.ping(); } catch {} } }, 5000).unref();

server.listen(PORT, () => {
  console.log(`Underdrone siap: http://localhost:${PORT}`);
  for (const l of Object.values(require('os').networkInterfaces()).flat()) if (l && l.family === 'IPv4' && !l.internal) console.log(`Satu WiFi:       http://${l.address}:${PORT}`);
});
