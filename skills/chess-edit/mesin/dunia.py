"""Isi dunia: bangunan, cahaya, kain, air, dan benda cerita. Semua fungsi menerima Layar s dan boleh dipanggil tiap frame."""
import math
import numpy as np
from functools import lru_cache
from .alat import *
from .inti import bahan
from .bentuk import *
from . import bidak as B

EMAS = dict(warna='#d9a441', warna2='#6b430f', logam=1., kasar=.28)
_acak = lru_cache(None)(lambda n, benih, k: np.random.RandomState(benih).rand(n, k))

# ---------- bangunan ----------
@lru_cache(None)
def _pilar():
    P = [(0, 0), (1.5, 0), (1.5, .25), (1.35, .32), (1.4, .5), (1.15, .62), (1.0, .8), (.92, 9.0), (1.0, 9.1), (1.05, 9.25), (1.2, 9.5), (1.5, 9.7), (1.5, 10), (0, 10)]
    return putaran(np.concatenate([np.linspace(a, b, 3)[:-1] for a, b in zip(P, P[1:])]+[[P[-1]]]), 96, lambda th, y: 1-.07*(np.abs(np.sin(th*8))**.6)*((y > .85) & (y < 8.95)))
def pilar(s, titik, tinggi=9., r=.55, b=None):
    """Deret pilar beralur. titik daftar (x, z)."""
    s.gambar(_pilar(), np.array([susun(geser(x, 0, z), besar(r, tinggi/10, r)) for x, z in titik]), b or bahan(warna='#6a6d78', warna2='#4a4d57', pola=1, skala=.5, kasar=.5))
def lantai_catur(s, terang='#b9b2a6', gelap='#14141a', ukuran=60, petak_=1., cermin=.8, kasar=.2, y=0.):
    """Lantai catur luas mengilap. petak_ ukuran petak."""
    s.gambar(lantai(), susun(geser(0, y, 0), besar(ukuran, 1, ukuran)), bahan(pola=3, warna=gelap, warna2=terang, kasar=kasar, cermin=cermin, bayang=False)); s.cermin_y = y
def tembok(s, M, w, h, b=None): s.gambar(layar(), susun(M, besar(w, h, 1)), b or bahan(pola=9, warna='#3b3d47', warna2='#15161b', skala=1.3, kasar=.8))
def jendela(s, M, lebar=2.2, tinggi=6., warna_='#4f78c8', kuat=1.6, bulan_='#e8f0ff', rangka='#1a1510'):
    """Jendela lengkung bercahaya bulan."""
    s.gambar(layar(), susun(M, besar(lebar, tinggi, 1)), bahan(pola=7, warna=rangka, nyala=warna(warna_)*kuat, nyala2=warna(bulan_), skala=tinggi/lebar, bayang=False))
@lru_cache(None)
def _tirai(lipat, benih):
    r = np.random.RandomState(benih); f = r.rand(4)*6
    def fn(U, W): # U atas ke bawah
        x = W-.5; a = .055*np.sin(W*lipat*6.283+f[0]+.5*np.sin(U*3+f[1]))+.025*np.sin(W*lipat*14+f[2]); jepit = 1-.42*np.exp(-((U-.62)/.16)**2); return np.stack([x*jepit-.25*(1-jepit), 1-U, a*(.6+.6*U)], -1)
    return permukaan(fn, 40, int(lipat*22))
def tirai(s, M, lebar=2.5, tinggi=7., warna_='#5a0d14', lipat=6, benih=1):
    s.gambar(_tirai(lipat, benih), susun(M, besar(lebar, tinggi, lebar)), bahan(pola=8, warna=warna_, warna2='#c89a3c', kasar=.75, kain=1.2))

