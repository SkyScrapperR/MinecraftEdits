"""Telinga skill: membaca sound pengguna lalu membuat peta potongan adegan dan detik kata. Cukup numpy.
Dipanggil buat.py: python -m lirik3d.dengar suara.mp3 ffmpeg keluar.json gambar.png [dari] [lama] [adegan]"""
import sys, json, subprocess, os, struct, zlib, numpy as np
SR, HOP, WIN = 22050, 256, 1024; FR = SR / HOP
def baca(f, ffmpeg, sr=SR, dari=0, lama=600):
    r = subprocess.run([ffmpeg, '-v', 'error', '-ss', str(dari), '-t', str(lama), '-i', f, '-vn', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, '<i2').astype('f') / 32768
    if len(x) < sr * .5: raise SystemExit('Berkas suara tidak terbaca: ' + r.stderr.decode(errors='replace')[-400:])
    return x
def spektrum(x):
    n = 1 + max(0, len(x) - 1) // HOP; p = np.pad(x, (WIN // 2, WIN)); w = np.hanning(WIN).astype('f'); S = np.empty((n, WIN // 2 + 1), 'f')
    for a in range(0, n, 2000):
        i = np.arange(a, min(n, a + 2000)); S[i] = np.abs(np.fft.rfft(p[i[:, None] * HOP + np.arange(WIN)] * w, axis=1))
    return S
def mel(S, n=48):
    f = np.fft.rfftfreq(WIN, 1 / SR); m = lambda h: 2595 * np.log10(1 + h / 700); t = 700 * (10 ** (np.linspace(m(35), m(10000), n + 2) / 2595) - 1); M = np.array([np.clip(np.minimum((f - a) / (b - a), (c - f) / (c - b)), 0, None) for a, b, c in zip(t, t[1:], t[2:])]); M /= M.sum(1, keepdims=True) + 1e-9; return S @ M.T.astype('f')
def rata(x, n):
    n = max(1, int(n)); k = np.hanning(n + 2)[1:-1]; k /= k.sum(); return np.convolve(np.pad(x, (n // 2, n - 1 - n // 2), 'edge'), k, 'valid')
def serangan(M):
    """kekuatan awal bunyi tiap bingkai"""
    L = np.log1p(M * 60 / (np.percentile(M, 99) + 1e-9)); m = L.copy(); m[:, 1:] = np.maximum(m[:, 1:], L[:, :-1]); m[:, :-1] = np.maximum(m[:, :-1], L[:, 1:]); d = np.zeros_like(L); d[2:] = np.clip(L[2:] - m[:-2], 0, None); o = d.mean(1); o = np.clip(o - rata(o, FR * .8), 0, None); return o / (o.std() + 1e-9), d
def tempo(o):
    n = len(o); F = np.fft.rfft(o - o.mean(), 2 * n); a = np.fft.irfft(np.abs(F) ** 2)[:n] / (np.arange(n, 0, -1)); a /= a[0] + 1e-9; bpm = np.arange(55, 200, .25); lag = 60 * FR / bpm
    k = np.interp(lag, np.arange(n), a) + .5 * np.interp(lag * 2, np.arange(n), a) + .33 * np.interp(lag * 4, np.arange(n), a) if n > 60 * FR / 55 * 4.2 else np.interp(lag, np.arange(n), a)
    w = k * np.exp(-.5 * (np.log2(bpm / 112) / .8) ** 2); i = int(np.argmax(w)); return float(bpm[i]), float(np.interp(lag[i], np.arange(n), a))
def ketukan(o, bpm):
    """rantai ketukan terbaik (pemrograman dinamis), lalu diluruskan bila temponya tetap"""
    P = 60 * FR / bpm; s = rata(o, 5); C = s.copy(); B = -np.ones(len(s), int); d = np.arange(-int(2 * P), -int(P / 2) + 1); h = -100 * np.log(-d / P) ** 2
    for i in range(-d[0], len(s)): q = C[i + d] + h; j = int(np.argmax(q)); C[i] = s[i] + q[j]; B[i] = i + d[j]
    i = len(s) - int(P) + int(np.argmax(C[-int(P):])) if len(s) > P else int(np.argmax(C)); b = []
    while i >= 0: b.append(i); i = B[i]
    b = np.array(b[::-1], float)
    if len(b) < 4: return b / FR, 9.
    n = np.arange(len(b)); k, c = np.polyfit(n, b, 1)
    for _ in range(6): r = np.abs(b - (k * n + c)); ok = r <= max(2., np.median(r) * 1.5); k, c = np.polyfit(n[ok], b[ok], 1) if ok.sum() > 3 else (k, c)
    dasar = s[np.clip(b.astype(int), 0, len(s) - 1)].mean(); baik = (-9, k, c)     # hampir semua lagu temponya tetap: coba kisi lurus
    for kk in np.unique(np.r_[k + np.linspace(-.12, .12, 49), P * (1 + np.linspace(-.02, .02, 81))]):
        m = np.arange(0, int(len(s) / kk)); y = s[np.clip(np.round(kk * m[None] + np.linspace(0, kk, 40, endpoint=False)[:, None]).astype(int), 0, len(s) - 1)].mean(1); j = int(np.argmax(y)); baik = max(baik, (float(y[j]), kk, j * kk / 40))
    r = np.abs((b - baik[2]) / baik[1] - np.round((b - baik[2]) / baik[1])) * baik[1] / FR; tetap = float(np.median(np.abs(b - (k * n + c))) / FR)
    if baik[0] > dasar * .82 or tetap < .03:
        v, k, c = baik; best = max(((s[np.clip(np.round(kk * np.arange(int((len(s) - 1 - c) / kk)) + cc).astype(int), 0, len(s) - 1)].mean(), kk, cc) for kk in k + np.linspace(-.02, .02, 21) for cc in c + np.linspace(-3, 3, 13)), key=lambda q: q[0]); _, k, c = best; a = int(np.ceil(-c / k)); b = k * np.arange(a, int((len(s) - 1 - c) / k) + 1) + c; tetap = 0.
    return b / FR, tetap
KM = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]); Km = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
def kunci_nada(x):
    n = 8192; w = np.hanning(n); f = np.fft.rfftfreq(n, 1 / SR); ok = (f > 65) & (f < 1800); c = (np.round(12 * np.log2(f[ok] / 440)).astype(int) + 9) % 12; K = np.zeros(12)
    for i in range(0, max(1, len(x) - n), n): q = np.abs(np.fft.rfft(x[i:i+n] * w[:len(x[i:i+n])], n))[ok]; K += np.bincount(c, q / (q.max() + 1e-6), 12)
    r = sorted(((np.corrcoef(np.roll(t, i), K)[0, 1], 'C C# D D# E F F# G G# A A# B'.split()[i], m) for i in range(12) for t, m in ((KM, 'mayor'), (Km, 'minor'))), reverse=True); return r[0][1], r[0][2], float(r[0][0] - max(q[0] for q in r if q[2] != r[0][2]))
def orang(f, ffmpeg, dari, lama):
    """bagian yang terdengar seperti orang bicara, dan kata-katanya bila pengenal ucapan tersedia"""
    try: from faster_whisper.vad import get_speech_timestamps, VadOptions
    except Exception: return None, None, 'pendengar ucapan belum terpasang'
    x = baca(f, ffmpeg, 16000, dari, lama); g = [(round(v['start'] / 16000, 2), round(v['end'] / 16000, 2)) for v in get_speech_timestamps(x, VadOptions(min_silence_duration_ms=250, speech_pad_ms=60))]; g = [q for q in g if q[1] - q[0] > .35]
    if not g: return [], [], ''
    try:
        from faster_whisper import WhisperModel
        import logging; logging.disable(50); os.environ.setdefault('HF_HUB_DISABLE_PROGRESS_BARS', '1'); os.environ.setdefault('HF_HUB_ETAG_TIMEOUT', '8'); m = WhisperModel(os.environ.get('MODEL_UCAPAN', 'small'), device='cpu', compute_type='int8'); s, i = m.transcribe(x, word_timestamps=True, vad_filter=True); K = [(round(w.start, 2), round(w.end, 2), w.word.strip()) for q in s for w in q.words]; return g, K, f'bahasa {i.language}'
    except Exception as e: return g, None, 'model pengenal kata tidak bisa diunduh di komputer ini'
def fitur(M, T):
    L = np.log1p(M * 60 / (np.percentile(M, 99) + 1e-9)); i = np.clip((np.asarray(T) * FR).astype(int), 0, len(L)); return np.array([L[a:max(a + 1, b)].mean(0) for a, b in zip(i, i[1:])])
def telaah(f, ffmpeg, dari=None, lama=None, adegan=None, maks=26., fps=24):
    x = baca(f, ffmpeg); D = len(x) / SR; S = spektrum(x); M = mel(S); o, d = serangan(M); bpm, yakin = tempo(o); b, tetap = ketukan(o, bpm); ada = yakin > .18 and len(b) >= 8 and (tetap < .06 or yakin > .35)
    rms = np.sqrt(rata((S ** 2).mean(1), FR * .4)); db = 20 * np.log10(rms / (np.percentile(rms, 98) + 1e-9) + 1e-4); bas = d[:, :7].mean(1); hid = np.where(db > -38)[0]; a0, z0 = (hid[0] / FR, min(D, hid[-1] / FR + .15)) if len(hid) else (0, D); at = lambda y, t: float(np.interp(t, np.arange(len(y)) / FR, y))
    if ada:                                             # ketuk pertama tiap birama: bas paling kuat dan warna bunyi berganti
        F = fitur(M, np.r_[b, D]); ganti = np.r_[0, np.linalg.norm(np.diff(F, axis=0), axis=1)]; bp = np.array([bas[max(0, int(t * FR) - 2):int(t * FR) + 4].max(initial=0) for t in b]); nilai = lambda y: (y - y.mean()) / (y.std() + 1e-9); q = nilai(bp) + nilai(ganti); fase = int(np.argmax([q[i::4].mean() for i in range(4)])); kisi = b[fase::4]
        while len(kisi) and kisi[0] - (kisi[1] - kisi[0] if len(kisi) > 1 else 9) > -.05: kisi = np.r_[max(0, kisi[0] - (kisi[1] - kisi[0])), kisi]
    else:                                               # tanpa ketukan: pakai jeda dan serangan kuat
        kisi = np.array([t for t in np.arange(a0, z0, .1)]); g = [t for t in np.arange(a0 + .3, z0 - .3, .05) if at(db, t) <= min(at(db, t - .1), at(db, t + .1)) and at(db, t) < at(rata(db, FR * 2), t) - 5]; kisi = np.array(sorted({round(t, 2) for t in g})) if len(g) >= 3 else kisi
    naik = lambda t: np.mean(db[int(max(0, t) * FR):int((t + 2) * FR) + 1]) - np.mean(db[int(max(0, t - 2) * FR):int(max(.05, t) * FR) + 1])
    # ----- pilih bagian
    if dari is None and D <= 35 and lama is None: A, Z = (a0 if a0 > .25 else 0.), z0
    else:
        if dari is not None: C = [dari]
        else: C = [t for t in kisi if t < D - 12] or [a0]
        def akhir(t):
            z = t + (lama or 22); k = [q for q in kisi if abs(q - z) < (1.2 if lama else 4.5) and q <= D + .05 and q - t <= maks + .5]
            if ada and k: k = sorted(k, key=lambda q: (round((q - t) / (kisi[1] - kisi[0])) % 4 != 0, round((q - t) / (kisi[1] - kisi[0])) % 2 != 0, abs(q - z)))
            return min(D, k[0] if k else z)
        def skor(t):
            z = akhir(t); p = [q for q in kisi if t + .22 * (z - t) < q < t + .72 * (z - t)]; led = max([naik(q) for q in p] or [0]); return .16 * np.clip(led, 0, 14) + .05 * np.mean(db[int(t * FR):int(z * FR) + 1]) + (z - t) * .02 + .1 * np.clip(at(o, t), 0, 4)
        A = max(C, key=skor); Z = akhir(A)
    T = Z - A; puncak = [(naik(q), q - A) for q in kisi if A + 2.5 < q < Z - 2.5]; ledak = max(puncak) if puncak else (0, T * .6); ledak = (float(ledak[0]), float(ledak[1]))
    # ----- potong adegan
    tepi = [float(q - A) for q in kisi if .3 < q - A < T - .3]; nov = {}
    for q in tepi:
        u = fitur(M, [max(0, A + q - 2), A + q, min(D, A + q + 2)]); nov[q] = float(np.linalg.norm(u[1] - u[0])) if len(u) > 1 else 0
    mx = max(nov.values(), default=1) or 1; N = adegan or int(np.clip(round(T / 2.6), 3, 12)); ideal = T / N; q0 = [0.] + sorted(tepi) + [T]; best = {(0, 0): (0., None)}
    for n in range(1, N + 1):
        for j in range(1, len(q0)):
            if (j == len(q0) - 1) != (n == N): continue
            for i in range(j):
                if (n - 1, i) in best:
                    L = q0[j] - q0[i]
                    if L < min(3., ideal * .6): continue
                    v = best[n-1, i][0] - ((L - ideal) / ideal) ** 2 * 1.6 + (nov.get(q0[j], 0) / mx * .55 + (.7 if ledak[0] > 3 and abs(q0[j] - ledak[1]) < .1 else 0) if n < N else 0)
                    if (n, j) not in best or v > best[n, j][0]: best[n, j] = (v, i)
    if (N, len(q0) - 1) in best:
        j = len(q0) - 1; P = [q0[j]]
        for n in range(N, 0, -1): j = best[n, j][1]; P.append(q0[j])
        P = P[::-1]
    else: P = list(np.linspace(0, T, N + 1))
    P = [round(p * fps) / fps for p in P]
    # ----- hentakan: tempat kata mendarat
    g, kt, cat = orang(f, ffmpeg, A, T); bicara = bool(g) and not ada
    bb = [t - A for t in b if -.02 < t - A < T] if ada else []; pk = [i for i in range(2, len(o) - 2) if o[i] == o[i-2:i+3].max() and o[i] > 1.1 and A <= i / FR < Z]; w = {}
    for i in pk:
        t = i / FR - A; dk = min(bb, key=lambda y: abs(y - t)) if bb else None; k = float(min(o[i], 6)) / 6
        if dk is not None and abs(dk - t) < .06: t, k = dk, k + .45 + (.25 if any(abs(dk + A - q) < .06 for q in kisi) else 0)
        elif dk is not None: k *= .6
        w[round(t, 3)] = max(k, w.get(round(t, 3), 0))
    if bicara: w = {round(u + .12, 3): 2. for u, _ in g} | {t: k * .5 for t, k in w.items() if all(abs(t - u - .12) > .3 for u, _ in g)}; ledak = (0., g[-1][0])
    if bb and len(w) < len(bb) / 2: [w.setdefault(round(t, 3), .5) for t in bb]
    adg = []
    for u, v in zip(P, P[1:]):
        L = v - u; ruang = [(k, t - u) for t, k in w.items() if (.45 if bicara else .75) <= t - u <= L - (1.2 if bicara else 1.7)]; ambil = []
        for k, t in sorted(ruang, reverse=True):
            if all(abs(t - y) >= .55 for _, y in ambil): ambil.append((k, t))
            if len(ambil) == 4: break
        i0, i1 = int((A + u) * FR), int((A + v) * FR) + 1; adg.append(dict(detik=round(L, 4), mulai=round(u, 3), hentakan=[round(t, 2) for t in sorted(t for _, t in ambil)] or [round(max(.8, L * .3), 2)], ketuk=[round(t - u, 3) for t in bb if u - .01 <= t < v], keras=round(float(np.mean(db[i0:i1])), 1), rapat=round(sum(1 for i in pk if i0 <= i < i1) / L, 1)))
    n = P[-1]; tt = np.arange(int(round(n * fps)) + 2) / fps + A; e = np.clip((np.interp(tt, np.arange(len(db)) / FR, db) + 32) / 32, 0, 1); pul = np.zeros(len(tt)); sb = np.percentile(bas, 99) + 1e-9
    for i in range(len(tt)): j = int(tt[i] * FR); pul[i] = max(pul[i-1] * .80 if i else 0, min(1, float(bas[max(0, j - 2):j + 3].max(initial=0)) / sb))
    nada, mode, beda = kunci_nada(x[int(A * SR):int(Z * SR)]); E = [a['keras'] for a in adg]; pusat = float((M[int(A*FR):int(Z*FR)] @ np.linspace(0, 1, M.shape[1])).sum() / (M[int(A*FR):int(Z*FR)].sum() + 1e-9))
    return dict(berkas=os.path.basename(f), panjang_asli=round(D, 2), mulai=round(A, 3), detik=round(n, 4), ada_ketukan=bool(ada), tempo=round(60 / float(np.median(np.diff(b))), 1) if ada else None, yakin_tempo=round(yakin, 2), nada=f'{nada} {mode}', yakin_nada=round(beda, 2), terang=round(pusat, 2), ledakan=dict(detik=round(ledak[1], 2), naik_db=round(ledak[0], 1)), adegan=adg, ucapan=g, kata=kt, catatan_ucapan=cat, energi=np.round(e, 3).tolist(), bas=np.round(pul, 3).tolist(), fps=fps), (o, db, A)
def gambar(R, sisa, ke, w=1200, h=260):
    o, db, A = sisa; im = np.full((h, w, 3), 18, 'u1'); T = R['detik']; X = lambda t: int(np.clip(t / T * (w - 1), 0, w - 1)); W = [(70, 110, 190), (190, 110, 70), (80, 160, 110), (150, 90, 170), (180, 160, 70), (90, 150, 170)]
    for i, a in enumerate(R['adegan']):
        for x in range(X(a['mulai']), X(a['mulai'] + a['detik'])): v = int(np.clip((np.interp(A + x / w * T, np.arange(len(db)) / FR, db) + 40) / 40, 0.02, 1) * 95); im[130 - v:130 + v, x] = W[i % 6]
        for t in a['ketuk']: im[236:246, X(a['mulai'] + t)] = 130
        for t in a['hentakan']: c = X(a['mulai'] + t); im[225:255, max(0, c-2):c+3] = (255, 210, 90)
        im[:, X(a['mulai'])] = 255
    for a, b in R['ucapan'] or []: im[6:14, X(a):X(b)] = (240, 120, 160)
    c = X(R['ledakan']['detik']); im[16:26, max(0, c-5):c+6] = (255, 70, 60); q = lambda n, d: struct.pack('>I', len(d)) + n + d + struct.pack('>I', zlib.crc32(n + d)); open(ke, 'wb').write(b'\x89PNG\r\n\x1a\n' + q(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + q(b'IDAT', zlib.compress(b''.join(b'\0' + r.tobytes() for r in im))) + q(b'IEND', b''))
def cerita(R):
    A = R['adegan']; t = R['tempo']; E = [a['keras'] for a in A]; L = R['ledakan']; g = R['ucapan']; j = next((i for i, a in enumerate(A) if a['mulai'] <= L['detik'] + .05 < a['mulai'] + a['detik']), len(A) - 1); p = [f"SOUND {R['berkas']}: {R['panjang_asli']:.1f} detik" + (f", dipakai detik {R['mulai']:.2f} sampai {R['mulai'] + R['detik']:.2f}" if R['panjang_asli'] - R['detik'] > .5 else ', dipakai utuh')]
    p.append(f"Ketukan : {t:.0f} per menit" + (' (bisa juga terasa setengah atau dua kalinya)' if t < 75 or t > 140 else '') if t else 'Ketukan : tidak ada ketukan tetap, potongan mengikuti jeda dan bunyi yang menonjol'); r = np.mean([a['rapat'] for a in A]); p.append('Rasa    : ' + ('suara bicara' if g and not t else 'lembut' if r < 2.2 else 'mengalir' if r < 4.5 else 'padat dan bertenaga') + ', bunyi ' + ('gelap' if R['terang'] < .28 else 'terang' if R['terang'] > .45 else 'hangat') + f", nada kira-kira {R['nada']}" + ' (mayor dan minor bisa tertukar)')
    p.append('Bentuk  : ' + (f"naik paling besar di detik {L['detik']:.1f} (adegan {j+1}), taruh perubahan besar dunia di sini" if L['naik_db'] > 3 else f"suara bicara. Kalimat terakhir mulai di detik {L['detik']:.1f} (adegan {j+1}), taruh perubahan besar dunia di situ" if g and not t else 'rata, tidak ada ledakan. Buat perubahan besar sendiri di awal adegan terakhir atau sebelum terakhir') + f". Kerasnya tiap adegan: {', '.join(f'{e:.0f}' for e in E)} dB")
    p.append('Ucapan  : ' + ('belum bisa diperiksa (' + R['catatan_ucapan'] + ')' if g is None else 'tidak terdengar orang bicara' if not g else 'ada yang terdengar seperti suara orang di detik ' + ', '.join(f'{a:.1f}-{b:.1f}' for a, b in g[:12])))
    if g: p.append('          ' + ('Kata terdengar (bisa salah): ' + ' '.join(f'{k}@{a:.1f}' for a, _, k in R['kata'][:80]) if R['kata'] else 'Kata-katanya tidak bisa dikenali di sini: ' + R['catatan_ucapan'] + '. Kalau ini suara pengguna sendiri, minta kalimatnya.')); p.append('          Kalau ini lagu atau rekaman orang lain, JANGAN menulis kata-katanya di layar. Tulis kalimat baru yang serasa.')
    p.append(f"\nPOTONGAN, sudah pas dengan sound ({len(A)} adegan, {R['detik']:.2f} detik):")
    for i, a in enumerate(A): p.append(f"  adegan {i+1}: {a['detik']:.2f} detik, kata mendarat di {', '.join(f'{x:.2f}' for x in a['hentakan'])}" + ('   <- perubahan besar' if i == j and (L['naik_db'] > 3 or g and not t) else ''))
    return '\n'.join(p)
if __name__ == '__main__':
    f, ff, ke, png, *a = sys.argv[1:]; a = [float(q) if q not in ('', '-') else None for q in a] + [None] * 3; R, sisa = telaah(f, ff, a[0], a[1], int(a[2]) if a[2] else None); json.dump(R, open(ke, 'w', encoding='utf8'), ensure_ascii=False); gambar(R, sisa, png); print(cerita(R))
