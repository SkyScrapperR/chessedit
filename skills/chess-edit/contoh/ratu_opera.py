"""Contoh jadi: "Ratu Gratis". Partai Opera, Morphy, Paris 1858, langkah 16 dan 17.
Jangan menyalin adegan, kata, atau urutannya. Baca untuk melihat cara memakai mesin."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mesin import *

g = Partai(pgn='1. e4 e5 2. Nf3 d6 3. d4 Bg4 4. dxe5 Bxf3 5. Qxf3 dxe5 6. Bc4 Nf6 7. Qb3 Qe7 8. Nc3 c6 9. Bg5 b5 10. Nxb5 cxb5 11. Bxb5+ Nbd7 12. O-O-O Rd8 13. Rxd7 Rxd7 14. Rd1 Qe6 15. Bxd7+ Nxd7 16. Qb8+ Nxb8 17. Rd8#', mulai=30)
film = Film('Ratu Gratis', 28, musik=dict(bpm=120, ledakan=(6., 22.), sepi=((14., 18.), (18., 22.))), keras_lagu=.75)
RATU, KUDA_, BENTENG, RAJA_H = g.cari('b3'), g.cari('d7'), g.cari('d1'), g.cari('e8')
p2 = Papan(g, [(4.0, 4.5, 'terbang')], 'malam')                               # papan datar pembuka
p3 = Papan(g, [(-2, -1, 'luncur'), (11.6, 13.0, 'terkam'), (21.0, 22.0, 'serbu')], 'arang')      # papan 3D
film.partai = [p2, p3]
TOSCA = '#12d6cf'

def studio(s, k=1.):
    s.langit('#26304a', '#161c2c', '#05060a', k); s.lampu((-9, 26, -12), '#eaf1ff', 2300*k, 2.2, arah=(0, 0, 0), sudut=30, bayang=True); s.lampu((8, 10, 9), '#7ea2ff', 90*k); s.panel((-.5, 1, -.6), '#cfe0ff', .8*k, 6)
    s.gambar(lantai(), susun(geser(0, -.36, 0), besar(60)), bahan(warna='#10141f', kasar=.45, pola=2, warna2='#0a0d15', skala=.35))

# ---------------- 0 sampai 6: papan datar, teka-teki ----------------
@film.adegan(0, 6)
def teka_teki(s, t, u):
    gl = antara(t, 1.9, 2.5)*(1-antara(t, 4.35, 4.6)); studio(s, 1-.8*gl)
    if gl > .02: q = petak('b3', 7); s.lampu(q+V(.6, 0, 1.5), '#ffffff', 60*gl, .2, arah=petak('b3'), sudut=9, lembut=.5)
    bg = antara(t, 4.95, 6.05, 'lurus')*.95
    atur = lambda i, t: dict(angkat=.25*denyut(t, [2.5, 3.0, 3.5], .12), miring=7*math.sin(t*26)*antara(t, 3.5, 4.0)*(t < 4), kali=1.15) if i == RATU and t < 4 else None
    if 2.95 < t < 6: p2.jejak(s, 0, antara(t, 3.0, 3.9, 'lurus') if t < 4.5 else 1, TOSCA, .9*(1-antara(t, 4.9, 5.2)), .8)
    if t >= 4.5: s.sorot_petak('b8', TOSCA, 1.); 
    p2.gambar(s, bangun=bg, gelap=.82*gl, terang=(RATU,), atur=atur)
    lencana(s, 'b8', '!!', t-4.62, besar_=.8*(1-antara(t, 5.3, 5.5)) if t < 5.5 else .001); gelombang(s, 'b8', t-4.5, TOSCA, 1.6); percik(s, petak('b8', .3), t-4.5, 160, '#9ffcf4', 5, 7, ukuran=.07)
    M = lambda z: susun(geser(0, -.30, z), putar('x', -90)); k = (1-gl)*(1-antara(t, 2.0, 2.35))
    if t < 2.4:
        tulis(s, 'Putih jalan', M(-6.1), .6, 'gading', 'ramping', isi=antara(t, .3, .65), tebal=.2, terang=max(.05, k)); tulis(s, 'Mat dalam 2', M(6.6), .78, 'gading', 'roman', isi=antara(t, .4, .8), tebal=.2, terang=max(.05, k))
    # kamera
    f = kunci(t, (0, 11), (.14, 11.6, 'masuk'), (.68, 34.5, 'keluar5'), (1.9, 31.5, 'lurus'), (3.9, 17), (4.35, 25, 'halus'), (4.5, 22, 'masuk'), (5.2, 15), (5.95, 7, 'masuk'))
    c = kunci(t, (0, V(-2.1, 0, 1.0)), (.14, V(-2.1, 0, .95)), (.68, V(0, 0, .2), 'keluar5'), (1.9, V(0, 0, .3)), (3.9, V(-1.6, 0, .3)), (4.35, V(-1.0, 0, -.6)), (4.5, V(-1.4, 0, -1.6)), (5.2, petak('b8')+V(.3, 0, .3)), (5.95, petak('b8')+V(0, .8, 0), 'masuk'))
    ml = kunci(t, (0, 24), (.14, 22, 'masuk'), (.7, -7, 'keluar5'), (1.9, 5, 'lurus'), (3.9, -9), (4.5, 6), (5.2, -4), (5.95, 0)); r = kunci(t, (0, 0), (5.2, 0), (5.95, 72, 'masuk')); a = math.radians(r); d = f*(1-.03*denyut(t, [1., 1.5], .12)-.05*denyut(t, [2.5, 3.0, 3.5], .14))
    s.kamera(c+V(0, d*math.cos(a), d*math.sin(a)+.001)+goyang(t, .06), c, 30, ml)
    s.efek(mekar=.7, garis=.9*denyut(t, [4.5], .25), garis_warna='#35e0d8', ca=.0016+.012*denyut(t, [4.5], .12), pajan=1.05, vinyet=.5, sabet=.5*antara(t, 5.6, 6, 'masuk5'), sabet_arah=(0, 1), bayang_w='#04060c')
film.getar(4.5, .22, .14); film.kilat(4.5, '#8ffcf4', .55, .07); film.kilat(6.0, '#fff0d8', 1.0, .10)

# ---------------- 6 sampai 11: aula, ratu berjalan ke tempat yang ia tahu ----------------
def aula(s, t, k=1.):
    s.langit('#141c33', '#1a1626', '#040305', .7*k); s.panel((0, .5, -1), '#6f97e8', 1.2*k, 9); s.panel((-1, .6, .4), '#ffb070', .6*k, 7)
    s.lampu((9, 18, -13), '#8fb2ff', 900*k, .4, arah=(-1.2, 0, 1), sudut=20, lembut=.5, bayang=True)
    lantai_catur(s, '#a79c90', '#101015', 60, cermin=.85, kasar=.16); s.kabut('#070b18', .015, .8)
    pilar(s, [(x*q, z) for x in (-1, 1) for q in (5.2,) for z in (-13, -8, -3, 2, 7)], 9.5, .5)
    tembok(s, geser(0, 0, -16.2), 30, 14)
    for x in (-3.3, 0, 3.3): jendela(s, geser(x, 1.5, -16), 2.5, 8.2, '#3f66b4', .85*k, bulan_='#000000')
    for x in (-1.65, 1.65, -5.2, 5.2): tirai(s, geser(x, 0, -15.5), 1.7, 10, '#5e0c16', 5, benih=int(x*10)+60)
    for i, (x, z) in enumerate(((-3.3, -6.5), (3.4, -7), (-3.6, -.5))): kandelabra(s, x, z, 2.1, benih=i+1, kuat=1.1*k)
    P = [(x, z) for x in (-2.35, 2.35) for z in (-10, -8, -6, -4, -2, 0, 2)]; s.gambar(bidak3d('p'), np.array([susun(geser(x, 0, z), besar(1.1)) for x, z in P]), bahan(**EBONI))
    s.gambar(bidak3d('k'), susun(geser(0, .0, -12.4), besar(1.5)), bahan(**EBONI)); s.gambar(bidak3d('b'), np.array([susun(geser(x, 0, -12), besar(1.3)) for x in (-1.5, 1.5)]), bahan(**EBONI))
    debu(s, (0, 2.5, -3), (9, 5, 18), 220, '#ffd9a8', .5, .014)
def sang_ratu(s, x, z, py=0., laju=1., **k):
    M = susun(geser(x, .03*abs(math.sin(s.t*3.1))*laju, z), putar('y', py), putar('x', -2.5*laju), putar('z', 1.6*math.sin(s.t*3.1)*laju), besar(1, 1.22, 1)); s.gambar(bidak.ratu_polos(), M, bahan(**{**GADING, 'skala': 1.})); s.gambar(bidak.mata_pejam(), M, bahan(**{**dunia.EMAS, 'warna': '#7a4a16'}))
    gaun(s, M, '#6d0a16', ekor=1.0, **k); mahkota(s, susun(M, geser(0, 1.38, 0), besar(1.04, .86, 1.04)), bahan(warna='#eeb04a', logam=1., kasar=.2)); return M
@film.adegan(6, 9)
def aula_jauh(s, t, u):
    aula(s, t); z = 1.6-1.25*(t-6); sang_ratu(s, 0, z); s.lampu((-2.4, 3.0, z+1.6), '#ffc795', 13, .3)
    tulis(s, 'dia tahu', susun(geser(0, 2.72, z-1.2), putar('x', 4)), .85, 'emas', 'indah', isi=antara(t, 6.5, 7.35, 'lurus'), tebal=.08, nyala=warna('#ffb24d')*1.1)
    m = lengkung(t, (6, V(-.5, .30, z+2.2)), (6.8, V(-1.1, .75, z+4.6)), (9, V(1.25, 1.35, z+4.3))); q = lengkung(t, (6, V(0, 1.1, z-2)), (6.8, V(.05, 1.75, z-1.5)), (9, V(0, 1.75, z-1)))
    s.kamera(m+goyang(t, .03), q, kunci(t, (6, 66), (6.9, 50, 'keluar')), kunci(t, (6, 12), (7, -3, 'keluar'), (9, 3)), fokus=(0, 1.2, z), buka=.018); s.efek(mekar=.8, garis=.2, garis_warna='#ff9a50', pajan=1.35, kontras=.5, bayang_w='#03050c', sabet=.4*(1-antara(t, 6, 6.35, 'keluar')), sabet_arah=(0, 1))
@film.adegan(9, 11.2)
def wajah_ratu(s, t, u):
    aula(s, t, .9); z = -5.2-.35*(t-9); kandelabra(s, 1.5, z+2.6, 1.9, benih=7, kuat=1.2); kandelabra(s, -1.35, z+3.6, 2.0, benih=8, kuat=1.2)
    for x in (-3.3, 0, 3.3): jendela(s, geser(x, 1., 9), 2.5, 8.2, '#3f66b4', .8, bulan_='#000000')
    sang_ratu(s, 0, z, 0, .5); s.lampu((1.9, 2.4, z-1.3), '#ffb377', 8, .3); s.lampu((-1.9, 2.0, z+.6), '#6f95ff', 13, .3)
    tulis(s, 'HARGANYA', susun(geser(.0, .60, z-.50), putar('y', 180), putar('x', -10)), .105, 'emas', 'ukir', isi=antara(t, 9.35, 9.9, 'lurus'), tebal=.14, nyala=warna('#ffb24d')*.35, lengkung_=-20)
    m = lengkung(t, (9, V(1.25, 1.0, z-2.4)), (11.2, V(-.55, 1.18, z-3.0))); s.kamera(m+goyang(t, .02), V(-.02, 1.12, z), 42, kunci(t, (9, -9), (11.2, 5)), fokus=(0, 1., z-.4), buka=.035); s.efek(mekar=.8, garis=.12, garis_warna='#ff9a50', pajan=1.3, kontras=.5, bayang_w='#03050c')
film.sabet(9, (1, 0), .3)

# ---------------- 11.2 sampai 14.4: kuda menerkam, ratu pecah ----------------
def ruang_papan(s, warna_utama='#ffd3a8', kuat=1., rim='#ff2a1c', rimk=1., kabut_='#0a0506'):
    s.langit('#0b090c', rim if rim != '#ff2a1c' else '#3a0a08', '#020202', .16); s.lampu((-4.5, 9, -1), warna_utama, 190*kuat, .5, arah=(.3, 0, -.6), sudut=34, bayang=True); s.lampu((7.5, 5.5, -8.5), rim, 85*rimk, .4, arah=(-1, .5, -3), sudut=40); s.lampu((-8, 4.5, -8.5), rim, 60*rimk, .4, arah=(-1, .5, -3), sudut=40); s.panel((.4, .5, -1), rim, 1.4*rimk, 12); s.panel((-1, .8, .6), warna_utama, .9*kuat, 8); s.kabut(kabut_, .02, .5)
    s.gambar(lantai(), susun(geser(0, -.36, 0), besar(60)), bahan(warna='#0b0a0c', kasar=.35))
PC = 12.88
def jam_pecah(t): u = t-PC; return .11*(1-math.exp(-u*14))+u*.30 if u > 0 else -1
@film.adegan(11.2, 14.4)
def terkam(s, t, u):
    ruang_papan(s); s.sorot_petak('b8', '#ff2a1c', .75*antara(t, 12.6, 13)*(1-.5*antara(t, 13.2, 14.4))); p3.gambar(s, kecuali=(RATU,) if t >= PC else (), atur=lambda i, t: dict(putar=8*math.sin(t*30)*antara(t, 11.3, 11.6)*(t < 11.6)) if i == KUDA_ and t < 13 else None)
    B8 = petak('b8')
    if t < PC: mahkota(s, susun(geser(B8+V(0, 1.38, 0)), besar(1.04, .9, 1.04)), bahan(warna='#eeb04a', logam=1., kasar=.2))
    else:
        w = jam_pecah(t); s.t, a = 13+w, s.t; p3.pecah(s, RATU, 13, 'b8', (-1.1, .2, 1.6), 1.7, 90, gaya=2.6); percik(s, B8+V(0, .8, 0), w, 220, '#ffcf9a', 7, 4.2, ukuran=.035, lama=1.4); s.t = a
        mahkota(s, susun(geser(B8+V(-.10-.5*w, 1.5+2.0*w-1.3*w*w, .2+2.7*w)), putar('x', -260*w), putar('z', 90*w), besar(1.0)), bahan(warna='#eeb04a', logam=1., kasar=.2)); gelombang(s, 'b8', (t-13)*.8, '#ff5a3c', 1.1, r=2.4)
    m = lengkung(t, (11.2, V(-1.7, 1.15, 2.1)), (12.0, V(-3.0, .6, .5)), (13.0, V(-3.3, .7, -.95)), (14.4, V(-1.3, 1.25, -.75))); q = kunci(t, (11.2, V(-1.55, .95, -3.)), (11.9, V(-1.45, 1.35, -3.)), (12.5, V(-2.2, 1.9, -3.3)), (13., V(-2.5, .95, -3.4)), (14.4, V(-2.5, 1.0, -3.1)))
    s.kamera(m+goyang(t, .02), q, kunci(t, (11.2, 58), (12.4, 62), (13, 54, 'masuk'), (14.4, 56)), kunci(t, (11.2, 6), (13, -10), (14.4, -3)), fokus=B8+V(0, 1, .2) if t > 12.3 else V(-1.5, 1, -2.9), buka=.012); s.efek(mekar=.75, garis=.6*denyut(t, [13.], .25), garis_warna='#ff5030', pajan=1.55, kontras=.55, bayang_w='#0a0203', ca=.0018+.012*denyut(t, [13.], .15))
film.getar(13., .16, .12); film.kilat(13., '#ff6a4a', .5, .06); film.sabet(11.2, (0, 1), .3)

# ---------------- 14.4 sampai 18: mahkota jatuh ke air ----------------
@film.adegan(14.4, 18)
def air_hitam(s, t, u):
    s.langit('#02040b', '#0a1530', '#010204'); s.bintang = .7; s.awan = .5; s.bulan((.10, .30, -1), 4.2, '#d5e4ff', 1.05); s.panel((.10, .30, -1), '#bcd3ff', 3.2, 90); s.panel((-.8, .7, .8), '#ffb070', 2.2, 7); s.panel((.9, .4, .5), '#ff9050', 1.2, 10); s.lampu((2.5, 9, -14), '#a9c6ff', 420, .5, arah=(0, 0, 0), sudut=16); s.lampu((-2.5, 2.2, 2.5), '#ff9f6a', 26*antara(t, 14.4, 15), .3); air(s, 0, '#02050c', 90, .55, 1.); s.kabut('#050b1a', .012)
    T = 15.0; y = kunci(t, (14.4, 4.2), (T, .1, 'masuk')) if t < T else .06+.05*math.sin((t-T)*5)*math.exp(-(t-T)*1.2)-.10*antara(t, 16, 18); r = max(0, T-t)
    mahkota(s, susun(geser(0, y, 0), putar('x', r*420+7*math.sin(t*1.7)), putar('z', r*160-9+4*math.sin(t*1.2)), putar('y', t*14), besar(1.5)), bahan(warna='#eeb04a', logam=1., kasar=.18))
    for i, (a, k) in enumerate(((T, 1.3), (T+.45, .7), (16.5, .5), (17.3, .35))): s.riak(0, 0, t-a, k)
    percik(s, (0, .1, 0), t-T, 200, '#cfe2ff', 2.4, 5.5, ukuran=.035, lama=1.0); kelopak(s, (0, 2.2, -1), (6, 5, 7), 60, '#8d0d1d', .10, .5)
    tulis(s, 'demi', susun(geser(-.2, 1.12, -4.5)), .82, 'neon', 'indah', isi=antara(t, 15.4, 15.95, 'lurus'), tebal=.08, nyala=warna('#cfe0ff')*.8); tulis(s, 'RAJANYA', susun(geser(0, .10-1.1*(1-antara(t, 16.25, 16.75, 'keluar')), -4.5)), None, 'perak', 'ukir', isi=1.01 if t > 16.25 else 0, tebal=.2, lebar=3.3, nyala=warna('#b9ccf0')*.28)
    m = lengkung(t, (14.4, V(.3, 5.6, 2.6)), (15.1, V(.5, 3.4, 4.0)), (16.2, V(-.5, 2.0, 4.6)), (18, V(.4, 1.6, 4.0))); q = lengkung(t, (14.4, V(0, 1.6, 0)), (15.1, V(0, .3, 0)), (16.2, V(0, .95, -2)), (18, V(0, 1.0, -2)))
    s.kamera(m+goyang(t, .03, .4), q, kunci(t, (14.4, 58), (16.2, 46)), kunci(t, (14.4, -14), (16, 3), (18, -2)), fokus=kunci(t, (15.5, V(0, .2, 0)), (16.4, V(0, .4, -3.6))), buka=.012); s.efek(mekar=.9, garis=.18, garis_warna='#7fa8ff', pajan=1.25, kontras=.45, bayang_w='#01040c')
film.sabet(14.4, (0, 1), .35)

# ---------------- 18 sampai 22: raja sendirian, jalur terbuka ----------------
def gelap_total(s, k=1.):
    s.langit('#0a0c12', '#07080c', '#010101', .5); s.lampu(petak('e8', 7.5), '#ffe3bd', 240*k, .2, arah=petak('e8'), sudut=12, lembut=.6, bayang=True); s.panel((0, 1, -.3), '#5f7fc0', .5, 5); s.lampu(petak('d1', 2.8)+V(-1.5, 0, 2.6), '#9fc4ff', 40, .3); s.lampu(petak('e8', 2.4)+V(2.6, 0, -2.6), '#ffb070', 60*k, .3, arah=petak('e8', 1), sudut=30); s.lampu(petak('e8', 2.2)+V(-2.8, 0, -2.2), '#7fb0ff', 60*k, .3, arah=petak('e8', 1), sudut=30); s.panel((.5, .25, 1), '#8fb4ff', 1.6, 26); s.panel((-1, .15, -.75), '#8fb4ff', 3.2, 9); s.panel((1, .15, -.75), '#ffb070', 3.0, 9); s.kabut('#04050a', .03, .55); s.gambar(lantai(), susun(geser(0, -.36, 0), besar(60)), bahan(warna='#060608', kasar=.4))
@film.adegan(18, 21)
def raja_sendiri(s, t, u):
    gelap_total(s); K = ['d%d' % i for i in range(2, 9)]
    for i, q in enumerate(K): a = 19.5+i*.2; s.sorot_petak(q, '#ffc46a', .55*antara(t, a, a+.12)*(1+.6*denyut(t, [a], .15)))
    p3.gambar(s, gelap=.55, terang=(RAJA_H, BENTENG), atur=lambda i, t: dict(putar=6*math.sin(t*9)*antara(t, 19.5, 21)*.35, bahan=dict(retak=.55*antara(t, 19.6, 21), tembus=5., nyala2=warna('#ff8a2a')*2.2)) if i == RAJA_H else None)
    tulis(s, 'jalurnya', susun(geser(-2.5, .012, -1.35), putar('x', -90)), .74, 'emas', 'indah', isi=antara(t, 19.4, 19.75, 'lurus'), tebal=.03, nyala=warna('#ffb24d')*.7); tulis(s, 'TERBUKA', susun(geser(-2.45, .012, -.35), putar('x', -90)), .50, 'emas', 'ukir', isi=antara(t, 19.75, 20.05, 'lurus'), tebal=.05, nyala=warna('#ffb24d')*.5)
    E8 = petak('e8'); m = lengkung(t, (18, E8+V(-1.0, 1.75, 1.5)), (18.95, E8+V(-.3, 2.0, 2.9)), (19.65, V(-2.1, 6.6, 6.0)), (21, V(-1.9, 5.6, 7.3))); q = lengkung(t, (18, E8+V(0, 1.55, 0)), (18.95, E8+V(0, 1.2, 0)), (19.65, V(-1.6, .2, -1.1)), (21, V(-1.55, .3, -.7)))
    s.kamera(m+goyang(t, .02), q, kunci(t, (18, 34), (19.7, 52)), kunci(t, (18, -8), (19.5, 5), (21, -3)), fokus=kunci(t, (18, 2.1), (19, 3.2), (19.7, 8.5)), buka=.02*(1-antara(t, 19, 19.7))+.004); s.efek(mekar=.8, pajan=1.4, kontras=.5, bayang_w='#020308', vinyet=.6, garis=.12, garis_warna='#ffb060')
@film.adegan(21, 22)
def serbu(s, t, u):
    gelap_total(s)
    for i in range(1, 9): s.sorot_petak('d%d' % i, '#ffc46a', .6)
    p3.gambar(s, gelap=.35, terang=(RAJA_H, BENTENG), atur=lambda i, t: dict(bahan=dict(retak=.55, tembus=5., nyala2=warna('#ff8a2a')*2.2)) if i == RAJA_H else None); b = p3.keadaan(t)[BENTENG][0]; bara(s, b+V(0, .5, 1.2), (.9, 1.2, 2.6), 160, '#ffb05a', 5*antara(t, 21.3, 21.6), .035, 2.)
    jejak_cahaya(s, [b+V(math.sin(i)*.12, .08+.05*(i % 5), .3+i*.16) for i in range(22)], '#ffb45a', 1.6*antara(t, 21.3, 21.6), .2)
    m = b+kunci(t, (21, V(.75, .7, 2.9)), (21.3, V(.6, .5, 2.5)), (21.8, V(.45, .8, 2.3)), (22, V(.35, 1.1, 2.2))); s.kamera(m+goyang(t, .03, 3), b+V(.12, .75, -1.), kunci(t, (21, 50), (21.35, 52), (21.95, 82, 'masuk')), kunci(t, (21, -5), (22, 9)), fokus=b+V(0, .8, 0), buka=.012); s.efek(mekar=.9, pajan=1.4, kontras=.5, garis=.3, garis_warna='#ffb060', bayang_w='#020308')
film.sabet(21., (1, 0), .25); film.sabet(22., (0, 1), .2, .12)

# ---------------- 22 sampai 24.8: mat ----------------
@film.adegan(22, 24.8)
def mat(s, t, u):
    ruang_papan(s, '#ffdcae', .8-.38*antara(t, 23.3, 23.8), '#ff8a3a', .9, '#050302'); w = t-22; D8 = petak('d8'); s.sorot_petak('d8', '#ffc46a', .8)
    for i, q in enumerate(('e7', 'f6', 'g5')): s.sorot_petak(q, '#ffc46a', .6*antara(t, 23.7+.12*i, 23.9+.12*i))
    jt = antara(t, 22.75, 23.45, 'masuk'); pt = .06*math.sin((t-23.45)*22)*math.exp(-(t-23.45)*6) if t > 23.45 else 0
    p3.gambar(s, atur=lambda i, t: dict(miring=-(90*(jt-pt)+3*math.sin(t*40)*(t < 22.75)), geser=(.55*jt, .33*jt, .25*jt), bahan=dict(retak=.75, tembus=5., nyala2=warna('#ff8a2a')*(3.2-1.8*antara(t, 23.4, 24.6)))) if i == RAJA_H else None)
    gelombang(s, 'd8', w, '#ffc46a', 1.6); percik(s, D8+V(0, .1, 0), w, 260, '#ffca80', 7, 6, ukuran=.045); asap(s, D8, w, 30, '#b9a08a', .05, 3.); asap(s, petak('f8'), t-23.45, 18, '#b9a08a', .05, 1.6); bara(s, (0, 2, -4), (9, 6, 6), 140, '#ff9a3a', 2.5, .02)
    tulis(s, 'SKAKMAT', susun(geser(-1.72, .014, .35), putar('x', -90)), None, 'bara', 'ukir', isi=antara(t, 23.3, 23.75, 'lurus'), tebal=.05, lebar=3.6, nyala=warna('#ff8a30')*(1.0+1.2*denyut(t, [23.75, 24.25], .2)))
    m = lengkung(t, (22, V(-1.7, 1.2, -.6)), (22.5, V(-1.7, .9, .2)), (23.25, V(-1.0, 1.7, 1.6)), (23.8, V(-1.75, 7.2, 5.0)), (24.8, V(-1.3, 7.9, 4.5))); q = lengkung(t, (22, V(-.4, .9, -3.6)), (22.5, V(-.05, .9, -3.6)), (23.25, V(.1, .5, -3.4)), (23.8, V(-1.25, 0, -1.15)), (24.8, V(-1.05, 0, -1.1)))
    s.kamera(m+goyang(t, .02), q, kunci(t, (22, 70), (22.6, 56, 'keluar'), (23.8, 54)), kunci(t, (22, 14), (22.6, -4, 'keluar'), (23.8, 6), (24.8, -4)), fokus=kunci(t, (22, 3.4), (23.2, 5.), (23.8, 8.2)), buka=.010*(1-antara(t, 23.2, 23.7))); s.efek(mekar=.75, garis=.9*denyut(t, [22.], .3)+.1, garis_warna='#ffb060', pajan=1.4, kontras=.5, bayang_w='#050203', ca=.0018+.014*denyut(t, [22.], .15))
film.kilat(22., '#ffe0b0', 1., .08); film.getar(22., .26, .16); film.getar(23.45, .06, .1)

# ---------------- 24.8 sampai 28: lukisan yang isinya detik pertama, jadi video berputar tanpa putus ----------------
LUKISAN = {}
film.siapkan.append(lambda m: LUKISAN.update(isi=foto(m.gambar(film.isi, 0., 24))))
@film.adegan(24.8, 28)
def lukisan(s, t, u):
    s.langit('#120d10', '#0c0809', '#020101', .6); W, H = 2.25, 4.; Y = 3.1; s.gambar(layar(), susun(geser(0, 0, -.12), besar(26, 12, 1)), bahan(pola=8, warna='#2a0a10', warna2='#2a0a10', kasar=.8, kain=.6)); s.gambar(kotak(), susun(geser(0, .42, .12), besar(3.6, .10, .75)), bahan(warna='#2a1710', warna2='#120a07', pola=2, skala=.8, kasar=.3, lapis=.7))
    mahkota(s, susun(geser(.0, .47, .28), putar('z', -7), putar('y', 20), besar(.95)), bahan(warna='#eeb04a', logam=1., kasar=.2)); lilin(s, [(-1.45, .47, .25, .55), (-1.2, .47, .38, .32)], .06, benih=2, kuat=.5); lilin(s, [(1.4, .47, .25, .46), (1.17, .47, .36, .62)], .06, benih=3, kuat=.5)
    bingkai_foto(s, geser(0, Y, 0), W, H, LUKISAN.get('isi'), terang=kunci(t, (24.8, .55), (27, .62), (28, 1.35))); s.lampu((0, 6.8, 3.2), '#ffd9a4', 46, .3, arah=(0, 2.6, 0), sudut=36, bayang=True); s.panel((0, .6, 1), '#ffca8a', .8, 8)
    s.gambar(kotak(), susun(geser(0, .245, .5), besar(2.0, .27, .03)), bahan(**{**dunia.EMAS, 'kasar': .4})); tulis(s, 'Morphy, Paris 1858', geser(0, .185, .525), None, 'hitam', 'ramping', isi=1.01, tebal=.04, lebar=1.8)
    kelopak(s, (0, 3, 1.4), (4, 6, 1.6), 26, '#8d0d1d', .07, .5); debu(s, (0, 3, 1.5), (5, 6, 2.5), 90, '#ffd9a8', .4, .01)
    fv = 40; dz = (H/2)/math.tan(math.radians(fv/2))+.02; m = lengkung(t, (24.8, V(-1.1, 1.4, 5.8)), (26.5, V(.35, 1.8, 7.5)), (27.1, V(.15, 2.5, 7.8)), (28, V(0, Y, dz))); q = lengkung(t, (24.8, V(0, 1.3, 0)), (26.5, V(0, 2.0, 0)), (27.1, V(0, 2.65, 0)), (28, V(0, Y, 0)))
    s.kamera(m+goyang(t, .015)*(1-antara(t, 27, 28)), q, fv, kunci(t, (24.8, -9), (26.3, 2), (28, 0)), fokus=(0, Y, 0), buka=.012*(1-antara(t, 26, 27))); k = antara(t, 27.4, 28); s.efek(mekar=.45*(1-k), pajan=1.35-.35*k, vinyet=.5*(1-k), kontras=.4*(1-k), jenuh=1.05, ao=.5*(1-k))
film.sabet(24.8, (-1, 0), .3)

# ---------------- bunyi ----------------
for a, b, c, *d in ((.0, 'desing', .5, .6), (.5, 'ketuk', .5), (1.0, 'ketuk', .45), (2.0, 'dentum', .45), (4.5, 'hantam', 1.), (4.52, 'lonceng', .35), (6.0, 'dentum', .9), (8.75, 'desing', .4, .5), (11.0, 'desing', .5, .5), (13.0, 'hantam', .95), (12.88, 'kaca', .8), (15.0, 'air', .9), (15.0, 'dentum', .5), (16.5, 'lonceng', .35), (20.9, 'desing', .5, .4), (22.0, 'hantam', 1.), (22.0, 'dentum', .9), (22.02, 'kaca', .35), (23.45, 'jatuh', .8), (24.6, 'desing', .4, .5), (26.0, 'lonceng', .3), (27.4, 'desing', .45, .7)): film.bunyi(a, b, c, **(dict(lama=d[0]) if d else {}))
for i in range(5): film.bunyi(3.0+i*.18, 'detak', .5)
for i in range(4): film.bunyi(2.0+i*.5, 'jantung', .5); film.bunyi(18.0+i*.75, 'jantung', .8)
for i in range(7): film.bunyi(19.5+i*.2, 'ketuk', .35+.05*i)
film.bunyi(4.0, 'desing', .6, lama=.5); film.bunyi(5.0, 'naik', .5, lama=1.); film.bunyi(20.0, 'naik', .7, lama=2.); film.bunyi(11.6, 'geser', .5, lama=.8)
film.halus(.13, .45, 3); film.halus(4.3, 4.6, 2); film.halus(11.2, 11.4, 2); film.halus(21.8, 22.2, 2)
