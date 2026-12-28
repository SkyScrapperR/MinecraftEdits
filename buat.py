#!/usr/bin/env python3
"""Satu pintu untuk semua langkah. Cukup Python 3.8+; sisanya dipasang sendiri oleh `siap`.
  python buat.py siap                 pasang mesin (Blender lewat paket bpy) dan ukur kecepatan
  python buat.py dengar lagu.mp3      baca sound: potongan adegan, detik kata, rasa, ide [--dari 42 --lama 20 --adegan 4]
  python buat.py ketuk nama --lama 30 --potong 3.1,5.4 --kata .35,1.75 [--ledakan 13.4]
                                      sound tidak bisa diunduh? catat detiknya dengan menonton, video jadi tanpa suara
  python buat.py ide "tema"           kartu ide acak yang belum pernah dipakai
  python buat.py periksa [adegan]     cek keterbacaan kata, kamera, terang, sambungan + lembar gambar
  python buat.py lihat adegan detik   satu gambar mutu penuh
  python buat.py coba                 video pratinjau kecil (di latar belakang)
  python buat.py video [cepat|terbaik]  video jadi 1080 piksel (di latar belakang, bisa dilanjutkan)
  python buat.py status               kemajuan dan sisa waktu
  python buat.py berhenti             hentikan render; gambar yang sudah jadi disimpan
  python buat.py blend adegan         simpan adegan sebagai berkas .blend
Naskah: naskah.py di folder ini, atau tambahkan --naskah lain.py"""
import sys, os, json, subprocess, shutil, time, hashlib, signal, platform
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, 'kerja'); C = os.path.join(D, '.mesin.json'); WIN = os.name == 'nt'; os.makedirs(K, exist_ok=True)
def baca(p, b=None):
    try: return json.load(open(p, encoding='utf8'))
    except Exception: return b if b is not None else {}
def tulis(p, d): json.dump(d, open(p + '.t', 'w', encoding='utf8')); os.replace(p + '.t', p)
def bisa(py):
    try: return subprocess.run([py, '-c', 'import bpy,numpy;print(bpy.app.version_string)'], capture_output=True, text=True, timeout=180).stdout.strip().splitlines()[-1:]
    except Exception: return []