# ---------- lilin ----------
@lru_cache(None)
def _lilin(): return putaran(haluskan([(0, 0), (1, 0), (1, .02), (1, .97), (.86, 1.0), (.6, .97), (0, .95)], 2), 24)
@lru_cache(None)
def _tempat(): return putaran(haluskan([(0, 0), (.42, 0), (.44, .03), (.36, .07), (.12, .12), (.07, .22), (.10, .30), (.06, .38), (.05, .8), (.09, .86), (.05, .92), (.05, 1.4), (.10, 1.46), (.2, 1.5), (.2, 1.53), (0, 1.52)], 2), 28)
def lilin(s, titik, r=.055, warna_='#ff9a3c', kuat=1., benih=0):
    """Lilin menyala. titik daftar (x, y, z, tinggi). Cahayanya digabung jadi satu lampu di tengah deret; panggil terpisah untuk kelompok berjauhan."""
    T = np.array(titik, float); n = len(T); s.gambar(_lilin(), np.array([susun(geser(*q[:3]), besar(r, q[3], r)) for q in T]), bahan(warna='#f1dfc0', kasar=.5, tembus=.6, nyala=warna('#ff9a4a')*.10*kuat))
    m = s.kam['mata']; A = _acak(n, benih+5, 1)[:, 0]; Ms = []
    for q, a in zip(T, A): d = m-q[:3]; Ms.append(susun(geser(q[0], q[1]+q[3]-.01, q[2]), putar('y', math.degrees(math.atan2(d[0], d[2]))), besar(r*3.2, r*7.5*(1+.10*math.sin(s.t*11+a*40)), 1)))
    s.gambar(layar(), np.array(Ms), bahan(pola=10, nyala=warna('#ffb45a')*9*kuat, alfa=.99, bayang=False), np.c_[A[:, None]*0+1, np.ones((n, 3))]); c = T[:, :3].mean(0)+V(0, T[:, 3].mean()+.2, 0)
    ked = 1+.08*math.sin(s.t*9+benih)+.05*math.sin(s.t*23+benih*3); s.partikel(T[:, :3]+np.c_[0*A, T[:, 3]+r*2.5, 0*A], r*9, warna(warna_)*.16*kuat*ked); s.lampu(c, warna_, 2.2*math.sqrt(n)*kuat*ked, .15)
def kandelabra(s, x, z, tinggi=1.7, y=0., cabang=5, kuat=1., benih=0, putar_=0.):
    """Tempat lilin emas bercabang."""
    k = tinggi/1.55; s.gambar(_tempat(), susun(geser(x, y, z), besar(k)), bahan(**EMAS)); P = [(x, y+1.52*k, z, .30*k)]
    for i in range(cabang-1):
        a = 6.283*i/(cabang-1)+putar_; q = V(x+.42*k*math.cos(a), y+1.18*k, z+.42*k*math.sin(a)); s.gambar(_lengan(), susun(geser(x, y+.9*k, z), putar('y', -math.degrees(a)), besar(k)), bahan(**EMAS)); P.append((*q, .26*k))
    lilin(s, P, .042*k, kuat=kuat, benih=benih)
@lru_cache(None)
def _lengan():
    def fn(U, W): a = U*math.pi*.98; cx = .21-.21*np.cos(a); cy = -.12*np.sin(a)+.28*U; th = W*6.283; r = .017; return np.stack([cx+r*np.cos(th)*np.sin(a+.3), cy+r*np.cos(th)*np.cos(a+.3), r*np.sin(th)], -1)
    return gabung(permukaan(fn, 18, 9, True), ubah(putaran([(0, -.02), (.05, 0), (.075, .02), (0, .02)], 16), geser(.42, .26, 0)))

# ---------- kain untuk bidak ----------
def _kainmesh(fn, nu, nv, tutup, simpan={}):
    """Mesh kain yang bentuknya berubah tiap saat; indeksnya tetap supaya cepat."""
    m = permukaan(fn, nu, nv, tutup); k = (nu, nv, fn.__qualname__, fn.kunci); 
    if k not in simpan: simpan[k] = m
    else: simpan[k]['v'] = m['v']; simpan[k]['baru'] = True
    return simpan[k]
def gaun(s, M, warna_='#8a0f1c', tepi='#e0b04a', angin=.5, ekor=.75, benih=0, rinci=1., tint=None):
    """Gaun panjang berlipit untuk ratu 3D. M matriks buah ratu yang sama. ekor = panjang kain di belakang (arah +z lokal)."""
    t = s.t
    def fn(U, W): # U 0 bawah .. 1 atas; titik lebih rapat di bawah
        U = U**1.25; th = W*6.283; y = .012+U*.90; pr = np.interp(U, [0, .06, .16, .30, .46, .60, .70, .80, .90, 1], [.60, .50, .42, .345, .295, .245, .178, .172, .215, .262]); bw = np.clip(1.08-U*1.35, 0, 1)**1.1
        fz = th*8+1.1*np.sin(U*3.4+benih)+.4*np.sin(t*1.6+U*4); lip = (np.abs(np.sin(fz))**.75-.55)*.17*bw+np.sin(th*21+t*.8+U*3)*.022*bw; blk = np.clip(np.sin(th), 0, 1)**1.7; r = pr*(1+lip)+ekor*blk*np.clip((.40-U)/.40, 0, 1)**2.4*(1+.35*lip)
        ay = .03*angin*bw*np.sin(t*2.1+U*4+th); return np.stack([r*np.cos(th)+ay, y+.03*np.sin(th*2+.5)*(U > .9), r*np.sin(th)+ay*.6], -1)
    fn.kunci = ('g', benih); s.gambar(_kainmesh(fn, 48, 193, True), M, bahan(pola=8, warna=warna_, warna2=tepi, kasar=.62, kain=1.5), tint)
