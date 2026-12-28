"""Mesin adegan: balok -> jala, bahan, langit, laut, kamera, gerak. Sumbu: x kanan, y menjauh, z atas. 1 satuan = 1 balok."""
import bpy, math, json, zlib, base64, numpy as np
from mathutils import Vector, Matrix, Euler
from .blok import Atlas, N, hex3
from . import huruf
HURUF = json.loads(zlib.decompress(base64.b85decode(huruf.DATA)))
HURUF['piksel']['C'] = [7, 0, '3e,7f,70,60,60,60,60,70,7f,3e']      # mulut lebar supaya tidak terbaca G
ARAH = [((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)],1), ((-1,0,0),[(0,1,0),(0,0,0),(0,0,1),(0,1,1)],1), ((0,1,0),[(1,1,0),(0,1,0),(0,1,1),(1,1,1)],1),
        ((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)],1), ((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)],0), ((0,0,-1),[(0,1,0),(1,1,0),(1,0,0),(0,0,0)],2)]
UV4 = np.array([(0,0),(1,0),(1,1),(0,1)], float)
def lin(h): c = hex3(h) / 255; return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)) + (1.,)
# ---------- laju ----------
def _e(p, j):
    p = min(1., max(0., p))
    if j == 'halus': return p * p * (3 - 2 * p)
    if j == 'masuk': return p ** 3
    if j == 'keluar': return 1 - (1 - p) ** 3
    if j == 'pegas': return 1 + 2.2 * (p - 1) ** 3 + 1.2 * (p - 1) ** 2 if p < 1 else 1.
    if j == 'pantul':
        for a, b, c in ((1/2.75, 0, 0), (2/2.75, 1.5/2.75, .75), (2.5/2.75, 2.25/2.75, .9375), (9, 2.625/2.75, .984375)):
            if p < a: return 7.5625 * (p - b) ** 2 + c
    if j == 'tahan': return 0. if p < 1 else 1.
    return p
def nilai(k, t):
    """k: fungsi t, angka, atau daftar (detik, nilai, laju)"""
    if callable(k): return np.asarray(k(t), float)
    if not isinstance(k, list): return np.asarray(k, float)
    if t <= k[0][0]: return np.asarray(k[0][1], float)
    for a, b in zip(k, k[1:]):
        if t < b[0]: return np.asarray(a[1], float) + (np.asarray(b[1], float) - np.asarray(a[1], float)) * _e((t - a[0]) / max(1e-6, b[0] - a[0]), b[2] if len(b) > 2 else 'halus')
    return np.asarray(k[-1][1], float)
# ---------- jala ----------
def jala(atlas, vox, skala=1., pivot=(0, 0, 0), vox2=None, rng=None, lepas=False, serat=False, bagi=0):
    P = np.array(list(vox), int).reshape(-1, 3); nm = list(vox.values())
    def ubin(daftar): c = {n: atlas.ambil(n) for n in set(daftar)}; return np.array([c[n] for n in daftar])
    T = ubin(nm); T2 = ubin([vox2.get(tuple(p), n) for p, n in zip(vox, nm)]) if vox2 else None
    lo = P.min(0) - 2; W = P.max(0) - lo + 3; kode = lambda q: ((q - lo) * (1, W[0], W[0] * W[1])).sum(1)
    K = np.sort(kode(P)); acak = np.random.default_rng(7).uniform(.92, 1.06, len(P)); V, U, U2, C, I = [], [], [], [], []
    for arah, sudut, sisi in ARAH:
        q = kode(P + arah); a = np.searchsorted(K, q); buka = np.ones(len(P), bool) if lepas else ~((a < len(K)) & (K[np.minimum(a, len(K)-1)] == q))
        i = np.where(buka)[0]
        if not len(i): continue
        V.append((P[i][:, None] + np.array(sudut)[None]).reshape(-1, 3)); e = .03
        for uu, tt in ((U, T), (U2, T2)):
            if tt is None: continue
            u, v = atlas.uv0(tt[i, sisi])
            if 0 < bagi:       # balok setengah: gambar blok membentang di 2-3 balok
                q0 = P[i]; a = (q0[:, 1] if arah[0] else q0[:, 0]) % bagi; b = (q0[:, 1] if arah[2] else q0[:, 2]) % bagi; w = (UV4 * (1 - 2*e/N) + e/N)[None]; uu.append((np.stack([u, v], 1)[:, None] + (np.stack([a, b], 1)[:, None] + w) / bagi / 32).reshape(-1, 2)); continue
            if serat:      # balok kecil: gambar blok membentang di banyak balok, bukan diulang di tiap balok
                g = P[i]; a = (g[:, 1] if arah[0] else g[:, 0]) % N; b = (g[:, 1] if arah[2] else g[:, 2]) % N; uu.append((np.stack([u + (a + .5) / N / 32, v + (b + .5) / N / 32], 1)[:, None] + UV4[None] * 1e-5).reshape(-1, 2)); continue
            w = (UV4 * (1 - 2*e/N) + e/N)[None]
            if sisi == 0:       # atas: tiap ubin diputar acak supaya coraknya tidak berulang
                k = (P[i] * (7, 13, 3)).sum(1) ** 2 % 4; w = np.stack([np.roll(w[0], j, 0) for j in range(4)])[k]
            uu.append((np.stack([u, v], 1)[:, None] + w / 32).reshape(-1, 2))
        C.append(acak[i] * (.97 if sisi == 1 else 1)); I.append(i)
    V = (np.concatenate(V) - np.array(pivot)) * skala; n = len(V) // 4
    me = bpy.data.meshes.new('j'); me.vertices.add(n*4); me.vertices.foreach_set('co', V.astype('f').ravel())
    me.loops.add(n*4); me.loops.foreach_set('vertex_index', np.arange(n*4, dtype='i')); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n*4, 4, dtype='i'))
    for nama, uu in (('uva', U), ('uvb', U2 or U)): me.uv_layers.new(name=nama).data.foreach_set('uv', np.concatenate(uu).astype('f').ravel())
    I = np.concatenate(I); me.attributes.new('corak', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate(C).astype('f'))
    me.attributes.new('sapu', 'FLOAT', 'FACE'); me.update(); me.validate(); return me, P[I]
