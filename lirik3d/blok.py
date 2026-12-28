"""Pustaka blok: gambar piksel 16x16 dibuat lewat kode, tidak menyalin gim mana pun."""
import numpy as np, colorsys, zlib
N, KOL = 16, 32                       # piksel per ubin, ubin per baris atlas
def hex3(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)
def _campur(rng, warna, petak=2, bobot=None):
    k = N // petak; i = rng.choice(len(warna), (k + 1, k + 1), p=bobot)
    a = np.kron(i, np.ones((petak, petak), int))[:N, :N]
    b = rng.choice(len(warna), (N, N)); a = np.where(rng.random((N, N)) < .35, b, a)
    return np.array([hex3(w) for w in warna])[a]
def bintik(r, *w): return _campur(r, w)
def halus(r, *w): return _campur(r, w, 4)
def papan(r, *w):
    a = _campur(r, w[:-1], 1) * .35 + np.array([hex3(w[i % (len(w)-1)]) for i in range(4)])[np.arange(N)//4][:, None] * .65
    a[3::4] = hex3(w[-1]); g = [3, 11, 6, 14]
    for i in range(4): a[i*4:i*4+3, g[i]] = hex3(w[-1])
    return a
def batang(r, *w):
    k = r.choice(len(w), N); return np.array([hex3(x) for x in w])[np.tile(k, (N, 1))] * r.uniform(.9, 1.08, (N, N, 1))
def bata(r, *w):
    a = _campur(r, w[:-1], 4)
    for y in range(4):
        a[y*4+3] = hex3(w[-1]); s = (y % 2) * 4
        for x in range(s, N, 8): a[y*4:y*4+4, x] = hex3(w[-1])
    return a
def genteng(r, *w):
    a = _campur(r, w, 4); a[3::4] *= .62; a[0::4] *= 1.12; a[:, 7::8] *= .8; return a
def kristal(r, *w):
    a = _campur(r, w[:-1], 4)
    for _ in range(5):
        x, y, l = *r.integers(0, N, 2), r.integers(3, 8)
        for i in range(l): a[(y - i//2) % N, (x + i) % N] = hex3(w[-1])
    return a
def wol(r, *w):
    a = _campur(r, w, 1); a[(np.arange(N)[:, None] + np.arange(N)//2) % 4 == 0] *= .93; return a
def bingkai(r, tepi, *w):
    a = _campur(r, w, 2); t = hex3(tepi); a[[0, -1]] = t; a[:, [0, -1]] = t; return a
def plester(r, *w):
    a = _campur(r, w[:-1], 4)*.6 + _campur(r, w[:-1], 1)*.4
    for _ in range(3): x, y = r.integers(0, N-4, 2); a[y, x:x+r.integers(2, 5)] = hex3(w[-1])
    return a
def garis(r, *w):
    a = _campur(r, w[:-1], 1); a[::5] = hex3(w[-1]); return a
def polos(r, w): return np.ones((N, N, 1)) * hex3(w)
# nama: (gambar atas, samping, bawah) atau satu gambar | sifat: nyala, kasar
B = {
 'rumput': [(bintik,'#6fae45','#7dbd4e','#629c3d','#8cc85a'), (bintik,'#8a6240','#7a5536','#97704b'), (bintik,'#7a5536','#8a6240')],
 'rumput_kering': [(bintik,'#c9a94f','#b89640','#d8bb63'), (bintik,'#8a6240','#7a5536'), (bintik,'#7a5536','#8a6240')],
 'rumput_malam': [(bintik,'#33605a','#2b534f','#3d6f63'), (bintik,'#4b3d42','#3f3339'), (bintik,'#3f3339','#4b3d42')],
 'salju_tanah': [(bintik,'#f4f8fc','#e8f0f8','#ffffff'), (bintik,'#8a6240','#7a5536','#97704b'), (bintik,'#7a5536','#8a6240')],
 'tanah': (bintik,'#8a6240','#7a5536','#97704b','#6d4a2e'), 'lumpur': (halus,'#5b4a3f','#4d3e35','#68564a'),
 'batu': (bintik,'#8b8d92','#7c7e84','#999ba0','#74767b'), 'batu_gelap': (bintik,'#4a4c56','#3e4049','#565864'),
 'kerikil': (bintik,'#8f8780','#6f6862','#aaa29a','#5e5852'), 'pasir': (bintik,'#e7d6a0','#dcc98f','#f0e2b4'),
 'pasir_senja': (bintik,'#e2a977','#d3976a','#edbb8b'), 'salju': (bintik,'#f7fafd','#ebf2f9','#ffffff'),
 'es': (kristal,'#8fb9f2','#7faced','#9fc6f7','#c9e2ff'), 'es_tua': (kristal,'#4d7fd6','#4373c9','#5b8de0','#8fb9f2'),
 'papan': (papan,'#b98a52','#c5965c','#ad7f49','#7f5a31'), 'papan_gelap': (papan,'#5e4030','#694938','#543829','#35231a'),
 'papan_merah': (papan,'#9c4435','#a84f3e','#8d3a2d','#5c231b'), 'papan_putih': (papan,'#ece4d6','#e2d8c7','#f5eee2','#b9ac97'),
 'kayu': [(garis,'#c7a36a','#b8935b','#8d6b3e'), (batang,'#6b4c32','#5d4029','#7b593c','#4f3622'), (garis,'#c7a36a','#b8935b','#8d6b3e')],
 'kayu_putih': [(garis,'#e8dcc0','#d8caa8','#a79a7c'), (batang,'#e9e6dd','#d9d5ca','#f3f1ea','#8f8c84'), (garis,'#e8dcc0','#d8caa8','#a79a7c')],
 'bata': (bata,'#b1553f','#a24a36','#bf634b','#d8c4b0'), 'bata_batu': (bata,'#8a8c93','#7b7d84','#96989f','#54565d'),
 'bata_putih': (bata,'#e9e1d2','#ded4c2','#f3ecdf','#b8ab95'), 'bata_ungu': (bata,'#7b6a94','#6e5e86','#897aa1','#4b3f5f'),
 'genteng': (genteng,'#b8513a','#a84732','#c65f45'), 'genteng_biru': (genteng,'#3d5f8f','#355480','#476b9e'),
 'genteng_ungu': (genteng,'#6e4668','#623d5d','#7b5174'), 'jerami': (garis,'#d9b45b','#c9a24b','#e6c670','#a5803a'),
 'daun': (bintik,'#4f8f3a','#437d31','#5da045','#2f5d24'), 'daun_tua': (bintik,'#2f6b45','#28603d','#387a50','#1b4630'),
 'daun_emas': (bintik,'#e0a02e','#cf8c22','#eeb645','#a86817'), 'daun_merah': (bintik,'#c9482f','#b53c26','#dc5b3d','#812414'),
 'sakura': (bintik,'#f3a9c4','#ea94b4','#fbc3d6','#d06f97'), 'daun_malam': (bintik,'#25524f','#1f4745','#2e615b','#153230'),
 'wol': (wol,'#d9dbe0','#cdd0d6','#e5e7eb'), 'wol_merah': (wol,'#c23b3b','#b33333','#d04848'), 'wol_kuning': (wol,'#f0bf3c','#e5b230','#f7cb52'),
 'wol_biru': (wol,'#3a67b5','#325ba4','#4674c4'), 'wol_hitam': (wol,'#24252b','#1d1e23','#2e3037'), 'wol_jingga': (wol,'#e67d2e','#d97024','#f08d42'),
 'kain': (halus,'#f1e6cf','#e8dbc0','#f7eedb'), 'emas': (bingkai,'#a8761c','#f6cf4e','#ecbf38','#ffe07a'), 'besi': (bingkai,'#6f747c','#c6cbd2','#b6bbc3','#d5d9df'),
 'karang_merah': (bintik,'#e2504a','#d13f3d','#ef6a5e','#b42f33'), 'karang_kuning': (bintik,'#f2c23b','#e4b02b','#fbd45d','#c8921b'),
 'karang_ungu': (bintik,'#a44fc4','#9341b3','#b665d3','#76309a'), 'karang_biru': (bintik,'#3a66dc','#2f57c8','#4f7cec','#2443a4'), 'karang_pink': (bintik,'#ee6fa8','#e05a97','#f78bbb','#bf4079'),
 'rumput_laut': (batang,'#2f7f5a','#256b4a','#3b956b'), 'kaca': (bingkai,'#dfeef7','#9cc7e6','#a9d1ed'), 'arang': (bintik,'#1c1b20','#141318','#26252b'),
 'jendela': ((bingkai,'#7a4a1e','#ffcf6b','#ffc24f','#ffdd8c'), 3.2), 'lampu': ((bingkai,'#c98a2c','#ffe3a0','#ffd37a','#fff0c8'), 6.), 'cahaya': ((halus,'#fff1cf','#ffe9b8','#fff7e2'), 5.),
 'cahaya_biru': ((halus,'#a9dcff','#93d0ff','#c4e8ff'), 4.), 'cahaya_pink': ((halus,'#ffb3dc','#ff9ccf','#ffc9e6'), 4.), 'lava': ((halus,'#ff7a1c','#ff9a2e','#f55a10','#ffc34d'), 4.5),
 'plester': (plester,'#e8dcc4','#dccfb4','#f0e6d2','#c9b897'), 'plester_kuning': (plester,'#e6b865','#d9a852','#efc778','#b98a3d'), 'plester_merah': (plester,'#c9705a','#bb614c','#d6826c','#964a39'), 'plester_biru': (plester,'#7ea6b4','#6f97a6','#90b6c3','#557b89'),
 'papan_hijau': (papan,'#4f8a78','#5b9886','#447a6a','#2c5448'), 'papan_biru': (papan,'#3d7396','#4781a6','#346585','#214560'), 'bunga_merah': (bintik,'#d8364a','#ef5a68','#3f8a3a','#ff8a94'), 'bunga_putih': (bintik,'#fbf6ea','#f0e3c8','#4c9840','#ffd257'),
 'daun_muda': (bintik,'#7cb84a','#6aa63e','#93cb5c','#4f8f3a'), 'batang_nyiur': (garis,'#a58a68','#967c5c','#6d563c'), 'jalan': (bata,'#c9a27a','#b98f68','#d6b38d','#8f6c4c'), 'jalan_bata': (bata,'#b56a4c','#a65c40','#c37a5a','#7a4431'), 'lumut': (bintik,'#5f7a48','#6f7d6a','#4f6a3c','#7f8a7a'),
 'batu_lumut': (bata,'#7f8a7c','#6f7d6a','#5f8048','#4c5a48'), 'sawah': (bintik,'#6fb23c','#83c548','#5a9a32','#a2da5c'), 'air_sawah': (halus,'#6fa9b8','#7db7c4','#8cc4cf'),
 'bulan': ((bintik,'#fdf3d8','#f6e8c4','#fff9e8','#ead7ab'), 1.5), 'neon_hijau': ((halus,'#8dffb0','#6ff79a','#b0ffc8'), 4.),
}
class Atlas:
    def __init__(s):
        s.p = N * KOL; s.rgb = np.zeros((s.p, s.p, 3)); s.nyala = np.zeros((s.p, s.p)); s.id = {}; s.n = 0; s.rata = {}
    def _isi(s, kode, nama, gelap=1.):
        kuat = 0.
        if isinstance(kode[0], tuple): kode, kuat = kode
        rng = np.random.default_rng(zlib.crc32(nama.encode())); g = np.clip(kode[0](rng, *kode[1:]), 0, 255) * gelap
        i = s.n; s.n += 1; y, x = divmod(i, KOL); q = np.s_[y*N:y*N+N, x*N:x*N+N]
        s.rgb[q] = g[::-1]; s.nyala[q] = kuat; return i
    def ambil(s, nama):
        """nama blok, '#rrggbb', atau '#rrggbb*3' (menyala kekuatan 3) -> (atas, samping, bawah)"""
        if nama in s.id: return s.id[nama]
        if nama.startswith('#'):
            h, _, k = nama.partition('*'); d = ((polos, h), float(k)) if k else (polos, h)
        elif nama in B: d = B[nama]
        else: raise KeyError(f"Blok '{nama}' tidak ada. Pilihan: {', '.join(sorted(B))}, atau warna '#rrggbb', atau '#rrggbb*3' untuk menyala.")
        t = [s._isi(k, nama + str(j)) for j, k in enumerate(d)] if isinstance(d, list) else [s._isi(d, nama)] * 3
        if s.n > KOL * KOL: raise ValueError('Terlalu banyak warna, maksimum 1024 ubin')
        s.id[nama] = tuple(t); return s.id[nama]
    def uv0(s, i): y, x = divmod(np.asarray(i), KOL); return x / KOL, y / KOL
def variasi(h, d=.06, rng=None):
    c = hex3(h) / 255; hh, l, sa = colorsys.rgb_to_hls(*c); l = min(1, max(0, l + d)); return '#%02x%02x%02x' % tuple(int(round(v*255)) for v in colorsys.hls_to_rgb(hh, l, sa))
