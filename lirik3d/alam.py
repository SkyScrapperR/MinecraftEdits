"""Dunia padat: tabur ribuan benda, rumput, kampung, pantai, sawah, dan benda besar. Semua rancangan sendiri."""
import math, numpy as np, bpy
from .dunia import nilai, lin, NT
from .blok import variasi
def tabur(d, contoh, titik, besar=(.8, 1.25), putar=True, angin=0., miring=0., nama='tabur'):
    """sebar salinan benda sampai puluhan ribu tanpa berat. contoh = daftar Benda (jadi cetakan, tidak tampil sendiri); titik = daftar (x,y,z) ; angin = derajat goyang"""
    T = np.array([q[:3] for q in titik], float).reshape(-1, 3); contoh = contoh if isinstance(contoh, (list, tuple)) else [contoh]; r = d.rng; n = len(T)
    if not n: return None
    h = d.benda(nama)
    def jadi():
        co = bpy.data.collections.new('cetakan')
        for i, b in enumerate(contoh):
            o = b.o; o.name = f'c{i:03d}'
            for q in [o] + list(o.children_recursive):
                for c in list(q.users_collection): c.objects.unlink(q)
                co.objects.link(q)
        me = bpy.data.meshes.new(nama); me.vertices.add(n); me.vertices.foreach_set('co', T.astype('f').ravel()); at = lambda k, ty, v: me.attributes.new(k, ty, 'POINT').data.foreach_set('value', v)
        at('idx', 'INT', r.integers(0, len(contoh), n).astype('i')); at('rot', 'FLOAT', (r.uniform(0, 6.283, n) if putar is True else r.integers(0, 4, n) * 1.5708 if putar == 4 else np.zeros(n)).astype('f')); at('skl', 'FLOAT', r.uniform(*besar, n).astype('f')); at('mir', 'FLOAT', np.radians(r.normal(0, miring, n)).astype('f'))
        ng = bpy.data.node_groups.new('tabur', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); t = NT(ng); i = t.n('NodeGroupInput'); o = t.n('NodeGroupOutput'); A = lambda k, ty='FLOAT': t.n('GeometryNodeInputNamedAttribute', {0: k}, data_type=ty).outputs[0]
        ci = t.n('GeometryNodeCollectionInfo', {'Separate Children': True, 'Reset Children': True}); ci.inputs[0].default_value = co; rx = A('mir')
        if angin:
            w = t.n('ShaderNodeValue', name='K'); d.film.kurva(ng, 'nodes["K"].outputs[0].default_value', 0, d.bingkai, d.waktu * 2.4, True); p = t.n('ShaderNodeSeparateXYZ', {0: t.n('GeometryNodeInputPosition').outputs[0]}); f = t.m('ADD', t.m('ADD', w.outputs[0], t.m('MULTIPLY', p.outputs[0], .35)), t.m('MULTIPLY', p.outputs[1], .22)); rx = t.m('ADD', rx, t.m('MULTIPLY', t.m('ADD', t.m('SINE', f), t.m('MULTIPLY', t.m('SINE', t.m('MULTIPLY', f, 2.3)), .4)), math.radians(angin)))
        ip = t.n('GeometryNodeInstanceOnPoints', {'Points': i.outputs[0], 'Instance': ci.outputs[0], 'Pick Instance': True, 'Instance Index': A('idx', 'INT'), 'Rotation': t.n('ShaderNodeCombineXYZ', {0: 0., 1: 0., 2: A('rot')}).outputs[0], 'Scale': A('skl')})
        ro = t.n('GeometryNodeRotateInstances', {0: ip.outputs[0], 'Rotation': t.n('ShaderNodeCombineXYZ', {0: 0., 1: rx, 2: 0.}).outputs[0], 'Local Space': False}); ng.links.new(ro.outputs[0], o.inputs[0])
        q = bpy.data.objects.new(nama, me); q.color = (1, -1, 0, 1); d.sc.collection.objects.link(q); q.modifiers.new('tabur', 'NODES').node_group = ng; q.parent = h.o.parent; h.nyata = q
        if 'lokasi' in h.k or 'putar' in h.k: q.parent = h.o
    d.efek.append(jadi); return h
