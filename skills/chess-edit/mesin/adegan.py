"""Adegan siap pakai. Tiap adegan satu baris di naskah, tetap bisa diubah lewat pilihannya.

    from mesin import *
    from mesin import adegan as D
    film = Film('Judul', 30, lagu='lagu.mp3')
    film.tokoh = D.Tokoh('n', 'hitam', ciri='lentera', warna='#2f7fff', lawan='q')
    film.main('d4 d5 ...', detik=[...], asal='g8')
    D.barisan(film, 4.1, 6.7, kecil='born to', besar='MARCH', pukul=4.6)

Semua adegan menerima: film, dari, sampai, kecil (kata sambung), besar (kata utama), pukul (detik hantaman, otomatis
dihentakkan dan dikilatkan), masuk ('kiri' 'kanan' 'atas' 'bawah' untuk sapuan dari bidikan sebelumnya), balik (cermin kiri kanan).
Tokoh selalu diskala setinggi pion di luar papan, jadi susunan kameranya pas untuk buah apa pun.
"""
import math, inspect, re
import numpy as np
try: import bpy
except ImportError: bpy = None
if bpy is not None:
    from .dunia import *
    from . import benda as B, dasar as A
    from .dasar import halus, keluar, kunci
DAFTAR = {}
LEHER = dict(p=(.60, .16), b=(.86, .15), r=(.72, .21), q=(1.06, .155), k=(1.12, .165), n=(.43, .24))
TINGGI = dict(p=.97, n=1.35, b=1.41, r=1.12, q=1.65, k=1.83)

