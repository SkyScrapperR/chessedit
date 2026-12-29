"""Film: kumpulan adegan, bunyi, sambungan, dan pemeriksaan otomatis."""
import math
import numpy as np
from .alat import *

class Film:
    def __init__(f, judul, lama, fps=30, lagu=None, lagu_mulai=0., musik=None, keras_lagu=.9, rasio=(9, 16)):
        """lagu: berkas suara dari pengguna. musik: dict untuk suara.musik(...) kalau tidak ada lagu."""
        f.judul, f.lama, f.fps, f.lagu, f.lagu_mulai, f.musik, f.keras_lagu, f.rasio = judul, lama, fps, lagu, lagu_mulai, musik, keras_lagu, rasio; f.ad = []; f.bn = []; f.sb = []; f.kl = []; f.gt = []; f.partai = []; f.siapkan = []; f.hl = []
    def adegan(f, dari, sampai):
        """@film.adegan(0, 4) def nama(s, t, u): s Layar, t detik film, u 0..1 di dalam adegan."""
        def d(fn): f.ad.append((dari, sampai, fn)); f.ad.sort(key=lambda q: q[0]); return fn
        return d
    def bunyi(f, t, nama, keras=.7, **k): f.bn.append((t, nama, keras, k))
    def sabet(f, t, arah=(1, 0), kuat=.35, lama=.22):
        """Kabur sapuan di sekitar potongan adegan pada detik t."""
        f.sb.append((t, arah, kuat, lama))
    def kilat(f, t, warna_='#ffffff', kuat=.8, lama=.16): f.kl.append((t, warna(warna_), kuat, lama))
    def halus(f, dari, sampai, kali=3):
        """Sub gambar lebih banyak untuk rentang yang geraknya sangat cepat, supaya blur tidak patah patah."""
        f.hl.append((dari, sampai, kali))
    def sub(f, t, n): return n*max([k for a, b, k in f.hl if a <= t < b] or [1])
    def getar(f, t, kuat=.08, lama=.18): f.gt.append((t, kuat, lama))
    def isi(f, s):
        t = s.t; q = [a for a in f.ad if a[0] <= t < a[1]]; q = q[-1] if q else (f.ad[-1] if t >= f.ad[-1][0] else f.ad[0]); q[2](s, t, min(1, max(0, (t-q[0])/(q[1]-q[0]))))
        for a, w, k, l in f.kl:
            if a <= t < a+l*6: s.ef['kilat'] = np.array(s.ef['kilat'], float)+w*k*math.exp(-(t-a)/l)
        for a, r, k, l in f.sb:
            if abs(t-a) < l: s.ef['sabet'] = max(s.ef['sabet'], k*(1-abs(t-a)/l)**2); s.ef['sabet_arah'] = r
        for a, k, l in f.gt:
            if a <= t < a+l*7: d = pukul(t, a, k, l); s.kam['mata'] = s.kam['mata']+d; s.kam['target'] = s.kam['target']+d*.5; s.kam['miring'] += d[0]*14
    def suara(f, berkas):
        from . import suara as S
        x = f.lagu
        if x is None and f.musik is not None: x = S.musik(f.lama, **f.musik)
        S.tulis_wav(berkas, S.campur(f.lama, x, f.bn, f.keras_lagu, f.lagu_mulai)); return berkas
    # ---------- pemeriksaan ----------
    def periksa(f, w=1080, h=1920):
        """Daftar masalah yang bisa dihitung: celah adegan, kamera diam, kata terpotong, terlalu besar, atau terlalu singkat."""
        from .inti import Layar
        M, info = [], []; ad = f.ad
        if not ad: return ['Belum ada adegan'], []
        if ad[0][0] > 0: M.append('Adegan pertama tidak mulai di detik 0')
        for a, b in zip(ad, ad[1:]):
            if b[0] > a[1]+1e-6: M.append('Celah kosong %.2f sampai %.2f' % (a[1], b[0]))
        if abs(ad[-1][1]-f.lama) > .05: M.append('Adegan terakhir berhenti di %.2f, padahal film %.2f' % (ad[-1][1], f.lama))
        dt = 1/12; T = np.arange(0, f.lama, dt); kam = []; kt = {}
        for t in T:
            s = Layar(t, w, h); f.isi(s); k = s.kam; kam.append(np.r_[k['mata'], k['target'], k['fov']*.05, k['miring']*.05, s.vp().ravel()*0])
            for teks, Mx, L, isi in getattr(s, 'catatan', []):
                u = np.linspace(-L/2, L/2, 9); P = np.array([[x, y, 0, 1] for x in u for y in (0, .75)])@Mx.T; q = s.proyeksi(P[:, :3]); d = kt.setdefault(teks, [])
                if (q[:, 2] <= 0).any(): d.append((t, 0, 0, False)); continue
                lb = q[:, 0].max()-q[:, 0].min(); tg = q[:, 1].max()-q[:, 1].min(); ok = q[:, 0].min() > .03 and q[:, 0].max() < .97 and q[:, 1].min() > .12 and q[:, 1].max() < .93; d.append((t, lb, tg*h/w, ok and isi >= .98 and max(tg*h/w, lb/ max(1, L)) > .025))
        kam = np.array(kam); g = np.abs(np.diff(kam, axis=0)).sum(1); diam = 0
        for i, q in enumerate(g):
            diam = diam+dt if q < .004 else 0
            if diam > .7: M.append('Kamera diam lebih dari 0,7 detik di sekitar detik %.1f' % T[i]); diam = -99
        for k, d in kt.items():
            baca = sum(dt for q in d if q[3]); lb = max([q[1] for q in d if q[3]] or [0]); info.append('kata "%s": terbaca %.1f dtk (%.1f sampai %.1f), lebar %.0f%% layar' % (k, baca, d[0][0], d[-1][0], lb*100)); perlu = .55+.045*len(k)
            if baca < perlu: M.append('Kata "%s" hanya terbaca utuh %.1f detik, perlu %.1f (terpotong tepi, terlalu kecil, atau terlalu cepat)' % (k, baca, perlu))
            if lb > .82: M.append('Kata "%s" memenuhi %.0f%% lebar layar, kecilkan supaya terasa bagian dari dunia' % (k, lb*100))
        p = np.array([a[1]-a[0] for a in ad]); info.append('%d adegan, rata rata %.1f detik, terpanjang %.1f' % (len(ad), p.mean(), p.max()))
        if p.max() > 6.5: M.append('Ada adegan %.1f detik, pecah supaya penonton tidak pergi' % p.max())
        jd = [j[1] for q in f.partai for j in q.j if 0 <= j[1] <= f.lama]; hb = sorted(b[0] for b in f.bn)
        for j in jd:
            if not any(abs(j-b) < .06 for b in hb): M.append('Langkah mendarat di detik %.2f tanpa bunyi tepat di situ' % j)
        return M, info
