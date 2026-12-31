"""Dua macam adegan, dan hanya dua: papan(...) partainya dimainkan di papan 3D, peran(...) satu peristiwa di partai itu dimainkan buah berkostum.

    from mesin import *
    from mesin import adegan as D
    film = Film('Judul', 60, lagu='lagu.mp3', putaran=True)
    film.main('e4 e5 ...', detik=[...])
    D.papan(film, dari, sampai, gaya=..., ruang=..., warna=...)
    D.peran(film, dari, sampai, langkah=NOMOR, ruang=..., cahaya=..., kamera=..., kostum=..., kecil=..., besar=...)

Semua adegan menerima: kecil (kata sambung), besar (kata utama), pukul (detik hantaman, otomatis dihentakkan dan dikilatkan), kuat,
masuk ('kiri' 'kanan' 'atas' 'bawah' untuk sapuan dari bidikan sebelumnya)."""
import math, inspect, re
import numpy as np
try: import bpy
except ImportError: bpy = None
if bpy is not None:
    from .dunia import *
    from . import benda as B, dasar as A
    from .dasar import halus, keluar, kunci
from . import juru as JR, peristiwa as PE, panggung as PG
DAFTAR = {}
LEHER = dict(p=(.60, .16), b=(.86, .15), r=(.72, .21), q=(1.06, .155), k=(1.12, .165), n=(.43, .24))
TINGGI = dict(p=.97, n=1.35, b=1.41, r=1.12, q=1.65, k=1.83)

class _Ruang:
    """Yang diterima tiap adegan: waktu, ketukan, tokoh, kata."""
    def __init__(c, film, a, z, o): c.film, c.a, c.z, c.o = film, a, z, o; c.pukul = o.get('pukul'); c.K = film.ketukan(); c.H = []; c.dasar = {}; c.depan = False
    def u(c, t): return (t-c.a)/(c.z-c.a)
    def masuk(c, t, d=.4, p=3): return keluar((t-c.a)/d, p)
    def getar(c, t, kuat=.04): w = t-(c.pukul if c.pukul is not None else c.a); return kuat*math.exp(-w/.13)*math.sin(t*92) if w >= 0 else 0.
    def nyala(c, t, d=.10): w = t-(c.pukul if c.pukul is not None else c.a); return math.exp(-w/d) if w >= -.01 else 0.
    def tulis(c, lok, tinggi=.8, lebar=2.1, kecil=(-.5, .72), **k):
        """Pasang kata kecil dan besar. Kata besar muncul di pukulan, atau di ketukan kedua bidikan."""
        ks, bs = c.o.get('kecil'), c.o.get('besar'); K = [q for q in c.K if q >= c.a-.02] or [c.a]; t2 = c.pukul if c.pukul is not None else (K[1] if len(K) > 1 and ks and c.z-K[1] > .8 else K[0]); t1 = (c.a-1. if c.a < .01 else min(c.a, t2-.2)) if ks else t2; x, y, z = lok; q = dict(pijarnya=1.1, alas=.93); q.update(k)
        from .rupa import huruf_kini; F = huruf_kini(c.film); ut_ = {'ut': c.__dict__.get('ut', '#ffd48a'), 'bl': c.__dict__.get('bl', '#9fd0ff')}; wb = ut_.get(F[4], F[4]); wk = ut_.get(F[5], F[5]); q.update({k_: v for k_, v in (('tebal', F[2]), ('warna_', wb), ('nyala', wb)) if v is not None and k_ not in (('warna_', 'nyala') if 'warna_' in k else ())}); q.update(font=F[0], logam=F[3], pijarnya=q['pijarnya']*F[6]) if q['pijarnya'] else q.update(font=F[0], logam=F[3])
        rapi = lambda w: w.capitalize() if F[0].startswith('Pirata') else w   # huruf patah tidak terbaca kalau kapital semua
        if bs: c.H.append((huruf(rapi(bs), tinggi*F[7], lok, lebar=lebar, **q), max(c.a, t2)))
        if ks: g = dict(q); [g.pop(n_, 0) for n_ in ('tebal', 'font', 'logam')]; g.update(logam=1. if F[3] == 1. else 0., warna_=k.get('warna_', wk or '#e6dcc8'), nyala=k.get('nyala', wk or '#ffe9c8'), pijarnya=0. if k.get('pijarnya') == 0. else .55 if c.depan else 1.5); c.H.append((huruf(ks.upper() if F[1] != 'GreatVibes-Regular' and F[1] != 'PirataOne-Regular' else ks, tinggi*.95*F[8], (x+kecil[0]*lebar*.6, y, z+kecil[1]*max(tinggi, .5)*1.25*(F[7] if F[7] > 1.1 else 1.)), font=F[1], tebal=.010, lebar=lebar*.8, **g), t1 if c.a < .01 else max(c.a, t1)))   # gambar pertama film sudah berisi kata, supaya sampulnya langsung bicara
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