def jubah(s, M, warna_='#0f2f45', tepi='#d9b25a', tinggi=1.0, lebar=.36, angin=.6, buka=.32, benih=0, laju=0., tint=None):
    """Jubah terbuka di depan (+x lokal) untuk raja, gajah, atau benteng. laju 0..1 = kain tertarik ke belakang saat bergerak ke +x."""
    t = s.t
    def fn(U, W):
        th = (buka+W*(2-2*buka))*math.pi; bw = 1-U; r = np.interp(U, [0, .3, .7, .92, 1], [lebar*1.5, lebar*1.22, lebar*.86, lebar*.60, lebar*.66]); lip = np.sin(th*7+t*.8+U*2)*.08*bw+.03*np.sin(th*13+t)*bw; r = r*(1+lip); x = r*np.cos(th); z = r*np.sin(th)
        x = x-laju*bw**1.6*(.75+.18*np.sin(t*9+W*9+U*6))-.05*angin*bw*np.sin(t*2.3+th*2); y = U*tinggi*(1-.0*bw)+laju*bw**2*.22*(1+.5*np.sin(t*11+W*7)); return np.stack([x, y+.015, z+.04*angin*bw*np.sin(t*1.9+W*5)], -1)
    fn.kunci = ('j', benih); s.gambar(_kainmesh(fn, 34, 81, False), M, bahan(pola=8, warna=warna_, warna2=tepi, kasar=.65, kain=1.3), tint)

# ---------- air ----------
def air(s, y=0., warna_='#03070f', ukuran=80, gelombang=1., skala=1., cermin=.75):
    """Permukaan air gelap. Tambah riak dengan s.riak(x, z, umur, kuat)."""
    s.gambar(lantai(), susun(geser(0, y, 0), besar(ukuran, 1, ukuran)), bahan(pola=5, warna=warna_, kasar=.06, cermin=cermin, gelom=gelombang, skala=skala, bayang=False)); s.cermin_y = y

# ---------- partikel ----------
def debu(s, pusat, luas, n=160, warna_='#ffe6c0', kuat=.35, ukuran=.018, laju=.12, benih=3):
    A = _acak(n, benih, 6); L = np.array(luas, float); P = (A[:, :3]+np.c_[np.sin(s.t*laju+A[:, 3]*6)*.1, s.t*laju*(.3+A[:, 4]), np.cos(s.t*laju*.8+A[:, 5]*6)*.1])%1.; s.partikel(np.array(pusat)+(P-.5)*L, ukuran*(.5+A[:, 3]), warna(warna_)[None]*(kuat*(.3+.7*np.abs(np.sin(s.t*.9+A[:, 4]*20))))[:, None])
def bara(s, pusat, luas, n=120, warna_='#ff7a22', kuat=3., ukuran=.02, laju=1.2, benih=4):
    A = _acak(n, benih, 6); L = np.array(luas, float); y = (A[:, 1]+s.t*laju*(.25+.5*A[:, 4])/max(L[1], .1))%1.; P = np.c_[A[:, 0]-.5+.08*np.sin(s.t*2+A[:, 3]*20)+.05*np.sin(s.t*5+A[:, 5]*20), y-.5, A[:, 2]-.5+.08*np.cos(s.t*1.7+A[:, 3]*20)]; s.partikel(np.array(pusat)+P*L, ukuran*(.4+A[:, 3]), warna(warna_)[None]*(kuat*(1-y)*(.6+.4*np.sin(s.t*20+A[:, 5]*50)))[:, None])