def titik(d, x, y, n, tinggi=0, tolak=None, rapat=None):
    """n titik acak di kotak x, y. tinggi = angka atau fungsi (x,y); tolak(x,y) True = kosong; rapat(x,y) 0..1 = peluang tumbuh"""
    P = d.rng.uniform((x[0], y[0]), (x[1], y[1]), (n, 2)); H = tinggi if callable(tinggi) else lambda a, b: tinggi; R = []
    for a, b in P:
        if tolak and tolak(a, b): continue
        if rapat and d.rng.random() > rapat(a, b): continue
        z = H(a, b)
        if z is not None: R.append((a, b, z))
    return R
def helai(d, warna=('#3f7030', '#5d9638', '#86bd4c', '#b7dc6e'), tinggi=11, n=24, lebar=11, k=1/12, nama='helai'):
    """serumpun rumput: pangkal gelap, ujung terang"""
    b = d.benda(nama, skala=k, pivot=(lebar/2, lebar/2, 1)); r = d.rng
    for _ in range(n):
        x, y = r.integers(0, lebar, 2); h = max(3, int(tinggi * r.uniform(.45, 1.1))); ax, ay = r.choice([-1, 0, 1], 2)
        for z in range(h): q = z / h; b.blok(x + ax * int(q * q * 2.4), y + ay * int(q * q * 2.4), z, warna[min(len(warna) - 1, int(q * len(warna)))])
    return b