def siap():
    c = baca(C); env = os.path.join(D, '.mesin'); py = os.path.join(env, 'Scripts' if WIN else 'bin', 'python.exe' if WIN else 'python'); cara = []
    if c.get('py') and bisa(c['py']): py = c['py']
    elif bisa(sys.executable): py = sys.executable
    elif not bisa(py):
        print('Memasang Blender (paket bpy, sekitar 430 MB, sekali saja)...', flush=True); calon = [x for x in (sys.executable, shutil.which('python3.13'), shutil.which('python3')) if x]; ok = False
        for p in calon:
            v = subprocess.run([p, '-c', 'import sys;print(sys.version_info[:2]==(3,13))'], capture_output=True, text=True).stdout
            if 'True' in v and subprocess.run([p, '-m', 'venv', env]).returncode == 0: ok = subprocess.run([py, '-m', 'pip', 'install', '-q', 'bpy>=5.1,<6', 'numpy']).returncode == 0; break
        if not ok:
            uv = shutil.which('uv')
            if not uv:
                a = os.path.join(D, '.alat'); subprocess.run([sys.executable, '-m', 'venv', a]); b = os.path.join(a, 'Scripts' if WIN else 'bin'); subprocess.run([os.path.join(b, 'python'), '-m', 'pip', 'install', '-q', 'uv']); uv = os.path.join(b, 'uv')
            shutil.rmtree(env, ignore_errors=True); ok = subprocess.run([uv, 'venv', '-q', '--python', '3.13', env]).returncode == 0 and subprocess.run([uv, 'pip', 'install', '-q', '--python', py, 'bpy>=5.1,<6', 'numpy']).returncode == 0
        if not ok or not bisa(py): sys.exit('GAGAL memasang Blender. Laporkan pesan di atas ke pengguna apa adanya. JANGAN menggantinya dengan gambar datar, Pillow, atau mesin lain.\nCara lain: pasang Python 3.13, lalu jalankan lagi: python3.13 buat.py siap')
    ff = c.get('ffmpeg') or shutil.which('ffmpeg')
    if not ff: subprocess.run([py, '-m', 'pip', 'install', '-q', 'imageio-ffmpeg']); ff = subprocess.run([py, '-c', 'import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())'], capture_output=True, text=True).stdout.strip()
    if not ff: sys.exit('GAGAL: ffmpeg tidak ada. Pasang ffmpeg lalu ulangi.')
    c.update(py=py, ffmpeg=ff); tulis(C, c); print('Blender', bisa(py)[0], '| ffmpeg siap. Mengukur kecepatan...', flush=True)
    if subprocess.run([py, '-c', 'import faster_whisper'], capture_output=True).returncode:
        print('Memasang pendengar ucapan (boleh gagal, skill tetap jalan)...', flush=True); q = subprocess.run([py, '-m', 'pip', 'install', '-q', 'faster-whisper'], capture_output=True)
        if q.returncode and shutil.which('uv'): subprocess.run(['uv', 'pip', 'install', '-q', '--python', py, 'faster-whisper'], capture_output=True)
    q = subprocess.run([py, '-c', "from faster_whisper import WhisperModel as W;W('small',device='cpu',compute_type='int8')"], capture_output=True); print('Pengenal kata: ' + ('siap' if q.returncode == 0 else 'tidak tersedia di komputer ini. Ketukan, bentuk, dan letak suara orang tetap terbaca, kata-katanya tidak'), flush=True)
    n = os.path.join(K, '_ukur.py'); open(n, 'w').write("from lirik3d import *\nfilm = Film('ukur')\n@film.adegan(1)\ndef a(d):\n    d.air(0); griya(d,16,14,2).di(0,8,0); rumput(d,(-12,12),(-6,8),1200,0); [pohon(d).di(x,12,0) for x in (-9,9)]; Tokoh(d).di(0,0,.5); d.kamera((0,(0,-14,5),(0,4,3)))\n"); t = time.time(); r = subprocess.run([py, '-m', 'lirik3d.mesin', n, K, 'lihat', 'a', '0', os.path.join(K, 'ukur.png')], cwd=D, capture_output=True, text=True)
    if r.returncode or not os.path.exists(os.path.join(K, 'ukur.png')): sys.exit('GAGAL render uji:\n' + (r.stdout + r.stderr)[-1500:])
    t = time.time() - t - 1.5; c['dtk'] = t; tulis(C, c); print(f'SIAP. Satu gambar sekitar {t:.0f} detik. Video 20 detik kira-kira {t*480/60:.0f} menit, pratinjaunya {t*240*.22/60+1:.0f} menit. Itu wajar: render berjalan di latar belakang.')
def mesin(*a, **k):
    c = baca(C)
    if not c.get('py'): sys.exit('Jalankan dulu: python buat.py siap')
    return subprocess.run([c['py'], '-m', 'lirik3d.mesin', NASKAH, K, *a], cwd=D, **k)
def dengar(a):
    o = {k: a[a.index('--' + k) + 1] if '--' + k in a else '-' for k in ('dari', 'lama', 'adegan')}; f = a[0]
    if not os.path.exists(f): sys.exit(f'Berkas {f} tidak ditemukan')
    if os.path.abspath(os.path.dirname(os.path.abspath(f))) != os.path.dirname(NASKAH): shutil.copy(f, os.path.dirname(NASKAH))
    n = os.path.basename(f); f = os.path.join(os.path.dirname(NASKAH), n); c = baca(C)
    if not c.get('py'): sys.exit('Jalankan dulu: python buat.py siap')
    r = subprocess.run([c['py'], '-m', 'lirik3d.dengar', f, c['ffmpeg'], f + '.peta.json', os.path.join(K, 'sound.png'), o['dari'], o['lama'], o['adegan']], cwd=D, capture_output=True, text=True, encoding='utf8', env=dict(os.environ, PYTHONIOENCODING='utf8'))
    if r.returncode: sys.exit((r.stdout + r.stderr)[-1500:])
    print(r.stdout); p = baca(f + '.peta.json'); print(f"Gambar peta: {os.path.join(K, 'sound.png')}\n\nRangka naskah.py (isi sendiri, jangan ubah jumlah adegan):\nfrom lirik3d import *\nfilm = Film('JUDUL', suara={n!r})")
    for i, x in enumerate(p['adegan']): print(f"\n@film.adegan()        # {x['detik']:.2f} detik\ndef adegan_{i+1}(d):    # d.kata(..., tepat=d.hentakan[0])  sampai [{len(x['hentakan'])-1}]")
    import ide; ide.kartu(os.path.splitext(n)[0])
