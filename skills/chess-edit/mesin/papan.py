"""Panggung papan: ikon datar, buah 3D, atau perubahan dari datar menjadi 3D. Semua gerak mengikuti Partai yang sudah diperiksa."""
import math
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw
from .alat import *
from .inti import bahan
from .bentuk import *
from . import bidak as B
from .teks import kata

PALET = {   # terang, gelap, bingkai ; ikon putih, ikon hitam ; buah 3D putih, hitam
    'arang':  dict(t='#c9ccd0', g='#4e5258', b='#0c0d10', ip='#f7f7f5', ih='#35363b', garis='#101116'),
    'senja':  dict(t='#f0d9c4', g='#8c4f48', b='#1c0d10', ip='#fff4e6', ih='#3a2328', garis='#1a0c0f'),
    'malam':  dict(t='#b7c3d6', g='#42506c', b='#080c18', ip='#f4f8ff', ih='#1d2740', garis='#070a14'),
    'hutan':  dict(t='#dfe3c8', g='#4f6b4a', b='#0c120c', ip='#fbfbef', ih='#2b352a', garis='#0a0f0a'),
    'ungu':   dict(t='#dccff0', g='#6d5796', b='#120c1e', ip='#fbf7ff', ih='#33274a', garis='#0f0a18'),
}
GADING = dict(warna='#efe4d2', warna2='#c7b08c', kasar=.27, lapis=.7, pola=1, skala=1.35, tembus=.4)
EBONI = dict(warna='#0e0d10', warna2='#241c1f', kasar=.2, lapis=1., pola=1, skala=2.2)
MUTU = {'!!': '#12b8b0', '!': '#3d8bd9', '?!': '#a457d6', '?': '#f08a24', '??': '#e02a2a', '*': '#3fae4b', '#': '#d8a520'}

GERAK = {}
def gerak(nama):
    def d(f): GERAK[nama] = f; return f
    return d
# tiap gerak: (u 0..1, p0, p1, t) -> (posisi, putar_y, miring, besar)
@gerak('luncur')
def _(u, a, b, t): e = LAJU['halus'](u); return a+(b-a)*e, 0, 0, 1.
@gerak('terbang')          # membesar ke arah kamera sambil berputar, lalu menghujam
def _(u, a, b, t):
    n = LAJU['keluar'](min(1, u/.62)); j = LAJU['masuk'](max(0, (u-.62)/.38)); p = a+(b-a)*(.86*n+.14*j); h = 2.6*math.sin(min(1, u/.62)*math.pi/2)*(1-j); return p+V(0, h, 0), 360*LAJU['halus'](min(1, u/.8)), 0, 1+.75*n*(1-j)
@gerak('lompat')
def _(u, a, b, t): e = LAJU['halus'](u); return a+(b-a)*e+V(0, 2.1*math.sin(math.pi*u)**.9, 0), 0, -22*math.sin(2*math.pi*u), 1+.15*math.sin(math.pi*u)
@gerak('serbu')            # mundur sedikit, lalu melesat
def _(u, a, b, t):
    d = (b-a)/max(1e-6, np.linalg.norm(b-a)); 
    if u < .28: return a-d*.45*LAJU['halus'](u/.28), 0, 8*LAJU['halus'](u/.28), 1.
    v = (u-.28)/.72; return a-d*.45+(b-a+d*.45)*LAJU['masuk'](v), 0, 8-22*math.sin(math.pi*min(1, v*1.0))*(v < 1), 1.
@gerak('terkam')           # melompat sampai tepat di atas sasaran, menggantung, lalu menghujam
def _(u, a, b, t):
    n = LAJU['halus'](min(1, u/.74)); j = max(0, (u-.80)/.20)**2.2; p = a+(b-a)*n; return p+V(0, (2.35*math.sin(min(1, u/.62)*math.pi/2)+.12*math.sin(max(0, u-.62)*9))*(1-j), 0), 0, -20*math.sin(min(1, u/.74)*math.pi*2)*(1-n*.6), 1+.12*n*(1-j)