def percik(s, pusat, umur, n=140, warna_='#ffd08a', kuat=6., laju=4.5, gaya=5., ukuran=.028, arah=(0, 1, 0), sebar=1., benih=9, lama=1.1):
    """Percikan dari satu titik. umur detik sejak hantaman."""
    if umur < 0 or umur > lama*1.6: return
    A = _acak(n, benih, 6); d = A[:, :3]-.5; d /= np.linalg.norm(d, axis=1)[:, None]; v = (np.array(arah, float)+d*sebar*1.2)*laju*(.25+A[:, 3:4]**2); P = np.array(pusat)+v*umur*(1-.25*umur)+np.c_[0*umur*A[:, 0], -.5*gaya*umur**2*np.ones(n), 0*A[:, 0]]; P[:, 1] = np.abs(P[:, 1]-.01)+.01; h = np.clip(1-umur/(lama*(.4+A[:, 4])), 0, 1)
    s.partikel(P, ukuran*(.5+A[:, 5])*h, warna(warna_)[None]*(kuat*h)[:, None])
def asap(s, pusat, umur, n=26, warna_='#8f8a86', kuat=.05, r=2.2, benih=12, lama=2.4):
    """Kepulan debu di lantai setelah hantaman."""
    if umur < 0 or umur > lama: return
    A = _acak(n, benih, 4); a = A[:, 0]*6.283; u = umur/lama; R = r*(1-(1-u)**3)*(.5+A[:, 1]*.6); s.partikel(np.array(pusat)+np.c_[R*np.cos(a), .12+.5*u*A[:, 2], R*np.sin(a)], (.35+.8*u)*(.6+A[:, 3]), warna(warna_)*kuat*(1-u)**1.5)
def hujan(s, pusat, luas, n=500, warna_='#a9c4ff', kuat=.35, laju=11., benih=6):
    A = _acak(n, benih, 4); L = np.array(luas, float); y = (A[:, 1]-s.t*laju/L[1]*(.8+.4*A[:, 3]))%1.; s.partikel(np.array(pusat)+(np.c_[A[:, 0], y, A[:, 2]]-.5)*L, .16, warna(warna_)*kuat, 1, math.pi/2)
@lru_cache(None)
def _kelopak():
    def fn(U, W): x = (W-.5)*np.sin(np.clip(U*1.15+.02, 0, 1)*math.pi)**.6*1.1; return np.stack([x, .45*(U-.4)**2+.8*x*x, U-.5], -1)
    return permukaan(fn, 9, 9)
def kelopak(s, pusat, luas, n=70, warna_='#a01024', ukuran=.09, laju=.35, benih=8, tint=1.):
    """Kelopak mawar jatuh berputar."""
    A = _acak(n, benih, 8); L = np.array(luas, float); y = (A[:, 1]-s.t*laju*(.6+.8*A[:, 3])/L[1])%1.; Ms = []
    for a, q in zip(A, y):
        p = np.array(pusat)+(V(a[0]+.05*math.sin(s.t*1.3+a[4]*20), q, a[2]+.05*math.cos(s.t+a[5]*20))-.5)*L; Ms.append(susun(geser(p), putar('y', a[4]*360+s.t*70*(a[5]-.5)), putar('x', a[6]*360+s.t*150*(a[3]-.3)), putar('z', 40*math.sin(s.t*2+a[7]*9)), besar(ukuran*(.6+.7*a[7]))))
    s.gambar(_kelopak(), np.array(Ms), bahan(warna=warna_, kasar=.55, kain=.9, bayang=False), (tint, tint, tint, 1))
def silau(s, pos, kuat=1., warna_='#bff6ff', ukuran=1.2, sudut=0.): s.partikel([pos], ukuran, warna(warna_)*kuat, 3, sudut); s.partikel([pos], ukuran*.8, warna(warna_)*kuat*.3, 0)
def jejak_cahaya(s, titik, warna_='#ffd9a0', kuat=1., ukuran=.12):
    """Ekor cahaya dari daftar titik (terbaru dulu)."""
    T = np.array(titik, float); n = len(T); k = np.linspace(1, 0, n)**1.6; s.partikel(T, ukuran*(.3+.7*k), warna(warna_)[None]*(kuat*k)[:, None])

# ---------- benda cerita ----------
@lru_cache(None)
def _bingkai_foto():
    P = haluskan([(0, 0), (0, .09), (.03, .13), (.06, .09), (.10, .08), (.16, .17), (.22, .20), (.28, .16), (.31, .10), (.35, .12), (.38, .07), (.38, 0)], 2); return P
