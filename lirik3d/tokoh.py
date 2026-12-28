"""Tokoh balok rancangan sendiri: kepala besar, badan kecil, rambut timbul. Menghadap -y pada hadap 0. Tinggi sekitar 2,8 balok."""
import math, numpy as np
from .dunia import nilai
from .blok import variasi
P = 1/9
class Tokoh:
    def __init__(s, d, kulit='#f0c09a', rambut='#2d2430', gaya='pendek', baju='#d8554a', celana='#3d4a78', sepatu='#f4efe6', syal=None, topi=None, besar=1., diam=False):
        """gaya: pendek, panjang, kuncir, keriting, kerudung. topi: caping, kupluk, warna '#..' untuk topi biasa. diam=True: tanpa gerak napas (perlu kalau kamera keluar dari matanya)"""
        s.d = d; s.akar = d.benda('tokoh'); s.akar.k['besar'] = besar; s.gerakan = {k: [] for k in ('kepala','badan','ki','ka','kki','kka')}; s.naik = []; s.dasar = (0,0,0); s.bag = {}; r = d.rng
        def bg(n, pos, pivot, tinggi): b = d.benda(n, skala=P, pivot=pivot, induk=s.akar); b.dasar = np.array(pos, float); b.tinggi = tinggi; s.bag[n] = b; return b
        bd = bg('badan',(0,0,7*P),(0,2.5,0),7*P)
        for x in range(-4,4):
            for y in range(5):
                for z in range(9): bd.blok(x,y,z,variasi(baju,r.choice([-.025,0,.02])) if z > 0 else celana)
        kp = bg('kepala',(0,0,16*P),(0,4.5,0),16*P)
        for x in range(-5,5):
            for y in range(9):
                for z in range(9): kp.blok(x,y,z,variasi(kulit,r.choice([0,0,.012])))
        for x in (-3,2): kp.blok(x,0,3,'#2a2030').blok(x,0,4,'#2a2030')
        kp.blok(-4,0,2,variasi(kulit,-.09)).blok(3,0,2,variasi(kulit,-.09)).blok(-1,0,1,variasi(kulit,-.13)).blok(0,0,1,variasi(kulit,-.13)); H = [rambut,variasi(rambut,.035),variasi(rambut,-.03)]; hr = lambda: H[r.integers(3)]
        if gaya == 'kerudung':
            for x in range(-6,6):
                for y in range(-1,10):
                    for z in range(-2,11):
                        tepi = x in (-6,5) or y == 9 or z in (10,-2,-1); muka = y == -1 and -4 <= x < 4 and 0 <= z < 7
                        if (tepi or y == -1) and not muka: kp.vox.setdefault((x,y,z),hr())
            for x in range(-5,5): bd.kotak((x,-1,5),(x,5,8),hr()) if x > -5 else None
        else:
            bawah = {'pendek':4,'keriting':3,'panjang':-4,'kuncir':4}.get(gaya)
            if bawah is None: raise KeyError('gaya rambut: pendek, panjang, kuncir, keriting, kerudung')
            for x in range(-6,6):
                for y in range(-1,10):
                    for z in range(-5,11):
                        sisi = x in (-6,5) and y > 1 and z >= bawah; blk = y == 9 and z >= bawah-1; ats = z in (9,10) and (z == 9 or (-5 <= x < 5 and 0 <= y < 9)); poni = y == -1 and z >= (6 if (x+20)%4 else 5) and z < 10
                        if (sisi or blk or ats or poni) and not (z == 10 and r.random() < .12) and not (gaya == 'keriting' and (sisi or blk) and r.random() < .15): kp.vox.setdefault((x,y,z),hr())
            if gaya == 'keriting':
                for _ in range(60): a = r.uniform(0,6.28); x,y,z = round(6.2*math.cos(a)),round(4.5+5.4*math.sin(a)),r.integers(5,12); kp.vox.setdefault((x,y,z),hr()) if y > 1 or z > 8 else None
            if gaya == 'kuncir': kp.bola((0,11,8),1.8,hr()); [kp.kotak((-1,11+q//3,6-q),(0,12+q//3,6-q),hr()) for q in range(7)]
        if topi == 'caping':
            for i in range(6): q = 9-i*1.7; [kp.blok(x,y+4,10+i,'#d9b45b' if (x+y)%2 else '#c69f45') for x in range(-9,9) for y in range(-9,10) if (x*x+y*y)**.5 <= q]
        elif topi == 'kupluk': [kp.blok(x,y,z,'wol_merah' if topi else 0) for x in range(-6,6) for y in range(-1,10) for z in range(7,12) if z < 11 or (abs(x) < 4 and 1 < y < 8)]; kp.kotak((-1,3,12),(0,5,13),'wol')
        elif topi: [kp.blok(x,y,z,topi) for x in range(-6,6) for y in range(-1,10) for z in range(8,12)]; kp.kotak((-5,-4,8),(4,-2,8),variasi(topi,-.05))
        if syal: bd.kotak((-5,-1,7),(4,5,9),syal); bd.kotak((2,-2,2),(3,-1,8),variasi(syal,-.03))
        for n, x in (('ki',5.5),('ka',-5.5)):
            b = bg(n,(x*P,0,15.5*P),(0,2,8),8*P); b.kotak((-2,0,0),(0,3,8),baju); b.kotak((-2,0,0),(0,3,2),kulit)
            for q in list(b.vox): b.vox[q] = variasi(b.vox[q],r.choice([-.02,0,.02]))
        for n, x in (('kki',2),('kka',-2)):
            b = bg(n,(x*P,0,7.5*P),(0,2,7),0); b.kotak((-2,0,0),(1,3,7),celana); b.kotak((-2,-1,0),(1,3,1),sepatu)
        for n, b in s.bag.items(): b.k['lokasi'] = tuple(b.dasar); b.k['putar'] = (lambda n: lambda t: s._sendi(n,t))(n)
        s.akar.k['lokasi'] = lambda t: s._tempat(t); s.akar.k['putar'] = lambda t: s._hadap(t); s.jalur = [(0,(0,0,0))]; s.arah = [(0,0)]
        if not diam: s.gerakan['ki'].append(lambda t: (2*math.sin(t*1.7),-4,0)); s.gerakan['ka'].append(lambda t: (-2*math.sin(t*1.7),4,0)); s.gerakan['kepala'].append(lambda t: (1.2*math.sin(t*1.1),0,2*math.sin(t*.7)))
    def _sendi(s, n, t): return sum((np.asarray(f(t),float) for f in s.gerakan[n]),np.zeros(3))
    def _tempat(s, t): return nilai(s.jalur,t)+np.array((0,0,sum(f(t) for f in s.naik)))
    def _hadap(s, t): return (0,0,float(nilai(s.arah,t)))
    def mata(s, x, y, z, hadap=0):
        """letak tengah mata kiri dunia untuk masuk_ubin(tokoh.mata(...), '#2a2030', besar=.111)"""
        a = math.radians(hadap); px, py = -2.5*P, -4.5*P; return (x+px*math.cos(a)-py*math.sin(a), y+px*math.sin(a)+py*math.cos(a), z+20*P)
    def di(s, x, y, z=0, hadap=0): s.jalur = [(0,(x,y,z))]; s.arah = [(0,hadap)]; return s
    def hadap(s, *k): s.arah = list(k); return s
    def jalan(s, *k, laju=1.):
        """k: (detik, (x,y,z)); berputar mengikuti arah, kaki dan tangan berayun"""
        s.jalur = [(t,p,'lurus') for t,p in k]; s.arah = []; sb = None
        for (a,p),(b,q) in zip(k,k[1:]):
            dx,dy = q[0]-p[0],q[1]-p[1]
            if abs(dx)+abs(dy) < .01: continue
            h = math.degrees(math.atan2(dx,-dy)); h = h if sb is None else sb+((h-sb+180)%360-180); s.arah += [(a,sb if sb is not None else h),(a+.25,h)]; sb = h
        ruas = [(a,b,math.dist(p,q)) for (a,p),(b,q) in zip(k,k[1:]) if math.dist(p,q) > .01]
        def ayun(t):
            for a,b,j in ruas:
                if a <= t <= b: v = j/(b-a); g = min(1,(t-a)/.2,(b-t)/.2); return 34*g*math.sin(t*max(5,v*3.4)*laju)
            return 0
        for n,f in (('ki',-1),('ka',1),('kki',1),('kka',-1)): s.gerakan[n].append((lambda f: lambda t: (f*ayun(t),0,0))(f))
        s.naik.append(lambda t: abs(ayun(t))/34*.07); return s
    def putar_sendi(s, sendi, *k):
        """sendi: kepala badan ki ka kki kka; k: (detik, (dongak, miring, tengok), laju)"""
        s.gerakan[sendi].append(lambda t: nilai(list(k),t)); return s
    def angkat(s, tangan='ka', sudut=150, mulai=0, lama=.4): return s.putar_sendi(tangan,(mulai,(0,0,0)),(mulai+lama,(-sudut,0,0)))
    def lambai(s, mulai, sampai, tangan='ka'):
        f = 1 if tangan == 'ka' else -1; g = lambda t: max(0,min(1,(t-mulai)/.35,(sampai-t)/.35)); s.gerakan[tangan].append(lambda t: (0,f*g(t)*(145+22*math.sin((t-mulai)*9)),0)); return s
    def lompat(s, mulai, tinggi=1.2, lama=.6): s.naik.append(lambda t: tinggi*4*max(0,(t-mulai)/lama*(1-(t-mulai)/lama)) if mulai < t < mulai+lama else 0); return s
    def duduk(s): s.putar_sendi('kki',(0,(-85,0,-6))); s.putar_sendi('kka',(0,(-85,0,6))); s.naik.append(lambda t: -.55); return s
    def tengok(s, *k): return s.putar_sendi('kepala',*k)
    def pegang(s, benda, tangan='ka', geser=(0,-.1,-.95)):
        b = s.bag[tangan]; benda.o.parent = b.o; benda.induk = b; benda.di(*geser); return s
    def membeku(s, mulai, sampai, blok='es'):
        for b in s.bag.values(): b.vox2 = {q: blok for q in b.vox}; b.sapuan = (0,0,-b.tinggi-(b.pivot[2]*P if b.nama[0] == 'k' and b.nama != 'kepala' else 0)); b.gerak('musim',[(mulai,-1),(sampai,5.5,'lurus')])
        return s