def _isi():
    """Sidik mesin, supaya gambar lama tidak dipakai sesudah mesinnya berubah."""
    import hashlib, os; d = os.path.dirname(os.path.abspath(__file__)); return hashlib.sha1(b''.join(open(os.path.join(d, q+'.py'), 'rb').read() for q in ('adegan', 'alam', 'papan', 'pahat', 'juru', 'lakon', 'panggung', 'peristiwa', 'rupa', 'benda', 'dunia', 'dasar', 'buah'))).hexdigest()[:10]
def adegan(kuat=.5):
    """Mendaftarkan adegan. Fungsi di bawahnya menerima (c, s) dan mengembalikan gerak(t)."""
    def d(fn):
        def panggil(film, dari, sampai, **o):
            if film.permainan is None: raise ValueError('Tulis dulu film.main(langkah, detik=[...])')
            kenal = {'kecil', 'besar', 'pukul', 'masuk', 'kuat'} | set(getattr(fn, 'pilihan', ())); asing = set(o)-kenal
            if asing: raise ValueError('Adegan %s tidak kenal pilihan %s. Yang ada: %s' % (fn.__name__, ', '.join(sorted(asing)), ', '.join(sorted(kenal))))
            if getattr(fn, 'cek', None): fn.cek(film, o)
            def bid(s):
                from . import rupa; rupa.pasang(film); c = _Ruang(film, dari, sampai, o); g = fn(c, s); k = s.camera
                if not c.H and (o.get('besar') or o.get('kecil')): c.depan = True; c.tulis((0, 0, 0), .5, 1.6, alas=.8, tebal=.03)
                def aman(t): R = g(t)+(c.kata(t) if c.depan else []); c.jaga(k, t); return R
                return aman
            bid.__name__ = '%s%d' % (fn.__name__, 1+sum(q[2].__name__.rstrip('0123456789') == fn.__name__ for q in film.bd)); bid.resep = (sorted(o.items()), repr(sorted(film.rupa.items())), repr(film.permainan), _isi(), fn.__name__); bid.jenis = fn.__name__; bid.o = o; film.bidikan(dari, sampai)(bid)
            if fn.__name__ == 'peran': _bunyi_peran(film, dari, sampai, o)
            if o.get('mundur'): film.mundurkan(dari, sampai)
            if o.get('pukul') is not None: film.kilat(o['pukul'], o.get('kuat', kuat))
            if o.get('masuk'): film.sapu(dari, o['masuk'])
            return bid
        panggil.__name__ = fn.__name__; panggil.khusus = getattr(fn, 'pilihan', ()); panggil.__doc__ = fn.__doc__; DAFTAR[fn.__name__] = panggil; return panggil
    return d
def pilihan(*n, cek=None):
    def d(fn): fn.pilihan = n; fn.cek = cek; return fn
    return d
def _lensa(fov, f=4.): k = kamera(fov); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = f; return k
def _harus(o, k, D):
    import difflib
    if k in o and o[k] not in D: q = difflib.get_close_matches(str(o[k]), D, 1, .5); raise ValueError('%s=%r tidak ada.%s Pilih: %s' % (k, o[k], ' Maksudmu %r?' % q[0] if q else '', ', '.join(D)))
def _tokoh(film):
    """film.rupa['tokoh'] = 'g1 merah' : buah yang mulai di g1 memakai syal merah di semua adegan. Kembalikan (petak, pakaian, warna)."""
    k = ((getattr(film, 'rupa', None) or {}).get('tokoh') or '').split(); return None if not k else (k[0], ' '.join(q for q in k[1:] if q in ('mahkota', 'syal')) or 'syal', next((q for q in k[1:] if q in PG.KAIN), 'merah'))