@gerak('hilang')           # lenyap di asal, muncul di tujuan
def _(u, a, b, t): return (a, 720*u*u, 0, max(.001, 1-LAJU['masuk'](u/.5))) if u < .5 else (b, 720*(1-u)**2, 0, LAJU['lewat']((u-.5)/.5))

@lru_cache(None)
def _bingkai():
    P = [(0, .0), (0, .05), (.06, .09), (.22, .09), (.26, .12), (.34, .12), (.42, .06), (.45, -.02), (.45, -.35), (0, -.35)]; P = haluskan(P, 1); n = len(P); v, f = [], []
    for k in range(4):
        a = math.radians(90*k); c, s = round(math.cos(a)), round(math.sin(a)); g = np.array([[(x+4)*e, y, x+4] for x, y in P for e in (-1, 1)], float); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); q = g@R.T
        i = np.arange(n-1)*2; ff = np.concatenate([np.c_[i, i+1, i+2], np.c_[i+1, i+3, i+2]]); w = q[ff].reshape(-1, 3); no = np.repeat(np.cross(q[ff[:, 1]]-q[ff[:, 0]], q[ff[:, 2]]-q[ff[:, 0]]), 3, 0); no /= np.maximum(1e-9, np.linalg.norm(no, axis=1))[:, None]
        if np.mean(no[:, 1]) < 0: no = -no
        o = sum(len(z) for z in v); v.append(np.c_[w, no, np.zeros((len(w), 2))]); f.append(np.arange(len(w)).reshape(-1, 3)+o)
    return dict(v=np.concatenate(v).astype('f4'), f=np.concatenate(f).astype('i4'))