class Tokoh:
    """Tokoh utama: jenis buah, warna, dan SATU ciri yang dibawanya di semua bidikan.
    ciri: 'syal', 'jubah', 'lentera', 'mahkota', 'panji'. warna: warna ciri itu. lawan: jenis buah musuh utamanya."""
    def __init__(s, buah='p', sisi='hitam', ciri='syal', warna='#d3141a', lawan='p', jadi=None, wujud=None, wujud_lawan=None, pasukan=None, nama=''):
        if buah not in LEHER or lawan not in LEHER: raise ValueError('buah dan lawan salah satu dari p n b r q k')
        if ciri not in ('syal', 'jubah', 'lentera', 'mahkota', 'panji'): raise ValueError('ciri salah satu dari syal, jubah, lentera, mahkota, panji')
        s.buah, s.sisi, s.ciri, s.warna, s.lawan, s.jadi = buah, sisi, ciri, warna, lawan, jadi or buah
        s.wujud, s.wujud_lawan, s.pasukan, s.nama, s.bentuk, s.K, s.ut = wujud, wujud_lawan, dict(pasukan or {}), nama, {}, (), '#ffd48a'   # wujud: benda atau makhluk apa pun, lihat wujud.py. pasukan: dict(p='lilin') mengganti rupa satu jenis buah
    @property
    def musuh(s): return 'putih' if s.sisi == 'hitam' else 'hitam'
    def __repr__(s): return repr((s.buah, s.sisi, s.ciri, s.warna, s.lawan, s.jadi, s.wujud, s.wujud_lawan, sorted(s.pasukan.items())))
    def bahan(s):
        n = 'ciri'+s.warna
        if n not in A._RESEP: r, g, b = (int(s.warna[i:i+2], 16) for i in (1, 3, 5)); A._RESEP[n] = lambda: kain(n, s.warna, '#%02x%02x%02x' % (r*5//9, g*5//9, b*5//9))
        return n
    def makhluk(s, induk, lawan=False):
        from . import wujud as W; return W.buat(W.baca(s.wujud_lawan if lawan else s.wujud, s.bentuk), s.bentuk, s.ut, induk, s.K)
    def alas(s, j, sisi, g, warna=None, lambang=True):
        """Tatakan berwarna sisinya, dan buah kecil yang melayang di atas kepala supaya penonton tahu ia berjalan seperti buah apa."""
        taruh(putaran([(0, 0), (.375, 0), (.385, .02), (.36, .07), (.32, .095), (0, .095)], sisi, 40), induk=g, nama='tatakan')
        if warna: taruh(pipa([(.345*math.cos(a), .345*math.sin(a), .088) for a in np.arange(36)/36*TAU], .013, pijar('gelangtokoh'+warna, warna, 5.).m, putus=True, res=1), induk=g, nama='cahaya')
        if lambang and warna:
            me = bidak(j, sisi).copy(); r, q, b = (int(warna[i:i+2], 16)/255 for i in (1, 3, 5)); h = '#%02x%02x%02x' % tuple(int(255*(.18+.82*v)) for v in (r, q, b)); me.materials.clear(); me.materials.append(pijar('lambang'+warna, h, 1.25).m); o = taruh(me, (0, 0, 1.44), sk=.30, nama='cahayalambang', induk=g); o.visible_shadow = False
            B._HIDUP.append(lambda t: [(setattr(o, 'location', (0, 0, 1.44+.035*math.sin(t*2.6))), o), (setattr(o, 'rotation_euler', (0, 0, t*1.1)), o)])
    def di_papan(s, j, sisi, g, siapa, hadapan=0.):
        """Satu buah di papan yang rupanya bukan buah catur. siapa: tokoh, lawan, atau nama benda pasukan."""
        d = kosong((0, 0, .09), (0, 0, hadapan), g); w = s.warna if siapa == 'tokoh' else '#ff4a3a' if siapa == 'lawan' else None; s.alas(j, sisi, g, w)
        if siapa in ('tokoh', 'lawan'): d.scale = (1.12,)*3; s.makhluk(d, siapa == 'lawan'); return
        from . import cipta as C; me = C.benda_cipta(dict(apa=siapa, bahan=None), s.bentuk, s.ut).copy(); v = np.array([q.co[:] for q in me.vertices]); L = np.ptp(v, axis=0); k = min(.62*TINGGI[j]/1.0/L[2], .66/max(L[0], L[1])); me.materials.clear(); me.materials.append(bahan(sisi)); taruh(me, sk=k, induk=d, nama='pasukan')
    def badan(s, j, sisi, induk):
        if j in s.pasukan and j != s.buah: g = kosong(induk=induk); s.di_papan(j, sisi, g, s.pasukan[j]); return
        if j == 'n': kuda_mewah(induk, sisi)
        else: taruh(bidak(j, sisi), induk=induk)
    def pasang(s, g, j, angin=(.9, .1, .22), simpul=(.7, -.8), ayun=1.3):
        """Pasang ciri di buah g yang jenisnya j."""
        z, r = LEHER[j]; q = dict(r=(r, r) if j != 'n' else (.262, .215), simpul=simpul, ayun=ayun)
        if s.ciri == 'syal': syal(g, z, bh=s.bahan(), tebal=.05, panjang=1.2, lebar=.18, arah=angin, **q)
        elif s.ciri == 'jubah': syal(g, z, bh=s.bahan(), tebal=.045, panjang=1.0, lebar=.52, ekor=1, arah=(angin[0], angin[1], -.35), **q)
        elif s.ciri == 'mahkota': m = mahkota(g, .15 if j == 'p' else .17); m.location = (0, 0, TINGGI[j]-(.07 if j in 'pb' else .14)); m.rotation_euler = (0, .10, 0)
        elif s.ciri == 'panji': e = kosong((-.12, .20, TINGGI[j]*.45), induk=g); e.scale = (.5,)*3; panji((0, 0, 0), TINGGI[j]*1.1+.75, s.bahan(), 0, (angin[0], angin[1], 0)).parent = e
        else:
            x = r+.20; taruh(pipa([(0, 0, z+.02), (x*.6, -.10, z+.14), (x, -.16, z+.10)], .014, 'besi'), induk=g); L = kosong((x, -.16, z-.10), induk=g)
            for P in ([(0, 0), (.066, 0), (.068, .012), (.05, .02)], [(.07, .15), (.05, .18), (.018, .205), (0, .21)]): taruh(putaran(P, 'emas', 6, sudut=10), induk=L)
            taruh(putaran([(0, .03), (.024, .045), (.032, .08), (.014, .125), (0, .145)], pijar('nyala'+s.warna, s.warna, 30.).m, 14), induk=L)
            for i in range(6): a = i/6*TAU; taruh(pipa([(.055*math.cos(a), .055*math.sin(a), .015), (.062*math.cos(a), .062*math.sin(a), .155)], .0045, 'emas'), induk=L)
            l = lampu('POINT', (x, -.20, z-.02), 30, s.warna, .06); l.parent = g; B._HIDUP.append(lambda t: [(setattr(L, 'rotation_euler', (.16*math.sin(t*3.1), .16*math.sin(t*2.3+1), 0)), L), (setattr(l.data, 'energy', 22*(1+.14*math.sin(t*12)+.08*math.sin(t*27))), ('energy', l.data))])
        return g
    def buat(s, lok=(0, 0, 0), rot=0., angin=(.9, .1, .22), simpul=(.7, -.8), ayun=1.3, jadi=False, tinggi=1.05):
        """Tokoh lengkap dengan cirinya. jadi=True memakai wujud barunya."""
        j = s.jadi if jadi else s.buah; g = kosong(lok, (0, 0, rot)); g['tokoh'] = 1; d = kosong(induk=g)
        if s.wujud:   # makhluk atau benda apa pun: menghadap kamera, sedikit serong
            d.scale = (tinggi/1.05,)*3; d.rotation_euler.z = math.radians(-16); s.makhluk(d)
            if jadi and s.jadi != s.buah: m = mahkota(d, .16); m.location = (0, 0, 1.02)
            return g
        d.scale = (tinggi/TINGGI[j],)*3
        if j == 'n': d.rotation_euler.z = math.radians(-30)
        s.badan(j, s.sisi, d); s.pasang(d, j, angin, simpul, ayun); return g
    def musuhnya(s, lok=(0, 0, 0), rot=0., j=None, tinggi=1.05):
        if s.wujud_lawan and j in (None, s.lawan): g = kosong(lok, (0, 0, rot)); d = kosong(rot=(0, 0, 14), induk=g); d.scale = (tinggi/1.05,)*3; s.makhluk(d, True); return g
        j = j or s.lawan; g = kosong(lok, (0, 0, rot)); d = kosong(induk=g); d.scale = (tinggi/TINGGI[j],)*3
        if j == 'n': d.rotation_euler.z = math.radians(210)
        s.badan(j, s.musuh, d); return g

class _Ruang:
    """Yang diterima tiap adegan: waktu, ketukan, tokoh, kata."""
    def __init__(c, film, a, z, o): c.film, c.a, c.z, c.o = film, a, z, o; c.T = film.tokoh; c.pukul = o.get('pukul'); c.m = -1 if o.get('balik') else 1; c.K = film.ketukan(); c.H = []; c.dasar = {}; c.depan = False
    def u(c, t): return (t-c.a)/(c.z-c.a)
    def masuk(c, t, d=.4, p=3): return keluar((t-c.a)/d, p)
    def lompat(c, t, tinggi=.18, lebar=.55):
        """Tinggi lompatan: mendarat tepat di tiap ketukan."""
        K = [k for k in c.K if k > t-1e-6]
        if not K: return 0.
        d = K[0]-t; j = min(lebar, .92*c.film.jarak_ketukan()); return tinggi*math.sin(math.pi*d/j)**1.1 if 0 < d < j else 0.
    def getar(c, t, kuat=.04): w = t-(c.pukul if c.pukul is not None else c.a); return kuat*math.exp(-w/.13)*math.sin(t*92) if w >= 0 else 0.
    def nyala(c, t, d=.10): w = t-(c.pukul if c.pukul is not None else c.a); return math.exp(-w/d) if w >= -.01 else 0.
    def tulis(c, lok, tinggi=.8, lebar=2.1, kecil=(-.5, .72), **k):
        """Pasang kata kecil dan besar. Kata besar muncul di pukulan, atau di ketukan kedua bidikan."""
        ks, bs = c.o.get('kecil'), c.o.get('besar'); K = [q for q in c.K if q >= c.a-.02] or [c.a]; t2 = c.pukul if c.pukul is not None else (K[1] if len(K) > 1 and ks and c.z-K[1] > .8 else K[0]); t1 = min(c.a, t2-.2) if ks else t2; x, y, z = lok; q = dict(pijarnya=1.1, alas=.55); q.update(k)
        from .rupa import huruf_kini; F = huruf_kini(c.film); ut_ = {'ut': c.__dict__.get('ut', '#ffd48a'), 'bl': c.__dict__.get('bl', '#9fd0ff')}; wb = ut_.get(F[4], F[4]); wk = ut_.get(F[5], F[5]); q.update({k_: v for k_, v in (('tebal', F[2]), ('warna_', wb), ('nyala', wb)) if v is not None and k_ not in (('warna_', 'nyala') if 'warna_' in k else ())}); q.update(font=F[0], logam=F[3], pijarnya=q['pijarnya']*F[6]) if q['pijarnya'] else q.update(font=F[0], logam=F[3])
        rapi = lambda w: w.capitalize() if F[0].startswith('Pirata') else w   # huruf patah tidak terbaca kalau kapital semua
        if bs: c.H.append((huruf(rapi(bs), tinggi*F[7], lok, lebar=lebar, **q), max(c.a, t2)))
        if ks: g = dict(q); [g.pop(n_, 0) for n_ in ('tebal', 'font', 'logam')]; g.update(logam=1. if F[3] == 1. else 0., warna_=k.get('warna_', wk or '#e6dcc8'), nyala=k.get('nyala', wk or '#ffe9c8'), pijarnya=0. if k.get('pijarnya') == 0. else .55 if c.depan else 1.5); c.H.append((huruf(ks.upper() if F[1] != 'GreatVibes-Regular' and F[1] != 'PirataOne-Regular' else ks, tinggi*.95*F[8], (x+kecil[0]*lebar*.6, y, z+kecil[1]*max(tinggi, .5)*1.25*(F[7] if F[7] > 1.1 else 1.)), font=F[1], tebal=.010, lebar=lebar*.8, **g), max(c.a, t1)))
    def kata(c, t): return [muncul(h, t, a) for h, a in c.H]
    def jaga(c, k, t):
        """Kata digeser secukupnya supaya selalu utuh di layar, seberapa pun panjangnya dan ke mana pun kameranya."""
        if not c.H: return
        M = k.rotation_euler.to_matrix(); kn, at, bl = (M.col[i] for i in range(3)); tg = math.tan(k.data.angle_y/2) if k.data.sensor_fit == 'VERTICAL' else math.tan(k.data.angle/2); rx = c.film.rasio[0]/c.film.rasio[1]
        if c.depan:   # adegan tanpa tempat kata sendiri: kata menempel di sepertiga atas layar
            D = max(1.2, (.40 if c.o.get('tutup') else .82 if not c.o.get('kamera') else .72)*k.data.dof.focus_distance); q = D*tg/1.7
            if '_naik' not in c.dasar: c.dasar['_naik'] = max(0., max(h.location.z+max(v[1] for v in h.bound_box) for h, _ in c.H)-.62)   # susunan yang tinggi diturunkan, supaya kata kecil tidak keluar dari tepi atas
            for h, _ in c.H:
                if h.name not in c.dasar: bx = [v[0] for v in h.bound_box]; c.dasar[h.name] = h.location.copy(); x_ = h.location.x; x_ += max(0., -.80-(x_+min(bx))); x_ -= max(0., x_+max(bx)-.80); c.dasar[h.name].x = x_ if max(bx)-min(bx) < 1.6 else -(max(bx)+min(bx))/2
                L = c.dasar[h.name]; h.rotation_euler = k.rotation_euler; h.location = k.location-bl*D+at*(D*tg*.52+(L.z-c.dasar['_naik'])*q)+kn*(L.x*q); h.scale = tuple(v*q for v in h.scale); h['ukur'] = q
            return
        for h, _ in c.H:
            if h.type != 'FONT': continue
            if h.name not in c.dasar: d = h.dimensions if h.scale.x > .99 else None; q = [Vector(v) for v in h.bound_box]; c.dasar[h.name] = (h.location.copy(), min(v.x for v in q), max(v.x for v in q), max(v.y for v in q))
            L, x0, x1, y1 = c.dasar[h.name]; ind = h.parent.location if h.parent else Vector(); R = h.rotation_euler.to_matrix(); g = Vector(); sk = 1.
            for _ in range(3):
                S = []
                for x, y in ((x0, 0), (x1, 0), (x0, y1), (x1, y1)):
                    v = L+g+ind+R @ Vector((x*sk, y*sk, 0))-k.location; dz = max(.1, -v.dot(bl)); S.append((v.dot(kn)/(dz*tg*rx), v.dot(at)/(dz*tg), dz))
                a, b, y, dz = min(q[0] for q in S), max(q[0] for q in S), max(q[1] for q in S), S[0][2]
                if b-a > 1.80: sk *= 1.78/(b-a); continue
                e = max(0, -.91-a)-max(0, b-.91); f = -max(0, y-.90)
                if abs(e)+abs(f) < 1e-4: break
                g += Vector((e*dz*tg*rx, 0, 0)) if abs(kn.x) > .6 else Vector(); g += Vector((0, 0, f*dz*tg)) if abs(R.col[1].z) > .6 else Vector()
            h.location = L+g; h.scale = tuple(q*sk for q in h.scale)

def _isi(fn):
    """Sidik berkas asal adegan, supaya gambar lama tidak dipakai sesudah mesinnya berubah."""
    import hashlib, os; d = os.path.dirname(os.path.abspath(__file__)); return hashlib.sha1(b''.join(open(q, 'rb').read() for q in sorted({inspect.getsourcefile(fn), os.path.join(d, 'papan.py'), os.path.join(d, 'wujud.py'), os.path.join(d, 'rupa.py'), os.path.join(d, 'cipta.py'), os.path.join(d, 'gagasan.py') if fn.__name__ in ('laga', 'papan_atas', 'putar', 'papan_kunci', 'papan_dekat', 'kurungan', 'hitung', 'buka_akhir', 'tutup_akhir') else os.path.join(d, 'papan.py')}))).hexdigest()[:10]
def adegan(kuat=.5):
    """Mendaftarkan adegan. Fungsi di bawahnya menerima (c, s) dan mengembalikan gerak(t)."""
    def d(fn):
        def panggil(film, dari, sampai, **o):
            if film.tokoh is None: raise ValueError('Isi dulu film.tokoh = Tokoh(...)')
            kenal = {'kecil', 'besar', 'pukul', 'masuk', 'balik', 'kuat', 'babak'} | set(getattr(fn, 'pilihan', ())); asing = set(o)-kenal
            if o.get('balik') is not None and not panggil.cermin: raise ValueError('Adegan %s tidak punya cermin. Hapus balik=' % fn.__name__)
            if asing: raise ValueError('Adegan %s tidak kenal pilihan %s. Yang ada: %s' % (fn.__name__, ', '.join(asing), ', '.join(sorted(kenal))))
            if o.get('babak', 0) and o['babak'] not in film.babak: raise ValueError('Babak %s belum ada. Tulis dulu film.main(..., babak=%s)' % (o['babak'], o['babak']))
            def bid(s):
                film.permainan = film.babak.get(o.get('babak', 0)); film.tokoh.bentuk = getattr(film, 'bentuk', {}); film.tokoh.K = film.ketukan(); from . import rupa; rupa.pasang(film); c = _Ruang(film, dari, sampai, o); g = fn(c, s); k = s.camera
                if not c.H and (o.get('besar') or o.get('kecil')): c.depan = True; c.tulis((0, 0, 0), .5, 1.6, alas=.8, tebal=.03)
                dn = [(q, q.default_value) for m_ in bpy.data.materials if m_.users and m_.name.split('.')[0].startswith(('bahaya', 'gelangtokoh')) and m_.node_tree for n_ in m_.node_tree.nodes if n_.type == 'EMISSION' for q in [n_.inputs['Strength']]]
                def aman(t):
                    R = g(t)+(c.kata(t) if c.depan else []); c.jaga(k, t); e = math.exp(-(t-max([q for q in c.K if q <= t+.01] or [t-1]))/.13) if dn else 0.
                    for q, b in dn: q.default_value = b*(.42+.75*e)   # tanda bahaya dan gelang tokoh berdenyut di tiap ketukan
                    return list(R)+[(q, 'default_value') for q, _ in dn]
                return aman
            bid.__name__ = '%s%d' % (fn.__name__, 1+sum(q[2].__name__.rstrip('0123456789') == fn.__name__ for q in film.bd)); bid.resep = (inspect.getsource(fn), sorted(o.items()), repr(film.tokoh)+repr(sorted((getattr(film, 'rupa', None) or {}).items()))+repr(sorted(getattr(film, 'bentuk', {}).items())), repr(film.babak.get(o.get('babak', 0))), fn.__name__, inspect.getsource(Tokoh), inspect.getsource(_Ruang), _isi(fn)); film.bidikan(dari, sampai)(bid)
            if o.get('pukul') is not None: film.kilat(o['pukul'], o.get('kuat', kuat))
            if o.get('masuk'): film.sapu(dari, o['masuk'])
            return bid
        panggil.__name__ = fn.__name__; panggil.khusus = getattr(fn, 'pilihan', ()); panggil.cermin = bool(re.search(r'\bc\.m\b|_bebas', inspect.getsource(fn))); panggil.__doc__ = fn.__doc__; DAFTAR[fn.__name__] = panggil; return panggil
    return d
def pilihan(*n):
    def d(fn): fn.pilihan = n; return fn
    return d
def _lensa(fov, f=4.): k = kamera(fov); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = f; return k
def _tanah(bh, x=30, y0=-12, y1=60): return taruh(jala('tanah', [(-x, y0, 0), (x, y0, 0), (x, y1, 0), (-x, y1, 0)], [(0, 1, 2, 3)], bh, False))

# ================= papan =================
def _papan(c):
    G = c.film.permainan; T = c.T; st = {}; sisi = 'hitam' if T.sisi == 'hitam' else 'putih'
    if not G: raise ValueError('Adegan papan butuh film.main(langkah, detik=..., asal=...)')
    def f(pc, sq=None, dari=None):
        j = pc.symbol().lower(); w = 'putih' if pc.color else 'hitam'; siapa = 'tokoh' if T.wujud and (sq is not None and chess.square_name(sq) == G['asal'] or dari is not None and st.get('hero') is dari) else 'lawan' if T.wujud_lawan and j == T.lawan and w != sisi else None
        if siapa:
            g = kosong(induk=st['g']); T.di_papan(j, w, g, siapa, (180 if G['balik'] else 0)+(-20 if siapa == 'tokoh' else 20)); st.setdefault('j', {})[id(g)] = j
            if siapa == 'tokoh' and dari is None: st['hero'] = g
            elif siapa == 'tokoh': m_ = mahkota(g, .16); m_.location = (0, 0, 1.18)
            return g
        g = kosong(rot=(0, 0, 90 if pc.color else -90), induk=st['g']); T.badan(j, w, g)
        if j == 'n': g.rotation_euler.z = math.radians(38 if pc.color else -38)
        st.setdefault('j', {})[id(g)] = j; return g
    class P_(Papan):
        def papan(q): st['g'] = q.g; Papan.papan(q)
    P = P_(' '.join(G['langkah']), G['detik'], fen=G['fen'], tanda=G['tanda'], buat_bidak=f, balik=G['balik'], cara=dict(G.get('cara') or {}, warna_nyala=T.warna)); a = titik(chess.parse_square(G['asal'])); P.tokoh = P.jadi = None
    for i, J in P.jejak.items():
        if J[0][1] == a and J[0][2] == 1.: P.tokoh = P.obj[i]; P.jalan = J
    if P.tokoh is None: raise ValueError('Tidak ada buah di petak asal '+G['asal'])
    P.jenis = {i: st['j'][i] for i in P.obj}
    def pasang(o, *k):
        if T.wujud: return
        if T.ciri in ('lentera', 'panji'): o = kosong(rot=(0, 0, -math.degrees(o.rotation_euler.z)-(180 if G['balik'] else 0)), induk=o)   # benda di tangan selalu di sisi kamera
        T.pasang(o, *k)
    pasang(P.tokoh, st['j'][id(P.tokoh)], (-.8, .35, .25), (-.7, -.7))
    for i, J in P.jejak.items():   # wujud baru sesudah promosi memakai ciri yang sama
        if len(J) > 1 and J[0][2] == 0. and any(abs(J[1][0]-q[0]) < .01 and q[1] is None for q in P.jalan[1:]): P.jadi = P.obj[i]; pasang(P.jadi, st['j'][i], (-.9, .25, .3), (.15, -1)); P.jejak_jadi = J
    for q in (P.tokoh, P.jadi):
        if q is not None: q['tokoh'] = 1
    m = -1 if G['balik'] else 1
    if c.o.get('ikut'):   # kamera mengikuti buah lain, tokohnya boleh sudah tidak ada
        b = titik(chess.parse_square(c.o['ikut'])); F = [i for i, J in P.jejak.items() if J[0][1] == b and J[0][2] == 1.]
        if not F: raise ValueError('Tidak ada buah di petak %s di posisi awal' % c.o['ikut'])
        for q in (P.tokoh, P.jadi):
            if q is not None: q['tokoh'] = 0
        P.jalan, P.jadi, P.fokus = P.jejak[F[0]], None, P.obj[F[0]]; P.fokus['tokoh'] = 1
    else: P.fokus = P.tokoh
    def tempat(t):
        J = P.jalan if not (P.jadi and t >= P.jejak_jadi[1][0]) else P.jejak_jadi; p = J[0][1]
        for ta, q, _ in J[1:]:
            if q is not None and t >= ta-.10: p = q
        return p[0]*m, p[1]*m
    P.tempat = tempat; return P
def _alas(c, s): from .laga import _panggung; return _panggung(c, s, False)
def _bebas(c, P, kam, T):
    """Pilih sisi dan tinggi kamera yang tidak tertutup buah lain. kam(t, m, h) mengembalikan letak kamera."""
    mb = -1 if c.film.permainan['balik'] else 1; hasil = []
    for m in ((c.m,) if 'balik' in c.o else (1, -1)):
        for h in (0., .7, 1.5):
            n = .16*h
            for t in T:
                K = np.array(kam(t, m, h)); x, y = P.tempat(t)
                for i, J in P.jejak.items():
                    p = None
                    for ta, q, sk in J:
                        if ta <= t: p = q if sk else None
                    if p is None or P.obj[i] in (P.fokus, P.jadi): continue
                    p = np.array([p[0]*mb, p[1]*mb])
                    if math.hypot(p[0]-x, p[1]-y) < .45: continue
                    tt = TINGGI[P.jenis[i]]
                    for z in (.35, .75, 1.15):
                        d = np.array([x, y, z])-K; u = float(np.dot(p-K[:2], d[:2])/np.dot(d[:2], d[:2])); s = np.linalg.norm(K[:2]+u*d[:2]-p)
                        if 0 < u < .95 and s < .60 and K[2]+u*d[2] < tt+.1: n += (1.6-u)*(1 if s < .42 else .45)/2
            hasil.append((n, len(hasil), m, h))
    P.halang = min(hasil)[0]; return min(hasil)[2:]
def _ikut(c, y):
    """Kata mengikuti arah pandang kamera di jarak y, jadi tidak pernah terpotong tepi layar."""
    e = kosong((0, y, 0))
    for h, _ in c.H: h.parent = e
    def geser(K, S, geser_=0.): u = (y-K[1])/(S[1]-K[1]+1e-6); e.location = (K[0]+(S[0]-K[0])*u+geser_, y, 0); return [e]
    return geser
def _judul(c, m=1):
    lampu('SPOT', (0, 2, 9), 900, '#ffe0b0', .6, (0, 6.4, 0), 46); H = []; q = [k for k in c.K if k > c.a+.05] or [c.a+.3]
    if c.o.get('kecil'): H.append((huruf(c.o['kecil'], 1.9, (-1.6, 8.0, -.2), (28, 0, 0), 2.6, 'GreatVibes-Regular', .03, nyala='#ffe2b0', warna_='#f0d8a8', lebar=5.), c.a))
    if c.o.get('besar'): H.append((huruf(c.o['besar'], 2.3, (-.15, 5.7, -.2), (28, 0, 0), 1.2, lebar=7.4), q[0]))
    c.H = H
def _mula(nama, ox, T0):
    """Letak kamera gambar pertama: (kamera, sasaran, miring, sudut lensa, jarak fokus, bukaan). Gambar terakhir di putar memakai angka yang sama."""
    x0, y0 = T0
    return dict(langit=((ox-1.9, -7.6, 14.6), (ox-.1, 1.15, 0), -11, 50, 16.4, 11.), rendah=((x0*.92+1.1, -9.4, 1.75), (x0*.80, .6, 1.0), 6, 40, 9.6, 7.), sisi=((9.2, -6.6, 3.1), (.4, .1, .35), -7, 40, 10.6, 9.), tokoh=((x0*.9-1.0, y0-2.9, 1.75), (x0*.9+.25, y0+2.6, .75), 7, 48, 3.4, 5.6), sudut=((-7.4, -8.6, 8.2), (.2, .4, 0), 13, 42, 13.6, 10.))[nama]
def _campur(a, b, q): return tuple(p+(r-p)*q for p, r in zip(a, b))
@adegan(.3)
@pilihan('tempat', 'cahaya', 'benda', 'awal')
def papan_atas(c, s):
    """Pembuka: seluruh papan tampil, langkah pembuka berjalan cepat. awal menentukan sudutnya: langit, rendah, sisi, tokoh, sudut."""
    _alas(c, s); P = _papan(c); (None if c.o.get('tempat') else _judul(c)); aw = c.o.get('awal', 'langit'); T0 = P.tempat(0.); ox = .42*T0[0]; M = _mula(aw, ox, T0); k = _lensa(M[3], M[5])
    if aw != 'langit':
        for q in (P.tokoh, P.jadi):
            if q is not None and aw != 'tokoh': q['tokoh'] = 0
    # tujuan kamera di akhir adegan, dipilih supaya geraknya terasa besar
    ox = .82*T0[0] if c.T.wujud else ox; Z = dict(langit=((ox+.6, -5.9, 9.2), (ox, .4, 0), 6), rendah=((ox-1.0, -8.3 if c.T.wujud else -6.6, 3.4), (ox*(.95 if c.T.wujud else .6), 1.4, .3), -5), sisi=((5.6, -8.6, 4.6), (0, .2, .1), 5), tokoh=((T0[0]*.55+.5, -9.9, 5.8), (T0[0]*.5, .5, .1), -5), sudut=((-2.2, -9.0, 5.4), (.1, .8, .1), -4))[aw]
    def gerak(t):
        u = c.u(t); q = halus(u)*.35+u*u*.65; gs = (sum(P.tempat(t+d_)[0] for d_ in np.linspace(-.34, .34, 9))/9-T0[0])*(.92 if aw == 'tokoh' else .75*halus(u*1.8)) if aw == 'tokoh' or c.T.wujud else 0.; K_, S_ = _campur(M[0], Z[0], q), _campur(M[1], Z[1], q); K_, S_ = (K_[0]+gs, K_[1], K_[2]), (S_[0]+gs, S_[1], S_[2]); fj = M[4]+((Vector(Z[0])-Vector(Z[1])).length-M[4])*q; mi = M[2]+(Z[2]-M[2])*q; v = halus((u-.12)/.62) if c.T.wujud and aw in ('langit', 'sudut', 'sisi') else 0.
        if v > 0: hx, hy = (sum(P.tempat(t+d_)[i_] for d_ in np.linspace(-.3, .3, 9))/9 for i_ in (0, 1)); K_, S_ = _campur(K_, (hx*.92+.9, hy-4.7, 2.7), v), _campur(S_, (hx*.96, hy+1.3, .8), v); fj += (5.1-fj)*v; mi *= 1-.6*v   # dari atas menukik ke tokohnya, supaya wajahnya dikenal sejak awal
        k.location = K_; hadap(k, S_, mi); k.data.dof.focus_distance = fj; return P.gerak(t)+(c.kata(t) if not c.depan else [])
    return gerak
def _pulang(P, cara, u, T1):
    """Semua buah kembali ke susunan awal. u 0 sampai 1. Di u=1 persis sama dengan detik 0."""
    R = P.gerak(-.4 if u > .5 else T1)
    if cara == 'balik':
        a = math.pi*u; ak = a if u < .5 else a-math.pi; P.g.rotation_euler = (ak, 0, math.pi if P.mb < 0 else 0); P.g.location = (0, 0, 5.2*math.sin(math.pi*u)); return R+[P.g]
    r3 = lambda *q: _hs(*q)
    for n, (i, J) in enumerate(P.jejak.items()):
        o = P.obj[i]; p1 = None
        for ta, q, sk in J: p1 = q if ta <= T1 and sk > .5 and q is not None else None if ta <= T1 and sk < .5 else p1
        p0 = J[0][1] if J[0][2] > .5 else None; h = P.H; z = lambda p: h.get((p[0], p[1]), 0.); g = .35*r3(n, 1); sc = 1.; ro = 0.
        if cara == 'pulang':
            v = halus((u-g*.8)/.62)
            if p0 and p1: L = math.hypot(p0[0]-p1[0], p0[1]-p1[1]); lok = (p1[0]+(p0[0]-p1[0])*v, p1[1]+(p0[1]-p1[1])*v, z(p1)+(z(p0)-z(p1))*v+(1.0+.45*L)*math.sin(math.pi*v)*(L > .1)); ro = TAU*v*(L > .1)
            elif p0: lok = (p0[0], p0[1], z(p0)+9*(1-keluar(v, 2.4))); sc = 1. if v > .01 else .001
            else: lok = (*p1[:2], z(p1)); sc = max(.001, 1-3*u)
        elif cara == 'hujan':
            if u < .36: v = halus(u/.34); lok = (*(p1 or (0, 0))[:2], (z(p1) if p1 else 0)-1.9*v); sc = 1.-.3*v if p1 else .001
            else:
                v = min(1., max(0., (u-.36-g*.75)/.30)); lok = (*(p0 or (0, 0))[:2], (z(p0) if p0 else 0)+10*(1-v)**1.6*(1 if v < 1 else 0)); sc = 1. if p0 and v > 0 else .001
        else:   # rakit
            a, b = p1 or p0, p0 or p1; v = halus(u); e = math.sin(math.pi*min(1, u*1.02))**.8; q = r3(n, 2)*TAU; lok = tuple(a[k]+(b[k]-a[k])*v for k in (0, 1)); lok = (lok[0]*(1+1.1*e)+1.6*e*math.cos(q), lok[1]*(1+1.1*e)+1.6*e*math.sin(q), z(b)*v+z(a)*(1-v)+(1.6+4.2*r3(n, 3))*e); ro = 2*TAU*v*(1 if r3(n, 4) > .5 else -1); sc = 1. if (p0 and p1) else (v if p0 else 1-v)
        o.location = lok; o.scale = (max(.001, sc),)*3; o.rotation_euler = (Matrix.Rotation(ro if u < 1 else 0., 3, 'Z' if cara != 'rakit' else Vector((r3(n, 5)-.5, r3(n, 6)-.5, .4)).normalized()) @ P.rot0[i]).to_euler('XYZ', o.rotation_euler); R.append(o)
    return R
def _hs(*a): x = math.sin(sum(v*w for v, w in zip(a, (12.9898, 78.233))))*43758.5453; return x-math.floor(x)
_JAUH = lambda ox: dict(langit=((ox+.3, -7.8, 6.0), (ox+.4, -1.5, 0), 71), rendah=((ox+6.4, -5.2, 6.4), (0, .2, 0), 34), sisi=((-6.6, -6.4, 7.0), (0, 0, 0), 40), tokoh=((ox+1.0, -8.8, 9.6), (0, .3, 0), -42), sudut=((7.4, -4.6, 5.6), (0, .2, 0), -38))
@adegan(.3)
@pilihan('tempat', 'cahaya', 'benda', 'awal', 'tutup')
def putar(c, s):
    """Kembali ke susunan awal, supaya ujung video menyambung. Taruh paling akhir kalau pembukanya papan_atas, dengan tempat, cahaya, benda, dan awal yang sama. tutup: mundur, pulang, rakit, balik, hujan."""
    _alas(c, s); P = _papan(c); f = c.film; lampu('SPOT', (0, 2, 9), 900, '#ffe0b0', .6, (0, 6.4, 0), 46) if not c.o.get('tempat') else 0; s['geser'] = f.lama if abs(c.z-f.lama) < .05 else 0.; D = f.permainan['detik']; T = np.array([-.4]+[d-.10 for d in D]+[D[-1]+.3]); L = c.z-c.a-.25; aw = c.o.get('awal', 'langit'); T0 = P.tempat(0.); ox = .42*T0[0]; M = _mula(aw, ox, T0); k = _lensa(M[3], M[5]); A_ = _JAUH(ox)[aw]; tt = c.o.get('tutup', 'mundur')
    for q in (P.tokoh, P.jadi):
        if q is not None and (aw != 'tokoh' or tt != 'mundur'): q['tokoh'] = 0
    def gerak(t):
        u = min(1, (t-c.a)/L); x = (1-(u*u*(3-2*u)*.55+u*.45))*(len(T)-1); q = 1-halus(u*1.02); k.location = _campur(M[0], A_[0], q); hadap(k, _campur(M[1], A_[1], q), M[2]+(A_[2]-M[2])*q*q); k.data.dof.focus_distance = M[4]+((Vector(A_[0])-Vector(A_[1])).length-M[4])*q
        return P.gerak(float(np.interp(x, range(len(T)), T))) if tt == 'mundur' else _pulang(P, tt, u, D[-1]+3.)
    return gerak
@adegan(.3)
@pilihan('tempat', 'cahaya', 'benda', 'awal')
def buka_akhir(c, s):
    """Pembuka dari gambar TERAKHIR partai, lalu waktunya ditarik mundur sampai susunan awal. Pasangannya tutup_akhir di ujung video."""
    _alas(c, s); P = _papan(c); D = c.film.permainan['detik']; T = np.array([-.4]+[d-.10 for d in D]+[D[-1]+4.]); aw = c.o.get('awal', 'langit'); T0 = P.tempat(D[-1]+9.); ox = .42*T0[0]; M = _mula(aw, ox, T0); k = _lensa(M[3], M[5]); A_ = _JAUH(ox)[aw]; h = .42*(c.z-c.a)
    for q in (P.tokoh, P.jadi):
        if q is not None: q['tokoh'] = 0
    def gerak(t):
        w = max(0., (t-c.a-h)/(c.z-c.a-h-.08)); u = min(1., w); x = (1-halus(u))*(len(T)-1); q = halus(c.u(t))*.8; K_, S_ = _campur(M[0], A_[0], q), _campur(M[1], A_[1], q); fj = M[4]+((Vector(A_[0])-Vector(A_[1])).length-M[4])*q; v = halus((w-.45)/.5) if c.T.wujud else 0.
        if v > 0: hx, hy = P.tempat(-.4); K_, S_ = _campur(K_, (hx*.9+1.0, hy-4.4, 2.3), v), _campur(S_, (hx*.95, hy+1.2, .75), v); fj += (4.6-fj)*v   # waktunya habis ditarik mundur, kamera menemukan tokohnya
        k.location = K_; hadap(k, S_, (M[2]+(A_[2]-M[2])*q*q)*(1-.7*v)); k.data.dof.focus_distance = fj; return P.gerak(float(np.interp(x, range(len(T)), T)))
    return gerak
@adegan(.3)
@pilihan('tempat', 'cahaya', 'benda', 'awal')
def tutup_akhir(c, s):
    """Langkah terakhir mendarat, lalu kamera naik ke gambar yang persis sama dengan buka_akhir."""
    _alas(c, s); P = _papan(c); f = c.film; s['geser'] = f.lama if abs(c.z-f.lama) < .05 else 0.; D = f.permainan['detik']; aw = c.o.get('awal', 'langit'); T0 = P.tempat(D[-1]+9.); ox = .42*T0[0]; M = _mula(aw, ox, T0); k = _lensa(M[3], M[5]); A_ = _JAUH(ox)[aw]; L = c.z-c.a-.2; tb = D[-1]+.5
    for q in (P.tokoh, P.jadi):
        if q is not None: q['tokoh'] = 0
    def gerak(t):
        u = min(1., (t-c.a)/L); q = 1-halus(u); k.location = _campur(M[0], A_[0], q); hadap(k, _campur(M[1], A_[1], q), M[2]+(A_[2]-M[2])*q*q); k.data.dof.focus_distance = M[4]+((Vector(A_[0])-Vector(A_[1])).length-M[4])*q; return P.gerak(t if t < tb else tb+(t-tb)*(5. if u < 1 else 50.))
    return gerak
@adegan(.4)
@pilihan('jarak', 'ikut', 'tempat', 'cahaya', 'benda')
def papan_dekat(c, s):
    """Kamera rendah mengikuti tokoh di papan sungguhan saat langkahnya jatuh. Untuk langkah penting."""
    _alas(c, s); P = _papan(c); k = _lensa(38, 3.2); r = c.o.get('jarak', 1.); xe, ye = P.tempat(c.z); T = [c.a+(c.z-c.a)*q for q in (.1, .35, .6, .85)]
    def titik_(t): return [sum(q)/5 for q in zip(*(P.tempat(t+d) for d in (-.12, -.06, 0, .06, .12)))]
    def kam(t, m, h): u = c.u(t); a = c.masuk(t, .5); p = titik_(t); return (p[0]*.85+m*(3.0-1.0*a-1.5*u)*r, p[1]-(5.2-.7*a-.5*u-.35*h)*r, (2.7-1.0*a-.3*u)*r+h)
    m, h = _bebas(c, P, kam, T); ik = None
    if c.o.get('besar') or c.o.get('kecil'): c.tulis((0, 0, 2.05-.55*h), .7, 2.3, alas=.85); ik = _ikut(c, max(ye, P.tempat(c.a)[1])+2.6)
    def gerak(t):
        u = c.u(t); a = c.masuk(t, .5); p = titik_(t); K = kam(t, m, h); S = (p[0]*.92, p[1]+.3, .85-.05*h); k.location = (K[0], K[1], K[2]+c.getar(t)); hadap(k, S, m*(9-6*a-7*u)); k.data.dof.focus_distance = (Vector(k.location)-Vector((p[0], p[1], .6))).length; return P.gerak(t)+c.kata(t)+(ik(K, S) if ik else [])
    return gerak
@adegan(.6)
@pilihan('ke', 'tanda', 'warna', 'ikut', 'tempat', 'cahaya', 'benda')
def papan_kunci(c, s):
    """Langkah kunci: buah mendarat, petak menyala, garis serangan menjalar ke sasaran, lencana muncul. ke='e2 d1' petak yang diserang, tanda='!!'."""
    _alas(c, s); P = _papan(c); k = _lensa(40, 5.); w = c.o.get('warna', '#ff2a1a'); tp = c.pukul if c.pukul is not None else c.a; x, y = P.tempat(max(tp, c.a)+.15); g = -1 if c.film.permainan['balik'] else 1; S = [(titik(chess.parse_square(q))[0]*g, titik(chess.parse_square(q))[1]*g) for q in (c.o.get('ke') or '').split()]; L = []
    kl = lampu('POINT', (x, y-1.2, 1.4), 0, '#fff0d8', .3); lampu('SPOT', (x-2, y-5, 5.5), 600, '#ffe0c0', .3, (x, y, .6), 30)
    for q in S: d = np.array(q)-[x, y]; n = np.linalg.norm(d)+1e-6; d = d/n; L.append(garis([(x+d[0]*.42, y+d[1]*.42, .30), (q[0]-d[0]*.30, q[1]-d[1]*.30, .30)], w, 20., .032))
    cx, cy = (np.mean([(x, y)]*2+S, 0) if S else (x, y)); q = 1+.10*len(S); ik = None
    def kam(t, m, h): u = c.u(t); a = c.masuk(t, .5); b = halus((t-tp-.15)/.7); return (cx+m*(2.8-1.0*a-2.6*b*.7-.4*u)*q, cy-(5.6-.8*a+.5*b-.35*h)*q, 2.5-.8*a+.55*b+h)
    m, h = _bebas(c, P, kam, [c.a+(c.z-c.a)*v for v in (.15, .4, .65, .9)])
    if c.o.get('besar') and not c.o.get('kecil'): c.tulis((0, 0, 3.2-.55*h), .85, 3.1, alas=.85); ik = _ikut(c, y+3.2)   # yang berpasangan memakai kata depan layar
    if c.o.get('tanda'): cc = kosong((x+m*.15, y+.1, 2.08)); taruh(putaran([(0, 0), (.30, 0), (.33, .02), (.33, .07), (.30, .09), (0, .09)], Bahan('lencana', w, .25, 0., Emission_Color=w, Emission_Strength=.7).m, 48), (0, 0, 0), (90, 0, 0), induk=cc); huruf(c.o['tanda'], .46, (0, -.10, -.16), (90, 0, 0), 1., 'BebasNeue-Regular', .012, warna_='#ffffff', nyala='#ffffff').parent = cc; c.H.append((cc, tp))
    def gerak(t):
        u = c.u(t); a = c.masuk(t, .5); b = halus((t-tp-.15)/.7); K = kam(t, m, h); xt, yt = P.tempat(t) if t < tp-.12 else (x, y); w = halus((tp-.12-t)/.18)*.92; Q = (cx+(x-cx)*(1-.55*b)+(xt-x)*w, cy+(y-cy)*(1-.55*b)+.2+(yt-y)*w, .95+.25*b-.05*h); k.location = (K[0], K[1], K[2]+c.getar(t, .05)); hadap(k, Q, m*(10-7*a-8*b)); k.data.dof.focus_distance = (Vector(k.location)-Vector((x, y, .6))).length; kl.data.energy = 240*c.nyala(t); R = P.gerak(t)+c.kata(t)+[(kl.data, 'energy')]+(ik(K, Q) if ik else [])
        for l in L: l.data.bevel_factor_end = halus((t-tp-.22)/.25); R.append((l.data, 'bevel_factor_end'))
        return R
    return gerak

# ================= dunia luar =================
@adegan(.55)
@pilihan('baris', 'petir')
def barisan(c, s):
    """Ribuan pion berhelm di hujan malam, tokoh di depan. Bagus untuk 'cuma satu dari banyak'. Petir menyambar di pukulan."""
    suasana(s, '#16294a', .050); langit(s, '#070c18', '#27426e', .55); _tanah(lumpur()); n = c.o.get('baris', 12); O = pasukan(n, 11, lewati=((0, 5), (0, 4), (0, 6)), y0=.0); T = [c.pukul if c.pukul is not None else c.a]+[k for k in c.K if k > (c.pukul or c.a)+.9][:1]
    if c.o.get('petir', True): petir((-6.5*c.m, 30, 15), (-7.5*c.m, 30, .5), T, 3, 50., .07); petir((5, 34, 16), (6.5, 34, .5), [t+.45 for t in T], 11, 50., .06)
    for x, y, b in ((-3.6, 1.6, 0), (3.1, 2.2, 1), (-1.9, 5., 2), (4.6, 6., 3), (-5.2, 7.5, 4), (1.4, 8.6, 5)): panji((x, y, 0), 3.0, c.T.bahan(), b)
    p = c.T.buat((0, -1.1, 0), 0, (.95*c.m, .1, .22), (.7*c.m, -.8)); hujan(420, ((-3.5, -4.2, 0), (3.5, 6, 5))); lampu('AREA', (-2.4, .8, 2.4), 230, '#7fa8ff', 1., (0, -1.1, .6)); lampu('AREA', (2.0, -2.6, 1.4), 50, '#ffb070', .7, (0, -1.1, .6)); fl = lampu('AREA', (0, 16, 9), 4200, '#8fb4ff', (14, 6), (0, 0, 0)); kt = lampu('SUN', (0, 0, 9), 0, '#cfe0ff', .05); kt.rotation_euler = (math.radians(-52), math.radians(18), 0); c.tulis((.05, 1.4, 2.02), .7, 2.05); k = _lensa(38, 4.); m = c.m
    def gerak(t):
        u = c.u(t); e = sum(math.exp(-(t-q)/.10) for q in T if t >= q-.01); kt.data.energy = 5*e; fl.data.energy = 4200+14000*e; a = c.masuk(t, .9); b = halus((u-.35)/.65); k.location = (m*(.55-1.45*a+1.75*b), -3.4-2.1*a+1.05*b, .62+.62*a-.35*b); hadap(k, (m*.10*b, .2, .72+.55*a+.03*b), m*(6-3*a-6*b)); k.data.dof.focus_distance = -1.1-k.location.y; h = c.lompat(t, .17); p.location.z = h
        for g, l, r in O: g.location.z = c.lompat(t-.03*r, .15)
        return [p, (kt.data, 'energy'), (fl.data, 'energy')]+[g for g, _, _ in O]+c.kata(t)
    return gerak
@adegan(.35)
def maju(c, s):
    """Dari samping dan rendah: barisan melompat serempak di tiap ketukan, tokoh di antaranya. Pendek, penuh gerak, tanpa kata."""
    suasana(s, '#1a3052', .055); langit(s, '#0a1222', '#33548a', .55); _tanah(lumpur()); O = pasukan(5, 13, jx=.80, jy=.95, y0=.75); D = pasukan(1, 4, jx=2.7, y0=-1.45); m = c.m
    for x, y, b in ((-2.6, 1.2, 0), (1.9, 1.7, 1), (4.6, 2.4, 2), (-5., 2.6, 3)): panji((x, y, 0), 2.7, c.T.bahan(), b)
    p = c.T.buat((0, -.1, 0), 90, (.1, .95, .2), (-.6, .8)); hujan(380, ((-3, -2.6, 0), (3, 3, 4.5)), 5); lampu('AREA', (0, 8, 5), 1100, '#8fb4ff', (12, 5), (0, 0, .3)); lampu('SPOT', (-2.6, -2.6, 2.6), 900, '#ffc48a', .3, (.6, 0, .5), 62); lampu('AREA', (3, -3.4, 2), 420, '#9fc0ff', 2, (0, .5, .6)); kt = lampu('AREA', (3, 7, 6), 0, '#e6efff', (8, 6), (0, 0, .5)); k = _lensa(34, 2.8)
    if c.o.get('besar'): c.tulis((.6, 1.3, 2.25), .6, 1.9)
    def gerak(t):
        u = c.u(t); h = c.lompat(t, .36); x = m*u*1.7; kt.data.energy = 5000*c.nyala(t, .09)
        for G in (O, D):
            for g, l, r in G: g.location = (l.x+x, l.y, h*(.8+.3*r))
        p.location = (x, -.1, h*1.1); k.location = (x+m*(1.2-1.8*u), -4.7+.4*u, .46+.14*u+c.getar(t, .02)); hadap(k, (x+.05, 0, .86), m*(6-5*u)); k.data.dof.focus_distance = 4.6-.4*u; return [p, (kt.data, 'energy')]+[g for G in (O, D) for g, _, _ in G]+c.kata(t)
    return gerak
@adegan(.35)
def laut(c, s):
    """Tokoh di rakit satu petak di laut malam, benteng raksasa jadi mercusuar. Untuk rasa sendirian."""
    m = dasar_laut(s); v = c.T.musuh; suar((2.9*c.m, 17, -.9), 4.3, v, 1.2, .5); suar((-4.6*c.m, 25, -.9), 5.2, v, 3.6, .4); g = .16 if v == 'putih' else 1.; lampu('SPOT', (-3*c.m, 8, 1.), 5200*g, '#a8c4ff', .6, (2.9*c.m, 17, 2.6), 34); lampu('SPOT', (3*c.m, 12, 1.), 9000*g, '#a8c4ff', .8, (-4.6*c.m, 25, 3.), 34); G = kosong(); rakit(G); p = c.T.buat((-.08, 0, 0), 0, (.9*c.m, -.15, .3), (.7*c.m, -.8)); p.parent = G; hujan(260, ((-3, -4, 0), (3, 5, 5)), 6, (.35, 0)); petir((-9, 44, 22), (-6, 44, 1), [c.pukul if c.pukul is not None else c.a+.45], 5, 60., .10); c.tulis((0, 3.2, 2.95), .62, 2.9, kecil=(-.35, .95)); k = _lensa(40, 5.); q = c.m
    def gerak(t):
        u = c.u(t); a = c.masuk(t, .7, 2); m.time = t*1.5; z, rx, ry = goyang_laut(t); G.location = (0, .6*u, z); G.rotation_euler = (rx, ry, .12); k.location = (q*(2.2-2.0*a-1.0*u), -5.6+.8*u, 1.75+.10*a+.14*math.sin(t*2.6)); hadap(k, (0, 3, 1.50), q*(7*math.sin(t*2.2)+7*(1-a))); k.data.dof.focus_distance = 5.; return [G, (m, 'time')]+c.kata(t)
    return gerak
@adegan(.5)
@pilihan('buah')
def raksasa(c, s):
    """Buah lawan raksasa bangkit dari laut di depan tokoh. Untuk ancaman yang datang tiba tiba. Mulai tepat di hantaman."""
    m = dasar_laut(s, 4, .62); j = c.o.get('buah', c.T.lawan if c.T.lawan != 'p' else 'b'); g = kosong((.55, 6.2, -6.)); b = c.T.musuhnya(j=j, tinggi=7.6); b.parent = g; G = kosong(); rakit(G); p = c.T.buat((-.08, 0, 0), 0, (-.9, -.35, .25), (-.7, -.8), 1.5); p.parent = G; hujan(260, ((-3, -4, 0), (3, 5, 6)), 6, (.35, 0)); kt = lampu('AREA', (-4, 11, 9), 0, '#dfeaff', (5, 5), (.5, 6, 3)); lampu('SPOT', (-5, 0, 5), 1500, '#8fb4ff', .5, (.5, 6, 3.4), 50); lampu('SPOT', (4, 1.5, .8), 420, '#ffb878', .4, (.5, 6, 3.4), 60)
    rs = np.random.RandomState(4); tt = pijar('tetes', '#cfe2ff', 1.1).m; D = [(taruh(putaran([(0, -1), (.8, -.5), (.95, 0), (.8, .5), (0, 1)], tt, 7), sk=rs.uniform(.010, .034)), rs.rand()*TAU, rs.uniform(1.0, 2.6), rs.uniform(2.5, 6.5), rs.uniform(0, .5)) for _ in range(150)]; k = _lensa(44, 6.); c.film.guncang(c.a, min(c.z, c.a+1.1), .8)
    if c.o.get('besar') or c.o.get('kecil'): c.tulis((-.1, 2.6, 3.05), .6, 2.3, alas=.8)
    def gerak(t):
        w = t-c.a; u = c.u(t); m.time = t*1.5; n = keluar(w/.95, 3); g.location.z = -7.4+6.1*n; g.rotation_euler = (math.radians(6*(1-n)), 0, math.radians(10*u)); z, rx, ry = goyang_laut(t); G.location = (-.35, 0-.5*n, z+.42*math.exp(-((w-.55)/.35)**2)); G.rotation_euler = (rx-math.radians(16)*math.exp(-((w-.5)/.3)**2), ry, -.1); kt.data.energy = 1500*(3.2*math.exp(-max(0, w)/.10)+(4*math.exp(-(w-.94)/.10) if w >= .94 else 0))
        for o, a, r, v, d in D: x = max(0, w-d); q = 1.1+r*x*.8; o.location = (.55+q*math.cos(a), 6.2+q*math.sin(a), .1+v*x-4.6*x*x if x > 0 else -5)
        k.location = (-1.1+.5*u, -5.0+.4*u, .95+.14*math.sin(t*1.8)); hadap(k, (.05, 5, 1.25+1.55*n), -7+9*u); k.data.dof.focus_distance = 6.5+2*n; return [g, G, (kt.data, 'energy'), (m, 'time')]+[q[0] for q in D]+c.kata(t)
    return gerak
@adegan(.3)
def ladang(c, s):
    """Berhadapan dengan lawan di padang rumput saat matahari terbenam. Tenang sebelum tebasan. Warna jingga."""
    globals()['_ladang'](s); kelopak(90, ((-2.6, -2.6, .1), (2.6, 5, 2.4))); p = c.T.buat((-.60, 0, 0), 90, (.35, .95, .15), (-.6, .8)); c.T.musuhnya((.66, .1, 0), 90, tinggi=1.05); c.tulis((0, 3.4, 2.25), 1.0, 2.5, alas=0., pijarnya=0., warna_='#1c0508', nyala='#1c0508', logam=0.); k = _lensa(38, 3.2)
    def gerak(t):
        u = c.u(t); a = c.masuk(t, .7, 2); q = halus((t-c.z+.45)/.45); p.location = (-.60-.16*q, 0, 0); p.rotation_euler = (0, math.radians(-13*q), math.radians(90)); k.location = (-3.0+2.4*a+.75*u, -5.75+.45*u, .42+.30*u); hadap(k, (0, 0, 1.02-.02*u), -10*(1-a)+4*u); k.data.dof.focus_distance = 5.6-.45*u; return [p]+c.kata(t)
    return gerak
@adegan(.7)
def tebas(c, s):
    """Tokoh menerjang dan lawan pecah jadi serpihan di pukulan. Taruh sesudah ladang, pukul di hentakan keras. Wajib ada pukul."""
    globals()['_ladang'](s); kelopak(130, ((-2.4, -2.4, .05), (2.4, 4, 2.4)), 5); T0 = c.pukul if c.pukul is not None else c.a+.6*(c.z-c.a); p = c.T.buat((-.80, 0, 0), 90, (.1, .98, .2), (-.6, .8)); j = c.T.lawan if c.T.lawan != 'n' else 'p'; sk = 1.05/TINGGI[j]; me = bidak(j, c.T.musuh).copy(); me.transform(Matrix.Scale(sk, 4)); S = pecah_bidak(me, 60); X = np.array([.50, 0, 0]); rs = np.random.RandomState(2); J = [(rs.randn(3), rs.uniform(.7, 1.4)) for _ in S]; dm = putaran([(0, -1), (.9, -.4), (.8, .5), (0, 1)], Bahan('serbuk', '#fff0dc', .8, Emission_Color='#ffd9a0', Emission_Strength=.4).m, 6); D = [(taruh(dm, sk=rs.uniform(.004, .013)), rs.randn(3), rs.uniform(1, 3.4), rs.uniform(.2, 1.1)) for _ in range(170)]; k = _lensa(34, 3.); kl = lampu('POINT', (.5, -.9, .8), 0, '#ffe8c8', .2)
    def gerak(t):
        u = c.u(t); w = max(0, t-T0); x = .8*keluar(w/.16, 2)*.42+.5*w; j = max(0, min(1, (t-T0+.53)/.53))**2.4; p.location = (-.80+.82*j+.35*keluar(w/.3, 2), 0, .275*math.sin(math.pi*min(1, j))); p.rotation_euler = (0, math.radians(-14*halus((t-c.a-.05)/.3)*(1-j)+26*j*(1-halus(w/.4))), math.radians(90))
        for (o, q), (r, v) in zip(S, J): d = q-np.array([-.2, 0, .55]); d = d/(np.linalg.norm(d)+.15); o.location = tuple(X+q+(d*np.array([1.5, 1.1, 1.0])+[1.25, 0, .35])*x*v+np.array([0, 0, -1.3*w*w])); o.rotation_euler = tuple(r*x*2.6)
        for o, r, v, z in D: o.location = (X[0]+.1+(abs(r[0])*.8+.2)*v*x*.7, r[1]*v*x*.4, z+r[2]*x*.4) if w > 0 else (0, 0, -3)
        kl.data.energy = 260*math.exp(-w/.08)*(t >= T0-.01); g = math.exp(-w/.12)*(w > 0)*.04; k.location = (-.55+.75*u+g*math.sin(t*90), -5.3+.2*u, .42+.12*u+g*math.cos(t*80)); hadap(k, (-.22+.66*u, 0, .82), 6-9*u); k.data.dof.focus_distance = 5.2; return [p, (kl.data, 'energy')]+[o for o, _ in S]+[q[0] for q in D]+c.kata(t)
    return gerak
def _salju():
    b = Bahan('salju', '#dfe9f5', .7, Subsurface_Weight=.15); d = b.derau(1.2, 9, .6); b.ke(b.campur(b.rentang(d, .35, .7), '#e8f0fa', '#9db4d0'), 'Base Color'); b.tonjol(b.derau(9, 8, .7), .35, .03); return b.m
@adegan(.4)
@pilihan('nisan')
def salju(c, s):
    """Padang salju dini hari dengan nisan bidak yang sudah gugur dan cahaya utara di langit. Untuk kehilangan dan kesepian. Warna biru hijau pucat."""
    suasana(s, '#6f93b8', .030); langit(s, '#0a1c34', '#7fb0cf', .9, '#2fd6a0'); _tanah(_salju()); rs = np.random.RandomState(7); m = c.m; bs = _salju()
    taruh(permukaan(lambda u, w: np.stack([(u-.5)*16, (w-.2)*18, .10*np.sin(u*17+w*4)*np.sin(w*11)+.05*np.sin(u*41)], -1), 90, 90, bs, 'gundukan'))
    for i in range(c.o.get('nisan', 26)): x, y = rs.uniform(-5, 5), rs.uniform(1.2, 13); j = 'pppnbr'[rs.randint(6)]; abs(x) < .9 and y < 4 or j == c.T.buah != 'p' or taruh(bidak(j, 'hitam' if rs.rand() < .5 else 'putih'), (x, y, -.22), (rs.uniform(-24, 24), rs.uniform(-24, 24), rs.uniform(0, 360)), rs.uniform(.9, 1.15))
    for i in range(9): a = rs.uniform(-1, 1); taruh(putaran([(1, 0), (.7, .30), (.42, .55), (.2, .82), (0, 1)], bs, 9, sudut=20, fr=lambda T, Z, R, i=i: 1+.18*np.sin(T*3+i)+.10*np.sin(T*7+i*2)), (a*34, 40+rs.uniform(0, 14), -.5), sk=(rs.uniform(9, 15), 8, rs.uniform(9, 16)))
    p = c.T.buat((0, 0, 0), 0, (.95*m, .2, .16), (.7*m, -.8), 1.5); debu(420, ((-3, -3.6, 0), (3, 6, 4.2)), '#ffffff', 1.6, (.006, .016), -.55, 4); lampu('SUN', (0, 0, 9), 2.2, '#bfe0ff', .05).rotation_euler = (math.radians(-58), math.radians(22), 0); lampu('AREA', (-2.2*m, -2.4, 1.6), 60, '#ffd2a0', 1., (0, 0, .6)); lampu('AREA', (2.4*m, 1.6, 2.2), 160, '#7fe0d0', 1.2, (0, 0, .6)); c.tulis((0, 2.8, 2.35), .85, 2.3, warna_='#dff4ff', nyala='#c8f0ff', alas=.35); k = _lensa(38, 3.2)
    def gerak(t): u = c.u(t); a = c.masuk(t, .8); k.location = (m*(2.4-1.9*a-.9*u), -3.2-2.0*a+.9*u, .45+.45*a+.25*u); hadap(k, (0, .2, .95+.35*a), m*(8-6*a-4*u)); k.data.dof.focus_distance = -k.location.y; p.rotation_euler = (math.radians(-4*math.sin(t*2)), 0, 0); return [p]+c.kata(t)
    return gerak
@adegan(.55)
def bara(c, s):
    """Papan terbakar: tokoh berjalan di antara reruntuhan benteng, bara beterbangan. Untuk serangan balik. Warna merah hitam."""
    suasana(s, '#3a0f08', .050); langit(s, '#120406', '#8a2410', .8, '#ff6a1c'); b = Bahan('arang', '#0d0a09', .75); r = b.derau(2.2, 9, .7, 1.2); q = b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', r, .5)), .0, .022, 1., 0.); b.atur('Emission Color', hexa('#ff5a14')); b.ke(b.mat('MULTIPLY', q, 3.2), 'Emission Strength'); b.tonjol(b.derau(6, 8), .5, .05); _tanah(b.m); rs = np.random.RandomState(3); m = c.m
    for i in range(20): x, y = rs.uniform(-4.5, 4.5), rs.uniform(1., 12); abs(x) < 1. and y < 5 or (j := 'rrpbn'[rs.randint(5)]) == c.T.buah or taruh(bidak(j, 'hitam' if rs.rand() < .6 else 'putih'), (x, y, -.15), (rs.uniform(-50, 50), rs.uniform(-50, 50), rs.uniform(0, 360)), rs.uniform(.9, 1.7))
    api = pijar('lidah', '#ff7a1e', 14.).m; F = []
    for i in range(70): x, y = rs.uniform(-4.5, 4.5), rs.uniform(.8, 11); abs(x) < .9 and y < 3 or F.append((taruh(putaran([(0, 0), (.05, .06), (.07, .16), (.045, .34), (.015, .52), (0, .6)], api, 8), (x, y, 0), sk=rs.uniform(.5, 1.8)), rs.rand()*9, rs.uniform(.7, 1.4)))
    p = c.T.buat((0, 0, 0), 0, (.9*m, .3, .35), (.7*m, -.8), 1.6); debu(330, ((-2.6, -3.2, .02), (2.6, 6, 4.2)), '#ff8a32', 18., (.003, .009), .9, 7); lampu('AREA', (0, 6, 2.2), 420, '#ff6a24', (6, 3), (0, 0, .6)); lampu('AREA', (-2*m, -2.6, 1.8), 70, '#ffb27a', .9, (0, 0, .6)); lampu('AREA', (2.4*m, 1., 2.6), 140, '#6f8cff', 1., (0, 0, .8)); kl = lampu('POINT', (0, 1.5, 1.2), 0, '#ffd0a0', .4); c.tulis((0, 2.6, 2.35), .95, 2.3, nyala='#ff9a3a'); k = _lensa(38, 3.4)
    def gerak(t):
        u = c.u(t); a = c.masuk(t, .6); h = c.lompat(t, .16); p.location = (0, -.5*u, h); kl.data.energy = 700*c.nyala(t); k.location = (m*(-1.6+1.2*a+1.1*u), -3.4-1.7*a+.7*u, .35+.35*a+.15*u+c.getar(t)); hadap(k, (0, 0, .85+.40*a), m*(-9+7*a+4*u)); k.data.dof.focus_distance = -.5*u-k.location.y
        for o, f, v in F: o.scale.z = o.scale.x*(1.1+.45*math.sin(t*9*v+f)+.2*math.sin(t*21+f)); o.rotation_euler = (.18*math.sin(t*6+f), .18*math.sin(t*7.3+f), 0)
        return [p, (kl.data, 'energy')]+[q[0] for q in F]+c.kata(t)
    return gerak
def _gigi(r, n, h, bh, dalam=.72):
    """Roda gigi rebah jari jari r."""
    a = np.arange(n*4)/(n*4)*TAU; R = np.where(np.arange(n*4) % 4 < 2, r, r*.87); N = len(a); v = [(q*math.cos(w), q*math.sin(w), z) for z in (0, h) for q, w in zip(R, a)]+[(r*dalam*math.cos(w), r*dalam*math.sin(w), z) for z in (0, h) for w in a]; f = []
    for i in range(N): j = (i+1) % N; f += [(i, j, N+j, N+i), (2*N+j, 2*N+i, 3*N+i, 3*N+j), (N+i, N+j, 3*N+j, 3*N+i), (j, i, 2*N+i, 2*N+j)]
    me = jala('gigi', v, f, bh, False); return me
@adegan(.45)
def jam(c, s):
    """Di dalam mesin jam raksasa, roda gigi berputar per ketukan. Untuk waktu yang habis atau langkah yang ditunggu. Warna tembaga dan hijau tua."""
    suasana(s, '#0e2420', .045); _tanah('lantai', 12, -8, 30); m = c.m; tb = Bahan('tembaga', '#b5652e', .28, 1.); d = tb.derau(7, 8, .65); tb.ke(tb.rentang(d, .3, .7, .18, .5), 'Roughness'); tb.ke(tb.campur(tb.rentang(d, .5, .7), '#c4743a', '#2f6a58'), 'Base Color'); G = []
    for x, y, z, r, n, v, bh in ((-2.5, 5.5, 2.2, 2.3, 26, 1, tb.m), (1.5, 6.1, 3.9, 1.7, 20, -1.35, 'emas'), (2.9, 5.2, .9, 1.35, 16, 1.7, tb.m), (-.6, 7.4, 5.4, 2.6, 30, -.88, tb.m), (-3.9, 4.4, 4.6, 1.1, 14, -2.1, 'emas')):
        g = kosong((x, y, z), (90, 0, 0)); taruh(_gigi(r, n, .22, bh), induk=g); taruh(putaran([(0, 0), (r*.16, 0), (r*.16, .3), (0, .34)], 'emas', 30), induk=g)
        for i in range(5): a = i/5*TAU; taruh(pipa([(r*.12*math.cos(a), r*.12*math.sin(a), .11), (r*.76*math.cos(a), r*.76*math.sin(a), .11)], r*.045, bh), induk=g)
        G.append((g, v))
    bd = kosong((m*2.0, 2.4, 4.6)); taruh(pipa([(0, 0, 0), (0, 0, -3.1)], .03, 'emas'), induk=bd); taruh(putaran([(0, -.05), (.38, -.03), (.42, 0), (.38, .03), (0, .05)], 'emas', 48), (0, 0, -3.3), (90, 0, 0), induk=bd); p = c.T.buat((0, 0, 0), 0, (.9*m, .1, .2), (.7*m, -.8))
    for sx in (-1, 1): kandelabra((sx*1.7, 1.4, 0), 1.4, 5, 16.)
    berkas_cahaya((1.5*m, 5, 7), (0, .2, 0), .3, 1.3, '#ffe2a8', .30); debu(200, ((-2, -2.6, .1), (2, 4, 4.)), '#ffdca0', 6., (.002, .006)); lampu('AREA', (3*m, 3, 5), 700, '#ffc27a', 2., (-1, 5.5, 2.5)); lampu('AREA', (-3*m, 2, 3), 260, '#3fd6b0', 1.5, (0, 0, .8)); lampu('SPOT', (-1.6*m, -3, 3), 260, '#ffe0b8', .3, (0, 0, .6), 34); c.tulis((0, 2.2, 2.55), .85, 2.2, alas=.75); k = _lensa(40, 3.6)
    def gerak(t):
        u = c.u(t); a = c.masuk(t, .6); n = sum(1 for q in c.K if q <= t); w = t-max([q for q in c.K if q <= t] or [t]); q = (n-1+keluar(w/.16, 3))*.22   # satu gigi tiap ketukan
        for g, v in G: g.rotation_euler = (math.radians(90), 0, q*v)
        bd.rotation_euler = (0, .55*math.cos(math.pi*(n+min(1, w/c.film.jarak_ketukan()))), 0); k.location = (m*(1.9-1.6*a-.8*u), -3.4-1.6*a+.8*u, .4+.6*a+.2*u+c.getar(t)); hadap(k, (0, .4, .9+.45*a), m*(8-6*a-4*u)); k.data.dof.focus_distance = -k.location.y; return [p, bd]+[g for g, _ in G]+c.kata(t)
    return gerak

# ================= istana =================
@adegan(.45)
def aula(c, s):
    """Aula marmer emas, raja lawan raksasa di ujung karpet. Mulai tepat di hantaman. Untuk skak, ancaman, atau pengadilan."""
    sm, r, q, yt, ye = globals()['_aula'](s)
    if c.T.musuh == 'hitam':
        for o in (r, q): o.data = o.data.copy(); o.data.materials[0] = bahan('hitam')   # disalin, supaya tokoh putih tidak ikut hitam
    p = c.T.buat((0, 0, 0), 0, (.8*c.m, -.35, .4), (.8*c.m, -.7), 1.4); lampu('AREA', (0, ye-1, 6), 700, '#ffd9a0', (4, 4), (0, 2, 1)); lampu('SPOT', (-2.6, yt-4, 5), 900, '#fff0d8', .3, (0, yt+.6, 2.2), 40); lampu('SPOT', (-2.4, -2.4, 3.4), 200, '#cfdcff', .3, (0, 0, .5), 34); berkas_cahaya((2.6, yt-2, 7), (0, yt+.4, .6), .4, 1.6, '#ffe2ae', .35); debu(140, ((-2, -1, .1), (2, 9, 4)), '#fff0cf', 5., (.003, .006)); kl = lampu('AREA', (0, 3, 6), 0, '#fff4e0', (3, 3), (0, 0, 0)); c.tulis((0, yt-1.6, 4.35), 1.15, 3.7, warna_='#c20d16', nyala='#e01018', alas=.72, logam=0., pijarnya=.9, tebal=.10); k = _lensa(42, 5.); m = c.m
    def gerak(t):
        w = t-c.a; u = c.u(t); a = c.masuk(t, .5); kl.data.energy = 330*math.exp(-w/.10); r.rotation_euler = (math.radians(-7*halus((w-.3)/.5)), 0, 0); p.location.z = .5*(1-min(1, w/.09+.35)); k.location = (m*(1.3-1.5*a+.55*u), -1.5-2.4*a+1.25*u, .30+.95*a+.2*u); hadap(k, (0, 5, 1.85-.25*a), m*(-6*(1-a)+2*u)); k.data.dof.focus_distance = .8-k.location.y; return [p, r, (kl.data, 'energy')]+c.kata(t)
    A._RESEP.update(sm); return gerak
@adegan(.3)
def bahu_raja(c, s):
    """Dari balik bahu raja raksasa: tokoh kecil maju, raja mundur, cahaya padam. Akhiri di bagian sepi lagu."""
    sm, r, q, yt, ye = globals()['_aula'](s, 5); q.location = (2.0, yt+.9, .64); p = c.T.buat((0, yt-3.4, 0), 180, (.8, .3, .35), (.8, -.7), 1.5); sp = lampu('SPOT', (0, yt-5.4, 5.2), 900, '#ffe9c4', .15, (0, yt-3.4, .3), 20); lampu('AREA', (-2.6, yt+1.6, 4), 420, '#ffd9a0', 1.5, (0, yt, 1.8)); lampu('AREA', (0, -2, 5.4), 500, '#ffc27a', (4, 3), (0, 6, .6)); berkas_cahaya((0, yt-5.0, 7), (0, yt-3.4, 0), .22, .95, '#ffe6b8', .5); debu(120, ((-1.8, yt-6, .1), (1.8, yt, 3.4)), '#fff0cf', 5., (.003, .006)); k = _lensa(44, 5.); L = [(l, l.data.energy) for l in bpy.context.scene.objects if l.type == 'LIGHT' and l is not sp]; K = [q for q in c.K if q > c.a+.1] or [c.a+.4]; t1 = K[0]; t2 = K[min(3, len(K)-1)]
    if c.T.musuh == 'hitam':
        for o in (r, q): o.data = o.data.copy(); o.data.materials[0] = bahan('hitam')   # disalin, supaya tokoh putih tidak ikut hitam
    def gerak(t):
        u = c.u(t); m = halus((t-t1-.1)/.24)*.45+halus((t-t2)/.3)*.25; r.location = (-.42-.25*m, yt+.55+.9*m, .64); f = 1-.985*halus((t-c.z+.65)/.5); R = [r, p, sp]
        for l, e in L:
            l.data.energy = l.data.energy*f if l.data.type == 'POINT' else e*f; R.append((l.data, 'energy'))
        d = halus((t-t1+.31)/.311); p.location = (0, yt-3.4+.95*d, .4*math.sin(math.pi*max(0, min(1, (t-t1+.31)/.311)))); sp.location.y = p.location.y-2.; q = halus(u*1.15); k.location = (1.75-2.25*q, yt+4.7-1.5*q, 4.7-1.75*q); hadap(k, (-.02, yt-3.0+.7*q, 1.35-.35*q), 13-17*q); k.data.dof.focus_distance = 7.6-1.4*q; return R
    A._RESEP.update(sm); return gerak
def _pajangan(c, sk):
    """Benda di atas altar: mahkota, atau buah lawan."""
    b = c.o.get('benda', 'mahkota')
    if b == 'mahkota': m = mahkota(); m.scale = (sk,)*3; return m
    g = kosong(); d = c.T.musuhnya(j=b, tinggi=.62*sk); d.parent = g; return g
@adegan(.35)
@pilihan('benda')
def katedral(c, s):
    """Katedral biru, tokoh di karpet merah menghadap mahkota (atau benda='q' dan lainnya) di altar yang disorot. Untuk tawaran besar."""
    suasana(s); ye = globals()['_katedral'](5); hadirin(7, .6); karpet(-4, 8.3); zc = altar(10.4)
    for y in (0.0, 3.2, 6.4):
        for sx in (-1, 1): kandelabra((sx*2.3, y+1.2, 0), 1.5, 5, 13., 30*y)
    for sx in (-1, 1): kandelabra((sx*1.5, 9.1, .13), 1.2, 7, 14., 10)
    p = c.T.buat((0, 1.6, 0), 0, (.75*c.m, -.25, .42), (.8*c.m, -.7)); o = _pajangan(c, 2.5); o.location = (0, 10.4, zc+.5); lampu('AREA', (0, ye-.6, 5.2), 700, '#7fb0ff', (3.4, 5.), (0, 2, .6)); lampu('SPOT', (0, 8.6, 7.5), 2600, '#ffe2b0', .2, (0, 10.4, 2.1), 26); lampu('SPOT', (-2.6, -1.2, 4.2), 330, '#cfe0ff', .25, (0, 1.6, .5), 26); lampu('SPOT', (2.2, 3.6, 2.6), 200, '#ffb070', .2, (0, 1.6, .6), 34); berkas_cahaya((0, 9.9, 9.6), (0, 10.4, 1.2), .25, 1.35, '#ffe0a8', .5); debu(200, ((-2, .5, .1), (2, 10, 4.5)), '#ffdcaa', 7., (.003, .007)); c.tulis((0, 9.2, 4.75), 1.0, 3.7, alas=.8); k = _lensa(42, 5.); m = c.m
    def gerak(t): u = c.u(t); a = c.masuk(t, .55); y = -1.1-1.9*a+.6*u; k.location = (m*(1.15-1.0*a-.35*u), y, .45+1.0*a+.25*u); hadap(k, (0, 6., 1.95-.35*a), m*9*(1-a)); k.data.dof.focus_distance = 3.2-y; o.rotation_euler = (0, 0, t*.9); o.location.z = zc+.42+.05*math.sin(t*2); p.rotation_euler = (math.radians(-5*u), 0, .1*math.sin(t*1.3)); return [o, p]+c.kata(t)
    return gerak
@adegan(.3)
@pilihan('benda')
def turun(c, s):
    """Mahkota (atau benda lain) turun pelan di sorot lampu, latar gelap. Untuk bagian sepi sebelum hentakan. Paling lama 1,5 detik."""
    suasana(s, '#050912', .05); m = _pajangan(c, 1.6); lampu('SPOT', (.15, .2, 4.6), 420, '#ffe6bd', .10, (0, 0, 1.0), 24); lampu('AREA', (-1.6, 1.8, 1.2), 30, '#7fa8ff', 1., (0, 0, 1.)); lampu('AREA', (1.5, -2.0, .9), 46, '#ffc080', .9, (0, 0, .9)); lampu('AREA', (-1.5, -2.2, 2.2), 26, '#ffe9cc', .9, (0, 0, 1.)); berkas_cahaya((0, .5, 4.4), (0, .25, -1.2), .30, .95, '#ffdca0', .13); debu(130, ((-.9, -1.4, -.2), (.9, 1.6, 2.6)), '#ffdcaa', 8., (.0015, .004), -.08, 3)
    for i in range(7):
        for sx in (-1, 1): kandelabra((sx*(1.7+.1*i), 2.5+1.5*i, -1.1), 1.4, 5, 6., 25*i, i < 3)
    for x, w, h, z0 in ((0, 2.5, 3.4, .5), (-1.95, 1.05, 3., .6), (1.95, 1.05, 3., .6)):
        for o in jendela(w, h, z0): taruh(o, (x, 14, 0))
    k = _lensa(34, 1.8)
    def gerak(t): u = c.u(t); m.location = (0, 0, 1.75-1.0*keluar(u, 2)); m.rotation_euler = (0, 0, t*1.1); k.location = (.35-.25*u, -3.5+.45*u, .55+.1*u); hadap(k, (0, 0, .98), 6-6*u); k.data.dof.focus_distance = 3.02-.45*u; return [m]
    return gerak
@adegan(.3)
@pilihan('benda')
def wajah(c, s):
    """Dekat: mahkota turun di atas kepala tokoh sementara kamera mengitarinya. Untuk godaan atau keputusan. Pendek, tanpa kata."""
    suasana(s, '#0a1428', .035); ye = globals()['_katedral'](5); hadirin(7, 1.0, .95); karpet(-4, 14)
    for y in (0.0, 3.2, 6.4, 9.6):
        for sx in (-1, 1): kandelabra((sx*2.2, y+1.2, 0), 1.5, 5, 13., 30*y)
    p = c.T.buat((0, 0, 0), 0, (.9, .55, .25), (.75, -.8), 1.5); lampu('SPOT', (-.5, -2.4, 3.4), 210, '#ffdfae', .3, (0, 0, .7), 30); lampu('AREA', (-1.6, 1.4, 1.6), 90, '#86b0ff', .8, (0, 0, .7)); lampu('AREA', (1.5, .8, 1.2), 50, '#ff9a4a', .7, (0, 0, .7)); lampu('AREA', (0, ye-.6, 5.), 700, '#6f9cff', (4, 4), (0, 0, 1)); debu(140, ((-1.2, -1.4, .1), (1.2, 4, 2.4)), '#ffdcaa', 7., (.002, .005)); m = _pajangan(c, .80); k = _lensa(34, 2.4); q = c.m
    def gerak(t): u = c.u(t); m.location = (0, 0, 1.70-.42*halus(u*1.1)); m.rotation_euler = (0, 0, t*1.6); k.location = (q*(-1.5+2.3*halus(u)), -2.75+.35*math.sin(u*math.pi), .55+.28*u); hadap(k, (.0, 0, 1.02), q*(9-15*u)); k.data.dof.focus_distance = 2.8; p.rotation_euler = (math.radians(-3-7*halus(u*1.2)), 0, 0); return [m, p]
    return gerak
def _dinding_cermin(a, b, zc):
    T = np.linspace(0, TAU, 65)[:-1]
    def pr(t): c, q = math.cos(t), math.sin(t); m = max(abs(c), abs(q)); return (6*c/m, 0, zc+6*q/m)
    v = [(a*1.05*math.cos(t), 0, zc+b*1.05*math.sin(t)) for t in T]+[pr(t) for t in T]; taruh(jala('dinding', v, [(i, (i+1) % 64, 64+(i+1) % 64, 64+i) for i in range(64)], 'batu', False)); bingkai_cermin(a, b, zc)
    for sx in (-1, 1): kandelabra((sx*1.45, -.55, 0), 1.25, 5, 12., 20*sx); taruh(permukaan(lambda u, w, sx=sx: np.stack([sx*(1.15+.95*w)+0*u, -.10-.07*np.sin(w*34+np.sin(u*3)*.6), 3.9*(1-u)], -1), 20, 160, 'beludru', 'tirai'))
def _kaca_ujung(y):
    for x, w, h, z0 in ((0, 2.6, 3.9, .9), (-2.4, 1.3, 3.5, 1.), (2.4, 1.3, 3.5, 1.)):
        for o in jendela(w, h, z0): taruh(o, (x, y, 0))
@adegan(.3)
@pilihan('bayangan')
def cermin(c, s):
    """Tokoh menatap cermin, yang tampak di sana wujud lain (bayangan='q'). Untuk mimpi atau tawaran. Sambung dengan pecah."""
    suasana(s, '#0a1020', .02); a, b, zc = .74, 1.14, 1.40; _dinding_cermin(a, b, zc); kaca_cermin(a*1.05, b*1.05, zc); taruh(jala('l', [(-7, -7, 0), (7, -7, 0), (7, .02, 0), (-7, .02, 0)], [(0, 1, 2, 3)], 'lantai', False)); p = c.T.buat((-.50, -1.0, 0), 0, (-.85, -.35, .12), (-.6, -1), 1., tinggi=.95); taruh(jala('l2', [(-7, .03, 0), (7, .03, 0), (7, 14, 0), (-7, 14, 0)], [(0, 1, 2, 3)], 'lantai', False)); j = c.o.get('bayangan', 'q'); q = kosong((0, 1.25, 0))
    if j == 'q': taruh(bidak('q', c.T.sisi, True), induk=q); gaun(q, bh='gaunputih'); m = mahkota(q, .175); m.location = (0, 0, 1.40); z, r = LEHER['q']; syal(q, 1.19, (.17, .17), .035, .95, .13, (.55, -.35, -.75), bh=c.T.bahan(), simpul=(.5, -1), ayun=.5, benih=3)
    else: d = kosong(induk=q); d.scale = (1.75/TINGGI[j],)*3; c.T.badan(j, c.T.sisi, d); c.T.pasang(d, j, (.55, -.35, -.4), (.5, -1), .6)
    for x in (-1.9, 1.9):
        for y in (2.2, 4.6, 7.): kandelabra((x, y, 0), 1.6, 5, 14., 15*y)
    _kaca_ujung(8.9); taruh(jala('uj', [(-7, 9, 0), (7, 9, 0), (7, 9, 9), (-7, 9, 9)], [(0, 1, 2, 3)], 'batu', False)); lampu('AREA', (0, 6, 4.4), 300, '#8fb8ff', (3, 3), (0, 1.2, 1.2)); lampu('SPOT', (1.3, .35, 3.0), 420, '#ffe6c0', .15, (0, 1.25, 1.1), 60); lampu('SPOT', (-1.6, .5, 1.4), 60, '#ffb070', .2, (0, 1.25, .9), 60); lampu('SPOT', (1.6, -3.4, 3.2), 150, '#a9c6ff', .3, (0, -1.5, .5), 30); lampu('SPOT', (-1.7, -2.6, 1.7), 60, '#ffc890', .2, (-.35, -1.1, .6), 30); debu(110, ((-1.2, -2.6, .2), (1.2, 4, 3.2)), '#ffdcaa', 6., (.002, .005), benih=2); c.tulis((.10, -.30, .60), .30, .95, kecil=(-.3, .85), nyala='#ffd28a', alas=.6, tebal=.012); k = _lensa(38, 5.)
    def gerak(t): u = c.u(t); a_ = c.masuk(t, .45); y = -5.9+.9*a_+.75*u; k.location = (.95-.8*u, y, .85+.45*u); hadap(k, (0, 0, 1.22), -6+6*u); k.data.dof.focus_distance = .2-y; h = max(0, min(1, (t-c.z+.235)/.235))**2; d = halus((t-c.z+.7)/.3); p.location = (-.38+.26*h, -1.0-.30*d+.88*h, 0); p.rotation_euler = (math.radians(-8*halus(u*1.5)+16*d-30*h), 0, 0); q.rotation_euler = (math.radians(7*halus(u*1.3)), 0, .05*math.sin(t*1.5)); return [p, q]+c.kata(t)
    return gerak
@adegan(.85)
def pecah(c, s):
    """Cermin meledak dan tokoh keluar dalam wujud barunya (Tokoh jadi=...). Mulai tepat di hentakan paling keras lagu."""
    suasana(s, '#0a1020', .02); a, b, zc = .74, 1.14, 1.40; _dinding_cermin(a, b, zc); taruh(jala('l', [(-7, -7, 0), (7, -7, 0), (7, 9, 0), (-7, 9, 0)], [(0, 1, 2, 3)], 'lantai', False)); _kaca_ujung(6.4); n = c.T.buat((0, 1.1, .55), -20, (-.8, -.5, .35), (.15, -1), jadi=True, tinggi=1.55); S = pecahan(a, b, zc); lampu('AREA', (0, 4.6, 3.4), 520, '#9cc0ff', (2.5, 3), (0, 0, 1.3)); lampu('SPOT', (1.7, -1.8, 3.2), 420, '#ffcf94', .2, (0, .1, 1.4), 40); lampu('AREA', (-1.8, -2.8, 1.8), 170, '#a6c2ff', (1, 2), (0, -.6, 1.4)); kl = lampu('POINT', (0, .7, 1.4), 0, '#fff0d8', .3); debu(170, ((-1.1, -2.6, .1), (1.1, 1.5, 3.0)), '#ff8a32', 16., (.002, .006), .9, 7); rs = np.random.RandomState(3); J = [(rs.randn(3), rs.uniform(.6, 1.6)) for _ in S]; k = _lensa(40, 4.); T0 = c.pukul if c.pukul is not None else c.a
    def gerak(t):
        w = max(0, t-T0); x = .55*keluar(w/.18, 2)*.45+w*.42
        for (o, q), (r, v) in zip(S, J): d = np.array([q[0]*1.3, q[1]-.05]); L = np.hypot(*d)+.05; sp = v*(1.6-1.0*min(1, L)); o.location = (q[0]*(1+3.4*x*v)+.12*r[0]*x, -x*3.1*sp-.02, zc+q[1]*(1+2.4*x*v)+.1*r[1]*x-.35*w*w); o.rotation_euler = tuple(1.7*r*x*(1.2 if L < .4 else .8))
        m = keluar(w/.55, 3); n.location = (-.10, 1.1-2.2*m-.25*w, .22+.12*m); n.rotation_euler = (0, math.radians(-20+30*m), math.radians(-24+20*m)); kl.data.energy = 260*math.exp(-w/.09); k.location = (.35-.25*w, -4.3-.35*keluar(w/.3)+.1*w, 1.05); hadap(k, (0, 0, 1.38), 5-6*w); k.data.dof.focus_distance = 3.9-1.0*m; return [n, (kl.data, 'energy')]+[o for o, _ in S]
    return gerak
@adegan(.5)
def bangkit(c, s):
    """Wujud baru tokoh berdiri di katedral lalu menghantam lantai di pukulan, kata besar di atasnya. Untuk jawaban yang tegas."""
    suasana(s, '#0c1830', .03); ye = globals()['_katedral'](5); hadirin(7, 1.6); karpet(-4, 9)
    for y in (0.0, 3.2, 6.4):
        for sx in (-1, 1): kandelabra((sx*2.3, y+1.2, 0), 1.5, 5, 13., 30*y)
    n = c.T.buat((-.08, 0, 0), 0, (-.8, .1, .38), (.15, -1), jadi=True, tinggi=1.30); lampu('AREA', (0, ye-.6, 5.2), 800, '#7fb0ff', (3.4, 5.), (0, 0, .8)); lampu('SPOT', (-1.6, 2.6, 3.2), 520, '#a8c8ff', .15, (0, 0, .8), 40); lampu('SPOT', (1.9, -1.9, 2.0), 170, '#ffc27a', .25, (0, 0, .8), 44); lampu('SPOT', (.6, -2.6, .3), 26, '#ff7a2a', .2, (0, 0, .7), 50); kl = lampu('AREA', (0, 7.5, 4.), 0, '#dfeaff', (4, 4), (0, 0, 1)); berkas_cahaya((0, 6.5, 8.6), (0, .8, 0), .4, 1.5, '#9cbcff', .35); debu(170, ((-1.7, -2.4, .02), (1.7, 3.5, 3.4)), '#ff8a32', 16., (.002, .006), .5, 7); P0 = c.pukul if c.pukul is not None else c.a+.55*(c.z-c.a); pk, c.pukul = c.pukul, None; c.tulis((.05, 1.6, 2.05), .78, 1.9, alas=.7); c.pukul = pk; c.H = [(h, c.a) for h, _ in c.H]; k = _lensa(40, 4.); m = c.m
    def gerak(t): u = c.u(t); a = c.masuk(t, .4); r = halus((t-c.a)/.4)*(1-halus((t-P0+.22)/.22)); g = math.exp(-(t-P0)/.14) if t >= P0 else 0.; kl.data.energy = 1500*g; n.rotation_euler = (0, math.radians(-20*r*m), math.radians(m*(-8+24*u))); n.location.z = .12*r; k.location = (m*(-.55+.85*u)+.035*g*math.sin(t*95), -4.7+1.0*a+.7*u, .62-.12*u+.035*g*math.cos(t*83)); hadap(k, (.06, 0, 1.08), m*(-5+7*u)); k.data.dof.focus_distance = -.2-k.location.y; return [n, (kl.data, 'energy')]+c.kata(t)
    return gerak
@adegan(.75)
def injak(c, s):
    """Wujud baru tokoh menginjak mahkota sampai permatanya terpental, tepat di pukulan. Wajib ada pukul."""
    suasana(s, '#0c1830', .03); globals()['_katedral'](4); hadirin(6, 2.2); karpet(-4, 9)
    for y in (0.0, 3.2, 6.4):
        for sx in (-1, 1): kandelabra((sx*2.3, y+1.2, 0), 1.5, 5, 13., 30*y)
    n = c.T.buat((0, 0, 0), -10, (-.8, .3, .4), (.15, -1), jadi=True, tinggi=1.30); m = mahkota(); m.location = (0, -.05, .005); H = c.pukul if c.pukul is not None else c.a+.5*(c.z-c.a); lampu('AREA', (0, 6.5, 5.), 700, '#7fb0ff', (3.4, 5.), (0, 0, .5)); lampu('SPOT', (-1.6, 2.6, 3.2), 420, '#a8c8ff', .15, (0, 0, .8), 44); lampu('SPOT', (1.7, -2.2, 1.6), 190, '#ffcb8a', .2, (0, 0, .4), 50); lampu('AREA', (-1.2, -1.8, .5), 16, '#ffb060', .5, (0, 0, .2)); kl = lampu('POINT', (0, -.7, .5), 0, '#ffe0b0', .25); berkas_cahaya((0, 5.5, 8.6), (0, .8, 0), .4, 1.5, '#9cbcff', .3); debu(120, ((-1.4, -1.8, .02), (1.4, 2.5, 2.6)), '#ff8a32', 16., (.0015, .005), .5, 7); rs = np.random.RandomState(6); G = []; pm = [bahan_permata(q) for q in ('#c4001a', '#0b4fd0', '#0a8a4a')]+[bahan('emas'), bahan('mutiara')]
    for i in range(80): r = rs.uniform(.012, .034) if i < 45 else rs.uniform(.005, .012); a = rs.rand()*TAU; v = rs.uniform(.9, 3.2); G.append((taruh(putaran([(0, -1), (.8, -.5), (.95, 0), (.8, .5), (0, 1)], pm[i % 5], 7, sudut=15), sk=(r, r, r*.6)), a, v, rs.uniform(.6, 2.6), rs.randn(3)))
    k = _lensa(36, 3.2)
    def gerak(t):
        u = c.u(t); j = max(0, min(1, (t-(H-.20))/.20))**2.2; w = max(0, t-H); n.location = (0, .05, .62-.50*j); n.rotation_euler = (math.radians(4*(1-j)), math.radians(-14*(1-j)), math.radians(-14)); q = 1 if w <= 0 else .24; m.scale = (1+.35*(1-q), 1+.35*(1-q), q)
        for o, a, v, z, r in G: x = .30+v*(w-.42*w*w); o.location = (x*math.cos(a), x*math.sin(a)-.05, max(.02, .08+z*w-2.6*w*w) if w > 0 else -.3); o.rotation_euler = tuple(r*w*9)
        kl.data.energy = 210*math.exp(-w/.10)*(t >= H-.01); g = math.exp(-w/.13)*(w > 0)*.04; k.location = (.75-.35*u+g*math.sin(t*95), -2.95-.30*keluar(w/.4), .30+.10*u+g*math.cos(t*83)); hadap(k, (0, 0, .54+.16*keluar(w/.5)), 5-5*u); k.data.dof.focus_distance = 2.75; return [n, m, (kl.data, 'energy')]+[g[0] for g in G]
    return gerak
@adegan(.3)
def rebah(c, s):
    """Tokoh gugur di lantai katedral, cirinya masih bergerak ditiup angin, pertanyaan untuk penonton di atasnya. Untuk penutup sebelum putar."""
    suasana(s, '#050b18', .085); ye = globals()['_katedral'](4); j = c.T.jadi; n = c.T.buat((-.55, .30, .33 if j != 'n' else .43), 0, (.55, -.70, .42), (-.2, -.9), .8, jadi=True, tinggi=1.35); n.rotation_euler = (math.radians(-96), 0, math.radians(-118)); m = mahkota(); m.location = (-.45, -.80, .0); m.rotation_euler = (0, 0, .5); m.scale = (.85,)*3
    for y in (1.2, 4.4, 7.6):
        for sx in (-1, 1): kandelabra((sx*2.2, y, 0), 1.5, 5, 9., 30*y)
    lampu('SPOT', (.2, -.2, 6.), 900, '#ffe2b4', .15, (0, .1, 0), 26); lampu('AREA', (0, ye-.7, 5), 620, '#7fb0ff', (3.4, 5), (0, 0, .4)); lampu('AREA', (-1.8, -2.4, 1.4), 28, '#ffc58a', 1., (0, 0, .3)); berkas_cahaya((.1, .3, 7), (0, .1, 0), .25, 1.15, '#ffe0a8', .30); debu(170, ((-1.5, -1.8, .05), (1.5, 3, 3.6)), '#ffdcaa', 7., (.002, .006), -.07); kelopak(26, ((-1.4, -1.6, .05), (1.4, 2, 3.2)), 4); c.tulis((.0, 1.72, 1.80), .62, 2.2, kecil=(-.05, .95), pijarnya=2., alas=.9); k = _lensa(38, 5.)
    def gerak(t): u = c.u(t); a = c.masuk(t, .9, 2); k.location = (-1.7+1.6*a+.45*u, -5.7+.5*a+.55*u, 1.15+.75*a-.35*u); hadap(k, (.0, 0, 1.05), -9+8*a+3*u); k.data.dof.focus_distance = 5.3-.8*u; return c.kata(t)
    return gerak
# dunia dari dunia.py yang namanya sama dengan adegan
if bpy is not None:
    from . import dunia as _W, benda as _N
    _ladang, _aula, _katedral = _W.ladang, _W.aula, _N.katedral
from .gagasan import *
from .laga import *   # adegan gagasan ikut terdaftar di sini