def _tokoh_di(film, ke):
    """(petak tokoh sesudah langkah ke, pakaian, warna), atau petak 'x..' kalau ia dimakan di langkah itu."""
    q = _tokoh(film)
    if not q: return None
    J = PE.jejak(film.permainan['langkah'], q[0], film.permainan['fen']); return (J[ke] or ('x'+J[ke-1] if J[ke-1] else ''),)+q[1:]
def _kejadian(film, E, o):
    """jenis='potret' mengganti pusat adegannya jadi tokoh utama yang menyaksikan kejadian itu, jenis='pemenang' jadi buah yang melangkah."""
    if o.get('jenis') == 'pemenang': G = film.permainan; return PE.potret(E, G['langkah'], E['pelaku'][2], G['fen']) or E
    if o.get('jenis') == 'potret': G = film.permainan; q = _tokoh_di(film, E['ke']); return (PE.potret(E, G['langkah'], q[0], G['fen']) if q and q[0] and q[0][0] != 'x' else None) or E
    return dict(E, jenis=o['jenis']) if o.get('jenis') else E
def _bunyi_peran(film, a, z, o):
    """Bunyi adegan peran: buah pecah, mahkota menggelinding, raja roboh, petir. Pelan, supaya bunyi langkah di papan tetap yang utama."""
    G = film.permainan; E = _kejadian(film, PE.baca(G['langkah'], G['fen'])[o['langkah']-1], o); pk = PG.pukul(a, z, o.get('saat', 'tepat'), o.get('pukul'), film.ketukan()); d = PG.susun(E, a, z, pk, o.get('ruang', 'kosong'), o.get('cahaya', 'lilin'), o.get('kamera', 'dorong'), o.get('kostum'), None, o.get('benih', 1), tokoh=_tokoh_di(film, o['langkah'])); t = max(a+.02, pk)
    if t > z-.05 or pk < a-.2: return
    for p in d['pemain']:
        if p.get('pecah') is not None: film.bunyi(t, 'runtuh', .42); ('mahkota' in p.get('kostum', '')) and film.bunyi(t+.42, 'logam', .20)
        if p.get('jatuh'): film.bunyi(t+.10, 'jatuh', .45); film.bunyi(t+.46, 'hantam', .40); 'mahkota' in p.get('kostum', '') and film.bunyi(t+.50, 'logam', .18)
    if o.get('ruang') in ('badai', 'hujan'): film.bunyi(t+.06, 'dentum', .22)
def _cek_papan(film, o):
    _harus(o, 'gaya', JR.GAYA); _harus(o, 'ruang', PG.RUANG); _harus(o, 'warna', PG.PAPAN); _harus(o, 'kain', PG.KAIN); _harus(o, 'pandang', ('putih', 'hitam'))