def ketuk(a):
    """peta dari detik yang dicatat dengan menonton: sound aslinya dipasang belakangan di aplikasi"""
    import math
    angka = lambda k, b='': sorted(float(x) for x in (a[a.index('--' + k) + 1] if '--' + k in a else b).replace(' ', '').split(',') if x); c = baca(C); FPS = 24
    if not c.get('ffmpeg'): sys.exit('Jalankan dulu: python buat.py siap')
    kata, lama = angka('kata'), angka('lama')
    if not a or a[0].startswith('--') or not lama or not kata: sys.exit('Contoh: python buat.py ketuk lagu --lama 30 --potong 3.1,5.4,9.9 --kata .35,1.75,2.15 --ledakan 13.4')
    kuat = angka('kuat') or kata; N = int(round(lama[0] * FPS)); B = [0] + [int(round(x * FPS)) for x in angka('potong')] + [N]; A = []
    if any(v - u < FPS for u, v in zip(B, B[1:])): sys.exit('Jarak antar potongan minimal 1 detik, dan semuanya harus di bawah --lama')
    for u, v in zip(B, B[1:]): q = [round(k - u / FPS, 3) for k in kata if u / FPS - .001 <= k < v / FPS]; h = [round(k - u / FPS, 3) for k in kuat if u / FPS - .001 <= k < v / FPS]; A.append(dict(mulai=round(u / FPS, 4), detik=(v - u) / FPS, hentakan=h or q or [.5], ketuk=q, keras=-12.))
    puncak = lambda t, L, r: min(1, sum(math.exp(-(t - k) / r) for k in L if 0 <= t - k < 1.5)); n = a[0] + '.mp3'; f = os.path.join(os.path.dirname(NASKAH), n)
    if subprocess.run([c['ffmpeg'], '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-t', str(N / FPS), f]).returncode: sys.exit('GALAT membuat berkas senyap')
    tulis(f + '.peta.json', dict(berkas=n, mulai=0., detik=N / FPS, ada_ketukan=True, tempo=0, ledakan=dict(detik=(angka('ledakan') or [N / FPS * .65])[0], naik_db=6.), adegan=A, fps=FPS, bas=[round(puncak(i / FPS, kuat, .3), 3) for i in range(N)], energi=[round(.35 + .5 * puncak(i / FPS, kata, .8), 3) for i in range(N)]))
    print(f"{len(A)} adegan, {N / FPS:.2f} detik, {len(kata)} kata. Videonya nanti tanpa suara.\nfilm = Film('JUDUL', suara={n!r})"); [print(f"adegan {i+1}: {x['detik']:.2f} detik, kata di {x['ketuk']}") for i, x in enumerate(A)]
def sidik():
    import glob; return hashlib.sha1(b''.join(open(x, 'rb').read() for x in [NASKAH] + sorted(glob.glob(os.path.join(os.path.dirname(NASKAH), '*.peta.json'))))).hexdigest()[:10]
def hidup(p):
    if not p: return False
    if WIN: return str(p) in subprocess.run(['tasklist', '/FI', f'PID eq {p}'], capture_output=True, text=True).stdout
    try: os.kill(p, 0); return open(f'/proc/{p}/stat').read().split(')')[-1].split()[0] != 'Z' if os.path.exists(f'/proc/{p}/stat') else True
    except OSError: return False
def bersih(x): return '\n'.join(l for l in x.splitlines() if l.strip() and not l.startswith(('00:', '01:', '02:', 'Saved:', 'Info:', 'Fra:', 'INFO')))
def info(m):
    r = mesin('info', m, capture_output=True, text=True); l = [x for x in r.stdout.splitlines() if x.startswith('INFO')]
    if not l: sys.exit(bersih(r.stdout + r.stderr)[-2500:] or 'naskah gagal dibaca')
    return json.loads(l[0][4:])