CAP = dict(padat=30, gempal=26, piksel=10)      # tinggi huruf besar dalam piksel, lainnya 20
# ---------- simpul bahan ----------
class NT:
    def __init__(s, nt): s.t = nt; nt.nodes.clear()
    def n(s, tipe, _=None, **k):
        x = s.t.nodes.new(tipe)
        for a, b in k.items(): setattr(x, a, b)
        for i, v in (_ or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x
    def m(s, op, *a, clamp=False): return s.n('ShaderNodeMath', dict(enumerate(a)), operation=op, use_clamp=clamp).outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v
        return x.outputs[2]
    def ramp(s, f, titik):
        r = s.n('ShaderNodeValToRGB', {0: f}); e = r.color_ramp.elements
        while len(e) > 1: e.remove(e[0])
        for i, (p, h) in enumerate(titik):
            q = e[0] if i == 0 else e.new(p); q.position = p; q.color = lin(h)
        return r.outputs[0]
L = lambda **k: k
LANGIT = {
 'emas':   L(warna=[(0,'#ffe2a6'),(.08,'#ffc58c'),(.22,'#e9a9a0'),(.5,'#8f8fc6'),(1,'#4664ad')], matahari=(9,0), sinar=('#ffcf94',5.2), kuat=1.25, cakram=(.085,14), awan=(.5,'#fff0d8','#a98fb4'), bintang=.0, kabut=('#e9c3a8',.0025)),
 'cerah':  L(warna=[(0,'#ffeccb'),(.12,'#cfe3f2'),(.4,'#7fbdf0'),(1,'#3a7fd0')], matahari=(32,50), sinar=('#ffe3b8',5.4), kuat=1.2, cakram=(.03,14), awan=(.54,'#ffffff','#b7c8e2'), bintang=.0, kabut=('#d9e6ee',.0022)),
 'senja':  L(warna=[(0,'#ffb765'),(.10,'#ff9a6a'),(.28,'#d27f9b'),(.55,'#7d6cb0'),(1,'#3d4f96')], matahari=(7,0), sinar=('#ffb27a',4.2), kuat=.95, cakram=(.075,14), awan=(.52,'#ffd9b0','#9b6f96'), bintang=.0, kabut=('#f0a487',.0035)),
 'fajar':  L(warna=[(0,'#ffe0a8'),(.10,'#ffc7a6'),(.30,'#e7b4cf'),(.6,'#97b4ea'),(1,'#5f8ad8')], matahari=(12,0), sinar=('#ffdcae',4.6), kuat=1.05, cakram=(.075,14), awan=(.5,'#fff3e0','#c9a5c4'), bintang=.0, kabut=('#ffd8c0',.003)),
 'siang':  L(warna=[(0,'#d8efff'),(.15,'#a5d6fb'),(.5,'#5fabf0'),(1,'#2f77d2')], matahari=(42,140), sinar=('#fff3dc',5.), kuat=1.1, cakram=(.03,14), awan=(.5,'#ffffff','#b9cfe6'), bintang=.0, kabut=('#cfe8fb',.0025)),
 'malam':  L(warna=[(0,'#33427f'),(.12,'#222f69'),(.4,'#121b49'),(1,'#080d2b')], matahari=(38,-30), sinar=('#9db8ff',1.5), kuat=.9, cakram=(0,0), awan=(.46,'#4a5a9c','#1b2556'), bintang=1., kabut=('#26336d',.004)),
 'biru':   L(warna=[(0,'#8d86c9'),(.10,'#6a71bf'),(.35,'#3c4c9f'),(1,'#1a2766')], matahari=(25,-40), sinar=('#b9c2ff',1.8), kuat=1., cakram=(0,0), awan=(.5,'#a59fdc','#4a4f92'), bintang=.5, kabut=('#6c70b8',.004)),
 'badai':  L(warna=[(0,'#77848f'),(.2,'#56616d'),(.6,'#363f4b'),(1,'#232a35')], matahari=(40,30), sinar=('#c7d6e6',1.6), kuat=.9, cakram=(0,0), awan=(.7,'#8f9aa6','#39424e'), bintang=.0, kabut=('#5d6873',.008)),
 'laut':   L(warna=[(0,'#0d4f86'),(.25,'#1673ab'),(.6,'#3fb1d3'),(1,'#a4ecf0')], matahari=(72,20), sinar=('#bff2ff',4.), kuat=.9, cakram=(0,0), awan=(0,'#ffffff','#ffffff'), bintang=.0, kabut=('#125f97',.022)),
 'angkasa':L(warna=[(0,'#0c0a22'),(.4,'#07061a'),(1,'#03030d')], matahari=(28,-55), sinar=('#fff2e0',5.), kuat=.7, cakram=(0,0), awan=(.42,'#39235e','#0a0820'), bintang=1.6, kabut=('#07061a',0.)),
}
class Benda:
    """Kumpulan balok yang bisa digerakkan sebagai satu benda."""
    def __init__(s, d, nama='benda', skala=1., pivot=(0, 0, 0), induk=None):
        s.d, s.nama, s.skala, s.pivot, s.induk = d, nama, skala, pivot, induk; s.vox = {}; s.vox2 = {}; s.k = {}; s.sapuan = None; s.lepas = False
        s.o = bpy.data.objects.new(nama, None); d.isi.append(s); s.o.color = (1, -1, 0, 1); s.kembar = []
        d.sc.collection.objects.link(s.o)
        if induk is not None: s.o.parent = getattr(induk, 'o', induk)
    def blok(s, x, y, z, b, b2=None):
        k = (int(round(x)), int(round(y)), int(round(z)))
        if b is None: s.vox.pop(k, None)
        else:
            s.vox[k] = b
            if b2: s.vox2[k] = b2
        return s
    def kotak(s, a, b, blok, b2=None, rongga=False):
        a, b = [sorted((int(round(p)), int(round(q)))) for p, q in zip(a, b)], None
        for x in range(a[0][0], a[0][1] + 1):
            for y in range(a[1][0], a[1][1] + 1):
                for z in range(a[2][0], a[2][1] + 1):
                    if rongga and a[0][0] < x < a[0][1] and a[1][0] < y < a[1][1] and a[2][0] < z < a[2][1]: continue
                    s.blok(x, y, z, blok, b2)
        return s
    def bola(s, c, r, blok, b2=None, acak=.0, gepeng=1.):
        R = int(r + 2)
        for x in range(-R, R + 1):
            for y in range(-R, R + 1):
                for z in range(-R, R + 1):
                    if (x*x + y*y + (z / gepeng) ** 2) ** .5 <= r + s.d.rng.uniform(-acak, acak): s.blok(c[0]+x, c[1]+y, c[2]+z, blok if isinstance(blok, str) else s.d.rng.choice(blok), b2)
        return s
    def di(s, x, y, z=0): s.k['lokasi'] = (x, y, z); return s
    def putar(s, hadap=0, dongak=0, miring=0): s.k['putar'] = (dongak, miring, hadap); return s
    def gerak(s, apa, kunci):
        """apa: lokasi | putar (dongak, miring, hadap) | besar | nyala | musim | terang ; kunci: [(detik, nilai, laju)] atau fungsi t"""
        assert apa in ('lokasi', 'putar', 'besar', 'nyala', 'musim', 'terang', 'susun'), f'gerak tidak dikenal: {apa}'
        s.k[apa] = kunci; return s
    def salin(s, x, y, z=0, hadap=0, besar=1.): s.kembar.append((x, y, z, hadap, besar)); return s
    def rontok(s, kunci, arah=(0, 0, 8), sebar=4., urut=(0, 0, 1), gelombang=1.6, putaran=5.):
        """benda terurai balok demi balok. kunci: [(detik, 0 utuh .. 1 habis)]; dari 1 ke 0 = tersusun. arah = ke mana balok pergi, sebar = acaknya, urut = arah gelombang atau titik (x,y,z,'dari')"""
        s.lepas = True; s._rontok = getattr(s, '_rontok', []) + [(kunci, arah, sebar, urut, gelombang, putaran)]; return s
    def _pasang_rontok(s, me, P):
        c = ((P + .5 - np.array(s.pivot)) * s.skala).repeat(4, 0); u, inv = np.unique(P, axis=0, return_inverse=True); inv = inv.ravel(); r = np.random.default_rng(zlib.crc32(s.nama.encode()) % 9999); ac = r.normal(0, .6, (len(u), 3)); ac = ac[inv].repeat(4, 0); rr = r.random(len(u))[inv].repeat(4, 0)
        for n, a in (('pus', c), ('aca', ac)): me.attributes.new(n, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.astype('f').ravel())
        for j, (kunci, arah, sebar, urut, gel, putaran) in enumerate(s._rontok):
            q = np.linalg.norm(c - np.array(urut[:3], float), axis=1) if len(urut) == 4 else c @ np.array(urut, float); q = (q - q.min()) / max(1e-6, np.ptp(q)); me.attributes.new(f'tun{j}', 'FLOAT', 'POINT').data.foreach_set('value', (q * .8 + rr * .2).astype('f'))
            ng = bpy.data.node_groups.new('rontok', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = NT(ng); i = t.n('NodeGroupInput'); o = t.n('NodeGroupOutput')
            at = lambda n, ty: t.n('GeometryNodeInputNamedAttribute', {0: n}, data_type=ty).outputs[0]; k = t.n('ShaderNodeValue', name='K'); s.d.film.kurva(ng, 'nodes["K"].outputs[0].default_value', 0, s.d.bingkai, np.array([float(nilai(kunci, x)) for x in s.d.waktu]), True)
            p = t.m('SUBTRACT', t.m('MULTIPLY', k.outputs[0], 1 + gel), t.m('MULTIPLY', at(f'tun{j}', 'FLOAT'), gel), clamp=True); vm = lambda op, a, b=None, sc=None: t.n('ShaderNodeVectorMath', {0: a, **({1: b} if b is not None else {}), **({'Scale': sc} if sc is not None else {})}, operation=op).outputs[0]
            pus = at('pus', 'FLOAT_VECTOR'); aca = at('aca', 'FLOAT_VECTOR'); pos = t.n('GeometryNodeInputPosition').outputs[0]; besar = t.m('SUBTRACT', 1., t.m('MULTIPLY', t.m('SUBTRACT', p, .5), 2.02, clamp=True)); rel = vm('SCALE', vm('SUBTRACT', pos, pus), sc=besar); rel = t.n('ShaderNodeVectorRotate', {'Vector': rel, 'Axis': aca, 'Angle': t.m('MULTIPLY', p, putaran)}).outputs[0]
            of = vm('ADD', vm('SCALE', aca, sc=t.m('MULTIPLY', p, sebar)), vm('SCALE', tuple(map(float, arah)), sc=t.m('POWER', p, 2.))); sp = t.n('GeometryNodeSetPosition', {0: i.outputs[0], 'Position': vm('ADD', vm('ADD', pus, rel), of)}); ng.links.new(sp.outputs[0], o.inputs[0]); s.o.modifiers.new('rontok', 'NODES').node_group = ng
    def jadi(s):
        if s.vox:
            me, P = jala(s.d.film.atlas, s.vox, s.skala, s.pivot, s.vox2 or None, lepas=s.lepas, serat=s.skala < .3, bagi=round(1 / s.skala) if .3 <= s.skala < .8 else 0); me.materials.append(s.d.film.bahan)
            if s.sapuan:
                c = np.array(s.sapuan); r = np.random.default_rng(3).uniform(0, 1.6, len(P)); w = np.linalg.norm((P + .5 - np.array(s.pivot)) * s.skala - c, axis=1) + r
                me.attributes['sapu'].data.foreach_set('value', w.astype('f'))
            old = s.o; s.o = bpy.data.objects.new(s.nama, me); s.o.color = (1, -1, 0, 1); s.d.sc.collection.objects.link(s.o); s.o.parent = old.parent
            for ch in list(old.children): ch.parent = s.o
            bpy.data.objects.remove(old); s._bentuk(me, P)
            if getattr(s, '_rontok', None): s._pasang_rontok(me, P)
            for x, y, z, h, b in s.kembar:
                q = bpy.data.objects.new(s.nama, me); q.location = (x, y, z); q.rotation_euler = (0, 0, math.radians(h)); q.scale = (b,)*3; q.color = s.o.color; s.d.sc.collection.objects.link(q)
            if s.kembar and 'lokasi' not in s.k: s.o.hide_render = True; s.o.hide_viewport = True
    def _bentuk(s, me, P): pass
    def pancang(s):
        d, o = s.d, s.o; T = d.waktu
        def tulis(jalur, nilai2, idx=None):
            for i in range(nilai2.shape[1]):
                v = nilai2[:, i]; j = i if idx is None else idx[i]
                if np.ptp(v) < 1e-6: getattr(o, jalur)[j] = v[0]; continue
                d.film.kurva(o, jalur, j, d.bingkai, v)
        for apa, k in s.k.items():
            v = np.array([np.broadcast_to(nilai(k, t), (3,)) if apa in ('lokasi', 'putar', 'besar') else np.atleast_1d(nilai(k, t)) for t in T], float)
            if apa == 'lokasi': tulis('location', v)
            elif apa == 'putar': tulis('rotation_euler', np.radians(v))
            elif apa == 'besar': tulis('scale', np.maximum(v, 1e-4))
            elif apa in ('nyala', 'musim', 'terang'): tulis('color', v, [('nyala', 'musim', 'terang').index(apa)])
def _bezier(K, t):
    if t <= K[0][0]: return K[0][1]
    for i in range(len(K) - 1):
        a, b = K[i], K[i+1]
        if t <= b[0]:
            h = b[0] - a[0]; p = (t - a[0]) / h
            def tg(j):
                if j == 0: return (K[1][1] - K[0][1]) / (K[1][0] - K[0][0]) * K[0][2]
                if j == len(K) - 1: return (K[-1][1] - K[-2][1]) / (K[-1][0] - K[-2][0]) * K[-1][2]
                if K[j][2] == 0: return K[j][1] * 0
                a0, b0 = (K[j][1] - K[j-1][1]) / (K[j][0] - K[j-1][0]), (K[j+1][1] - K[j][1]) / (K[j+1][0] - K[j][0]); w = (K[j][0] - K[j-1][0]) / (K[j+1][0] - K[j-1][0]); return a0 * (1 - w) + b0 * w
            p2, p3 = p*p, p*p*p
            return (2*p3-3*p2+1)*a[1] + (p3-2*p2+p)*h*tg(i) + (-2*p3+3*p2)*b[1] + (p3-p2)*h*tg(i+1)
    return K[-1][1]
class Adegan:
    def __init__(s, film, nama, detik):
        s.film, s.nama, s.detik, s.sc = film, nama, detik, film.sc; s.rng = np.random.default_rng(zlib.crc32(nama.encode())); s.isi = []; s.katakata = []; s.bunyi = []
        n = int(round(detik * film.fps)); s.n = n; s.bingkai = np.arange(-1, n + 1); s.waktu = s.bingkai / film.fps; s.kam = []; s._kabut = None; s.goyang = .012; s._tutup = []; s.lampu2 = []; s.efek = []; s.latar = []; s.masuk = s.keluar = None; s._fokus = None; s._sabet = None
        s.langit('senja')
    # ----- irama dari sound pengguna
    def irama(s, i):
        P = s.film.peta; a = P['adegan'][i] if P and i < len(P['adegan']) else None; s.hentakan = a['hentakan'] if a else []; s.ketuk = a['ketuk'] if a else []; s.awal = sum(x[1] for x in s.film.daftar[:i]); s.ledakan = P['ledakan']['detik'] - s.awal if P else None
    def denyut(s, dasar=.6, puncak=1.4, apa='bas'):
        """angka yang mengikuti sound: apa = bas (berdenyut di pukulan bas), energi (keras pelannya), ketuk (tiap ketukan). Pakai di gerak('nyala'|'besar'|'terang', ...) atau lampu(kunci=...)"""
        P = s.film.peta
        if not P: return lambda t: dasar + (puncak - dasar) * .5
        if apa == 'ketuk': return lambda t: dasar + (puncak - dasar) * s.pukul(t)
        y = np.array(P[apa]); return lambda t: dasar + (puncak - dasar) * float(np.interp((t + s.awal) * P['fps'], np.arange(len(y)), y))
    def pukul(s, t): return max([math.exp(-(t - b) / .13) * (1. if any(abs(b - h) < .05 for h in s.hentakan) else .4) for b in s.ketuk if 0 <= t - b < 1] or [0.])
    # ----- langit dan cahaya
    def langit(s, nama='senja', ke=None, dari=0, sampai=None, **ubah):
        """nama kunci LANGIT; ke + dari/sampai: berubah ke langit lain. ubah: matahari=(tinggi, arah), awan=(banyak, terang, gelap), bintang, kuat, kabut=(warna, padat)"""
        for x in (nama, ke):
            if x and x not in LANGIT: raise KeyError(f"Langit '{x}' tidak ada. Pilihan: {', '.join(LANGIT)}")
        a = dict(LANGIT[nama], **ubah); s._langit = (a, dict(LANGIT[ke], **ubah.get('ubah_ke', {})) if ke else a, dari, sampai or s.detik); return s
    def kabut(s, warna, padat): s._kabut = (warna, padat); return s
    def lampu(s, x, y, z, warna='#ffc27a', kuat=60, jari=.4, kunci=None, induk=None):
        l = bpy.data.lights.new('lampu', 'POINT'); l.color = lin(warna)[:3]; l.energy = kuat * 10; l.shadow_soft_size = jari; o = bpy.data.objects.new('lampu', l); o.location = (x, y, z); s.sc.collection.objects.link(o)
        if induk is not None: s.lampu2.append((o, induk))
        if kunci: s.efek.append(lambda: s.film.kurva(l, 'energy', 0, s.bingkai, np.array([float(nilai(kunci, t)) * kuat * 10 for t in s.waktu]), True))
        return o
    # ----- benda
    def benda(s, nama='benda', skala=1., pivot=(0, 0, 0), induk=None): return Benda(s, nama, skala, pivot, induk)
    def air(s, z=0, warna='#1d4f86', ombak=.25, luas=400, kilap=.08, terang=.0, dangkal=None):
        """bidang air memantul. z boleh daftar kunci [(detik, tinggi)] supaya laut surut atau pasang. dangkal = ((x,y), (rx,ry), warna) air jernih di sekitar pulau"""
        zk = z if isinstance(z, list) else None; z = 0. if zk else z; me = bpy.data.meshes.new('air'); r = luas; me.from_pydata([(-r,-r,z),(r,-r,z),(r,r,z),(-r,r,z)], [], [(0,1,2,3)]); m = bpy.data.materials.new('air'); t = NT(m.node_tree)
        w = t.n('ShaderNodeValue'); s.film.kurva(m.node_tree, f'nodes["{w.name}"].outputs[0].default_value', 0, s.bingkai, s.waktu * .5, True)
        g = t.n('ShaderNodeNewGeometry'); h = 0
        for sk, k in ((.35, 1.), (1.3, .35)):
            p = t.n('ShaderNodeVectorMath', {0: g.outputs['Position'], 1: (sk, sk * 1.7, sk)}, operation='MULTIPLY'); no = t.n('ShaderNodeTexNoise', {'Vector': p.outputs[0], 'W': w.outputs[0], 'Scale': 1., 'Detail': 2.}, noise_dimensions='4D'); h = t.m('ADD', h, t.m('MULTIPLY', no.outputs[0], k))
        W = lin(warna)
        if dangkal:
            (cx, cy), (rx, ry), wd = dangkal; q = t.n('ShaderNodeVectorMath', {0: t.n('ShaderNodeVectorMath', {0: t.n('ShaderNodeVectorMath', {0: g.outputs['Position'], 1: (cx, cy, z)}, operation='SUBTRACT').outputs[0], 1: (1/rx, 1/ry, 0)}, operation='MULTIPLY').outputs[0]}, operation='LENGTH').outputs['Value']; q = t.m('ADD', q, t.m('MULTIPLY', t.m('SUBTRACT', h, .67), .5)); W = t.mix(t.m('MULTIPLY', t.m('SUBTRACT', 1.25, q), 2.2, clamp=True), lin(warna), lin(wd))
        b = t.n('ShaderNodeBump', {'Height': h, 'Strength': ombak, 'Distance': 1.}); bs = t.n('ShaderNodeBsdfPrincipled', {'Base Color': W, 'Roughness': kilap, 'IOR': 1.45, 'Normal': b.outputs[0], 'Emission Color': W, 'Emission Strength': terang})
        s.film.tutup_bahan(t, bs.outputs[0]); me.materials.append(m); o = bpy.data.objects.new('air', me); s.sc.collection.objects.link(o); s._air = z
        if zk: s.film.kurva(o, 'location', 2, s.bingkai, np.array([float(nilai(zk, t)) for t in s.waktu]))
        return o
    def tanah(s, tinggi, x, y, atas='rumput', isi='tanah', dalam=3, atas2=None, sapu=None, nama='tanah'):
        """tanah dari fungsi tinggi(x, y) (angka bulat atau None = kosong). atas boleh fungsi (x, y, z). atas2 + sapu=(pusat): berganti musim, lalu gerak('musim', ...)"""
        b = s.benda(nama)
        H = {(i, j): tinggi(i, j) for i in range(x[0], x[1] + 1) for j in range(y[0], y[1] + 1)}
        for (i, j), h in H.items():
            if h is None: continue
            h = int(round(h)); m = min([int(round(H[q])) if H.get(q) is not None else h - dalam for q in ((i+1, j), (i-1, j), (i, j+1), (i, j-1))] + [h]); a = atas(i, j, h) if callable(atas) else atas
            for z in range(min(h, m), h + 1): b.blok(i, j, z, a if z == h else (isi(i, j, z) if callable(isi) else isi), (atas2(i, j, h) if callable(atas2) else atas2) if atas2 and z == h else None)
        if atas2: b.sapuan = sapu or (0, 0, 0)
        return b
    def bising(s, x, y, skala=20., biji=0):
        """gelombang acak halus -1..1 untuk bukit"""
        r = np.random.default_rng(biji + 11); v = 0
        for i in range(5): a, p = r.uniform(0, 6.283, 2); f = (1 + i * .75) / skala * 2; v += math.sin((x * math.cos(a) + y * math.sin(a)) * f + p) / (1 + i * .6)
        return v / 2.6
    # ----- kata
    def kata(s, teks, di, tinggi=None, blok='cahaya', huruf='tebal', hadap=0, dongak=0, tebal=2, sisi=None, tepi=None, muncul='naik', mulai=0., tepat=None, lama=.5, jeda=.06, hilang=None, lengkung=0., renggang=1.5, terang=0., pas=.80, induk=None, baca=None):
        """Tulis kata sebagai benda. di = tengah bawah. hadap/dongak derajat (dongak=-90 rebah di tanah menghadap langit). muncul: naik|jatuh|susun|nyala|ketik|ada. hilang=(cara, detik): buyar|tenggelam|padam|ciut. tepat = detik kata terasa mendarat, pakai d.hentakan[i] (mulai dihitung mundur). tinggi kosong = ukuran dihitung sendiri supaya selebar `pas` (0.8 = 80%) layar saat dibaca. terang 0..1 = bercahaya sendiri"""
        otomatis = tinggi is None; tinggi = tinggi or 4.; F = HURUF[huruf]; cap = CAP.get(huruf, 20); px = tinggi / cap; renggang = {'piksel': 1.2, 'padat': 2.4, 'gempal': 1.6}.get(huruf, renggang) if renggang == 1.5 else renggang; G = []; x = 0
        for ch in teks:
            if ch == ' ': x += {'piksel': 5, 'padat': 9}.get(huruf, 8); continue
            c = ch if ch in F else ch.upper()
            if c not in F: raise KeyError(f"Huruf '{ch}' belum ada di gaya {huruf}")
            w, y0, rows = F[c]; G.append((x, w, y0, [int(r or '0', 16) for r in rows.split(',')])); x += w + renggang
        lebar = x - renggang; akar = s.benda('kata ' + teks, induk=induk); akar.di(*di).putar(hadap, dongak); hs = []
        sentuh = (len(G) - 1) / 2 * jeda + {'naik': .42, 'jatuh': .36, 'nyala': .3, 'ketik': .42}.get(muncul, 0) * lama if muncul not in ('susun', 'rakit') else (len(G) - 1) * jeda + lama * .75
        if tepat is not None: mulai = max(0., tepat - sentuh)
        for i, (x0, w, y0, rows) in enumerate(G):
            h = Huruf(s, teks + str(i), px, (w / 2, tebal / 2, 0), akar); n = len(rows); P = {(c, n - 1 - r + y0) for r, v in enumerate(rows) for c in range(w) if v >> (w - 1 - c) & 1}
            for (a, b) in P:
                w1 = blok if isinstance(blok, str) else blok(a + x0, b) if callable(blok) else blok[min(len(blok) - 1, max(0, int((1 - (b + .5) / cap) * len(blok))))]
                for y in range(tebal): h.blok(a, y, b, w1 if y == 0 or not sisi else sisi)
            if tepi:
                for (a, b) in {(a + u, b + v) for a, b in P for u in (-1, 0, 1) for v in (-1, 0, 1)}:
                    for y in range(1, tebal + 1): h.vox.setdefault((a, y, b), tepi)
            cx = (x0 + w / 2 - lebar / 2) * px; sudut = lengkung * (2 * cx / max(1e-6, lebar * px)); zz = -abs(math.sin(math.radians(sudut))) * abs(cx) * .5 * (1 if lengkung > 0 else -1); p = np.array((cx, 0, zz)); t0 = mulai + i * jeda; t1 = t0 + lama; K = {}
            h.k['putar'] = (0, sudut, 0); h.k['lokasi'] = tuple(p); h.titik = np.array([(a + .5 - w / 2, 0, b + .5) for a, b in P]) * px
            if muncul == 'naik': h.k['lokasi'] = [(t0, tuple(p - (0, 0, tinggi * 1.25))), (t1, tuple(p), 'pegas')]; h.k['besar'] = [(t0 - .01, 0), (t0, 1, 'tahan')]
            elif muncul == 'jatuh': h.k['lokasi'] = [(t0, tuple(p + (0, 0, tinggi * 5))), (t1, tuple(p), 'pantul')]; h.k['besar'] = [(t0 - .01, 0), (t0, 1, 'tahan')]
            elif muncul == 'nyala': h.k['nyala'] = [(t0, .03), (t0 + lama * .3, 1.25), (t0 + lama * .45, .3), (t1, 1.)]
            elif muncul == 'ketik': h.k['besar'] = [(t0, 0), (t1, 1, 'pegas')]
            elif muncul == 'susun': h.lepas = True; h.susun = [(t0, 1.), (t1 + .25, 0., 'keluar')]; h.k['besar'] = [(t0 - .01, 0), (t0, 1, 'tahan')]
            elif muncul == 'rakit': h.rontok([(t0, 1.), (t1 + .15, 0., 'keluar')], arah=(0, -tinggi * .8, tinggi * 1.6), sebar=tinggi * .8, urut=(1, 0, 1))
            elif muncul != 'ada': raise KeyError('muncul: naik, jatuh, susun, rakit, nyala, ketik, ada')
            if terang: h.k['terang'] = terang
            if hilang:
                c, t = hilang; t += i * .03
                if c == 'buyar': h.lepas = True; h.susun = (getattr(h, 'susun', None) or [(0, 0.)]) + [(t, 0.), (t + .8, 1.3, 'masuk')]; h.k['besar'] = (h.k.get('besar') or [(0, 1)]) + [(t + .55, 1), (t + .85, 0)]
                elif c == 'tenggelam': k = h.k['lokasi']; h.k['lokasi'] = (k if isinstance(k, list) else [(0, tuple(p))]) + [(t, tuple(p)), (t + .6, tuple(p - (0, 0, tinggi * 1.3)), 'masuk')]
                elif c == 'padam': h.k['nyala'] = (h.k.get('nyala') or [(0, 1)]) + [(t, 1), (t + .4, .03)]
                elif c == 'ciut': h.k['besar'] = (h.k.get('besar') or [(0, 1)]) + [(t, 1), (t + .3, 0, 'masuk')]
                elif c == 'rontok': h.rontok([(t, 0.), (t + .9, 1., 'masuk')], sebar=tinggi * .5, arah=(tinggi * .6, 0, tinggi * .5))
                else: raise KeyError('hilang: buyar, rontok, tenggelam, padam, ciut')
            hs.append(h)
        akhir = mulai + (len(G) - 1) * jeda + (lama if muncul != 'susun' else lama + .25)
        s.katakata.append(dict(mendarat=mulai + sentuh, teks=teks, huruf=hs, siap=akhir, habis=baca or (hilang[1] if hilang else s.detik), akar=akar, lebar=lebar * px, tinggi=tinggi, pas=pas if otomatis else None)); s.bunyi.append((mulai, muncul, len(G))); akar.lebar = lebar * px; return akar
    def tumpuk(s, baris, di, lebar=12., hadap=0, dongak=0, huruf='padat', celah=.16, tepat=None, selang=0., induk=None, **k):
        """beberapa baris kata rata kiri kanan jadi satu balok huruf (tiap baris dibesarkan sampai selebar `lebar`). di = tengah BAWAH tumpukan. tepat = detik baris pertama, boleh daftar per baris"""
        F = HURUF[huruf]; cap = CAP.get(huruf, 20); rg = {'piksel': 1.2, 'padat': 2.4, 'gempal': 1.6}.get(huruf, 1.5); sp = {'piksel': 5, 'padat': 9}.get(huruf, 8); T = []
        for b in baris: w = sum(sp if c == ' ' else F[c if c in F else c.upper()][0] + rg for c in b) - rg; T.append(lebar * cap / w)
        a = s.benda('tumpuk', induk=induk); a.di(*di).putar(hadap, dongak); z = sum(T) + celah * T[0] * (len(T) - 1); R = []
        for i, (b, t) in enumerate(zip(baris, T)):
            z -= t; tp = tepat[i] if isinstance(tepat, (list, tuple)) else None if tepat is None else tepat + i * selang; x = {q: (v[i] if isinstance(v, list) and q in ('blok', 'muncul', 'hilang') else v) for q, v in k.items()}
            R.append(s.kata(b, (0, 0, z), tinggi=t, huruf=huruf, tepat=tp, induk=a, **x)); z -= celah * T[0]
        a.tinggi = sum(T) + celah * T[0] * (len(T) - 1); a.baris = R; return a
    # ----- kamera
    def kamera(s, *k):
        """tiap kunci: (detik, posisi, lihat, {fov, miring, tegas})"""
        s.kam = [(q[0], np.array(q[1], float), np.array(q[2], float), q[3] if len(q) > 3 else {}) for q in k]; return s
    def pose(s, t):
        K = sorted(s.kam, key=lambda q: q[0]); g = lambda f: _bezier([(q[0], f(q), 0 if q[3].get('tegas') else 1 if q[3].get('lanjut') or 0 < i < len(K)-1 else 0) for i, q in enumerate(K)], t)
        if len(K) == 1: return K[0][1], K[0][2], K[0][3].get('fov', 50), K[0][3].get('miring', 0)
        p, l = g(lambda q: q[1]), g(lambda q: q[2]); fv, mr = 50., 0.; F, M = [], []; K = [(q[0], q[1], q[2], dict(q[3])) for q in K]
        for q in K: fv = q[3].get('fov', fv); mr = q[3].get('miring', mr); F.append(fv); M.append(mr)
        w = lambda V: float(_bezier([(q[0], np.float64(v), 0 if q[3].get('tegas') else 1 if q[3].get('lanjut') or 0 < i < len(K)-1 else 0) for i, (q, v) in enumerate(zip(K, V))], t)); return p, l, min(120, max(8, w(F))), w(M)
    def fokus(s, titik, bukaan=.25):
        """blur kedalaman: titik = (x,y,z) atau kunci [(detik, (x,y,z))]; bukaan = lebar lensa dalam balok, .1 halus sampai 1 kuat"""
        s._fokus = (titik, bukaan); return s
    def sabet(s, masuk=None, keluar=None, kuat=28):
        """potongan cepat tepat di ketukan: kamera menyabet ke kiri|kanan|atas|bawah|putar di ujung adegan. Pasangkan keluar adegan ini dengan masuk adegan berikutnya"""
        s._sabet = (masuk, keluar, kuat); return s
    def masuk_ubin(s, pos, blok, hadap=0, dongak=0, besar=1., lama=.8): s.masuk = (dict(pos=pos, hadap=hadap, dongak=dongak, besar=besar, lama=lama), blok); return s
    def keluar_ubin(s, pos, blok, hadap=0, dongak=0, besar=1., lama=.8): s.keluar = (dict(pos=pos, hadap=hadap, dongak=dongak, besar=besar, lama=lama), blok); return s
    def masuk_bingkai(s, pos, tinggi, hadap=0, dongak=0): s.masuk = (dict(pos=pos, hadap=hadap, dongak=dongak, besar=tinggi), None); return s
    def keluar_bingkai(s, pos, tinggi, hadap=0, dongak=0): s.keluar = (dict(pos=pos, hadap=hadap, dongak=dongak, besar=tinggi), None); return s
    def suara(s, *latar): s.latar += latar; return s
    def paskan(s):
        """ukur kata terhadap layar pada saat dibaca"""
        for k in s.katakata:
            if not k['pas'] or k['akar'].induk is not None: continue
            a = k['akar']; c = nilai(a.k['lokasi'], k['siap']); dg, mr, hd = np.radians(nilai(a.k['putar'], k['siap'])); x = np.array((math.cos(hd) * math.cos(mr), math.sin(hd) * math.cos(mr), 0)); up = np.array((math.sin(dg) * math.sin(hd), -math.sin(dg) * math.cos(hd), math.cos(dg))); K = []
            for t in np.linspace(k['siap'], min(k['siap'] + 1.3, max(k['siap'] + .02, min(k['habis'], s.detik - (s.keluar[0]['lama'] if s.keluar else 0)) - .1)), 5):
                p, l, fv, _ = s.pose(t); f = (l - p) / np.linalg.norm(l - p); r = np.cross(f, (0, 0, 1)); r /= max(1e-6, np.linalg.norm(r)); u = np.cross(r, f); T = math.tan(math.radians(fv / 2)); asp = s.film.rasio[0] / s.film.rasio[1]; layar = lambda q: ((q - p) @ r / max(.01, (q - p) @ f) / T / asp, (q - p) @ u / max(.01, (q - p) @ f) / T)
                e = .01; L, R, B = layar(c - x * e), layar(c + x * e), layar(c + up * e); m = layar(c); lx = abs(R[0] - L[0]) / 2 / e; ly = max(1e-6, math.dist((m[0] * asp, m[1]), (B[0] * asp, B[1])) / e); ruang = min(k['pas'], .90 - abs(m[0])); jauh = ruang < k['pas'] * .55; K.append((jauh, max(.05, min(2 * ruang / max(1e-6, lx) / k['lebar'], .36 / ly / k['tinggi']))))
            a.k['besar'] = float(min([v for j, v in K if not j] or [np.median([v for _, v in K])]))
    def tutup(s, warna, kunci): s._tutup = (warna, kunci); return s
class Huruf(Benda):
    susun = None
    def __init__(s, d, nama, px, pivot, akar): super().__init__(d, nama, px, pivot, akar)
    def _bentuk(s, me, P):
        if not s.susun: return
        r = np.random.default_rng(zlib.crc32(s.nama.encode())); o = s.o; o.shape_key_add(name='utuh'); kb = o.shape_key_add(name='buyar'); u, inv = np.unique(P, axis=0, return_inverse=True); inv = inv.ravel()
        a = r.normal(0, 1, (len(u), 3)); a = a / np.linalg.norm(a, axis=1)[:, None] * r.uniform(.6, 1.6, (len(u), 1)) * s.skala * 26; co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        ds = a[inv].repeat(4, 0); c = ((u + .5 - np.array(s.pivot)) * s.skala)[inv].repeat(4, 0); kb.data.foreach_set('co', (c + (co - c) * .35 + ds).astype('f').ravel()); kb.slider_max = 2.
        s.d.film.kurva(me.shape_keys, 'key_blocks["buyar"].value', 0, s.d.bingkai, np.array([float(nilai(s.susun, t)) for t in s.d.waktu]), True)
