"""Film: daftar bidikan, kata, kilat, bunyi, dan pemeriksaan. Bagian ini jalan tanpa Blender."""
import inspect, hashlib, math, os
letup_waktu = lambda t, a, d=.26: 0. if t < a else min(1., (t-a)/d)

def jenis_bunyi(L, fen=None):
    """[(jenis, buah)] tiap langkah untuk suara.bidak: langkah, makan, skak, mat, rokade, atau promosi."""
    from .catur import papan_dari
    b = papan_dari(fen); O = []
    for s in L: m = b.parse_san(s); p = b.piece_at(m.from_square).symbol().lower(); x = b.is_capture(m); rk = b.is_castling(m); b.push(m); O.append(('mat' if b.is_checkmate() else 'skak' if b.is_check() else 'promosi' if m.promotion else 'makan' if x else 'rokade' if rk else 'langkah', p))
    return O

class Film:
    def __init__(f, judul, lama, fps=24, lagu=None, lagu_mulai=0., musik=None, keras_lagu=.9, bahasa='en', rasio=(9, 16), denyut=1., putaran=False):
        """lagu: berkas dari pengguna. musik: dict untuk suara.musik(...) kalau tidak ada lagu. bahasa: bahasa kata di layar. denyut: kuat hentakan lensa otomatis di awal birama, 0 mematikan."""
        f.judul, f.lama, f.fps, f.lagu, f.lagu_mulai, f.musik, f.keras_lagu, f.bahasa, f.rasio = judul, lama, fps, lagu, lagu_mulai, musik, keras_lagu, bahasa, rasio
        f.bd = []; f.kl = []; f.rd = []; f.bn = []; f.pt = []; f.kamus = {}; f.hb = []; f.gc = []; f.sp = []; f.denyut = denyut; f._bm = []; f._kt = None; f.permainan = None; f.putaran = putaran; f.rupa = {}
    def bidikan(f, dari, sampai):
        """@film.bidikan(0, 2)  def nama(s): bangun dunia; return gerak. gerak(t) mengatur benda di detik t dan mengembalikan daftar benda yang bergerak."""
        def d(fn): f.bd.append((dari, sampai, fn)); f.bd.sort(key=lambda q: q[0]); return fn
        return d
    def kata(f, k):
        """Kata di layar menurut bahasa film. Isi dulu film.kamus = dict(en=dict(...), id=dict(...))."""
        return f.kamus[f.bahasa][k]
    def kilat(f, t, kuat=.4, lama=.07, hentak=None):
        """Kilat cahaya. Yang .25 ke atas otomatis ikut menghentak lensa; hentak=0 mematikannya."""
        f.kl.append((t, kuat, lama)); h = (kuat if kuat >= .25 else 0) if hentak is None else hentak
        if h: f.hentak(t, h)
    def hentak(f, t, kuat=.5): f.hb.append((t, kuat))                       # lensa meloncat maju, bergetar, warnanya terbelah
    def guncang(f, dari, sampai, kuat=.4): f.gc.append((dari, sampai, kuat))   # getar terus menerus, untuk badai atau raksasa
    def sapu(f, t, arah='kiri', kuat=1.): f.sp.append((t, arah, kuat))      # sapuan cepat tepat di potongan antar bidikan
    def redup(f, dari, sampai, kuat=.3): f.rd.append((dari, sampai, kuat))
    def bunyi(f, t, nama, keras=.7, **k): f.bn.append((t, nama, keras, k))
    def partai(f, pgn=None, **k):
        """Daftarkan partai supaya cek membuktikan semua langkahnya sah."""
        from .catur import Partai
        g = Partai(pgn=pgn, **k); f.pt.append(g); return g
    def main(f, langkah, detik, fen=None, tanda=None):
        """Partai film ini. langkah SAN dipisah spasi, detik kapan tiap langkah mendarat, tanda={nomor mulai 0: '!!'} hanya yang ada sumbernya."""
        L = [q for q in langkah.replace('.', '. ').split() if not q.rstrip('.').isdigit()]; f.partai(None, fen=fen, langkah=' '.join(L))
        if len(L) != len(detik): raise ValueError('%d langkah tapi %d detik' % (len(L), len(detik)))
        if list(detik) != sorted(detik): raise ValueError('Detik langkah harus urut naik')
        f.permainan = dict(langkah=L, detik=list(detik), fen=fen, tanda=dict(tanda or {}))
        for t, (j, b) in zip(detik, jenis_bunyi(L, fen)): (f.bunyi(t, 'bidak', .7, jenis=j, buah=b) if t > 0 else None)   # tiap buah yang mendarat berbunyi
    def mundurkan(f, a, z):
        """Partainya diputar balik dari a sampai z: ketukan buahnya terdengar cepat dan pelan, makin rapat lalu melambat."""
        n = min(14, len(f.permainan['langkah'])); [f.bunyi(round(a+(z-a)*(.08+.80*(i/n)**1.0), 3), 'bidak', .45, jenis='mundur', buah='pnbrq'[i*3 % 5]) for i in range(n)]
    def ketukan(f):
        """Detik semua ketukan film: dari peta lagu, atau dari bpm musik buatan."""
        if f._kt is None:
            import json
            p = os.path.splitext(f.lagu)[0]+'.peta.json' if f.lagu else ''
            if p and not os.path.exists(p) and os.path.exists(f.lagu): from . import suara as S; json.dump(S.dengar(S.baca(f.lagu)), open(p, 'w'))
            if p and os.path.exists(p): f._kt = [q-f.lagu_mulai for q in json.load(open(p))['ketukan'] if -.01 <= q-f.lagu_mulai <= f.lama+1]
            else: b = 60/float((f.musik or {}).get('bpm', 120)); f._kt = [i*b for i in range(int(f.lama/b)+2)]
        return f._kt
    def jarak_ketukan(f): k = f.ketukan(); d = sorted(b-a for a, b in zip(k, k[1:])); return d[len(d)//2] if d else .5
    # ---------- dipakai buat.py ----------
    def bingkai(f, i):
        a, z, _ = f.bd[i]; return round(a*f.fps), round(z*f.fps)
    def nama(f, i): return '%02d-%s' % (i, f.bd[i][2].__name__)
    def sidik(f, i, *k):
        a, z, fn = f.bd[i]; r = getattr(fn, 'resep', None); return hashlib.sha1((inspect.getsource(fn)+(repr((r, [round(q, 2) for q in f.ketukan() if a-.6 < q < z+.6])) if r else '')+repr((a, z, f.fps, f.bahasa, k))).encode()).hexdigest()[:8]
    def terang(f, t):
        x = 1.
        for a, z, k in f.rd: x = min(x, 1+(k-1)*max(0, min(1, (t-a+.08)/.08))*max(0, min(1, (z+.25-t)/.25)))
        return x
    def cahaya(f, t): return sum(k*math.exp(-(t-a)/l) for a, k, l in f.kl if t >= a-.5/f.fps)
    def siap_lensa(f, wav):
        """Baca ketukan suara jadi supaya denyut lensa pas dengan lagu apa pun."""
        if not f.denyut or f._bm: return
        from . import suara as S
        p = S.dengar(S.baca(wav)); e = p['energi']; f._bm = [(q, min(1., 1.4*e[min(len(e)-1, int(q*10)+1)])) for q in p['birama']]
    def lensa(f, t):
        """Perbesaran, geseran, putaran, belahan warna, dan sapuan di detik t."""
        z = 1.; dx = dy = r = k = 0.; e = lambda a, d: math.exp(-(t-a)/d) if t >= a-.4/f.fps else 0.
        for a, q in f.hb: g = q*e(a, .16); z += .085*q*e(a, .13); dx += .014*g*math.sin(t*71+a); dy += .018*g*math.cos(t*83+a*2); r += .016*g*math.sin(t*59+a); k += 11*q*e(a, .09)
        for a, q in f._bm: z += .013*f.denyut*q*e(a, .14)
        for a, b, q in f.gc:
            if a <= t <= b: g = q*min(1, (t-a)/.15, (b-t)/.15); dx += .006*g*math.sin(t*31+a); dy += .007*g*math.sin(t*37+1); r += .006*g*math.sin(t*23); z += .012*g
        z = max(z, 1+2.1*max(abs(dx), abs(dy)*9/16)+3.6*abs(r)) if dx or dy or r else z; s = None
        for a, arah, q in f.sp:   # tiga bingkai sebelum dan sesudah potongan
            n = (t-a)*f.fps; ax = 1 if arah in ('kiri', 'kanan') else 0; m = 1 if arah in ('kiri', 'atas') else -1
            if -3.4 < n < -.4: u = (n+3.5)/3; s = (ax, m*.55*q*u*u, .02+.34*q*u*u)
            elif -.4 <= n < 3.6: u = 1-(n+.5)/4; s = (ax, -m*.42*q*u*u, .01+.30*q*u*u)
        return dict(zum=z, dx=dx, dy=dy, putar=r, kroma=k, sapu=s)
    def suara(f, berkas):
        from . import suara as S
        x = f.lagu
        if x is None and f.musik is not None: x = S.musik(f.lama, **f.musik)
        f.dengaran = []; S.tulis_wav(berkas, S.campur(f.lama, x, f.bn, f.keras_lagu, f.lagu_mulai, f.dengaran)); return berkas
    def periksa(f, peta=None):
        """(masalah, catatan). peta = hasil suara.dengar untuk lagu film ini."""
        M, I = [], []
        if not f.bd: return ['Belum ada bidikan'], []
        if f.bd[0][0] > 0: M.append('Bidikan pertama tidak mulai di detik 0')
        for a, b in zip(f.bd, f.bd[1:]):
            if abs(a[1]-b[0]) > 1e-3: M.append('Celah atau tumpang tindih di %.2f dan %.2f' % (a[1], b[0]))
        if abs(f.bd[-1][1]-f.lama) > .05: M.append('Bidikan terakhir berhenti di %.2f, padahal film %.2f' % (f.bd[-1][1], f.lama))
        L = [z-a for a, z, _ in f.bd]; I.append('%d bidikan, rata rata %.1f detik, terpanjang %.1f' % (len(L), sum(L)/len(L), max(L)))
        if f.putaran and L[-1] < 3.7: L = L[:-1]   # pemutaran balik di ujung boleh sedikit lebih lama
        if max(L) > 3.2: M.append('Ada bidikan %.1f detik. Pecah, patokannya paling lama 3 detik' % max(L))
        L = [z-a for a, z, _ in f.bd]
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