@adegan(.45)
@pilihan('gaya', 'pandang', 'petak', 'akhir', 'ruang', 'warna', 'kain', 'panah', 'padam', 'lensa', 'jaring', 'mundur', 'benih', cek=_cek_papan)
def papan(c, s):
    """Partai dimainkan di papan 3D. Kameranya dicarikan sudut yang tidak saling menutupi. gaya dan ruang lihat: python buat.py pilihan.
    petak='g5 d8' ikut dibingkai. akhir='d8' tujuan gaya selam. padam=[(dari, sampai, 'd8')] menyorot petak itu saja. panah=[(detik, 'g5d8')] ancaman. mundur=True memutar partainya balik ke awal."""
    from . import papan as P_
    G = c.film.permainan; o = c.o; dt = G['detik']; w = o.get('warna', 'anggur'); R = P_.ruang_papan(c, s, o.get('ruang', 'balairung'), o.get('kain', 'merah')); c.ut, c.bl = R['ut'], R['bl']; md = o.get('mundur')
    P = P_.Papan(G['langkah'], dt, fen=G['fen'], tanda=G['tanda'], warna=w, balik=o.get('pandang') == 'hitam', hias=not md, tokoh=_tokoh(c.film), panah=[(q[0], q[1], q[2] if len(q) > 2 else '#ff2a2a', q[3] if len(q) > 3 else 9.) for q in o.get('panah', [])])
    P.suasana(c.ut, c.bl)
    for q in o.get('padam', []): P.padam(*q)
    if P.br.is_checkmate() and o.get('jaring'): P.jaring(o['jaring'] if o['jaring'] is not True else dt[-1]+.24)
    k = kamera(JR.FOV); P.kam = k; k.data.clip_end = 400; k.data.dof.use_dof = True; k.data.dof.aperture_fstop = .7; L = P_.garis_lensa(k, o.get('cahaya', '#7ff0e6')); LS = o.get('lensa'); J = jalur_papan(c.film, c.a, c.z, o)['jalur']; q = J[len(J)//2]; P.samping(math.degrees(math.atan2(q[1][0]-q[2][0], q[2][1]-q[1][1]))); D = [d for d in dt if c.a-.3 < d < c.z+.2]
    mulai = -9. if not md else dt[0]-1.; tv = (lambda t: t) if not md else lambda t: (dt[-1]+.05)+(mulai-dt[-1]-.05)*(lambda u: u*u*(3-2*u) if u < 1 else 1.)(max(0., min(1., (t-c.a-.08)/(c.z-c.a-.30))))
    def gerak(t):
        v = tv(t); e = 0. if md else max([math.exp(-(t-d)/.11)*math.cos((t-d)*40) for d in D if t >= d] or [0.]); K, T, r = (kunci(t, *[(q[0], q[i]) for q in J]) for i in (1, 2, 3)); k.location = (K[0], K[1], K[2]-.10*e); hadap(k, T, r); y = P.tempat(v); s.__setitem__('fokus', (float(y[0]), float(y[1]), .05, 1.25, .30)) if not md else None; k.data.dof.focus_distance = max(.5, (Vector(k.location)-Vector(T)).length)
        return P.gerak(v)+L((y[0], y[1], .8), math.exp(-(t-LS)/.22) if LS is not None and t >= LS else 0.)
    return gerak
def jalur_papan(film, a, z, o):
    """Jalur kamera satu adegan papan. Adegan pertama dan terakhir film yang berputar memakai letak kamera yang sama di ujungnya."""
    G = film.permainan; pt = (o.get('petak') or '').split(); q = JR.rancang(G['langkah'], G['detik'], G['fen'], a, z, o.get('gaya', 'ayun'), o.get('pandang', 'putih'), pt, bool(o.get('besar') or o.get('kecil')), o.get('benih', 0), o.get('akhir'), o.get('ruang') in JR.LAPANG)
    if o.get('mundur') and film.bd and film.putaran:
        f = next(b for b in film.bd if b[0] < .01); J = jalur_papan(film, f[0], f[1], f[2].o)['jalur'][0]; q['jalur'][-1] = (z,)+tuple(J[1:])
    return q
def _cek_peran(film, o):
    _harus(o, 'ruang', PG.RUANG); _harus(o, 'cahaya', PG.CAHAYA); _harus(o, 'kamera', PG.KAMERA); _harus(o, 'kain', PG.KAIN); _harus(o, 'saat', PG.SAAT); PG.kostum(o.get('kostum') or {}); n = o.get('langkah')
    if not isinstance(n, int) or not 1 <= n <= len(film.permainan['langkah']): raise ValueError('langkah= harus nomor langkah 1 sampai %d' % len(film.permainan['langkah']))
@adegan(.5)
@pilihan('langkah', 'saat', 'ruang', 'cahaya', 'kamera', 'kostum', 'kain', 'benih', 'jenis', cek=_cek_peran)
def peran(c, s):
    """Satu langkah di partainya dimainkan sebagai adegan oleh buah buah yang benar benar ada di sana. langkah=nomor langkahnya, saat=sebelum, tepat, atau sesudah.
    kostum={'q': 'gaun mahkota merah'}. Letak pemain dan kejadiannya diambil dari papan, jadi langkah lain menghasilkan adegan lain."""
    from . import lakon as LK; G = c.film.permainan; o = c.o; E = PE.baca(G['langkah'], G['fen'])[o['langkah']-1]; E = _kejadian(c.film, E, o); pk = PG.pukul(c.a, c.z, o.get('saat', 'tepat'), o.get('pukul'), c.K)
    d = PG.susun(E, c.a, c.z, pk, o.get('ruang', 'kosong'), o.get('cahaya', 'lilin'), o.get('kamera', 'dorong'), o.get('kostum'), None, o.get('benih', 1), tokoh=_tokoh_di(c.film, o['langkah'])); return LK.main(c, s, d, o.get('kain', 'merah'))
