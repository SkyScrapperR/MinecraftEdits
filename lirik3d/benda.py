"""Benda siap pakai. Semua mengembalikan Benda dengan alas di z=0; pakai .di(x,y,z).putar(hadap) atau .salin(x,y,z,hadap,besar) berkali-kali."""
import math, numpy as np, bpy
from .dunia import nilai, lin, NT
from .blok import variasi
def pohon(d, jenis='bulat', tinggi=6, daun=None, batang='kayu', nama='pohon'):
    b = d.benda(nama, pivot=(.5, .5, 0)); r = d.rng; h = tinggi
    if jenis == 'bulat': b.kotak((0,0,0),(0,0,h-1),batang); b.bola((0,0,h),2.6,daun or 'daun',acak=.45,gepeng=.8); b.bola((1,-1,h+1),1.7,daun or 'daun',acak=.4)
    elif jenis == 'sakura':
        b.kotak((0,0,0),(0,0,h-2),batang); x = 0
        for i in range(3): b.blok(1+i,0,h-2+i,batang); b.blok(-1-i,(i>1),h-3+i,batang)
        for c, q in (((3,0,h+1),2.9),((-3,1,h),2.6),((0,-1,h+2),3.0)): b.bola(c,q,daun or 'sakura',acak=.6,gepeng=.62)
        for _ in range(9): a, c = r.integers(-4,5), r.integers(-2,3); b.blok(a,c,h-1,daun or 'sakura')
    elif jenis == 'cemara':
        b.kotak((0,0,0),(0,0,h),batang); n = h + 2
        for i in range(2, n+1):
            q = max(0, (n - i) * .42 + (.9 if i % 2 == 0 else 0))
            for x in range(-5,6):
                for y in range(-5,6):
                    if (x*x+y*y)**.5 <= q and (x or y or i > h): b.blok(x,y,i,daun or 'daun_tua')
        b.blok(0,0,n+1,daun or 'daun_tua')
    elif jenis == 'kelapa':
        x = 0
        for z in range(h): x += (z in (h//3, 2*h//3)); b.blok(x,0,z,batang)
        for a in range(8):
            for q in range(1,5): b.blok(x+round(math.cos(a*.785)*q),round(math.sin(a*.785)*q),h-(q>2)-(q>3),daun or 'daun')
        b.blok(x,0,h,daun or 'daun')
    elif jenis == 'kering':
        b.kotak((0,0,0),(0,0,h),batang)
        for i,(dx,dy) in enumerate(((1,0),(-1,0),(0,1),(0,-1),(1,0))):
            for q in range(1,4-(i>2)): b.blok(dx*q,dy*q,h-3+(i%3)+q//2,batang)
    else: raise KeyError('pohon: bulat, sakura, cemara, kelapa, kering')
    return b
def bunga(d, warna='#ffd23c', tengah='#8a4a1c', tinggi=7, nama='bunga'):
    b = d.benda(nama, skala=1/9, pivot=(.5,.5,0)); b.kotak((0,0,0),(0,0,tinggi),'#3f8a3a'); b.blok(1,0,2,'#56a548').blok(2,0,3,'#56a548').blok(-1,0,3,'#4c9840'); z = tinggi+1
    for x in range(-2,3):
        for y in range(-2,3):
            if abs(x)+abs(y) < 4: b.blok(x,y,z,tengah if abs(x)+abs(y) < 2 else (warna if (x+y)%2 else variasi(warna,-.06)))
    return b
def ilalang(d, warna=('#6fae45','#86c055','#5b9638'), nama='ilalang'):
    b = d.benda(nama, skala=1/9, pivot=(4,4,0)); r = d.rng
    for _ in range(15):
        x, y, h, k = *r.integers(0,9,2), r.integers(3,9), r.choice([-1,0,0,1])
        for z in range(h): b.blok(x+(k if z > h*.6 else 0),y,z,warna[min(2,z*3//h)] if z < h-1 else warna[1])
    return b
def rumah(d, l=8, p=7, t=4, dinding='papan_putih', tiang='kayu', atap='genteng', jendela='jendela', pintu='papan_gelap', cerobong=True, nama='rumah'):
    """depan rumah menghadap -y. Titik (0,0) di tengah lantai. .jendela = letak tengah kaca depan (tambahkan posisi rumah) untuk masuk/keluar_ubin"""
    b = d.benda(nama); x0, y0 = -(l//2), -(p//2); x1, y1 = x0+l-1, y0+p-1; b.kotak((x0,y0,0),(x1,y1,t),dinding,rongga=True); b.kotak((x0,y0,0),(x1,y1,0),'bata_batu')
    for x in (x0,x1):
        for y in (y0,y1): b.kotak((x,y,0),(x,y,t),tiang)
    b.kotak((0,y0,1),(0,y0,2),pintu)
    b.jendela = []; c = (x0+x1)/2
    for k in range(3 if l > 7 else 2,l//2,3):
        for x in (round(c-k),round(c+k)):
            if x not in (0,x0,x1): b.kotak((x,y0,2),(x,y0,3 if t > 3 else 2),jendela); b.jendela.append((x+.5,y0,2.5+(t > 3)))
    for y in range(y0+2,y1-1,3): b.blok(x0,y,2,jendela).blok(x1,y,2,jendela)
    for i in range(p//2+2):
        z = t+i; b.kotak((x0-1,y0-1+i,z),(x1+1,y0-1+i,z),atap); b.kotak((x0-1,y1+1-i,z),(x1+1,y1+1-i,z),atap)
        if y0+i <= y1-i: b.kotak((x0,y0+i,z),(x0,y1-i,z),dinding); b.kotak((x1,y0+i,z),(x1,y1-i,z),dinding)
    if cerobong: b.kotak((x1-1,y1-1,t+1),(x1-1,y1-1,t+p//2+3),'bata')
    return b
def mercusuar(d, tinggi=16, warna=('bata_putih','wol_merah'), nama='mercusuar'):
    b = d.benda(nama)
    for z in range(tinggi):
        q = 3.4 - 1.2*z/tinggi
        for x in range(-4,5):
            for y in range(-4,5):
                if q-1.2 < (x*x+y*y)**.5 <= q: b.blok(x,y,z,warna[(z//4)%2])
    b.blok(0,-3,1,'papan_gelap').blok(0,-3,2,'papan_gelap').blok(0,-3,8,'jendela'); t = tinggi
    b.kotak((-3,-3,t),(3,3,t),'batu_gelap'); b.kotak((-1,-1,t+1),(1,1,t+2),'lampu')
    for x in (-2,2):
        for y in (-2,2): b.kotak((x,y,t+1),(x,y,t+3),'batu_gelap')
    b.kotak((-2,-2,t+4),(2,2,t+4),warna[1]); b.kotak((-1,-1,t+5),(1,1,t+5),warna[1]); b.blok(0,0,t+6,warna[1]); b.puncak = (0,0,t+2); return b
def berkas(d, dari, panjang=60, lebar=9, warna='#ffe9b0', kuat=.5, putar=None, induk=None):
    """berkas cahaya mercusuar: kerucut tembus pandang. putar = kunci hadap derajat"""
    me = bpy.data.meshes.new('berkas'); n = 14; v = [(0,0,0)]+[(math.cos(i/n*6.283)*lebar/2,-panjang,math.sin(i/n*6.283)*lebar/2) for i in range(n)]; me.from_pydata(v,[],[(0,i+1,(i+1)%n+1) for i in range(n)]); m = bpy.data.materials.new('berkas'); t = NT(m.node_tree)
    c = t.n('ShaderNodeSeparateXYZ',{0:t.n('ShaderNodeTexCoord').outputs['Object']}); f = t.m('MULTIPLY',t.m('POWER',t.m('ADD',1.,t.m('DIVIDE',c.outputs[1],float(panjang)),clamp=True),1.6),kuat*.5); e = t.n('ShaderNodeEmission',{0:lin(warna),1:f}); a = t.n('ShaderNodeAddShader',{0:e.outputs[0],1:t.n('ShaderNodeBsdfTransparent').outputs[0]}); s = t.n('ShaderNodeOutputMaterial'); m.node_tree.links.new(a.outputs[0],s.inputs[0])
    b = d.benda('berkas',induk=induk); b.di(*dari); o = bpy.data.objects.new('kerucut',me); me.materials.append(m); d.sc.collection.objects.link(o); o.parent = b.o; o.visible_shadow = False
    if putar is not None: b.gerak('putar',(lambda q: (lambda t: (0,0,float(nilai(q,t)))))(putar))
    return b
def kincir(d, tinggi=14, dinding='papan_gelap', layar='wol', laju=40, nama='kincir'):
    b = d.benda(nama)
    for z in range(tinggi):
        q = round(4 - 2*z/tinggi); b.kotak((-q,-q,z),(q,q,z),'bata_batu' if z < 3 else dinding,rongga=z not in (0,tinggi-1))
        if q > 1 and z >= 3:
            for x in (-q,q):
                for y in (-q,q): b.blok(x,y,z,'kayu')
    for i in range(4): b.kotak((-3+i,-3+i,tinggi+i),(3-i,3-i,tinggi+i),'genteng_ungu')
    b.kotak((0,-4,1),(0,-4,2),'papan'); b.blok(0,-3,7,'jendela'); g = d.benda('baling',induk=b); g.di(.5,-3.6,tinggi-1.5); g.pivot = (.5,.5,.5); g.blok(0,0,0,'kayu')
    for ax,az in ((1,0),(0,1),(-1,0),(0,-1)):
        for k in range(1,9):
            g.blok(ax*k,0,az*k,'kayu')
            if k > 2: g.blok(ax*k-az,0,az*k+ax,layar)
            if k > 3: g.blok(ax*k-2*az,0,az*k+2*ax,layar)
    g.gerak('putar',lambda t: (0,t*laju,0)); b.baling = g; return b
def perahu(d, panjang=11, lambung='papan', layar='kain', tiang=True, nama='perahu'):
    """haluan ke arah -y"""
    b = d.benda(nama, pivot=(.5,0,0)); n = panjang//2
    for y in range(-n,n+1):
        q = 2 if abs(y) < n-2 else 1 if abs(y) < n else 0; naik = 1 if abs(y) >= n-1 else 0; b.kotak((-q,y,naik),(q,y,naik),lambung); b.blok(-q,y,1+naik,'papan_gelap').blok(q,y,1+naik,'papan_gelap')
    if tiang:
        b.kotak((0,1,1),(0,1,11),'kayu')
        for z in range(3,11): w = round((11-z)*.55)+1; b.kotak((-w,0,z),(w,0,z),layar)
    return b
def sampan(d, nama='sampan'):
    b = d.benda(nama, skala=.25, pivot=(.5,0,0))
    for y in range(-11,12):
        a = abs(y); q = 4 if a < 6 else 3 if a < 9 else 2 if a < 11 else 1; z = 0 if a < 8 else 1 if a < 10 else 2; b.kotak((-q,y,z),(q,y,z),'papan')
        for k in range(1,3): b.blok(-q-(k>1),y,z+k,'papan_gelap').blok(q+(k>1),y,z+k,'papan_gelap')
    for y in (-4,4): b.kotak((-4,y,2),(4,y+1,2),'papan')
    return b
def lentera(d, tiang=0, warna='#ffbf66', kuat=25, nama='lentera', induk=None):
    """lampu kecil; tiang = tinggi tiang dalam balok (0 = tanpa tiang)"""
    b = d.benda(nama, skala=1/8, pivot=(.5,.5,0), induk=induk); h = int(tiang*8)
    if h: b.kotak((0,0,0),(0,0,h),'papan_gelap')
    b.kotak((-2,-2,h),(2,2,h),'#3a2b22'); b.kotak((-1,-1,h+1),(1,1,h+4),'#ffd07a*7')
    for x in (-2,2):
        for y in (-2,2): b.kotak((x,y,h+1),(x,y,h+4),'#3a2b22')
    b.kotak((-2,-2,h+5),(2,2,h+5),'#3a2b22'); b.kotak((-1,-1,h+6),(1,1,h+6),'#3a2b22'); b.blok(0,0,h+7,'#3a2b22')
    if kuat: d.lampu(0,0,(h+3)/8+.35,warna,kuat,.25,induk=b)
    return b
def jembatan(d, panjang=20, lebar=5, blok='papan', pagar='papan_gelap', lampu=True, nama='jembatan'):
    """membentang searah y mulai 0"""
    b = d.benda(nama); w = lebar//2; b.kotak((-w,0,0),(w,panjang-1,0),blok)
    for y in range(panjang):
        for x in (-w-1,w+1):
            b.blok(x,y,0,pagar); b.blok(x,y,1,pagar)
            if y % 5 == 2: b.kotak((x,y,-4),(x,y,2),pagar); b.blok(x,y,3,'lampu') if lampu else None
    return b
def awan(d, p=9, nama='awan', blok='#fbf3f0'):
    b = d.benda(nama)
    for z in (0,1):
        for _ in range(4): x, y = d.rng.integers(-p//2,p//2,2); w = d.rng.integers(2,max(3,p//2)); b.kotak((x,y//2,z),(x+w,y//2+w//2,z),blok)
    return b
def gunung(d, r=16, h=14, atas='batu', salju=.7, biji=0, nama='gunung'):
    t = lambda x,y: (lambda q: round(h*max(0,1-q)**1.35*(1+.35*d.bising(x,y,9,biji))+d.bising(x,y,5,biji+3)) if q < 1 else None)((x*x+y*y)**.5/r)
    return d.tanah(t,(-r,r),(-r,r),atas=lambda x,y,z: 'salju' if z > h*salju else atas,isi=lambda x,y,z: 'salju' if z > h*salju+1 else atas,dalam=2,nama=nama)
def bulan(d, r=16, sabit=0., blok='bulan', skala=1., nama='bulan'):
    """piringan bulan menghadap -y. sabit 0 = purnama, .3 sampai .8 = sabit"""
    b = d.benda(nama, skala=skala, pivot=(0,0,0)); K = [(d.rng.uniform(-.7,.7)*r,d.rng.uniform(-.7,.7)*r,d.rng.uniform(.08,.2)*r) for _ in range(9)]
    for x in range(-r,r+1):
        for z in range(-r,r+1):
            if x*x+z*z > (r-.4)**2 or (sabit and (x-r*(1.15-sabit)*.9)**2+(z-r*.25)**2 < (r*.95)**2): continue
            kw = any((x-a)**2+(z-c)**2 < q*q for a,c,q in K); b.blok(x,0,z,'#d9c79a*1.1' if kw else blok)
            if not kw: b.blok(x,-1,z,blok)
    return b
def ikan(d, warna='#ff8a3c', garis='#fff4e6', nama='ikan'):
    """menghadap +x"""
    b = d.benda(nama, skala=.14, pivot=(4,.5,2))
    for x in range(8):
        h = [1,2,2,3,3,2,2,1][x]
        for z in range(-h+2,h+2): b.blok(x,0,z,garis if x in (2,5) else warna)
    for z in range(-1,5): b.blok(-1,0,z,warna).blok(-2,0,z,warna) if z in (-1,0,3,4) else b.blok(-1,0,z,warna)
    b.blok(6,-1,2,'#1a1a22').blok(6,1,2,'#1a1a22'); return b
def paus(d, warna='#3f5f8c', perut='#c9d8e6', nama='paus'):
    """paus besar menghadap +x; ekor bergerak sendiri. .mata = letak mata"""
    b = d.benda(nama, skala=.5, pivot=(0,0,0))
    for x in range(-14,17):
        f = (1-((x-3)/14.5)**2 if x > -11 else .12); q = max(.8,5.6*max(.02,f)**.5) if x > -11 else 1.4
        for y in range(-6,7):
            for z in range(-6,7):
                if (y*y+(z*1.12)**2)**.5 <= q: b.blok(x,y,z,perut if z < -1.4 and x > -7 else variasi(warna,.04 if (x*7+y*3+z)%5 == 0 else 0))
    for s in (-1,1):
        for k in range(5): b.kotak((3-k,s*(5+k),-3-k//2),(6-k,s*(5+k),-3-k//2),warna)
        b.kotak((11,s*4,0),(12,s*4,1),'#0b0d16')
    e = d.benda('ekor',skala=.5,induk=b); e.di(-7,0,0)
    for k in range(6): e.kotak((-k-1,-k-1,0),(-k,k+1,0),warna)
    e.gerak('putar',lambda t: (0,14*math.sin(t*2.6),0)); b.ekor = e; b.mata = (6.05,-2.05,.5); return b
def karang(d, jenis='kipas', blok='karang_merah', nama='karang'):
    b = d.benda(nama); r = d.rng
    if jenis == 'kipas':
        for x in range(-3,4):
            for z in range(0,7):
                if (x*x*.9+(z-3)**2)**.5 < 3.4 and r.random() > .16: b.blok(x,0,z,blok)
        b.kotak((0,0,0),(0,0,2),blok)
    elif jenis == 'tabung':
        for _ in range(6): x,y = r.integers(-2,3,2); b.kotak((x,y,0),(x,y,r.integers(2,7)),blok)
    elif jenis == 'otak': b.bola((0,0,1),2.6,blok,acak=.3)
    elif jenis == 'rumput':
        for _ in range(5):
            x,y = r.integers(-2,3,2); b.kotak((x,y,0),(x,y,r.integers(4,11)),'rumput_laut')
    else: raise KeyError('karang: kipas, tabung, otak, rumput')
    return b
def gedung(d, l=6, p=6, t=14, dinding='bata_ungu', nyala=.45, nama='gedung'):
    b = d.benda(nama); b.kotak((0,0,0),(l-1,p-1,t),dinding,rongga=True)
    for z in range(2,t-1,3):
        for x in range(1,l-1,2):
            for y in (0,p-1): b.blok(x,y,z,'jendela' if d.rng.random() < nyala else '#27304f')
        for y in range(1,p-1,2):
            for x in (0,l-1): b.blok(x,y,z,'jendela' if d.rng.random() < nyala else '#27304f')
    b.kotak((0,0,t+1),(l-1,p-1,t+1),'batu_gelap'); return b
def burung(d, warna='#f5f1ea', nama='burung'):
    b = d.benda(nama, skala=.12, pivot=(0,0,0)); b.kotak((-1,-3,0),(1,3,1),warna); b.blok(0,-4,1,'#f0a030'); s = []
    for k in (-1,1):
        w = d.benda('sayap',skala=.12,induk=b); w.di(k*.12,0,.12); w.kotak((0 if k > 0 else -6,-1,0),(6 if k > 0 else 0,1,0),warna); w.gerak('putar',(lambda k: lambda t: (0,k*38*math.sin(t*11),0))(k))
    return b
def partikel(d, jenis='salju', n=120, pusat=(0,0,8), luas=(24,24,16), laju=1., warna=None, besar=1.):
    """salju, hujan, gelembung, kunang, kelopak, bara, debu, meteor. Bergerak terus dan berulang di dalam kotak"""
    P = dict(salju=('#ffffff*.5',.09,(.3,.1,-1.6)),hujan=('#bcd4ff*.6',.05,(0,0,-22)),gelembung=('#d5f6ff*.9',.12,(0,0,1.9)),kunang=('#ffe27a*9',.07,(.2,.1,.15)),kelopak=('#ffb9d2',.12,(.9,.2,-1.)),bara=('#ff8b2e*8',.07,(.3,0,1.8)),debu=('#fff0cf*2',.04,(.1,.05,.05)),meteor=('#fff3d6*12',.16,(-9,-4,-13)))
    if jenis not in P: raise KeyError(f"partikel: {', '.join(P)}")
    w, s, v = P[jenis]; r = d.rng; b = d.benda(jenis, skala=s*besar, pivot=(.5,.5,.5)); b.blok(0,0,0,warna or w); b.butir = (r.uniform(-.5,.5,(n,3)),r.uniform(0,6.28,(n,3)),r.uniform(.6,1.4,n)); c, L, v = np.array(pusat,float), np.array(luas,float), np.array(v)*laju; asli = b.jadi
    def jadi():
        asli(); me = b.o.data; b.o.hide_render = True; T = d.waktu[:,None]
        for i in range(n):
            o = bpy.data.objects.new(jenis,me); d.sc.collection.objects.link(o); u, f, k = b.butir[0][i], b.butir[1][i], b.butir[2][i]; o.color = (1,-1,0,1); X = (u*L+v*k*T+L/2) % L-L/2+c+(np.sin(T*1.3+f)*(.0 if jenis in ('hujan','meteor') else .35)); q = np.abs((X-c)/L*2).max(1); g = np.clip((1-q)*9,0,1)*k
            if jenis == 'kunang': g = g*(.35+.65*np.clip(np.sin(d.waktu*2.2+f[0]*3)*1.6,0,1))
            for j in range(3): d.film.kurva(o,'location',j,d.bingkai,X[:,j]); d.film.kurva(o,'scale',j,d.bingkai,np.maximum(g,1e-3)*(12 if jenis in ('hujan','meteor') and j == 2 else 1))
            if jenis == 'meteor': o.rotation_euler = (math.atan2(4,13),-math.atan2(-9,13),0)
            elif jenis != 'hujan':
                for j in range(3): d.film.kurva(o,'rotation_euler',j,d.bingkai,f[j]+d.waktu*(.8+f[j]*.2))
    b.jadi = jadi; return b