class Papan:
    """jadwal: daftar (detik mulai, detik mendarat, gerak) untuk tiap langkah Partai."""
    def __init__(p, partai, jadwal, palet='arang', putih=None, hitam=None):
        p.g = partai; p.j = jadwal; p.pal = PALET[palet] if isinstance(palet, str) else palet; p.putih = {**GADING, **(putih or {})}; p.hitam = {**EBONI, **(hitam or {})}; p.pc = {}
        if len(jadwal) > len(partai.langkah): raise ValueError('Jadwal lebih banyak daripada langkah')
        for a, b in zip(jadwal, jadwal[1:]):
            if b[0] < a[1]-1e-6: raise ValueError('Langkah berikutnya mulai sebelum langkah sebelumnya mendarat: %s' % (b,))
    def keadaan(p, t):
        """{id: (posisi, putar_y, miring, besar, sedang_bergerak)} pada detik t, buah yang sudah dimakan tidak ada."""
        n = sum(1 for q in p.j if t >= q[1]); L = {i: (petak(q), 0., 0., 1., False) for i, q in p.g.letak[n].items()}
        if n < len(p.j) and t >= p.j[n][0]:
            a, b, c = p.j[n]; l = p.g.langkah[n]; L[l['id']] = (*GERAK[c]((t-a)/(b-a), petak(l['dari']), petak(l['ke']), t), True)
            if l['rokade']: r = l['rokade']; L[r['id']] = (*GERAK['luncur']((t-a)/(b-a), petak(r['dari']), petak(r['ke']), t), True)
        return L
    def jenis(p, i, t):
        """Jenis buah, sudah memperhitungkan promosi."""
        for k, q in enumerate(p.j):
            l = p.g.langkah[k]
            if l['id'] == i and l['promosi'] and t >= q[1]: return l['promosi']
        return p.g.buah[i]['jenis']
    def gambar(p, s, bangun=1., gelap=0., terang=(), kecuali=(), atur=None, dasar=True, cermin=.55, bingkai=True, arah_kuda=None, garis=.42):
        """bangun: 0 = ikon datar rebah (seperti papan di layar), 1 = buah 3D berdiri; di antaranya buah bangkit satu per satu.
        gelap 0..1 meredupkan semua kecuali id pada terang. kecuali: id yang tidak digambar.
        atur: fungsi(id, t) -> dict(angkat, geser, putar, miring, besar, kali, bahan) untuk gerak tambahan."""
        t = s.t; P = p.pal; k = 1-gelap; tr = set(terang)
        if dasar:
            r = 1-antara(bangun, .0, .5); b = bahan(pola=3, warna=P['g'], warna2=P['t'], kasar=.22+.5*r, rata=1. if r > .5 else 0., cermin=cermin*(1-r) if r < 1 else 0., bayang=False); s.gambar(lantai(), besar(8, 1, 8), b, (k, k, k, 1))
            if bingkai: s.gambar(_bingkai(), None, bahan(warna=P['b'], warna2='#000000', pola=2, skala=.5, kasar=.3, lapis=.6), (max(k, .25),)*3+(1,))
        for i, (q, py, mr, bs, jln) in p.keadaan(t).items():
            if i in kecuali: continue
            bu = p.g.buah[i]; j = p.jenis(i, t); a = atur(i, t) if atur else None; a = a or {}; q = q+V(0, a.get('angkat', 0), 0)+np.array(a.get('geser', (0, 0, 0))); py += a.get('putar', 0); mr += a.get('miring', 0); bs *= a.get('besar', 1); kk = (1 if i in tr else k)*a.get('kali', 1)
            d = np.hypot(*(petak(bu['asal'])[[0, 2]]))/5.6; u = min(1, max(0, bangun*1.7-d*.7)) if 0 < bangun < 1 else bangun
            T = (kk, kk, kk, 1)
            if u < .5:   # ikon datar
                me, tx = B.ikon(j); e = LAJU['halus'](u/.5); wr = P['ip'] if bu['putih'] else P['ih']
                M = susun(geser(q+V(0, .085+.40*e+.02, .0+.04*e)), putar('x', -90*(1-e)), putar('y', py), putar('z', -mr), besar(bs)); s.gambar(me, M, bahan(pola=4, tekstur=tx, warna=wr, warna2=P['garis'], retak=garis, skala=.85, kasar=.55, rata=.0 if e > 0 else .6), T)
            if u >= .5:
                e = LAJU['lewat']((u-.5)/.5) if u < 1 else 1.; h = {**(p.putih if bu['putih'] else p.hitam), **a.get('bahan', {})}; hd = 0.
                if j == 'n': hd = (90 if bu['putih'] else -90) if arah_kuda is None else arah_kuda
                M = susun(geser(q), putar('y', py+hd+(1-e)*200), putar('z', -mr) if j != 'n' else putar('z', mr), besar(bs*(.55+.45*e))); s.gambar(B.bidak3d(j), M, bahan(**h), T)
    # ---------- tanda-tanda ----------
    def jejak(p, s, n, maju=1., warna_='#59f0e4', kuat=1., sisa=1.):
        """Menyalakan jalur langkah ke n (0 = pertama) petak demi petak. maju 0..1."""
        J = p.g.langkah[n]['jalur']; m = maju*len(J)
        for i, q in enumerate(J):
            u = min(1, max(0, m-i)); 
            if u > 0: s.sorot_petak(q, warna_, kuat*u*(1 if i == int(m) else sisa))
    def pecah(p, s, i, t0, q, dorong=(0, 0, 0), kuat=1.6, n=64, lambat=1., gaya=3.2, bahan_=None, tahan=9.):
        """Buah dengan id i pecah di petak q sejak detik t0."""
        u = (s.t-t0)*lambat
        if u < 0 or u > tahan: return
        k = (i, n)
        if k not in p.pc: p.pc[k] = B.pecah(B.bidak3d(p.g.buah[i]['jenis']), n)
        s.gambar(B.pecahan(p.pc[k], u, dorong, kuat, gaya), geser(petak(q)), bahan(**{**(p.putih if p.g.buah[i]['putih'] else p.hitam), 'tembus': 0., **(bahan_ or {})}))