@lru_cache(None)
def _bingkai_mesh(w, h):
    P = _bingkai_foto(); v = []
    for a, (lw, lh) in ((0, (w, h)), (90, (h, w)), (180, (w, h)), (270, (h, w))):
        n = 48; u = np.linspace(-1, 1, n)
        G = np.stack([(u[:, None]*(lw/2+P[None, :, 0])), np.repeat((-(lh/2+P[:, 0]))[None], n, 0), np.repeat(P[None, :, 1], n, 0)+.012*np.cos(u[:, None]*lw*22)*((P[None, :, 0] > .13) & (P[None, :, 0] < .27))], -1)
        m = permukaan(lambda U, W, G=G: G, n, len(P)); 
        if m['v'][:, 5].mean() < 0: m['v'][:, 3:6] *= -1
        v.append(ubah(m, putar('z', a)))
    return gabung(*v)
def bingkai_foto(s, M, w, h, isi=None, terang=1., b=None):
    """Bingkai emas berukir berpusat di M, menghadap +z. isi = array gambar uint8 (h,w,4) dari foto(...), dipakai sebagai lukisan."""
    s.gambar(_bingkai_mesh(round(w, 3), round(h, 3)), M, b or bahan(**EMAS))
    if isi is not None: s.gambar(layar(), susun(M, geser(0, -h/2, .02), besar(w, h, 1)), bahan(pola=11, tekstur=isi, warna=V(1, 1, 1)*.25, nyala=V(1, 1, 1)*.6*terang, kasar=.35, lapis=.3))
def foto(a):
    """Mengubah hasil gambar Mesin (h,w,3) menjadi tekstur untuk bingkai_foto."""
    f = (a.astype(float)/255.)**2.2; return (np.dstack([f, np.ones(f.shape[:2])])).astype('f4')
@lru_cache(None)
def _mahkota():
    b = putaran(haluskan([(.20, 0), (.235, .0), (.24, .03), (.235, .075), (.25, .09), (.27, .16), (.262, .165), (.225, .09), (.205, .07), (.20, 0)], 1), 72); q = [b]
    for i in range(9):
        a = i/9*6.283; q.append(ubah(putaran(haluskan([(0, -.06), (.055, -.05), (.042, .03), (.013, .13), (0, .14)], 2), 16), susun(geser(.258*math.cos(a), .16, .258*math.sin(a)), putar('y', -math.degrees(a)), putar('z', -12)))); q.append(ubah(bola(14), susun(geser(.285*math.cos(a), .315, .285*math.sin(a)), besar(.026))))
    return gabung(*q)
def mahkota(s, M, b=None): s.gambar(_mahkota(), M, b or bahan(warna='#e9b54a', logam=1., kasar=.18))
@lru_cache(None)
def _pedang():
    def fn(U, W): th = W*6.283; w = np.where(U < .86, .075-.02*U, (.0578)*np.clip((1-U)/.14, 0, 1)); return np.stack([w*np.cos(th), -U*2.1, .02*np.sign(np.sin(th))*np.abs(np.sin(th))**1.4*np.clip((1-U)*8, 0, 1)], -1)
    return permukaan(fn, 40, 33, True), gabung(ubah(kotak(), susun(geser(0, .03, 0), besar(.62, .06, .08))), ubah(bola(16), susun(geser(.32, .03, 0), besar(.055))), ubah(bola(16), susun(geser(-.32, .03, 0), besar(.055))), ubah(putaran([(0, 0), (.035, 0), (.045, .2), (.035, .42), (0, .42)], 20), geser(0, .05, 0)), ubah(bola(20), susun(geser(0, .53, 0), besar(.075))))
def pedang(s, M):
    """Pedang; ujungnya ke bawah (-y), pangkal di titik 0."""
    a, b = _pedang(); s.gambar(a, M, bahan(warna='#dfe6ee', logam=1., kasar=.14)); s.gambar(b, M, bahan(**EMAS))