def kembang(d, warna='#ffd23c', tengah='#7a3f16', tinggi=9, lebar=2, k=1/9, menghadap=True, nama='kembang'):
    """bunga bertangkai yang mendongak ke kamera (-y); lebar 1 kecil, 2 sedang, 3 bunga matahari"""
    b = d.benda(nama, skala=k, pivot=(.5, .5, 1)); g = ('#3a7a34', '#4c9840'); b.kotak((0, 0, 0), (0, 0, tinggi), g[0])
    for z, s in ((tinggi//4, 1), (tinggi//2, -1)): b.blok(s, 0, z, g[1]).blok(2*s, 0, z+1, g[1])
    for x in range(-lebar, lebar+1):
        for z in range(-lebar, lebar+1):
            q = max(abs(x), abs(z)) + .5 * min(abs(x), abs(z))
            if q <= lebar + .5: c = tengah if q < lebar * .55 else (warna if (x+z) % 2 else variasi(warna, -.07)); b.blok(x, -1 if menghadap else x*0, tinggi + z if menghadap else tinggi, c) if menghadap else b.blok(x, z, tinggi, c)
    return b
def rumput(d, x, y, n, tinggi=0, tolak=None, warna=None, tinggi_helai=10, besar=(.7, 1.4), angin=7, bunga=(), n_bunga=0, rapat=None):
    """padang rumput bergoyang plus bunga. bunga = daftar warna"""
    w = [warna] if warna else [('#3f7030', '#5d9638', '#86bd4c', '#b7dc6e'), ('#37692f', '#548c36', '#79b045', '#a5cf5e'), ('#4a7431', '#6f9d3a', '#9ac04f', '#cfe07a')]; C = [helai(d, q, tinggi_helai + k, 22 + 3*k) for q in w for k in (0, 3)]; tabur(d, C, titik(d, x, y, n, tinggi, tolak, rapat), besar, True, angin, nama='rumput')
    if bunga: tabur(d, [kembang(d, c, '#7a3f16' if i % 2 == 0 else '#ffe08a', 7 + 2*(i % 3), 1 + i % 2) for i, c in enumerate(bunga)], titik(d, x, y, n_bunga or n // 8, tinggi, tolak, rapat), (.9, 1.5), False, angin * .7, nama='bunga')
def asap(d, x, y, z, n=9, warna='#e9e4e2', besar=1., laju=1.):
    """asap cerobong dari balok yang naik dan mengecil"""
    for i in range(n):
        b = d.benda('asap', skala=.5 * besar, pivot=(.5, .5, .5)); b.kotak((0, 0, 0), (1, 1, 1), warna) if i % 2 else b.blok(0, 0, 0, warna); f = i / n; r = d.rng.uniform(-1, 1, 3)
        b.gerak('lokasi', (lambda f, r: lambda t: (x + 2.6 * ((f + t * .22 * laju) % 1) ** 1.5 + r[0] * .25, y + r[1] * .25, z + 4.6 * ((f + t * .22 * laju) % 1)))(f, r)); b.gerak('besar', (lambda f: lambda t: max(1e-3, 1.25 * math.sin(math.pi * min(1, ((f + t * .22 * laju) % 1) ** .7))))(f)); b.gerak('putar', (lambda r: lambda t: r * 60 * t)(r))
    return d
# ---------- bangunan dari balok setengah ----------
DINDING = ('bata_putih', 'plester', 'plester_kuning', 'plester_merah', 'plester_biru', 'papan')
def griya(d, l=14, p=12, lantai=1, dinding='plester', tiang='papan_gelap', atap='genteng', bentuk='pelana', alas='bata_batu', nyala=.7, panggung=0, nama='griya'):
    """rumah rinci, balok setengah. l, p dalam balok setengah. bentuk: pelana, limas, tumpang (atap bertingkat), datar. Depan -y, titik nol di tengah lantai. .atas = tinggi puncak"""
    b = d.benda(nama, skala=.5); r = d.rng; x0, y0 = -(l//2), -(p//2); x1, y1 = x0+l-1, y0+p-1; z = 0
    if panggung:
        for x in (x0, 0, x1):
            for y in (y0, y1): b.kotak((x, y, 0), (x, y, panggung), 'papan_gelap')
        z = panggung; b.kotak((x0-1, y0-4, z), (x1+1, y1+1, z), 'papan'); b.kotak((x0-1, y0-4, z+1), (x1+1, y0-4, z+1), 'papan_gelap'); [b.blok(x, y0-4, z+2, 'papan_gelap') for x in range(x0-1, x1+2, 2)]
        for i in range(panggung): b.kotak((-1, y0-5-i, 0), (1, y0-5-i, panggung-i-1), 'papan')
    else: b.kotak((x0-1, y0-1, 0), (x1+1, y1+1, 1), alas); b.kotak((-2, y0-2, 0), (2, y0-2, 0), alas); z = 1
    for q in range(lantai):
        t = 7; a, c = z+1, z+t; g = 1 if q and r.random() < .6 else 0; X0, X1, Y0 = x0-g, x1+g, y0-g
        b.kotak((X0, Y0, a), (X1, y1, c), dinding, rongga=True)
        for x in (X0, X1):
            for y in (Y0, y1): b.kotak((x, y, a), (x, y, c), tiang)
        for y in (Y0, y1): b.kotak((X0, y, c), (X1, y, c), tiang)
        for x in (X0, X1): b.kotak((x, Y0, c), (x, y1, c), tiang)
        if g: b.kotak((X0, Y0, a), (X1, Y0, a), tiang)
        J = [x for x in range(X0+2, X1-2, 5)]; mid = 0 if q == 0 else None
        for x in J:
            if mid is not None and x-1 <= 1 and x+2 >= -1: continue
            for yy, s in ((Y0, -1), (y1, 1)):
                lamp = 'jendela' if r.random() < nyala else 'kaca'
                b.kotak((x, yy, a+2), (x+1, yy, a+4), lamp); b.kotak((x-1, yy+s, a+2), (x-1, yy+s, a+4), 'papan_hijau'); b.kotak((x+2, yy+s, a+2), (x+2, yy+s, a+4), 'papan_hijau'); b.kotak((x-1, yy+s, a+1), (x+2, yy+s, a+1), tiang)
                if r.random() < .5: [b.blok(x+k, yy+s, a+2, r.choice(['bunga_merah', 'bunga_putih', 'daun'])) for k in (0, 1)]
        for y in range(Y0+3, y1-2, 5):
            for xx, s in ((X0, -1), (X1, 1)):
                b.kotak((xx, y, a+2), (xx, y+1, a+4), 'jendela' if r.random() < nyala else 'kaca'); b.kotak((xx+s, y-1, a+1), (xx+s, y+2, a+1), tiang)
        if q == 0:
            b.kotak((-1, y0, a), (0, y0, a+4), 'papan_gelap'); b.blok(0, y0-1, a+2, 'emas') if False else None; b.kotak((-2, y0, a), (-2, y0, a+5), tiang); b.kotak((1, y0, a), (1, y0, a+5), tiang); b.kotak((-3, y0-1, a+6), (2, y0-1, a+6), atap); b.kotak((-3, y0-2, a+5), (2, y0-2, a+5), atap); b.kotak((2, y0-1, a+4), (2, y0-1, a+4), 'lampu')
        z = c
    z += 1; X0, X1, Y0, Y1 = x0-2, x1+2, y0-2, y1+2; sisi = variasi('#7a3b30', -.02)
    if bentuk == 'datar': b.kotak((x0-1, y0-1, z), (x1+1, y1+1, z), alas); [b.blok(x, y, z+1, alas) for x in range(x0-1, x1+2) for y in range(y0-1, y1+2) if (x in (x0-1, x1+1) or y in (y0-1, y1+1)) and (x+y) % 2]; b.atas = (z+2)/2; return b
    if bentuk == 'pelana':
        n = (Y1-Y0)//2 + 1
        for i in range(n):
            a, c = Y0+i, Y1-i; h = z-1+i
            for y in {a, c}: b.kotak((X0, y, h), (X1, y, h), atap); b.kotak((X0, y, h-1), (X0, y, h-1), tiang) if i else None; b.kotak((X1, y, h-1), (X1, y, h-1), tiang) if i else None
            if a+2 <= c-2: b.kotak((x0, a+2, h), (x0, c-2, h), dinding); b.kotak((x1, a+2, h), (x1, c-2, h), dinding)
        h = z-1+n-1; b.kotak((X0, (Y0+Y1)//2, h+1), (X1, (Y0+Y1+1)//2, h+1), tiang); puncak = h+1
        for x in (x0, x1): b.kotak((x, -1, z+1), (x, 0, z+2), 'jendela')
    else:
        i = 0; h = z-1; X, Z, Y, W = X0, X1, Y0, Y1; naik = 0
        while X <= Z and Y <= W:
            for x in range(X, Z+1):
                for y in range(Y, W+1):
                    if x in (X, Z) or y in (Y, W) or Z-X < 2 or W-Y < 2: b.blok(x, y, h, atap)
            i += 1; h += 1
            if bentuk == 'tumpang' and i % 4 == 0 and Z-X > 6 and W-Y > 6: X += 2; Z -= 2; Y += 2; W -= 2; b.kotak((X, Y, h-1), (Z, W, h+1), dinding, rongga=True); [b.kotak((x, y, h-1), (x, y, h+1), tiang) for x in (X, Z) for y in (Y, W)]; h += 1; X -= 1; Z += 1; Y -= 1; W += 1
            else: X += 1; Z -= 1; Y += 1; W -= 1
        puncak = h; b.kotak((0, 0, h-1), (0, 0, h+1), 'emas')
    b.cerobong = None
    if bentuk == 'pelana' and r.random() < .75: cx, cy = x1-3, y1-3; b.kotak((cx, cy, z), (cx+1, cy+1, puncak+2), 'bata'); b.kotak((cx-1, cy-1, puncak+3), (cx+2, cy+2, puncak+3), 'bata_batu'); b.cerobong = ((cx+1)/2, (cy+1)/2, (puncak+4)/2)
    b.atas = puncak / 2; return b
def warung(d, kain=('#d8483e', '#f6ead2'), nama='warung'):
    """kios dengan tenda bergaris dan buah"""
    b = d.benda(nama, skala=.5); r = d.rng
    for x in (-4, 4):
        for y in (-3, 3): b.kotak((x, y, 0), (x, y, 7 if y > 0 else 6), 'papan_gelap')
    b.kotak((-4, -3, 0), (4, -3, 2), 'papan'); b.kotak((-4, 3, 0), (4, 3, 4), 'papan'); w = ['#e0482f', '#f2a52c', '#7fb83f', '#8b4fb0', '#f4d24a']
    for x in range(-4, 5):
        b.blok(x, -3, 3, w[(x+4)//2]); b.blok(x, -2, 3, w[(x+4)//2]) if x % 2 else None
        for y in range(-5, 5): b.blok(x, y, 6 + (y+5)//4, kain[(x//1) % 2])
        b.blok(x, -5, 5, kain[(x) % 2])
    b.blok(0, 0, 5, 'lampu'); return b
def dermaga(d, panjang=20, lebar=6, kaki=6, nama='dermaga'):
    """papan di atas air searah y dari 0, balok setengah, bertiang dan berlampu"""
    b = d.benda(nama, skala=.5); w = lebar//2
    for y in range(panjang): b.kotak((-w, y, 0), (w, y, 0), 'papan' if y % 7 else 'papan_gelap')
    for y in range(1, panjang, 6):
        for x in (-w-1, w+1): b.kotak((x, y, -kaki), (x, y, 3), 'papan_gelap')
    for y in range(4, panjang, 12): b.kotak((w+1, y, 3), (w+1, y, 6), 'papan_gelap'); b.blok(w, y, 6, 'papan_gelap'); b.blok(w, y, 5, 'lampu')
    return b
def jukung(d, warna='#2f7fa3', garis='#f4e7c5', layar='#f6d9a0', kata=None, nama='jukung'):
    """perahu cadik; haluan ke -y. layar=None tanpa layar"""
    b = d.benda(nama, skala=.5, pivot=(.5, .5, 0))
    for y in range(-11, 12):
        a = abs(y); q = 2 if a < 7 else 1 if a < 10 else 0; n = 0 if a < 8 else 1 if a < 10 else 3 if y < 0 else 2
        b.kotak((-q, y, n), (q, y, n), warna)
        for s in (-1, 1): b.blok(s*q, y, n+1, warna).blok(s*q, y, n+2, garis)
    b.blok(0, -12, 5, garis).blok(0, -12, 4, garis).blok(0, 12, 4, garis)
    for y in (-4, 4): b.kotak((-9, y, 3), (9, y, 3), '#9a6b3f')
    for s in (-1, 1): b.kotak((s*9, -9, 1), (s*9, 9, 1), garis); b.blok(s*9, -4, 2, '#9a6b3f').blok(s*9, 4, 2, '#9a6b3f')
    if layar:
        b.kotak((0, 0, 2), (0, 0, 27), 'papan_gelap'); L = layar if isinstance(layar, (list, tuple)) else (layar, variasi(layar, -.05))
        for z in range(6, 27): w = round(9.5 - (z-6) * .36); b.kotak((-w, 1, z), (w, 1, z), L[(z // 3) % len(L)])
        b.kotak((-10, 1, 5), (10, 1, 5), 'papan_gelap')
    return b
def nyiur(d, tinggi=9, nama='nyiur'):
    b = d.benda(nama, skala=.5, pivot=(.5, .5, 0)); h = tinggi * 2; f = lambda z: 4.5 * (z/h) ** 2; r = d.rng
    for z in range(h): x = round(f(z)); b.blok(x, 0, z, 'batang_nyiur'); b.blok(x+1, 0, z, 'batang_nyiur') if z < h*.6 else None
    X = round(f(h))
    for a in range(9):
        t = a/9*6.283 + r.uniform(-.15, .15); up = r.uniform(1.4, 2.6)
        for q in range(1, 12): x, y, z = X+math.cos(t)*q, math.sin(t)*q, h+up*math.sin(q/11*3.4)*1.6-(q/6)**2; b.blok(x, y, z, 'daun' if q < 7 else 'daun_muda'); q > 1 and q < 10 and [b.blok(x-math.sin(t)*s, y+math.cos(t)*s, z-1, 'daun_tua' if q < 5 else 'daun') for s in (-1, 1)]
    for a in range(3): b.blok(X+(a-1), -1, h-1, '#a06a35')
    return b
def rimbun(d, tinggi=5, daun=('daun', 'daun_tua', 'daun_muda'), r=3.4, nama='rimbun'):
    """pohon berdaun lapis dengan balok setengah: terang di atas, gelap di bawah"""
    b = d.benda(nama, skala=.5, pivot=(.5, .5, 0)); h = tinggi*2; g = d.rng; b.kotak((0, 0, 0), (1, 1, h), 'kayu')
    for _ in range(4): a = g.uniform(0, 6.28); [b.blok(math.cos(a)*q*.8, math.sin(a)*q*.8, h-3+q, 'kayu') for q in range(1, 5)]; b.blok(round(math.cos(a)*1.6), round(math.sin(a)*1.6), 0, 'kayu')
    R = r*2
    for c, q in [((.5, .5, h+R*.35), R*.78)] + [((math.cos(a)*R*.55, math.sin(a)*R*.55, h+g.uniform(-.1, .5)*R), R*g.uniform(.42, .6)) for a in np.arange(6)*1.047+g.uniform(0, 1)]:
        k = int(q+2)
        for x in range(-k, k+1):
            for y in range(-k, k+1):
                for z in range(-k, k+1):
                    e = (x*x+y*y+(z*1.25)**2)**.5
                    if q*.55 < e <= q+g.uniform(-.9, .5): b.blok(int(c[0])+x, int(c[1])+y, int(c[2])+z, daun[2] if z > q*.45 else daun[0] if z > -q*.25 else daun[1])
    return b
def pagar(d, dari, ke, nama='pagar'):
    b = d.benda(nama, skala=.5); n = int(max(abs(ke[0]-dari[0]), abs(ke[1]-dari[1]))*2)
    for i in range(n+1):
        x, y = (dari[0]+(ke[0]-dari[0])*i/n)*2, (dari[1]+(ke[1]-dari[1])*i/n)*2; b.blok(x, y, 1, 'papan').blok(x, y, 3, 'papan') if i % 4 else b.kotak((x, y, 0), (x, y, 4), 'papan_gelap')
    return b
def lampion(d, dari, ke, n=8, lendut=1.2, warna=('#ffcf7a*9', '#ff8f5a*8', '#ffe9b8*9'), nama='lampion'):
    """rentang lampu gantung antara dua titik"""
    a, c = np.array(dari, float), np.array(ke, float); b = d.benda(nama, skala=.125); m = int(np.linalg.norm(c-a)*8)
    f = lambda q: a+(c-a)*q-np.array((0, 0, lendut*4*q*(1-q)))
    for i in range(m+1): b.blok(*(f(i/m)*8), '#2a2024')
    for i in range(n): p = f((i+.5)/n)*8; w = warna[i % len(warna)]; b.kotak(p-(1, 1, 4), p+(1, 1, -2), w); b.blok(*(p-(0, 0, 1)), '#2a2024')
    return b
def kerbau(d, warna='#5a5560', nama='kerbau'):
    """menghadap -y, tinggi sekitar 2 balok"""
    b = d.benda(nama, skala=1/8, pivot=(.5, 0, 0)); v = lambda z: variasi(warna, -.05 if z < 6 else d.rng.choice([0, .02, -.02]))
    for x in range(-4, 5):
        for y in range(-7, 9):
            for z in range(6, 15):
                if (abs(x) == 4 and z in (6, 14)) or (y in (-7, 8) and z == 14): continue
                b.blok(x, y, z, v(z))
    for x in (-3, 3):
        for y in (-6, 6): b.kotak((x-1, y-1, 0), (x+1, y+1, 6), variasi(warna, -.06)); b.kotak((x-1, y-1, 0), (x+1, y+1, 0), '#2a262b')
    b.kotak((0, 9, 5), (0, 9, 12), variasi(warna, -.08)); h = d.benda('kepala kerbau', skala=1/8, pivot=(.5, 0, 0), induk=b); h.di(0, -7/8, 11/8); h.kotak((-3, -6, 0), (3, 0, 5), warna); h.kotak((-2, -9, -1), (2, -6, 3), variasi(warna, .04)); h.blok(-1, -9, 1, '#2a262b').blok(1, -9, 1, '#2a262b').blok(-3, -5, 3, '#16131a').blok(3, -5, 3, '#16131a'); h.kotak((-5, -3, 3), (-4, -2, 4), warna); h.kotak((4, -3, 3), (5, -2, 4), warna)
    for s in (-1, 1): h.kotak((s*3, -3, 6), (s*6, -3, 6), '#d9cdb6'); h.blok(s*7, -3, 7, '#d9cdb6').blok(s*7, -3, 8, '#efe6d2').blok(s*6, -3, 9, '#efe6d2')
    h.gerak('putar', lambda t: (8*math.sin(t*1.4), 0, 5*math.sin(t*.8))); return b
def surya(d, x, y, z, r=14, warna='#ffd08a', kuat=9, nama='surya'):
    """matahari raksasa sebagai benda bundar dengan lingkar cahaya, menghadap -y. Taruh jauh di belakang kata"""
    for q, k, tr in ((1., kuat, 0), (1.9, kuat*.16, 1)):
        n = 64; me = bpy.data.meshes.new(nama); me.from_pydata([(0, 0, 0)]+[(math.cos(i/n*6.2832)*r*q, 0, math.sin(i/n*6.2832)*r*q) for i in range(n)], [], [(0, i+1, (i+1) % n+1) for i in range(n)]); m = bpy.data.materials.new(nama); t = NT(m.node_tree); lp = t.n('ShaderNodeLightPath').outputs[0]
        p = t.n('ShaderNodeVectorMath', {0: t.n('ShaderNodeTexCoord').outputs['Object']}, operation='LENGTH').outputs['Value']; j = t.m('DIVIDE', p, r*q); f = t.m('SUBTRACT', 1., t.m('MULTIPLY', t.m('POWER', j, 3.), .35)) if not tr else t.m('POWER', t.m('SUBTRACT', 1., j, clamp=True), 1.5); e = t.n('ShaderNodeEmission', {0: lin(warna), 1: t.m('MULTIPLY', f, float(k))}); s = e.outputs[0]
        if tr: s = t.n('ShaderNodeAddShader', {0: s, 1: t.n('ShaderNodeBsdfTransparent').outputs[0]}).outputs[0]
        o = t.n('ShaderNodeOutputMaterial'); m.node_tree.links.new(s, o.inputs[0]); me.materials.append(m); ob = bpy.data.objects.new(nama, me); ob.location = (x, y-(.5 if tr else 0), z); ob.visible_shadow = False; ob.visible_diffuse = False; d.sc.collection.objects.link(ob)
    return ob
def penyu(d, r=26, tempurung=('#3f5a3a', '#5b7a48', '#7d9a58'), kulit='#6f8f6a', tinggi=9, nama='penyu'):
    """penyu raksasa berenang ke arah -y; punggungnya bisa ditempati. Titik nol = tengah punggung di permukaan z=0. .kepala, .sirip bergerak sendiri"""
    b = d.benda(nama); a, c = r, r*1.22
    for x in range(-r-1, r+2):
        for y in range(-int(c)-1, int(c)+2):
            q = ((x/a)**2+(y/c)**2)**.5
            if q > 1.0: continue
            h = round(tinggi*(1-q**2.6))-tinggi; sx, sy = (x+500*11+(y//11 % 2)*5) % 11, (y+500*11) % 11; w = tempurung[0] if sx in (0, 1) or sy in (0, 1) else tempurung[2] if 4 <= sx <= 8 and 4 <= sy <= 8 else tempurung[1]
            for z in range(h-(2 if q < .9 else 3), h+1): b.blok(x, y, z, w if q < .92 else '#c9b878')
    K = lambda k: variasi(kulit, k); h = d.benda('kepala', induk=b, pivot=(.5, 0, 0)); h.di(0, -c+2, -tinggi+1)
    for y in range(-15, 1):
        q = 5.2 if -13 < y < -4 else 3.6 if y >= -4 else 3.9
        for x in range(-6, 7):
            for z in range(-3, 5):
                if (x*x+(z*1.3)**2)**.5 <= q: h.blok(x, y, z, K(.05 if (x*3+y*5) % 7 == 0 else -.03 if (x+y) % 5 == 0 else 0))
    for s in (-1, 1): h.kotak((s*5, -11, 0), (s*5, -9, 1), '#12141c'); h.blok(s*5, -11, 1, '#ffffff')
    h.gerak('putar', lambda t: (4*math.sin(t*1.1), 0, 7*math.sin(t*.7))); b.kepala = h; b.sirip = []
    for s in (-1, 1):
        for depan, y0, L, W in ((1, -c*.55, r*1.05, 8), (0, c*.68, r*.5, 7)):
            f = d.benda('sirip', induk=b, pivot=(0, 0, 0)); f.di(s*a*(.84 if depan else .66), y0, -tinggi+1)
            for i in range(int(L)):
                q = i/L; w = W*(1-.62*q**1.5)*(1 if q < .9 else .6); m = (q*L*.42 if depan else q*L*.55)
                for j in range(int(-w/2), int(w/2)+1): f.blok(s*i, j+m, -int(q*2), K(.06 if (i//2+j//2) % 3 == 0 else -.04 if (i+j) % 4 == 0 else 0)); f.blok(s*i, j+m, -int(q*2)-1, K(-.06))
            f.gerak('putar', (lambda s, g: lambda t: (0, s*(16 if g else 8)*math.sin(t*1.5+(0 if g else 1.2)), s*(13 if g else 9)*math.cos(t*1.5+(0 if g else 1.2))))(s, depan)); b.sirip.append(f)
    return b
def riak(d, x, y, z, n=26, lebar=(8, 26), panjang=30, warna='#e9f6fb', nama='riak'):
    """buih yang tertinggal di belakang perahu yang bergerak ke -y"""
    r = d.rng; b = d.benda(nama, skala=.25)
    for i in range(n*9):
        q = r.random()**.8; s = r.choice([-1, 1]); w = lebar[0]+(lebar[1]-lebar[0])*q
        if r.random() < 1-q*.8: b.kotak(((s*w+r.normal(0, 1.4)), q*panjang*4, 0), ((s*w+r.normal(0, 1.4)+r.integers(0, 3)), q*panjang*4+r.integers(0, 4), 0), warna)
    return b.di(x, y, z)

# ---------- kaca, pasir jatuh ----------
def bejana(d, profil, warna='#dff1ff', kuat=1., sisi=72, induk=None, nama='bejana'):
    """bejana kaca bening hasil putaran: profil = [(jari, z), ...] dari bawah ke atas (gelas, toples, bola salju, jam pasir). Isinya tetap terlihat, tepinya berkilau. Bisa digerakkan seperti benda lain"""
    b = d.benda(nama, induk=induk); P = profil; n = len(P); me = bpy.data.meshes.new(nama); V = [(math.cos(i/sisi*math.tau)*r, math.sin(i/sisi*math.tau)*r, z) for r, z in P for i in range(sisi)]
    me.from_pydata(V, [], [(j*sisi+i, j*sisi+(i+1) % sisi, (j+1)*sisi+(i+1) % sisi, (j+1)*sisi+i) for j in range(n-1) for i in range(sisi)]); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); m = bpy.data.materials.new(nama); t = NT(m.node_tree)
    f = t.n('ShaderNodeLayerWeight', {0: .22}).outputs['Facing']; g = t.n('ShaderNodeBsdfGlossy', {'Color': lin(warna), 'Roughness': .04}); e = t.n('ShaderNodeEmission', {0: lin(warna), 1: .35*kuat}); a = t.n('ShaderNodeAddShader', {0: g.outputs[0], 1: e.outputs[0]}); x = t.n('ShaderNodeMixShader', {0: t.m('MULTIPLY', t.m('ADD', .03, t.m('POWER', f, 3.)), .75*kuat, clamp=True), 1: t.n('ShaderNodeBsdfTransparent').outputs[0], 2: a.outputs[0]})
    lp = t.n('ShaderNodeLightPath').outputs['Is Camera Ray']; z = t.n('ShaderNodeMixShader', {0: lp, 1: t.n('ShaderNodeBsdfTransparent').outputs[0], 2: x.outputs[0]}); o = t.n('ShaderNodeOutputMaterial'); m.node_tree.links.new(z.outputs[0], o.inputs[0]); me.materials.append(m)
    q = bpy.data.objects.new(nama, me); q.visible_shadow = False; d.sc.collection.objects.link(q); q.parent = b.o; return b
def guyur(d, x, y, z0, z1, r=.6, n=900, laju=16, warna=('#f2d48a', '#e2b660', '#ffe9b0'), skala=.12, induk=None, nama='guyur'):
    """aliran pasir jatuh dari z0 (atas) ke z1 (bawah), terus menerus. warna boleh menyala: '#ffd98a*2'"""
    g = d.benda(nama, induk=induk).di(x, y, 0); L = z0-z1; R = d.rng; S = min(L/2, 4*r+1.5); C = []; m = max(6, int(n*S/(L+S))); P = [(R.normal(0, r*.45), R.normal(0, r*.45), z) for z in R.uniform(0, S, m)]
    for w in warna: c = d.benda('butir', skala=skala, pivot=(.5, .5, .5)); c.kotak((0, 0, 0), (0, 0, int(R.integers(0, 4))), w); C.append(c)
    k = R.bit_generator.state; h = tabur(d, C, [(a, b, z1+z+q*S) for q in range(int(L/S)+2) for a, b, z in P if z1+z+q*S < z0+S], (.6, 1.5), False, nama=nama); h.o.parent = g.o; h.induk = g
    h.gerak('lokasi', lambda t: (0, 0, -((t*laju) % S))); return g
def tempel(b, induk):
    """jadikan benda b bagian dari benda induk (ikut bergerak dan berputar)"""
    a = getattr(b, 'akar', b); a.o.parent = induk.o; a.induk = induk; return b
def miniatur(d, isi, besar=.02, poros=(0, 0, 0), nama='miniatur'):
    """seluruh dunia dijadikan satu benda: isi = fungsi tanpa argumen yang membangun dunia itu seperti biasa. poros = titik di dunia asli yang jadi pusat putar dan letaknya. Lalu .di/.putar/.gerak seperti benda lain. Untuk kejutan ukuran: dunia tadi ternyata di dalam botol, laci, atau genggaman. d.lampu di dalam isi tidak ikut, taruh lampu di luar"""
    luar = d.benda(nama); dalam = d.benda('isi', induk=luar).di(*(-besar*p for p in poros)); dalam.k['besar'] = besar; n = len(d.isi); isi()
    for b in d.isi[n:]:
        if b.induk is None and b.o.parent is None: tempel(b, dalam)
    return luar
