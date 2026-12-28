"""Pekerja: dijalankan oleh buat.py. python -m lirik3d.mesin naskah.py folder_kerja perintah ..."""
import sys, os, time, json, math, hashlib, inspect, importlib.util, subprocess, shutil, numpy as np, bpy
from mathutils import Vector
from .film import Film, MUTU
from .dunia import nilai
AMAN = (.05, .95, .07, .80)      # kiri, kanan, atas, bawah: di luar ini tertutup tombol Instagram
def muat(p):
    sys.path.insert(0, os.path.dirname(os.path.abspath(p))); sp = importlib.util.spec_from_file_location('naskah', p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); f = [v for v in vars(m).values() if isinstance(v, Film)]
    if len(f) != 1: raise SystemExit('naskah harus punya tepat satu Film(...)')
    if not f[0].daftar: raise SystemExit('naskah belum punya adegan')
    return f[0]
def baca_png(p):
    im = bpy.data.images.load(p); w, h = im.size; a = np.empty(w*h*4, 'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1, :, :3]
def tulis_png(a, p):
    h, w = a.shape[:2]; im = bpy.data.images.new('x', w, h); im.pixels.foreach_set(np.dstack([a[::-1], np.ones((h, w))]).astype('f').ravel()); im.filepath_raw = p; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def kabur(a, r):
    for _ in range(2):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.repeat(a.take([0], ax), r+1, ax), a, np.repeat(a.take([-1], ax), r, ax)], ax), ax, dtype='f8'); n = a.shape[ax]; a = ((c.take(range(2*r+1, 2*r+1+n), ax) - c.take(range(0, n), ax)) / (2*r+1)).astype('f')
    return a
