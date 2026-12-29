"""Film: daftar bidikan, kata, kilat, bunyi, dan pemeriksaan. Bagian ini jalan tanpa Blender."""
import inspect, hashlib, math, os
letup_waktu = lambda t, a, d=.26: 0. if t < a else min(1., (t-a)/d)

class Film:
    def __init__(f, judul, lama, fps=24, lagu=None, lagu_mulai=0., musik=None, keras_lagu=.9, bahasa='en', rasio=(9, 16)):
        """lagu: berkas dari pengguna. musik: dict untuk suara.musik(...) kalau tidak ada lagu. bahasa: bahasa kata di layar."""
        f.judul, f.lama, f.fps, f.lagu, f.lagu_mulai, f.musik, f.keras_lagu, f.bahasa, f.rasio = judul, lama, fps, lagu, lagu_mulai, musik, keras_lagu, bahasa, rasio
        f.bd = []; f.kl = []; f.rd = []; f.bn = []; f.pt = []; f.kamus = {}
    def bidikan(f, dari, sampai):
        """@film.bidikan(0, 2)  def nama(s): bangun dunia; return gerak. gerak(t) mengatur benda di detik t dan mengembalikan daftar benda yang bergerak."""
        def d(fn): f.bd.append((dari, sampai, fn)); f.bd.sort(key=lambda q: q[0]); return fn
        return d
    def kata(f, k):
        """Kata di layar menurut bahasa film. Isi dulu film.kamus = dict(en=dict(...), id=dict(...))."""
        return f.kamus[f.bahasa][k]
    def kilat(f, t, kuat=.4, lama=.07): f.kl.append((t, kuat, lama))
    def redup(f, dari, sampai, kuat=.3): f.rd.append((dari, sampai, kuat))
    def bunyi(f, t, nama, keras=.7, **k): f.bn.append((t, nama, keras, k))
    def partai(f, pgn=None, **k):
        """Daftarkan partai supaya cek membuktikan semua langkahnya sah."""
        from .catur import Partai
        g = Partai(pgn=pgn, **k); f.pt.append(g); return g
    # ---------- dipakai buat.py ----------
    def bingkai(f, i):
        a, z, _ = f.bd[i]; return round(a*f.fps), round(z*f.fps)
    def nama(f, i): return '%02d-%s' % (i, f.bd[i][2].__name__)
    def sidik(f, i, *k):
        a, z, fn = f.bd[i]; return hashlib.sha1((inspect.getsource(fn)+repr((a, z, f.fps, f.bahasa, k))).encode()).hexdigest()[:8]
    def terang(f, t):
        x = 1.
        for a, z, k in f.rd: x = min(x, 1+(k-1)*max(0, min(1, (t-a+.08)/.08))*max(0, min(1, (z+.25-t)/.25)))
        return x
    def cahaya(f, t): return sum(k*math.exp(-(t-a)/l) for a, k, l in f.kl if t >= a-.5/f.fps)
    def suara(f, berkas):
        from . import suara as S
        x = f.lagu
        if x is None and f.musik is not None: x = S.musik(f.lama, **f.musik)
        S.tulis_wav(berkas, S.campur(f.lama, x, f.bn, f.keras_lagu, f.lagu_mulai)); return berkas
    def periksa(f, peta=None):
        """(masalah, catatan). peta = hasil suara.dengar untuk lagu film ini."""
        M, I = [], []
        if not f.bd: return ['Belum ada bidikan'], []
        if f.bd[0][0] > 0: M.append('Bidikan pertama tidak mulai di detik 0')
        for a, b in zip(f.bd, f.bd[1:]):
            if abs(a[1]-b[0]) > 1e-3: M.append('Celah atau tumpang tindih di %.2f dan %.2f' % (a[1], b[0]))
        if abs(f.bd[-1][1]-f.lama) > .05: M.append('Bidikan terakhir berhenti di %.2f, padahal film %.2f' % (f.bd[-1][1], f.lama))
        L = [z-a for a, z, _ in f.bd]; I.append('%d bidikan, rata rata %.1f detik, terpanjang %.1f' % (len(L), sum(L)/len(L), max(L)))
        if max(L) > 3.2: M.append('Ada bidikan %.1f detik. Pecah, patokannya paling lama 3 detik' % max(L))
        if f.lama > 12 and len(L) < f.lama/2.4: M.append('Cuma %d bidikan untuk %.0f detik. Patokannya satu bidikan tiap 2 detik' % (len(L), f.lama))
        if peta:
            k = sorted(set(peta['ketukan']+peta['hentakan'])); off = f.lagu_mulai
            for a, _, fn in f.bd[1:]:
                d = min(abs(a+off-q) for q in k)
                if d > .07 and peta['energi'][min(len(peta['energi'])-1, int((a+off)*10))] > .15: M.append('Potongan %s di detik %.2f meleset %.2f detik dari ketukan terdekat' % (fn.__name__, a, d))
            for t, kuat, _ in f.kl:
                d = min(abs(t+off-q) for q in k)
                if kuat >= .4 and d > .07: M.append('Hantaman di detik %.2f meleset %.2f detik dari ketukan' % (t, d))
        for b, K in f.kamus.items():
            if set(K) != set(f.kamus[f.bahasa]): M.append('Kamus bahasa %s tidak lengkap' % b)
        if f.kamus: n = sum(len(v.split()) for v in f.kamus[f.bahasa].values()); I.append('%d kata di layar, bahasa %s' % (n, f.bahasa))
        return M, I
