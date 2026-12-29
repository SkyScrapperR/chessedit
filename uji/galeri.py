"""Galeri bahan: satu gambar per benda, untuk memastikan semua fungsi dunia berjalan. python buat.py lembar ../../uji/galeri.py --jarak 1 --kolom 6 --lebar 240"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'))
from mesin import *
film = Film('Galeri', 12); g = Partai(pgn='1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5', mulai=5)
P = [Papan(g, [(5.2, 6, 'serbu')], w) for w in ('senja', 'hutan', 'ungu', 'arang')]
def dasar(s, k=1.):
    s.langit('#1a2338', '#141826', '#050508'); s.lampu((-4, 8, 5), '#ffe2c0', 190*k, .4, arah=(0, 0, 0), sudut=34, bayang=True); s.panel((-1, .15, -.75), '#8fb4ff', 3, 9); s.panel((1, .15, -.75), '#ffb070', 3, 9); s.panel((0, .6, 1), '#ffffff', .8, 8); s.kabut('#0a0e18', .02, .5); s.efek(pajan=1.3)
def lihat_(s, f=36, y=1.): s.kamera((1.2, y+.9, 6.5), (0, y, 0), f)
def _(i):
    def d(fn): film.adegan(i, i+1)(fn); return fn
    return d
@_(0)
def a(s, t, u): dasar(s); lantai_catur(s); takhta(s, I()); s.gambar(bidak3d('k'), geser(0, .64, .1), bahan(**EBONI)); lihat_(s, 40, 1.4)
@_(1)
def b(s, t, u): dasar(s); lantai_catur(s); s.gambar(bidak3d('b'), putar('y', -70), bahan(**GADING)); jubah(s, putar('y', -70), '#0f2f45', laju=.6); lihat_(s, 26, .8)
@_(2)
def c(s, t, u): dasar(s); lantai_catur(s); s.gambar(bidak3d('k'), None, bahan(**EBONI)); pedang(s, susun(geser(.9, 2.3, .3), putar('z', -12))); rantai(s, (-1.4, 2.2, .3), (1.4, 1.5, .5), .4, .13); lihat_(s, 36, 1.2)
@_(3)
def d(s, t, u): dasar(s); lantai_catur(s); gelas(s, besar(1.6)); lihat_(s, 24, .8)
@_(4)
def e(s, t, u): dasar(s, .3); air(s); kota(s); s.bulan((.2, .25, -1)); hujan(s, (0, 3, 0), (10, 8, 10)); s.awan = .8; silau(s, (0, 2, -3), 2); tulis(s, 'GOTIK', geser(0, .1, -2), .9, 'batu', 'gotik'); lihat_(s, 45, 1.)
@_(5)
def f(s, t, u): dasar(s); P[0].gambar(s, 0); panah(s, 'g4', 'd1', u*2); panah(s, 'd4', 'f3', 1, '#ffb02b'); lencana(s, 'e5', '?!', .8); lencana(s, 'd4', '??', .8); s.kamera((0, 30, .01), (0, 0, 0), 30, 5)
@_(6)
def h(s, t, u): dasar(s); P[1].gambar(s, .55); s.kamera((0, 14, 12), (0, 0, 0), 40)
@_(7)
def i(s, t, u): dasar(s); P[2].gambar(s, 1); s.kamera((3, 5, 11), (0, 0, 0), 44)
@_(8)
def j(s, t, u): dasar(s); lantai_catur(s); [tulis(s, q.upper(), geser(0, 3.2-.62*n, 0), .42, q, 'tebal') for n, q in enumerate(('emas', 'perak', 'gading', 'merah', 'neon', 'bara'))]; lihat_(s, 40, 1.8)
@_(9)
def k(s, t, u): dasar(s); tembok(s, geser(0, 0, -2), 8, 8); lantai_catur(s); pilar(s, [(-1.6, -1), (1.6, -1)], 5, .3); lilin(s, [(0, 0, 0, .6), (.3, 0, .2, .4)]); lihat_(s, 46, 1.6)
@_(10)
def l(s, t, u): dasar(s); lantai_catur(s); s.gambar(bidak3d('q'), None, bahan(**{**EBONI, 'retak': .8, 'tembus': 5., 'nyala2': warna('#ff8a2a')*2.5})); lihat_(s, 30, .9)
@_(11)
def m(s, t, u): dasar(s); lantai_catur(s); [s.gambar(bidak3d(q), geser(n % 3-1, 0, n//3*1.6-1), bahan(**(GADING if n % 2 else EBONI))) for n, q in enumerate('rnbqkp')]; s.efek(pajan=1.3, tinta=.45); lihat_(s, 36, .9)