def takhta(s, M, warna_='#5a0d14'):
    K = lambda x, y, z, a, b, c: susun(M, geser(x, y, z), besar(a, b, c)); g = bahan(**EMAS); k = bahan(warna=warna_, kasar=.7, kain=1.2)
    s.gambar(kotak(), np.array([K(-.62, 1.35, -.45, .10, 2.7, .12), K(.62, 1.35, -.45, .10, 2.7, .12), K(0, 2.66, -.45, 1.34, .10, .14), K(-.62, .42, .42, .10, .84, .10), K(.62, .42, .42, .10, .84, .10), K(-.62, .95, 0, .12, .07, .98), K(.62, .95, 0, .12, .07, .98), K(0, .52, .46, 1.3, .08, .06)]), g); s.gambar(kotak(), np.array([K(0, .56, 0, 1.16, .16, .9), K(0, 1.62, -.44, 1.14, 1.9, .10)]), k)
    s.gambar(bola(20), np.array([K(-.62, 2.78, -.45, .10, .10, .10), K(.62, 2.78, -.45, .10, .10, .10), K(0, 2.86, -.45, .15, .15, .15)]), g)
@lru_cache(None)
def _mata_rantai():
    def fn(U, W): a = U*6.283; b = W*6.283; x = .5*np.cos(a); y = .30*np.sin(a)*(1-.0*np.cos(a)); d = np.stack([np.cos(a), np.sin(a), 0*a], -1); return np.stack([x, y, 0*x], -1)+.085*(d*np.cos(b)[..., None]+np.stack([0*b, 0*b, np.sin(b)], -1))
    return permukaan(fn, 28, 11, True)
def rantai(s, a, b, kendur=.3, r=.10, b_=None):
    """Rantai besi dari titik a ke b."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a)+kendur; n = max(3, int(L/(r*.78))); Ms = []
    f = lambda u: a+(b-a)*u-V(0, kendur*4*u*(1-u), 0)
    for i in range(n):
        u = (i+.5)/n; d = f(min(1, u+.01))-f(max(0, u-.01)); d /= np.linalg.norm(d); e = np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(0, 1, 0)); e /= np.linalg.norm(e); g = np.cross(d, e); 
        if i%2: e, g = g, -e
        M = np.eye(4); M[:3, 0] = d*r; M[:3, 1] = e*r; M[:3, 2] = g*r; M[:3, 3] = f(u); Ms.append(M)
    s.gambar(_mata_rantai(), np.array(Ms), b_ or bahan(warna='#8d929c', logam=1., kasar=.35))
@lru_cache(None)
def _gelas(): return putaran(haluskan([(0, 0), (.27, 0), (.28, .015), (.10, .05), (.035, .09), (.028, .42), (.05, .47), (.17, .54), (.245, .66), (.255, .80), (.21, 1.0), (.202, 1.0), (.245, .80), (.235, .67), (.165, .555), (0, .50)], 2), 48)
def gelas(s, M, isi=.6, warna_='#7a0716'):
    s.gambar(putaran_isi(round(isi, 2)), M, bahan(warna=warna_, kasar=.05, lapis=1., nyala=warna(warna_)*.25)); s.gambar(_gelas(), M, bahan(warna='#dfe8ef', kasar=.03, lapis=1., alfa=.10))
@lru_cache(None)
def putaran_isi(f): y = .52+.42*f; return putaran([(0, .515), (.15, .56), (.228, .68), (.240, min(y, .8)), (.235, y), (0, y)], 40)
@lru_cache(None)
def _gunungan(n, benih):
    r = np.random.RandomState(benih); x = np.linspace(-1, 1, n); a = np.zeros(n)
    for f in (1.5, 3, 7, 15, 31): a += np.interp(x, np.linspace(-1, 1, int(f*4)+2), r.rand(int(f*4)+2))/f
    return a/a.max()
def kota(s, z=-30, lebar=70, n=46, warna_='#0a0c14', nyala='#ffb45a', benih=5, y=0.):
    """Siluet kota jauh dengan jendela menyala."""
    A = _acak(n, benih, 5); x = (np.arange(n)/(n-1)-.5)*lebar; h = 3+7*A[:, 0]**2; w = lebar/n*(.8+.7*A[:, 1]); s.gambar(kotak(), np.array([susun(geser(a, y+b/2, z-3*q), besar(c, b, 1)) for a, b, c, q in zip(x, h, w, A[:, 2])]), bahan(warna=warna_, kasar=.9)); r = np.random.RandomState(benih); P = []
    for a, b, c, q in zip(x, h, w, A[:, 2]):
        for _ in range(int(b*1.6)): P.append((a+(r.rand()-.5)*c*.8, y+r.rand()*b*.92, z-3*q+.55))
    s.partikel(np.array(P), .11, warna(nyala)*.9)