def poles(a, i, warna=1.08):
    """sinar lembut di bagian terang, warna, tepi gelap, bintik film"""
    h, w = a.shape[:2]; q = max(1, w // 180); hh, ww = h//q*q, w//q*q; k = a[:hh, :ww].reshape(hh//q, q, ww//q, q, 3).mean((1, 3)); t = np.clip(k - .72, 0, 1) * 1.9; b = kabur(t, 3) * .55 + kabur(t, 11) * .5
    yi = np.clip((np.arange(h) + .5) / q - .5, 0, b.shape[0]-1.001); xi = np.clip((np.arange(w) + .5) / q - .5, 0, b.shape[1]-1.001); y0, x0 = yi.astype(int), xi.astype(int); fy, fx = (yi-y0)[:, None, None].astype('f'), (xi-x0)[None, :, None].astype('f'); r = b[y0]*(1-fy) + b[y0+1]*fy; B = r[:, x0]*(1-fx) + r[:, x0+1]*fx
    a = 1 - (1 - a) * (1 - np.clip(B, 0, 1)); g = a @ np.array([.3, .59, .11], 'f'); a = g[..., None] + (a - g[..., None]) * (1.04 * warna); a = np.clip(a, 0, 1); a = a + (a*a*(3-2*a) - a) * .28
    y, x = np.ogrid[-1:1:h*1j, -1:1:w*1j]; a = a * (1 - .20 * np.clip((x*x*.8 + y*y*.8) - .45, 0, 1))[..., None]; return np.clip(a + np.random.default_rng(i).normal(0, .006, (h, w, 1)), 0, 1).astype('f')
def kunci(film, nama):
    """sidik adegan: hanya adegan yang berubah yang dirender ulang"""
    src = open(film.naskah, encoding='utf8').read(); f = {n: inspect.getsource(g) for n, _, g in film.daftar}; luar = src
    for x in f.values(): luar = luar.replace(x, '')
    i = [n for n, _, _ in film.daftar].index(nama); N = [n for n, _, _ in film.daftar]; tetangga = ''.join(f[N[(i+k) % len(N)]] for k in (-1, 1)) if 'bingkai(' in f[nama] else ''
    return hashlib.sha1((f[nama] + luar.split('\n@film')[0] + tetangga + film.sidik_peta).encode()).hexdigest()[:8]
def daftar_gambar(film, kerja, mutu):
    L = MUTU[mutu][2]; q = []
    for nama, detik, _ in film.daftar:
        d = os.path.join(kerja, 'gambar', mutu, f'{nama}-{kunci(film, nama)}'); q += [(nama, i, f'{d}/{i:05d}.png') for i in range(0, int(round(detik * film.fps)), L)]
    return q
def kerja_render(film, kerja, mutu, hanya=None):
    Q = daftar_gambar(film, kerja, mutu)
    for nama, _, _ in film.daftar:
        perlu = [(i, p) for n, i, p in Q if n == nama and not os.path.exists(p)]
        if perlu and (not hanya or nama in hanya):
            film.bangun(nama); film.atur(mutu); os.makedirs(os.path.dirname(perlu[0][1]), exist_ok=True)
            for i, p in perlu: film.gambar(i, p + '.tmp.png'); os.replace(p + '.tmp.png', p)
def rakit(film, kerja, mutu, ke, ffmpeg):
    from . import suara
    lompat = MUTU[mutu][2]; Q = daftar_gambar(film, kerja, mutu); film.adegan_jadi = []; film.dalam = True
    for nama, _, _ in film.daftar: film.bangun(nama); film.adegan_jadi.append(film.d)
    wav = film.nada.get('berkas') or os.path.join(kerja, 'suara.wav')
    if not film.nada.get('berkas'): suara.buat(film, wav)
    elif not os.path.isabs(wav): wav = os.path.join(film.folder, wav)
    a = baca_png(Q[0][2]); h, w = a.shape[:2]; k = 1080 / min(w, h) if mutu != 'coba' else 1.5; W, H = int(round(w*k/2))*2, int(round(h*k/2))*2
    vf = f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.35' + (",drawbox=x=0:y=ih-10:w=iw:h=10:color=red@0.7:t=fill" if mutu == 'coba' else ''); p = subprocess.Popen([ffmpeg, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(film.fps / lompat), '-i', '-', '-ss', str(film.nada.get('mulai', 0)), '-i', wav, '-t', str(film.total / film.fps), '-vf', vf, '-c:v', 'libx264', '-crf', '18', '-maxrate', '10M', '-bufsize', '20M', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-af', f'afade=t=in:d=0.01,afade=t=out:st={film.total / film.fps - .05:.3f}:d=0.05', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', ke], stdin=subprocess.PIPE)
    for i, (_, _, f) in enumerate(Q): p.stdin.write((poles(baca_png(f), i, film.warna) * 255 + .5).astype('u1').tobytes())
    p.stdin.close()
    if p.wait(): raise SystemExit('ffmpeg gagal')
def periksa(film, kerja, hanya=None):
    from bpy_extras.object_utils import world_to_camera_view as W2C
    lap, baris, gagal = [], [], 0; jumlah = len(film.daftar)
    for u, (nama, detik, _) in enumerate(film.daftar):
        if hanya and nama not in hanya: continue
        film.bangun(nama); d = film.d; sc = film.sc; film.atur('intip'); cam = d.o_kamera; T = []; catat = lambda ok, x: lap.append(f"{'  ok  ' if ok else ' BAIKI'} [{nama}] {x}") or (0 if ok else 1)
        for k in d.katakata:
            a, b = k['siap'], min(k['habis'], detik) - .05; ts = np.linspace(a, max(a + .01, b), 7); baca, masalah, terbaik = 0, {}, (0, a)
            for t in ts:
                sc.frame_set(int(max(0, min(d.n-1, round(t*film.fps))))); dg = bpy.context.evaluated_depsgraph_get(); C = cam.matrix_world.translation; dalam = lihat = n = 0; huruf_min = 1.; ys, xs = [], []; nm = {h.o.name for h in k['huruf']}
                for h in k['huruf']:
                    M = h.o.evaluated_get(dg).matrix_world; l0, n0 = lihat, n
                    for q in h.titik[::max(1, len(h.titik)//14)]:
                        P = M @ Vector((q[0], -h.pivot[1]*h.skala - .01, q[2])); c = W2C(sc, cam, P); n += 1; xs.append(c.x); ys.append(1-c.y); m = c.z > 0 and AMAN[0] <= c.x <= AMAN[1] and AMAN[2] <= 1-c.y <= AMAN[3]; dalam += m; v = P - C; r = sc.ray_cast(dg, C, v.normalized(), distance=max(.01, v.length - .12)); lihat += (not r[0]) or r[4].name in nm
                    huruf_min = min(huruf_min, (lihat - l0) / max(1, n - n0))
                tg = np.ptp(ys); lb = np.ptp(xs); s = min(dalam, lihat) / n
                if s > terbaik[0]: terbaik = (s, t)
                if dalam/n >= .85 and lihat/n >= .75 and huruf_min >= .5 and tg >= .028: baca += 1
                else:
                    if dalam/n < .85: q = 'terlalu lebar' if lb > .88 else 'keluar bidang aman'; masalah[q] = min(masalah.get(q, 9e9), lb)
                    if lihat/n < .75 or huruf_min < .5: masalah['tertutup'] = max(masalah.get('tertutup', 0), 1-min(lihat/n, huruf_min))
                    if tg < .028: masalah['terlalu kecil'] = 1
            dur = baca / 7 * max(.01, b - a); perlu = .45 + .035 * len(k['teks']); T.append(terbaik[1]); gagal += catat(dur >= perlu, f"kata '{k['teks']}' terbaca {dur:.1f} detik, perlu {perlu:.1f}" + ('' if dur >= perlu else ': ' + '; '.join({'terlalu lebar': lambda v: f'terlalu lebar ({v*100:.0f}% layar): kosongkan tinggi atau mundurkan kamera', 'keluar bidang aman': lambda v: 'keluar bidang aman: geser kata atau arah kamera (atas 7%, bawah 20% layar tertutup tombol)', 'tertutup': lambda v: f'ada huruf yang tertutup benda lain sampai {v*100:.0f}%: pindahkan kata atau benda di depannya', 'terlalu kecil': lambda v: 'terlalu kecil: dekatkan'}[a](b) for a, b in masalah.items()) or 'waktu terlalu singkat, munculkan lebih awal'))
        if film.peta and d.katakata and (d.ketuk or d.hentakan):
            pas = [min(abs(k['mendarat'] - b) for b in d.ketuk + d.hentakan) for k in d.katakata]; lari = [k['teks'] for k, v in zip(d.katakata, pas) if v > .09]; gagal += catat(len(lari) * 3 <= len(pas), 'kata mendarat bersama sound' + (f", kecuali {', '.join(lari)}: pakai tepat=d.hentakan[i]" if lari else ''))
        P = d.lintasan; dekat = 0
        for i in range(8, d.n-8, 4):
            sc.frame_set(i); dg = bpy.context.evaluated_depsgraph_get(); M = cam.matrix_world; r = sc.ray_cast(dg, M.translation, -M.col[2].xyz, distance=.35); dekat += bool(r[0])
        gagal += catat(dekat <= 1, 'kamera menembus atau menempel benda' if dekat > 1 else 'jalur kamera bebas'); g = np.linalg.norm(np.diff(P, axis=0), axis=1); diam = (g < 1e-3).mean(); gagal += catat(diam < .5, f'kamera bergerak {100-diam*100:.0f}% waktu')
        T = sorted([.02, detik - .06] + T + ([detik*.5] if len(T) < 3 else [])); T = [T[int(round(i))] for i in np.linspace(0, len(T)-1, 6)]; G = []
        for i, t in enumerate(T): p = f'{kerja}/intip_{nama}_{i}.png'; film.gambar(int(min(d.n-1, t*film.fps)), p); G.append(baca_png(p)); os.remove(p)
        L = np.mean([x.mean() for x in G[1:-1]]); gagal += catat(.09 < L < .82, f'terang rata-rata {L:.2f}' + ('' if .09 < L < .82 else ' (terlalu gelap, tambah lampu atau kuat langit)' if L <= .09 else ' (terlalu terang)')); baris.append(np.concatenate([poles(x, 1, film.warna) for x in G], 1))
    if not hanya:
        for i, (a, _, _) in enumerate(film.daftar):
            film.dalam = True
        S = {}; 
        for nama, _, _ in film.daftar: film.bangun(nama); S[nama] = (film.d.masuk, film.d.keluar, film.d._tutup, film.d._sabet)
        N = [x[0] for x in film.daftar]
        for a, b in zip(N, N[1:] + N[:1]):
            k, m = S[a][1], S[b][0]; ku, mu = S[a][2], S[b][2]; tutup = ku and mu and ku[0] == mu[0] and float(nilai(ku[1], next(x[1] for x in film.daftar if x[0] == a))) > .97 and float(nilai(mu[1], 0)) > .97
            ok = bool((k and m and k[1] and k[1] == m[1]) or (m and m[1] is None) or (k and k[1] is None) or tutup or (film.peta and ((S[a][3] or (0, 0))[1] or (S[b][3] or (0, 0))[0]))); lap.append(f"{'  ok  ' if ok else ' BAIKI'} sambungan {a} -> {b}: " + ('menyambung' if ok else 'belum menyambung. Pakai d.sabet(keluar=...) dan d.sabet(masuk=...) tepat di ketukan, keluar_ubin + masuk_ubin dengan blok yang sama, masuk_bingkai, atau tutup warna sama')); gagal += not ok
        if film.peta: ok = abs(film.total / film.fps - film.peta['detik']) < .06; lap.append(f"{'  ok  ' if ok else ' BAIKI'} panjang video {film.total / film.fps:.2f} detik, sound {film.peta['detik']:.2f} detik" + ('' if ok else f": naskah harus punya {len(film.peta['adegan'])} adegan dengan @film.adegan() kosong")); gagal += not ok
        nk = sum(1 for x in lap if ' kata ' in x); dt = film.total/film.fps; lap.append(f"{'  ok  ' if 5 <= dt <= 60 else ' BAIKI'} panjang {dt:.1f} detik, {nk} kata, {len(N)} adegan"); gagal += not 5 <= dt <= 60
    tulis_png(np.concatenate(baris, 0), f'{kerja}/lembar.png'); print('\n'.join(lap)); print(f'\n{"LULUS" if not gagal else str(gagal) + " HAL PERLU DIBAIKI"}. Lihat gambar {kerja}/lembar.png (tiap baris satu adegan).'); return gagal
def utama():
    naskah, kerja, cmd, *arg = sys.argv[1:]; film = muat(naskah); film.naskah = os.path.abspath(naskah); film.folder = os.path.dirname(os.path.abspath(naskah)); film.kerja = kerja; film.perintah = [sys.executable, '-m', 'lirik3d.mesin', naskah, kerja]; os.makedirs(kerja, exist_ok=True)
    if cmd == 'periksa': sys.exit(1 if periksa(film, kerja, arg) else 0)
    elif cmd == 'render': kerja_render(film, kerja, arg[0], arg[1:])
    elif cmd == 'rakit': rakit(film, kerja, arg[0], arg[1], arg[2])
    elif cmd == 'sambung': film.dalam = True; film.bangun(arg[0]); film.atur('jadi', exr=True); film.gambar(film.d.n-1 if arg[1] == 'akhir' else 0, f'{kerja}/sambung_{arg[0]}_{arg[1]}_{kunci(film, arg[0])}.exr')
    elif cmd == 'lihat': film.bangun(arg[0]); film.atur('jadi'); film.gambar(int(float(arg[1])*film.fps), f'{kerja}/x.png'); tulis_png(poles(baca_png(f'{kerja}/x.png'), 1, film.warna), arg[2])
    elif cmd == 'blend': film.bangun(arg[0]); film.atur('jadi'); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(arg[1]))
    elif cmd == 'info': Q = daftar_gambar(film, kerja, arg[0]); print('INFO' + json.dumps(dict(total=len(Q), ada=sum(os.path.exists(p) for _, _, p in Q), detik=film.total / film.fps)))
if __name__ == '__main__': utama()