@lru_cache(None)
def _panah():
    im = Image.new('L', (400, 260)); ImageDraw.Draw(im).polygon([(8, 8), (392, 130), (8, 252), (70, 130)], fill=255); return ekstrusi(np.asarray(im)/255., 1/400, .12, asal=(392, 130))
def panah(s, dari, ke, maju=1., warna_='#ff2b2b', lebar=.16, y=.34, nyala=1.2, alfa=1.):
    """Panah dari petak ke petak, tumbuh dengan maju 0..1. Untuk ancaman atau ide langkah."""
    if maju <= 0: return
    a = petak(dari, y) if isinstance(dari, str) else np.array(dari, float); b = petak(ke, y) if isinstance(ke, str) else np.array(ke, float); d = b-a; L = np.linalg.norm(d); u = d/L; e = LAJU['keluar'](min(1, maju)); uj = a+u*(L-.12)*e; r = math.degrees(math.atan2(-u[2], u[0])); kp = .72*min(1, e*3); pj = max(.01, np.linalg.norm(uj-a)-kp*.8-.2)
    h = dict(warna=warna_, nyala=warna(warna_)*nyala, kasar=.4, alfa=alfa); s.gambar(kotak(), susun(geser(a+u*(.2+pj/2)), putar('y', r), besar(pj, .06, lebar)), bahan(**h)); me, tx = _panah()
    s.gambar(me, susun(geser(uj), putar('y', r), putar('x', -90), besar(kp)), bahan(pola=4, tekstur=tx, skala=.5, warna2=warna(warna_)*.5, **h))

@lru_cache(None)
def _cakram():
    im = Image.new('L', (300, 300)); ImageDraw.Draw(im).ellipse([6, 6, 294, 294], fill=255); return ekstrusi(np.asarray(im)/255., 1/288, .16, asal=(150, 150))
def lencana(s, q, tanda, umur, besar_=.62, warna_=None, tegak=False, y=.35, geser_=(.42, 0, -.42), terang=1.):
    """Lencana mutu langkah (!!, !, ?!, ?, ??, *, #) di sudut petak. umur = detik sejak muncul."""
    if umur < 0: return
    e = LAJU['pegas'](min(1, umur/.7)); w = warna_ or MUTU[tanda]; P = (petak(q) if isinstance(q, str) else np.array(q, float))+np.array(geser_)+V(0, y, 0); me, tx = _cakram(); R = I() if tegak else putar('x', -90); M = susun(geser(P), R, putar('z', (1-e)*-80), besar(besar_*max(.001, e)))
    s.gambar(me, M, bahan(pola=4, tekstur=tx, warna=w, warna2=warna(w)*.35, nyala=warna(w)*.35*terang, skala=.3, kasar=.35, lapis=.5)); f, x, L = kata({'*': '★', '#': '#'}.get(tanda, tanda) if tanda != '*' else '!', 'tebal', .2, .02)
    s.gambar(f, susun(M, geser(0, -.27, .12), besar(.54 if len(tanda) < 2 else .5)), bahan(pola=4, tekstur=x, warna='#ffffff', warna2='#c8d0d8', nyala=V(.6, .6, .6), skala=.4, kasar=.5))
def gelombang(s, pos, umur, warna_='#8ff4ee', kuat=1., lama=.8, r=3.2):
    """Gelombang hantaman di lantai + kilat cahaya. pos petak atau titik."""
    if umur < 0 or umur > lama: return
    P = petak(pos, .06) if isinstance(pos, str) else np.array(pos, float); u = umur/lama; R = r*LAJU['keluar'](u); k = (1-u)**2*kuat
    s.gambar(_cincin(), susun(geser(P), besar(max(.01, R), 1, max(.01, R))), bahan(warna='#000000', nyala=warna(warna_)*3*k, tambah=True, bayang=False)); s.lampu(P+V(0, .9, 0), warna_, 14*k, .3)
@lru_cache(None)
def _cincin(): return putaran([(.90, 0), (.97, .01), (1., 0)], 96)