def mulai(m):
    st = baca(os.path.join(K, 'status.json'))
    if hidup(st.get('pid')): sys.exit(f"Masih ada render '{st['mutu']}' berjalan. Lihat: python buat.py status")
    if m != 'coba' and baca(os.path.join(K, 'lulus.json')).get('sidik') != sidik(): sys.exit('Naskah ini belum LULUS periksa. Jalankan: python buat.py periksa, baiki yang bertanda BAIKI, baru render.')
    i = info(m); log = open(os.path.join(K, 'render.log'), 'w'); k = dict(creationflags=0x00000208) if WIN else dict(start_new_session=True); p = subprocess.Popen([sys.executable, os.path.abspath(__file__), '_latar', m, '--naskah', NASKAH], cwd=D, stdout=log, stderr=log, stdin=subprocess.DEVNULL, **k)
    tulis(os.path.join(K, 'status.json'), dict(pid=p.pid, mutu=m, mulai=time.time(), awal=i['ada'], total=i['total'], naskah=NASKAH)); d = baca(C).get('dtk', 6) * dict(coba=.22, cepat=.55, jadi=1, terbaik=3)[m]; print(f"Render {'pratinjau' if m == 'coba' else 'penuh'} berjalan di latar belakang: {i['total']} gambar, {i['ada']} sudah ada, kira-kira {(i['total']-i['ada'])*d/60+1:.0f} menit.\nPantau tiap beberapa menit: python buat.py status\nJangan dihentikan karena lama. Kalau terputus, jalankan perintah yang sama, ia melanjutkan.")
def latar(m):
    c = baca(C); nama = os.path.splitext(os.path.basename(NASKAH))[0]; ke = os.path.join(D, f"{nama}{'-pratinjau' if m == 'coba' else ''}.mp4")
    for _ in range(4):
        if mesin('render', m).returncode == 0: break
    else: sys.exit('GALAT render')
    if mesin('rakit', m, ke, c['ffmpeg']).returncode: sys.exit('GALAT rakit')
    st = baca(os.path.join(K, 'status.json')); st.update(selesai=ke, lama=time.time() - st.get('mulai', time.time())); tulis(os.path.join(K, 'status.json'), st)
def status():
    st = baca(os.path.join(K, 'status.json'))
    if not st: return print('Belum ada render.')
    if st.get('selesai'): return print(f"SELESAI dalam {st['lama']/60:.0f} menit: {st['selesai']}")
    i = info(st['mutu']); j = i['ada'] - st['awal']; lj = (time.time() - st['mulai']) / max(1, j)
    if hidup(st['pid']): print(f"BERJALAN: {i['ada']}/{i['total']} gambar" + (f", sisa kira-kira {(i['total']-i['ada'])*lj/60+.5:.0f} menit" if j else ''))
    else: print(f"TERPUTUS di {i['ada']}/{i['total']}. Lanjutkan dengan perintah yang sama. Akhir catatan:\n" + bersih(open(os.path.join(K, 'render.log'), errors='replace').read())[-1200:])
if __name__ == '__main__':
    a = sys.argv[1:]; NASKAH = os.path.join(D, 'naskah.py')
    if '--naskah' in a: i = a.index('--naskah'); NASKAH = os.path.abspath(a[i+1]); del a[i:i+2]
    q = a[0] if a else ''
    if q == 'siap': siap()
    elif q == 'dengar': dengar(a[1:])
    elif q == 'ketuk': ketuk(a[1:])
    elif q == 'ide': import ide; ide.kartu(' '.join(a[1:]))
    elif q == 'periksa':
        r = mesin('periksa', *a[1:], capture_output=True, text=True); print(bersih(r.stdout + ('' if r.returncode in (0, 1) and 'LULUS' in r.stdout or 'BAIKI' in r.stdout else r.stderr))[-6000:])
        if r.returncode == 0 and not a[1:]: tulis(os.path.join(K, 'lulus.json'), dict(sidik=sidik()))
        sys.exit(r.returncode)
    elif q == 'lihat': p = os.path.join(K, f'lihat_{a[1]}_{a[2]}.png'); r = mesin('lihat', a[1], a[2], p, capture_output=True, text=True); print(p if r.returncode == 0 else bersih(r.stdout + r.stderr)[-2500:])
    elif q == 'coba': mulai('coba')
    elif q == 'video': mulai('terbaik' if 'terbaik' in a else 'cepat' if 'cepat' in a else 'jadi')
    elif q == 'status': status()
    elif q == 'berhenti':
        p = baca(os.path.join(K, 'status.json')).get('pid')
        if hidup(p): subprocess.run(['taskkill', '/F', '/T', '/PID', str(p)]) if WIN else os.killpg(p, signal.SIGTERM); print('Dihentikan. Gambar yang sudah jadi disimpan.')
        else: print('Tidak ada render berjalan.')
    elif q == 'blend': p = os.path.join(D, a[1] + '.blend'); r = mesin('blend', a[1], p, capture_output=True, text=True); print(p if os.path.exists(p) else bersih(r.stdout + r.stderr)[-2000:])
    elif q == '_latar': latar(a[1])
    else: print(__doc__)
