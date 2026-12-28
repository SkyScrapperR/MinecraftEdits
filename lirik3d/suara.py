"""Musik latar dan bunyi dibuat lewat kode (numpy saja), jadi bebas hak cipta."""
import numpy as np, wave, zlib
SR = 44100
NADA = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
KORD = {'sendu': [(0,'m'),(8,'M'),(3,'M'),(10,'M')], 'hangat': [(0,'M'),(7,'M'),(9,'m'),(5,'M')], 'tegang': [(0,'m'),(1,'M'),(0,'m'),(7,'M')], 'ajaib': [(0,'M'),(2,'M'),(9,'m'),(5,'M')], 'riang': [(0,'M'),(5,'M'),(7,'M'),(5,'M')]}
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def halus(x, n): k = np.hanning(n); return np.convolve(x, k / k.sum(), 'same')
def rendah(x, fc):
    X = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X / (1 + (w / fc) ** 4) ** .5, len(x))
def pita(x, a, b):
    X = np.fft.rfft(x); w = np.fft.rfftfreq(len(x), 1/SR); return np.fft.irfft(X * np.exp(-(np.log((w + 1) / (a*b) ** .5) / np.log((b/a) ** .5)) ** 2), len(x))
def piano(m, d=2.6, v=.5):
    t = np.arange(int(d*SR)) / SR; y = sum(np.sin(6.2832*f(m)*k*(1+.0004*k*k)*t) * np.exp(-t*(1.4+.8*k)) / k**1.5 for k in range(1, 8)); return y * np.minimum(1, t/.004) * v * np.minimum(1, (d-t)/.2)
def bantal(m, d, v=.1):
    t = np.arange(int(d*SR)) / SR; y = sum(np.sin(6.2832*f(m)*k*t*(1+e)+k*e*900) / k**1.9 for k in range(1, 6) for e in (-.0025, 0, .003)); return y * v * np.clip(np.minimum(t/1.1, (d-t)/1.1), 0, 1) ** 1.3
def buat(film, ke):
    n = film.nada; T = film.total / film.fps; N = int((T + .01) * SR); L = np.zeros(N); R = np.zeros(N); rng = np.random.default_rng(zlib.crc32(film.judul.encode()))
    def taruh(y, t, pan=0., v=1.):
        i = int(t*SR)
        if i < 0: y = y[-i:]; i = 0
        y = y[:max(0, N-i)]; L[i:i+len(y)] += y*v*min(1, 1-pan); R[i:i+len(y)] += y*v*min(1, 1+pan)
    dasar = 48 + NADA[n.get('kunci', 'D')[0]] + ('#' in n.get('kunci', 'D')); K = KORD[n.get('suasana', 'sendu')]; ketuk = 60 / n.get('tempo', 80); bar = max(1, round(T / (ketuk*4))); pb = T / bar; ketuk = pb / 4
    def kord(t): g, j = K[int(t / pb) % len(K)]; return [dasar+g, dasar+g+(3 if j == 'm' else 4), dasar+g+7]
    for b in range(bar):
        c = kord(b*pb+.01)
        for m in c: taruh(bantal(m, pb+1.2, .055), b*pb-.4, .3 if m % 2 else -.3)
        taruh(bantal(c[0]-12, pb+.6, .10), b*pb)
        for q in range(8):
            if rng.random() < n.get('ramai', .6): taruh(piano(c[[0,2,1,2,0,1,2,1][q]] + 12*(q % 3 > 0), 2.2, .09), b*pb + q*ketuk/2 + rng.normal(0, .008), rng.uniform(-.4, .4))
    t0 = 0.; noise = lambda d: rng.normal(0, 1, int(d*SR))
    for d in film.adegan_jadi:
        for t, jenis, k in d.bunyi:
            c = kord(t0+t); m = c[rng.integers(3)] + 24; taruh(piano(m, 3, .30), t0+t+.05); taruh(piano(m+12, 2.4, .10), t0+t+.05, .3)
            if jenis in ('naik', 'jatuh'):
                tt = np.arange(int(.5*SR))/SR; taruh(np.sin(6.2832*(48*tt+18*(1-np.exp(-tt*22))/2.2))*np.exp(-tt*8)*.42, t0+t+(.28 if jenis == 'jatuh' else .1)); taruh(rendah(noise(.5), 700)*np.exp(-tt*9)*.5, t0+t+.1)
            elif jenis == 'susun': [taruh(piano(c[q % 3]+36+12*(q % 2), .7, .035), t0+t+.05*q, rng.uniform(-.8, .8)) for q in range(12)]
            elif jenis == 'nyala': tt = np.arange(int(.35*SR))/SR; taruh(pita(noise(.35), 1800, 6000)*np.exp(-tt*14)*.5, t0+t)
        y = np.zeros(int(d.detik*SR)+SR); w = len(y); tt = np.arange(w)/SR
        for la in d.latar:
            if la == 'laut': y += rendah(noise(w/SR)[:w], 650)*(.35+.3*np.sin(tt*.9)**2)*.55
            elif la == 'angin': y += pita(noise(w/SR)[:w], 250, 900)*(.4+.35*np.sin(tt*.6+1)**2)*.40
            elif la == 'bawah_air': y += rendah(noise(w/SR)[:w], 170)*1.0; [taruh(np.sin(6.2832*(500+q*70)*np.arange(2600)/SR*(1+np.arange(2600)/5200))*np.hanning(2600)*.05, t0+rng.uniform(0, d.detik), rng.uniform(-.7, .7)) for q in range(int(d.detik*4))]
            elif la == 'hujan': y += pita(noise(w/SR)[:w], 1500, 7000)*.16
            elif la == 'jangkrik': y += np.sin(6.2832*4300*tt)*(np.sin(6.2832*17*tt) > .2)*(np.sin(6.2832*.9*tt) > -.2)*.012
            elif la == 'burung': [taruh(np.sin(6.2832*np.cumsum(2600+900*np.sin(np.arange(4000)/SR*90+q))/SR)*np.hanning(4000)*.04, t0+rng.uniform(0, d.detik), rng.uniform(-.8, .8)) for q in range(int(d.detik*1.5))]
            elif la == 'api': y += pita(noise(w/SR)[:w]*(rng.random(w) > .9994), 600, 3000)*9*.12+rendah(noise(w/SR)[:w], 300)*.18
            else: raise KeyError('suara: laut, angin, bawah_air, hujan, jangkrik, burung, api')
        y *= np.clip(np.minimum((tt+.25)/.5, (d.detik+.35-tt)/.6), 0, 1); taruh(y, t0, 0, .5); t0 += d.detik
        q = np.arange(int(1.1*SR))/SR; e = np.exp(-((q-.6)/.2)**2); taruh(pita(noise(1.1), 300, 2400)*e*.42, (t0-.6) % T if t0 < T-.1 else t0-.6)
    def gema(x):
        y = x.copy()
        for dl, g in ((.031, .28), (.047, .24), (.071, .2), (.113, .16), (.191, .12), (.293, .08)): k = int(dl*SR); y[k:] += x[:-k]*g
        return y
    L, R = gema(L), gema(R); p = max(np.abs(L).max(), np.abs(R).max(), 1e-6); a = np.tanh(np.stack([L, R], 1) / p * 1.5) * .84; e = int(.03*SR); a[:e] *= np.linspace(0, 1, e)[:, None]; a[-e:] *= np.linspace(1, 0, e)[:, None]
    with wave.open(ke, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype('<i2').tobytes())
