"""The pawn who said no. Satu pion bersyal merah ditawari mahkota, memilih jadi kuda, lalu gugur untuk timnya.
Partai: jebakan Lasker di Albin Countergambit, 6...exf2+ 7.Ke2 fxg1=N+ 8.Rxg1 Bg4+.
Contoh ini menunjukkan cara memakai mesin. Jangan menyalin dunia, kata, atau urutannya."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mesin import *

film = Film('The pawn who said no', 34.95, fps=24, bahasa='en', musik=dict(bpm=127.3, ledakan=(4.587, 19.98), sepi=((19., 19.9),)))
film.partai('1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+ 8. Rxg1 Bg4+')
film.kamus = dict(
    en=dict(cuma='just a', pion='PAWN', barisan='born to', maju='MARCH', petak='ONE SQUARE', sekali='at a time', mundur='no way', balik='BACK', skak='CHECK', mahkota='THE CROWN', jadi='be a', ratu='QUEEN?', tidak='NO.', garpu='KING or QUEEN?', kenapa='why not', tanya='A QUEEN?'),
    id=dict(cuma='cuma', pion='PION', barisan='lahir untuk', maju='MAJU', petak='SATU PETAK', sekali='tiap langkah', mundur='tak ada', balik='MUNDUR', skak='SKAK', mahkota='MAHKOTA', jadi='jadi', ratu='RATU?', tidak='TIDAK', garpu='RAJA atau RATU?', kenapa='kenapa bukan', tanya='RATU?'))
HEN = 19.98
LANGKAH = 'd4 d5 c4 e5 dxe5 d4 e3 Bb4+ Bd2 dxe3 Bxb4 exf2+ Ke2 fxg1=N+ Rxg1 Bg4+'
DETIK = [.139, .374, .608, .843, 1.077, 1.312, 1.547, 1.787, 2.027, 2.485, 2.741, 3.445, 3.915, 28.0, 29.429, 30.368]

def buat_film(rekam=None):
    """Bidak papan. Pion d7 memakai syal merah, dan kuda hasil promosinya memakai syal yang sama."""
    st = dict(n=0)
    def f(pc):
        j = pc.symbol().lower(); w = 'putih' if pc.color else 'hitam'; g = kosong(rot=(0, 0, 90 if pc.color else -90), induk=st['g']); st['n'] += 1
        if j == 'n': kuda_mewah(g, w); g.rotation_euler.z = math.radians(38 if pc.color else -38)
        else: taruh(bidak(j, w), induk=g)
        return g
    return f, st

def pasang_papan(s):
    f, st = buat_film(); P = Papan.__new__(Papan); g = [None]
    class Q(Papan):
        def papan(q): st['g'] = q.g; Papan.papan(q)
    P = Q(LANGKAH, DETIK, tanda={9: 'x', 11: '!', 13: '!!', 15: '!!'}, buat_bidak=f)
    for i, J in P.jejak.items():
        if len(J) > 1 and J[0][1] == titik(chess.D7) and J[0][2] == 1.: P.pion = P.obj[i]
        if J[0][1] == titik(chess.G1) and J[0][2] == 0.: P.kuda = P.obj[i]
        if J[0][1] == titik(chess.E1) and J[0][2] == 1.: P.raja = P.obj[i]
        if J[0][1] == titik(chess.D1) and J[0][2] == 1.: P.ratu = P.obj[i]
        if J[0][1] == titik(chess.C8) and J[0][2] == 1.: P.gajah = P.obj[i]
    P.kuda.rotation_euler.z = math.radians(-38); syal(P.pion, arah=(-.8, .35, .25), panjang=1.0, lebar=.17, tebal=.05, r=(.16, .16), simpul=(-.7, -.7), ayun=1.3); syal(P.kuda, .43, (.262, .215), .05, 1.1, .18, (-.9, .25, .3), simpul=(.15, -1), laju=7., ayun=1.2); return P

def judul_papan():
    """Kata pembuka rebah di lantai di seberang papan, jadi jatuhnya di sepertiga atas layar."""
    lampu('SPOT', (0, 2, 9), 900, '#ffe0b0', .6, (0, 6.4, 0), 46); return huruf(film.kata('cuma'), 1.25, (-2.15, 7.55, -.2), (28, 0, 0), 2.6, 'GreatVibes-Regular', .02, nyala='#ffe2b0', warna_='#f0d8a8'), huruf(film.kata('pion'), 1.8, (-.30, 5.75, -.2), (28, 0, 0), 1.1)

@film.bidikan(0, 2.027)
def bid_papan1(s):
    suasana_papan(s); P = pasang_papan(s); h1, h2 = judul_papan(); k = kamera(50); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 11.
    def gerak(t):
        u = t/2.027; q = halus(u)*.35+u*u*.65; k.location = (-1.9+2.5*q, -7.6+1.7*q, 14.6-5.4*q); hadap(k, (-.1+.1*q, 1.15-.75*q, 0), -11+17*q); k.data.dof.focus_distance = 16.4-5.5*q; return P.gerak(t)+[muncul(h1, t, .0), muncul(h2, t, .139)]
    return gerak

@film.bidikan(2.027, 4.1)
def bid_papan2(s):
    suasana_papan(s); P = pasang_papan(s); k = kamera(36); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 3.
    def gerak(t):
        R = P.gerak(t); u = (t-2.027)/(4.10-2.027); fk = kunci(t, (2.3, titik(chess.D4)), (2.5, titik(chess.E3)), (3.28, titik(chess.E3)), (3.46, titik(chess.F2))); q = keluar((t-3.445)/.4, 2) if t > 3.445 else 0
        k.location = (fk[0]-2.2+1.2*u, fk[1]+4.6-1.0*u, 2.3-.55*u-.35*q); g = math.exp(-abs(t-3.445)/.12)*.05*(t >= 3.445); k.location.z += g*math.sin(t*90); hadap(k, (fk[0]+.05, fk[1]-.4, .62), -7+9*u); k.data.dof.focus_distance = (Vector(k.location)-Vector((fk[0], fk[1], .6))).length; return R
    return gerak

@film.bidikan(4.1, 6.752)
def bid_hujan1(s):
    suasana(s, '#16294a', .050); langit(s, '#070c18', '#27426e', .5); taruh(jala('tn', [(-30, -12, 0), (30, -12, 0), (30, 60, 0), (-30, 60, 0)], [(0, 1, 2, 3)], lumpur(), False)); O = pasukan(13, 11, lewati=((0, 5), (0, 4), (0, 6)), y0=.0); petir((-6.5, 30, 15), (-7.5, 30, .5), (4.587, 5.803), 3, 50., .07); petir((5, 34, 16), (6.5, 34, .5), (5.323, 6.272), 11, 50., .06)
    for x, y, b_ in ((-3.6, 1.6, 0), (3.1, 2.2, 1), (-1.9, 5., 2), (4.6, 6., 3), (-5.2, 7.5, 4), (1.4, 8.6, 5)): panji((x, y, 0), 3.0, 'beludru', b_)
    p = tokoh((0, -1.1, 0), 0, arah=(.95, .1, .22), panjang=1.25, lebar=.18, tebal=.05, r=(.16, .16), simpul=(.7, -.8), ayun=1.4); hujan(420, ((-3.5, -4.2, 0), (3.5, 6, 5)))
    rim = lampu('AREA', (-2.4, .8, 2.4), 26, '#7fa8ff', 1., (0, -1.1, .6)); ky = lampu('AREA', (2.0, -2.6, 1.4), 7, '#ffb070', .7, (0, -1.1, .6)); kt = lampu('SUN', (0, 0, 9), 0, '#cfe0ff', .05, None); kt.rotation_euler = (math.radians(-52), math.radians(18), 0); fl = lampu('AREA', (0, 16, 9), 60, '#8fb4ff', (14, 6), (0, 0, 0))
    h1 = huruf(film.kata('barisan'), .56, (-.55, 1.4, 2.66), (90, 0, 0), 1.4, 'GreatVibes-Regular', .015, nyala='#dbe8ff', warna_='#c8d4e8'); h2 = huruf(film.kata('maju'), .70, (.05, 1.4, 2.02), (90, 0, 0), .9, lebar=2.05); k = kamera(38); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 4.
    Kt = [(4.587, 9., .10), (4.70, 6., .16), (5.803, 5., .10), (6.272, 3., .08)]
    def gerak(t):
        u = (t-4.10)/(6.752-4.10); e = sum(a*math.exp(-(t-h)/l) for h, a, l in Kt if t >= h-.001); kt.data.energy = e*.55; fl.data.energy = (60 if t < 4.587 else 4200)+e*1800; rim.data.energy = 26 if t < 4.587 else 230; ky.data.energy = 7 if t < 4.587 else 46; a = keluar((t-4.587)/.9, 3) if t > 4.587 else 0
        c = halus((t-5.1)/1.65); k.location = (.55-1.45*a+1.75*c, -3.4-2.1*a+1.05*c, .62+.62*a-.35*c); hadap(k, (.10*c, .2, .72+.55*a+.03*c), 6-3*a-6*c); k.data.dof.focus_distance = -1.1-k.location.y
        for i, (g, l, r) in enumerate(O): g.location.z = .16*max(0, math.sin(((t-4.86-.03*r)/.4713 % 1)*math.pi))**1.2*(t > 5.1)
        p.location.z = .18*max(0, math.sin(((t-4.86)/.4713 % 1)*math.pi))**1.2*(t > 5.1); return [p, muncul(h1, t, 4.864), muncul(h2, t, 5.323), (kt.data, 'energy'), (fl.data, 'energy'), (rim.data, 'energy'), (ky.data, 'energy')]+[g for g, _, _ in O]
    return gerak

@film.bidikan(6.752, 8.64)
def bid_hujan2(s):
    """Dari samping dan rendah: barisan melompat serempak di ketukan, kilat di belakang."""
    suasana(s, '#1a3052', .055); langit(s, '#0a1222', '#33548a', .55); taruh(jala('tn', [(-30, -12, 0), (30, -12, 0), (30, 60, 0), (-30, 60, 0)], [(0, 1, 2, 3)], lumpur(), False)); O = pasukan(5, 13, jx=.80, jy=.95, y0=.75); D = pasukan(1, 4, jx=2.7, y0=-1.45)
    for x, y, b_ in ((-2.6, 1.2, 0), (1.9, 1.7, 1), (4.6, 2.4, 2), (-5., 2.6, 3)): panji((x, y, 0), 2.7, 'beludru', b_)
    p = tokoh((0, -.1, 0), 90, arah=(.1, .95, .2), panjang=1.2, lebar=.19, tebal=.05, r=(.16, .16), simpul=(-.6, .8), ayun=1.4); hujan(380, ((-3, -2.6, 0), (3, 3, 4.5)), 5); lampu('AREA', (0, 8, 5), 1100, '#8fb4ff', (12, 5), (0, 0, .3)); lampu('SPOT', (-2.6, -2.6, 2.6), 520, '#ffc48a', .3, (.6, 0, .5), 62); lampu('AREA', (3, -3.4, 2), 130, '#9fc0ff', 2, (0, .5, .6)); kt = lampu('AREA', (3, 7, 6), 0, '#e6efff', (8, 6), (0, 0, .5)); k = kamera(34); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 2.8; H = [6.752, 7.221, 7.691, 8.16]
    def gerak(t):
        u = (t-6.752)/(8.64-6.752); f = ((t-6.752)/.4713) % 1; h = math.sin(min(1, f/.72)*math.pi)**1.1*.34; e = 4*math.exp(-(t-7.691)/.10)*(t >= 7.691)+2.5*math.exp(-(t-6.752)/.08)*(t >= 6.752); kt.data.energy = 1600*e; x = u*1.7
        for G in (O, D):
            for g, l, r in G: g.location = (l.x+x, l.y, max(0, h*(.8+.3*r)))
        p.location = (x, -.1, h*1.1); g_ = math.exp(-(f*.4713)/.08)*.018; k.location = (x+.9-1.4*u, -3.7+.3*u, .42+.12*u+g_*math.sin(t*91)); hadap(k, (x+.05, 0, .80), 5-3*u); k.data.dof.focus_distance = 3.6-.3*u; return [p, (kt.data, 'energy')]+[g for G in (O, D) for g, _, _ in G]
    return gerak

@film.bidikan(8.64, 10.53)
def bid_laut1(s):
    m = dasar_laut(s); suar((2.9, 17, -.9), 4.3, 'putih', 1.2, .5); suar((-4.6, 25, -.9), 5.2, 'putih', 3.6, .4); lampu('SPOT', (-3, 8, 1.), 5200, '#a8c4ff', .6, (2.9, 17, 2.6), 34); lampu('SPOT', (3, 12, 1.), 9000, '#a8c4ff', .8, (-4.6, 25, 3.), 34); petir((-9, 44, 22), (-6, 44, 1), (9.118, 10.06), 5, 60., .10); G = kosong(); rakit(G); p = tokoh((-.08, 0, 0), 0, arah=(.9, -.15, .3), panjang=1.15, lebar=.18, tebal=.05, r=(.16, .16), simpul=(.7, -.8), ayun=1.4); p.parent = G; hujan(260, ((-3, -4, 0), (3, 5, 5)), 6, (.35, 0))
    h1 = huruf(film.kata('petak'), .46 if len(film.kata('petak')) > 9 else .5, (0, 3.2, 2.75), (90, 0, 0), .9); h2 = huruf(film.kata('sekali'), .56, (.2, 3.2, 2.22), (90, 0, 0), 1.4, 'GreatVibes-Regular', .015, nyala='#dbe8ff', warna_='#c8d4e8', alas=.6); k = kamera(40); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.
    def gerak(t):
        u = (t-8.64)/(10.53-8.64); a = keluar(u/.4, 2); m.time = t*1.5; z, rx, ry = goyang_laut(t); G.location = (0, .6*u, z); G.rotation_euler = (rx, ry, .12); k.location = (2.2-2.0*a-1.0*u, -5.6+.8*u, 1.75+.10*a+.14*math.sin(t*2.6)); hadap(k, (0, 3, 1.50), 7*math.sin(t*2.2)+7*(1-a)); k.data.dof.focus_distance = 4.9; return [G, muncul(h1, t, 8.64), muncul(h2, t, 9.589), (m, 'time')]
    return gerak

@film.bidikan(10.53, 12.416)
def bid_laut2(s):
    """Gajah putih raksasa bangkit dari air, rakit kecil terangkat."""
    m = dasar_laut(s, 4, .62); g = kosong((.55, 6.2, -6.)); taruh(bidak('b', 'putih'), induk=g, sk=5.4); G = kosong(); rakit(G); p = tokoh((-.08, 0, 0), 0, arah=(-.9, -.35, .25), panjang=1.15, lebar=.18, tebal=.05, r=(.16, .16), simpul=(-.7, -.8), ayun=1.5); p.parent = G; hujan(260, ((-3, -4, 0), (3, 5, 6)), 6, (.35, 0)); kt = lampu('AREA', (-4, 11, 9), 0, '#dfeaff', (5, 5), (.5, 6, 3)); lampu('SPOT', (-5, 0, 5), 1500, '#8fb4ff', .5, (.5, 6, 3.4), 50); lampu('SPOT', (4, 1.5, .8), 420, '#ffb878', .4, (.5, 6, 3.4), 60)
    rs = np.random.RandomState(4); tt = pijar('tetes', '#cfe2ff', 1.1).m; D = [(taruh(putaran([(0, -1), (.8, -.5), (.95, 0), (.8, .5), (0, 1)], tt, 7), sk=rs.uniform(.010, .034)), rs.rand()*TAU, rs.uniform(1.0, 2.6), rs.uniform(2.5, 6.5), rs.uniform(0, .5)) for _ in range(150)]; k = kamera(44); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 6.
    def gerak(t):
        w = t-10.53; u = w/(12.416-10.53); m.time = t*1.5; n = keluar(w/.95, 3); g.location.z = -6.+4.7*n; g.rotation_euler = (math.radians(6*(1-n)), 0, math.radians(200+10*u)); z, rx, ry = goyang_laut(t); G.location = (-.35, 0-.5*n, z+.42*math.exp(-((w-.55)/.35)**2)); G.rotation_euler = (rx-math.radians(16)*math.exp(-((w-.5)/.3)**2), ry, -.1); e = 3.2*math.exp(-w/.10)*(w >= 0)+4*math.exp(-(w-.94)/.10)*(w >= .94); kt.data.energy = 1500*e
        for o, a, r, v, d in D: x = max(0, w-d); q = 1.1+r*x*.8; o.location = (.55+q*math.cos(a), 6.2+q*math.sin(a), .1+v*x-4.6*x*x if x > 0 else -5)
        k.location = (-1.1+.5*u, -5.0+.4*u, .95+.14*math.sin(t*1.8)); hadap(k, (.05, 5, 1.25+1.55*n), -7+9*u); k.data.dof.focus_distance = 6.5+2*n; return [g, G, (kt.data, 'energy'), (m, 'time')]+[q[0] for q in D]
    return gerak

@film.bidikan(12.416, 14.304)
def bid_ladang(s):
    ladang(s); kelopak(90, ((-2.6, -2.6, .1), (2.6, 5, 2.4))); p = tokoh((-.60, 0, 0), 90, arah=(.35, .95, .15), panjang=1.2, lebar=.19, tebal=.05, r=(.16, .16), simpul=(-.6, .8), ayun=1.4); q = taruh(bidak('p', 'putih'), (.66, .1, 0)); h1 = huruf(film.kata('mundur'), .66, (-.45, 3.4, 3.02), (90, 0, 0), 0., 'GreatVibes-Regular', .02, warna_='#1c0508', logam=0.); h2 = huruf(film.kata('balik'), 1.02, (0, 3.4, 2.14), (90, 0, 0), 0., warna_='#1c0508', logam=0.); k = kamera(38); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 3.2
    def gerak(t):
        u = (t-12.416)/(14.304-12.416); a = keluar(u/.4, 2); c = halus((t-13.85)/.45); p.location = (-.60-.16*c, 0, 0); p.rotation_euler = (0, math.radians(-13*c), math.radians(90)*0+math.radians(90)); k.location = (-3.0+2.4*a+.75*u, -5.75+.45*u, .42+.30*u); hadap(k, (0, 0, 1.02-.02*u), -10*(1-a)+4*u); k.data.dof.focus_distance = 5.6-.45*u; return [p, muncul(h1, t, 12.416), muncul(h2, t, 12.907)]
    return gerak

@film.bidikan(14.304, 15.723)
def bid_tebas(s):
    ladang(s); kelopak(130, ((-2.4, -2.4, .05), (2.4, 4, 2.4)), 5); p = tokoh((-.95, 0, 0), 90, arah=(.1, .98, .2), panjang=1.25, lebar=.19, tebal=.05, r=(.16, .16), simpul=(-.6, .8), ayun=1.4); T0 = 15.253; S = pecah_bidak(bidak('p', 'putih'), 60); X = np.array([.50, 0, 0]); rs = np.random.RandomState(2); J = [(rs.randn(3), rs.uniform(.7, 1.4)) for _ in S]; deb = Bahan('serbuk', '#fff0dc', .8, Emission_Color='#ffd9a0', Emission_Strength=.4).m; dm = putaran([(0, -1), (.9, -.4), (.8, .5), (0, 1)], deb, 6); D = [(taruh(dm, sk=rs.uniform(.004, .013)), rs.randn(3), rs.uniform(1, 3.4), rs.uniform(.2, 1.1)) for _ in range(170)]; k = kamera(34); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 3.; kl = lampu('POINT', (.5, -.9, .8), 0, '#ffe8c8', .2)
    def gerak(t):
        u = (t-14.304)/(15.723-14.304); w = max(0, t-T0); x = .8*keluar(w/.16, 2)*.42+.5*w; j = max(0, min(1, (t-14.72)/(T0-14.72)))**2.4; p.location = (-.95+.97*j+.35*keluar(w/.3, 2), 0, .5*math.sin(math.pi*min(1, j))*.55); p.rotation_euler = (0, math.radians(-14*halus((t-14.35)/.3)*(1-j)+26*j*(1-halus(w/.4))), math.radians(90))
        for (o, c), (r, v) in zip(S, J): d = c-np.array([-.2, 0, .55]); d = d/(np.linalg.norm(d)+.15); o.location = tuple(X+c+(d*np.array([1.5, 1.1, 1.0])+[1.25, 0, .35])*x*v+np.array([0, 0, -1.3*w*w])); o.rotation_euler = tuple(r*x*2.6)
        for o, r, v, z in D: o.location = (X[0]+.1+(abs(r[0])*.8+.2)*v*x*.7, r[1]*v*x*.4, z+r[2]*x*.4) if w > 0 else (0, 0, -3)
        kl.data.energy = 260*math.exp(-w/.08)*(t >= T0-.01); g = math.exp(-w/.12)*(w > 0)*.04; k.location = (-.9+1.0*u+g*math.sin(t*90), -4.9-.1*u, .42+.12*u+g*math.cos(t*80)); hadap(k, (-.24+.74*u, 0, .78), 6-9*u); k.data.dof.focus_distance = 4.9; return [p, (kl.data, 'energy')]+[o for o, _ in S]+[q[0] for q in D]
    return gerak

@film.bidikan(15.723, 17.141)
def bid_aula1(s):
    sm, r, q, yt, ye = aula(s); p = tokoh((0, 0, 0), 0, arah=(.8, -.35, .4), panjang=1.05, lebar=.18, tebal=.05, r=(.16, .16), simpul=(.8, -.7), ayun=1.4); lampu('AREA', (0, ye-1, 6), 700, '#ffd9a0', (4, 4), (0, 2, 1)); lampu('SPOT', (-2.6, yt-4, 5), 900, '#fff0d8', .3, (0, yt+.6, 2.2), 40); lampu('SPOT', (-2.4, -2.4, 3.4), 200, '#cfdcff', .3, (0, 0, .5), 34); berkas_cahaya((2.6, yt-2, 7), (0, yt+.4, .6), .4, 1.6, '#ffe2ae', .35); debu(140, ((-2, -1, .1), (2, 9, 4)), '#fff0cf', 5., (.003, .006)); kl = lampu('AREA', (0, 3, 6), 0, '#fff4e0', (3, 3), (0, 0, 0)); h = huruf(film.kata('skak'), 1.15, (0, yt-1.6, 4.35), (90, 0, 0), .9, warna_='#c20d16', nyala='#e01018', alas=.72, logam=0., tebal=.10); k = kamera(42); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.
    def gerak(t):
        w = t-15.723; u = w/(17.141-15.723); a = keluar(w/.5, 3); g = math.exp(-w/.13)*.05; j = 1-min(1, w/.09+.35); p.location = (0, 0, .5*j); r.location.x = -.15+.12*math.sin(t*2)*0; kl.data.energy = 330*math.exp(-w/.10); r.rotation_euler = (math.radians(-7*halus((w-.3)/.5)), 0, 0); k.location = (1.3-1.5*a+.55*u, -1.5-2.4*a+1.25*u+g*math.sin(t*90), .30+.95*a+.2*u+g*math.cos(t*77)); hadap(k, (0, 5, 1.85-.25*a), -6*(1-a)+2*u); k.data.dof.focus_distance = .8-k.location.y; return [p, r, muncul(h, t, 15.723), (kl.data, 'energy')]
    A._RESEP.update(sm); return gerak

@film.bidikan(17.141, 19)
def bid_aula2(s):
    """Dari belakang bahu raja: pion kecil di bawah, raja mundur, cahaya padam."""
    sm, r, q, yt, ye = aula(s, 5); q.location = (2.0, yt+.9, .64); p = tokoh((0, yt-3.4, 0), 180, arah=(.8, .3, .35), panjang=1.05, lebar=.18, tebal=.05, r=(.16, .16), simpul=(.8, -.7), ayun=1.5); sp = lampu('SPOT', (0, yt-5.4, 5.2), 900, '#ffe9c4', .15, (0, yt-3.4, .3), 20); ar = lampu('AREA', (-2.6, yt+1.6, 4), 420, '#ffd9a0', 1.5, (0, yt, 1.8)); ab = lampu('AREA', (0, -2, 5.4), 500, '#ffc27a', (4, 3), (0, 6, .6)); br, bb = berkas_cahaya((0, yt-5.0, 7), (0, yt-3.4, 0), .22, .95, '#ffe6b8', .5); debu(120, ((-1.8, yt-6, .1), (1.8, yt, 3.4)), '#fff0cf', 5., (.003, .006)); k = kamera(44); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.; L = [(l, l.data.energy) for l in bpy.context.scene.objects if l.type == 'LIGHT' and l not in (sp,)]
    def gerak(t):
        w = t-17.141; u = w/(19.0-17.141); m = halus((t-17.611)/.24)*.45+halus((t-18.56)/.3)*.25; r.location = (-.42-.25*m, yt+.55+.9*m, .64); r.rotation_euler = (math.radians(9*halus((t-17.5)/.2)*(1-halus((t-17.85)/.3))), 0, 0); f = 1-.985*halus((t-18.35)/.5)
        R = [r, p]
        for l, e in L:
            if l.data.type == 'POINT': l.data.energy *= f
            else: l.data.energy = e*f
            R.append((l.data, 'energy'))
        j = max(0, math.sin(min(1, max(0, (t-17.3)/.311))*math.pi)); p.location = (0, yt-3.4+.95*halus((t-17.3)/.311), .4*j); sp.location.y = p.location.y-2.; c = halus(u*1.15); k.location = (1.75-2.25*c, yt+4.7-1.5*c, 4.7-1.75*c); hadap(k, (-.02, yt-3.0+.7*c, 1.35-.35*c), 13-17*c); k.data.dof.focus_distance = 7.6-1.4*c; return R+[sp]
    A._RESEP.update(sm); return gerak

@film.bidikan(19, 19.98)
def bid_turun(s):
    suasana(s, '#050912', .05); m = mahkota(); m.scale = (1.6,)*3; lampu('SPOT', (.15, .2, 4.6), 420, '#ffe6bd', .10, (0, 0, 1.0), 24); lampu('AREA', (-1.6, 1.8, 1.2), 30, '#7fa8ff', 1., (0, 0, 1.)); lampu('AREA', (1.5, -2.0, .9), 46, '#ffc080', .9, (0, 0, .9)); lampu('AREA', (-1.5, -2.2, 2.2), 26, '#ffe9cc', .9, (0, 0, 1.))
    berkas_cahaya((0, .5, 4.4), (0, .25, -1.2), .30, .95, '#ffdca0', .13); debu(130, ((-.9, -1.4, -.2), (.9, 1.6, 2.6)), '#ffdcaa', 8., (.0015, .004), -.08, 3)
    for i in range(7):
        for sx in (-1, 1): kandelabra((sx*(1.7+.1*i), 2.5+1.5*i, -1.1), 1.4, 5, 6., 25*i, i < 3)
    for x, w, h, z0 in ((0, 2.5, 3.4, .5), (-1.95, 1.05, 3., .6), (1.95, 1.05, 3., .6)):
        for o in jendela(w, h, z0): taruh(o, (x, 14, 0))
    k = kamera(34); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 1.8
    def gerak(t):
        u = (t-19.0)/.98; m.location = (0, 0, 1.75-1.0*keluar(u, 2)); m.rotation_euler = (0, 0, t*1.1); k.location = (.35-.25*u, -3.5+.45*u, .55+.1*u); hadap(k, (0, 0, .98), 6-6*u); k.data.dof.focus_distance = 3.02-.45*u; return [m]
    return gerak

@film.bidikan(19.98, 20.93)
def bid_wide(s):
    suasana(s); ye = katedral(5); hadirin(7, .6); karpet(-4, 8.3); zc = altar(10.4)
    for y in (0.0, 3.2, 6.4):
        for sx in (-1, 1): kandelabra((sx*2.3, y+1.2, 0), 1.5, 5, 13., 30*y)
    for sx in (-1, 1): kandelabra((sx*1.5, 9.1, .13), 1.2, 7, 14., 10)
    p = tokoh((0, 1.6, 0), 0, arah=(.75, -.25, .42), panjang=.85, lebar=.17, tebal=.05, r=(.16, .16), simpul=(.8, -.7), ayun=1.3); m = mahkota(); m.location = (0, 10.4, zc+.5); m.scale = (2.5,)*3
    lampu('AREA', (0, ye-.6, 5.2), 700, '#7fb0ff', (3.4, 5.), (0, 2, .6)); lampu('SPOT', (0, 8.6, 7.5), 2600, '#ffe2b0', .2, (0, 10.4, 2.1), 26); lampu('SPOT', (-2.6, -1.2, 4.2), 330, '#cfe0ff', .25, (0, 1.6, .5), 26); lampu('SPOT', (2.2, 3.6, 2.6), 200, '#ffb070', .2, (0, 1.6, .6), 34)
    berkas_cahaya((0, 9.9, 9.6), (0, 10.4, 1.2), .25, 1.35, '#ffe0a8', .5)
    for i, y in enumerate((1.6, 4.8, 8.)): berkas_cahaya((4.7, y, 4.6), (-.8, y-1.2, 0), .5, 1., '#6f9cff', .09)
    debu(200, ((-2, .5, .1), (2, 10, 4.5)), '#ffdcaa', 7., (.003, .007))
    e = Bahan('emasnyala', '#e0a040', .3, 1.); e.atur('Emission Color', hexa('#ffb54a')); e.atur('Emission Strength', .95); tx = huruf(film.kata('mahkota'), 1.0, (0, 9.2, 4.75), (90, 0, 0), 1.0, tebal=.07, alas=.8, lebar=3.7)
    k = kamera(42); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.
    def gerak(t):
        u = (t-HEN)/(20.93-HEN); a = keluar(min(1, (t-HEN)/.55), 3); y = -1.1-1.9*a-.35*u; k.location = (1.15-1.0*a-.35*u, y+.5*u, .45+1.0*a+.25*u); hadap(k, (0, 6., 1.95-.35*a), 9*(1-a)); k.data.dof.focus_distance = 3.2-y; sk = letup(t, HEN); tx.scale = (sk,)*3
        m.rotation_euler = (0, 0, t*.9); m.location.z = zc+.42+.05*math.sin(t*2); p.rotation_euler = (math.radians(-5*u), 0, .1*math.sin(t*1.3)); return [m, p, tx]
    return gerak

@film.bidikan(20.93, 21.87)
def bid_wajah(s):
    suasana(s, '#0a1428', .035); ye = katedral(5); hadirin(7, 1.0, .95); karpet(-4, 14)
    for y in (0.0, 3.2, 6.4, 9.6):
        for sx in (-1, 1): kandelabra((sx*2.2, y+1.2, 0), 1.5, 5, 13., 30*y)
    p = tokoh((0, 0, 0), 0, arah=(.9, .55, .25), panjang=1.15, lebar=.19, tebal=.05, r=(.16, .16), simpul=(.75, -.8), ayun=1.5)
    lampu('SPOT', (-.5, -2.4, 3.4), 210, '#ffdfae', .3, (0, 0, .7), 30); lampu('AREA', (-1.6, 1.4, 1.6), 90, '#86b0ff', .8, (0, 0, .7)); lampu('AREA', (1.5, .8, 1.2), 50, '#ff9a4a', .7, (0, 0, .7)); lampu('AREA', (0, ye-.6, 5.), 700, '#6f9cff', (4, 4), (0, 0, 1)); debu(140, ((-1.2, -1.4, .1), (1.2, 4, 2.4)), '#ffdcaa', 7., (.002, .005))
    m = mahkota(); m.scale = (.80,)*3; k = kamera(34); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 2.4
    def gerak(t):
        u = (t-20.93)/(21.87-20.93); m.location = (0, 0, 1.62-.42*halus(u*1.1)); m.rotation_euler = (0, 0, t*1.6); k.location = (-1.5+2.3*halus(u), -2.75+.35*math.sin(u*math.pi), .55+.28*u); hadap(k, (.0, 0, 1.02), 9-15*u); k.data.dof.focus_distance = 2.8; p.rotation_euler = (math.radians(-3-9*halus(u*1.2)), 0, math.radians(3*math.sin(t*3))); return [m, p]
    return gerak

def ratu_cermin(lok=(0, 0, 0), rot=0.):
    """Ratu di dunia cermin: gaun malam, mahkota, dan syal merah yang sama."""
    g = kosong(lok, (0, 0, rot)); taruh(bidak('q', 'hitam', True), induk=g); gaun(g, bh='gaunputih'); m = mahkota(g, .175); m.location = (0, 0, 1.40); syal(g, 1.19, (.17, .17), .035, .95, .13, (.55, -.35, -.75), simpul=(.5, -1), ayun=.5, benih=3); return g

@film.bidikan(21.87, 23.755)
def bid_cermin(s):
    suasana(s, '#0a1020', .02); BC = .0
    # sisi nyata
    taruh(jala('l', [(-7, -7, 0), (7, -7, 0), (7, 0.02, 0), (-7, 0.02, 0)], [(0, 1, 2, 3)], 'lantai', False))
    a, b, zc = .74, 1.14, 1.40; T = np.linspace(0, TAU, 65)[:-1]; W = []; 
    def pr(t): c, q = math.cos(t), math.sin(t); m = max(abs(c), abs(q)); return (6*c/m, 0, zc+6*q/m)
    v = [(a*1.05*math.cos(t), 0, zc+b*1.05*math.sin(t)) for t in T]+[pr(t) for t in T]; taruh(jala('dinding', v, [(i, (i+1) % 64, 64+(i+1) % 64, 64+i) for i in range(64)], 'batu', False))
    bingkai_cermin(a, b, zc); kaca_cermin(a*1.05, b*1.05, zc)
    for sx in (-1, 1): kandelabra((sx*1.45, -.55, 0), 1.25, 5, 12., 20*sx); taruh(permukaan(lambda u, w, sx=sx: np.stack([sx*(1.15+.95*w)+0*u, -.10-.07*np.sin(w*34+np.sin(u*3)*.6), 3.9*(1-u)], -1), 20, 160, 'beludru', 'tirai'))
    p = tokoh((-.50, -1.0, 0), 0, arah=(-.85, -.35, .12), panjang=.95, lebar=.15, tebal=.055, r=(.165, .165), simpul=(-.6, -1))
    # sisi cermin: katedral lain dengan ratu
    g = kosong((0, 0, 0)); taruh(jala('l2', [(-7, .03, 0), (7, .03, 0), (7, 14, 0), (-7, 14, 0)], [(0, 1, 2, 3)], 'lantai', False)); q = ratu_cermin((0, 1.25, 0), 0)
    for x in (-1.9, 1.9):
        for y in (2.2, 4.6, 7.): kandelabra((x, y, 0), 1.6, 5, 14., 15*y)
    for x, w, h, z0 in ((0, 2.6, 3.9, .9), (-2.4, 1.3, 3.5, 1.), (2.4, 1.3, 3.5, 1.)):
        for o in jendela(w, h, z0): taruh(o, (x, 8.9, 0))
    taruh(jala('uj', [(-7, 9, 0), (7, 9, 0), (7, 9, 9), (-7, 9, 9)], [(0, 1, 2, 3)], 'batu', False))
    lampu('AREA', (0, 6, 4.4), 300, '#8fb8ff', (3, 3), (0, 1.2, 1.2)); lampu('SPOT', (1.3, .35, 3.0), 420, '#ffe6c0', .15, (0, 1.25, 1.1), 60); lampu('SPOT', (-1.6, .5, 1.4), 60, '#ffb070', .2, (0, 1.25, .9), 60)
    lampu('SPOT', (1.6, -3.4, 3.2), 150, '#a9c6ff', .3, (0, -1.5, .5), 30); lampu('SPOT', (-1.7, -2.6, 1.7), 60, '#ffc890', .2, (-.35, -1.1, .6), 30); lampu('AREA', (0, -.35, 1.6), 14, '#9fc0ff', (1.2, 1.8), (0, -1.6, .6))
    debu(110, ((-1.2, -2.6, .2), (1.2, 4, 3.2)), '#ffdcaa', 6., (.002, .005), benih=2)
    e = Bahan('emasnyala2', '#f0c070', .3, 1.); e.atur('Emission Color', hexa('#ffd28a')); e.atur('Emission Strength', 1.6); t1 = taruh(tulis(film.kata('jadi'), e.m, .25, .008, 'GreatVibes-Regular', tumpul=.003), (-.02, -.05, .80), (90, 0, 0)); t2 = taruh(tulis(film.kata('ratu'), e.m, .205 if len(film.kata('ratu')) > 5 else .27, .012, 'CinzelDecorative-Bold', tumpul=.003), (.12, -.06, .56), (90, 0, 0))
    k = kamera(38); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.
    def gerak(t):
        u = (t-21.87)/(23.755-21.87); a = keluar(min(1, (t-21.87)/.45), 3); y = -5.9+.9*a+.75*u; k.location = (.95-.8*u, y, .85+.45*u); hadap(k, (0, 0, 1.22), -6+6*u); k.data.dof.focus_distance = .2-y; t1.scale = (letup(t, 21.87),)*3; t2.scale = (letup(t, 22.336),)*3; md = halus((t-23.05)/.3); hj = max(0, min(1, (t-23.52)/.235))**2; p.location = (-.38+.26*hj, -1.0-.30*md+.88*hj, 0)
        p.rotation_euler = (math.radians(-8*halus(u*1.5)+16*md-30*hj), 0, 0); q.rotation_euler = (math.radians(7*halus(u*1.3)), 0, .05*math.sin(t*1.5)); return [p, q, t1, t2]
    return gerak

@film.bidikan(23.755, 24.704)
def bid_pecah(s):
    suasana(s, '#0a1020', .02); a, b, zc = .74, 1.14, 1.40; T = np.linspace(0, TAU, 65)[:-1]
    def pr(t): c, q = math.cos(t), math.sin(t); m = max(abs(c), abs(q)); return (6*c/m, 0, zc+6*q/m)
    v = [(a*1.05*math.cos(t), 0, zc+b*1.05*math.sin(t)) for t in T]+[pr(t) for t in T]; taruh(jala('dinding', v, [(i, (i+1) % 64, 64+(i+1) % 64, 64+i) for i in range(64)], 'batu', False)); taruh(jala('l', [(-7, -7, 0), (7, -7, 0), (7, 9, 0), (-7, 9, 0)], [(0, 1, 2, 3)], 'lantai', False)); bingkai_cermin(a, b, zc)
    for sx in (-1, 1): kandelabra((sx*1.45, -.55, 0), 1.25, 5, 12., 20*sx); taruh(permukaan(lambda u, w, sx=sx: np.stack([sx*(1.15+.95*w)+0*u, -.10-.07*np.sin(w*34+np.sin(u*3)*.6), 3.9*(1-u)], -1), 20, 160, 'beludru', 'tirai'))
    for x, w, h, z0 in ((0, 2.6, 3.9, .9), (-2.4, 1.3, 3.5, 1.), (2.4, 1.3, 3.5, 1.)):
        for o in jendela(w, h, z0): taruh(o, (x, 6.4, 0))
    n = kuda((0, 1.1, .55), -78, arah=(-.8, -.5, .35)); n.scale = (1.22,)*3; S = pecahan(a, b, zc)
    lampu('AREA', (0, 4.6, 3.4), 520, '#9cc0ff', (2.5, 3), (0, 0, 1.3)); lampu('SPOT', (1.7, -1.8, 3.2), 420, '#ffcf94', .2, (0, .1, 1.4), 40); lampu('AREA', (-1.8, -2.8, 1.8), 170, '#a6c2ff', (1, 2), (0, -.6, 1.4)); kl = lampu('POINT', (0, .7, 1.4), 0, '#fff0d8', .3)
    bara = debu(170, ((-1.1, -2.6, .1), (1.1, 1.5, 3.0)), '#ff8a32', 16., (.002, .006), .9, 7); rs = np.random.RandomState(3); J = [(rs.randn(3), rs.uniform(.6, 1.6)) for _ in S]
    k = kamera(40); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 4.
    def gerak(t):
        w = max(0, t-23.755); x = .55*keluar(w/.18, 2)*.45+w*.42   # cepat dulu, lalu melambat
        for (o, c), (r, v) in zip(S, J):
            d = np.array([c[0]*1.3, c[1]-.05]); L = np.hypot(*d)+.05; sp = v*(1.6-1.0*min(1, L)); o.location = (c[0]*(1+3.4*x*v)+.12*r[0]*x, -x*3.1*sp-.02, zc+c[1]*(1+2.4*x*v)+.1*r[1]*x-.35*w*w); o.rotation_euler = tuple(1.7*r*x*(1.2 if L < .4 else .8))
        m = keluar(w/.55, 3); n.location = (-.10, 1.1-2.2*m-.25*w, .22+.12*m); n.rotation_euler = (0, math.radians(-20+30*m), math.radians(-70+22*m)); kl.data.energy = 260*math.exp(-w/.09)
        k.location = (.35-.25*w, -4.3-.35*keluar(w/.3)+.1*w, 1.05); hadap(k, (0, 0, 1.38), 5-6*w); k.data.dof.focus_distance = 3.9-1.0*m; return [n, (kl.data, 'energy')]+[o for o, _ in S]
    return gerak

@film.bidikan(24.704, 26.112)
def bid_kuda(s):
    suasana(s, '#0c1830', .03); ye = katedral(5); hadirin(7, 1.6); zc = 0; karpet(-4, 9)
    for y in (0.0, 3.2, 6.4):
        for sx in (-1, 1): kandelabra((sx*2.3, y+1.2, 0), 1.5, 5, 13., 30*y)
    n = kuda((-.08, 0, 0), -30, arah=(-.8, .1, .38), panjang=1.15); m = mahkota(None, .26); m.location = (.80, .42, .215); m.rotation_euler = (math.radians(58), math.radians(24), .7)
    lampu('AREA', (0, ye-.6, 5.2), 800, '#7fb0ff', (3.4, 5.), (0, 0, .8)); lampu('SPOT', (-1.6, 2.6, 3.2), 520, '#a8c8ff', .15, (0, 0, .8), 40); lampu('SPOT', (1.9, -1.9, 2.0), 170, '#ffc27a', .25, (0, 0, .8), 44); lampu('SPOT', (.6, -2.6, .3), 26, '#ff7a2a', .2, (0, 0, .7), 50); kl = lampu('AREA', (0, 7.5, 4.), 0, '#dfeaff', (4, 4), (0, 0, 1))
    berkas_cahaya((0, 6.5, 8.6), (0, .8, 0), .4, 1.5, '#9cbcff', .35); debu(170, ((-1.7, -2.4, .02), (1.7, 3.5, 3.4)), '#ff8a32', 16., (.002, .006), .5, 7)
    e = Bahan('emasnyala3', '#f0b050', .3, 1.); e.atur('Emission Color', hexa('#ffb54a')); e.atur('Emission Strength', .12); lampu('AREA', (-.9, -.6, 3.3), 60, '#ffe0ae', (2., .6), (0, 1.6, 2.2)); tx = taruh(tulis(film.kata('tidak'), e.m, .74 if len(film.kata('tidak')) < 4 else .44, .05, 'CinzelDecorative-Bold', .10), (.05, 1.6, 2.0), (90, 0, 0))
    k = kamera(40); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 4.
    H = [24.704, 25.653, 26.581]
    def gerak(t):
        u = (t-24.704)/(26.112-24.704); a = keluar((t-24.704)/.4, 3); r = halus((t-24.72)/.45)*(1-halus((t-25.42)/.233))   # berdiri, lalu menghantam lantai
        n.rotation_euler = (0, math.radians(-20*r), math.radians(-38+24*u)); n.location.z = .10*r; g = sum(math.exp(-(t-h)/.12)*(t >= h) for h in H); kl.data.energy = 1500*g
        y = -4.3+1.0*a+.7*u; gg = math.exp(-(t-25.653)/.16)*(t >= 25.653)*.035; k.location = (-.55+.85*u+gg*math.sin(t*95), y, .62-.12*u+gg*math.cos(t*83)); hadap(k, (.06, 0, 1.02), -5+7*u); k.data.dof.focus_distance = -.2-y; tx.scale = (letup(t, 24.704),)*3; return [n, tx, (kl.data, 'energy')]
    return gerak

@film.bidikan(26.112, 27.061)
def bid_injak(s):
    suasana(s, '#0c1830', .03); katedral(4); hadirin(6, 2.2); karpet(-4, 9)
    for y in (0.0, 3.2, 6.4):
        for sx in (-1, 1): kandelabra((sx*2.3, y+1.2, 0), 1.5, 5, 13., 30*y)
    n = kuda((0, 0, 0), -60, arah=(-.8, .3, .4), panjang=1.1); m = mahkota(); m.location = (0, -.05, .005); H = 26.581
    lampu('AREA', (0, 6.5, 5.), 700, '#7fb0ff', (3.4, 5.), (0, 0, .5)); lampu('SPOT', (-1.6, 2.6, 3.2), 420, '#a8c8ff', .15, (0, 0, .8), 44); lampu('SPOT', (1.7, -2.2, 1.6), 190, '#ffcb8a', .2, (0, 0, .4), 50); lampu('AREA', (-1.2, -1.8, .5), 16, '#ffb060', .5, (0, 0, .2)); kl = lampu('POINT', (0, -.7, .5), 0, '#ffe0b0', .25)
    berkas_cahaya((0, 5.5, 8.6), (0, .8, 0), .4, 1.5, '#9cbcff', .3); debu(120, ((-1.4, -1.8, .02), (1.4, 2.5, 2.6)), '#ff8a32', 16., (.0015, .005), .5, 7)
    rs = np.random.RandomState(6); G = []; pm = [bahan_permata(c) for c in ('#c4001a', '#0b4fd0', '#0a8a4a')]+[bahan('emas'), bahan('mutiara')]
    for i in range(80):
        r = rs.uniform(.012, .034) if i < 45 else rs.uniform(.005, .012); a = rs.rand()*TAU; v = rs.uniform(.9, 3.2); G.append((taruh(putaran([(0, -1), (.8, -.5), (.95, 0), (.8, .5), (0, 1)], pm[i % 5], 7, sudut=15), sk=(r, r, r*.6)), a, v, rs.uniform(.6, 2.6), rs.randn(3)))
    k = kamera(36); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 3.2
    def gerak(t):
        u = (t-26.112)/(27.061-26.112); j = max(0, min(1, (t-(H-.20))/.20))**2.2; w = max(0, t-H); n.location = (0, .05, .62-.50*j); n.rotation_euler = (math.radians(4*(1-j)), math.radians(-14*(1-j)), math.radians(-52)); q = 1 if w <= 0 else .24; m.scale = (1+.35*(1-q), 1+.35*(1-q), q); m.rotation_euler = (0, 0, .4)
        for o, a, v, z, r in G: x = .30+v*(w-.42*w*w); o.location = (x*math.cos(a), x*math.sin(a)-.05, max(.02, .08+z*w-2.6*w*w) if w > 0 else -.3); o.rotation_euler = tuple(r*w*9)
        kl.data.energy = 210*math.exp(-w/.10)*(t >= H-.01); gg = math.exp(-w/.13)*(w > 0)*.04; k.location = (.75-.35*u+gg*math.sin(t*95), -2.75-.30*keluar(w/.4), .30+.10*u+gg*math.cos(t*83)); hadap(k, (0, 0, .50+.16*keluar(w/.5)), 5-5*u); k.data.dof.focus_distance = 2.55; return [n, m, (kl.data, 'energy')]+[g[0] for g in G]
    return gerak

@film.bidikan(27.061, 29.429)
def bid_papan3(s):
    suasana_papan(s); P = pasang_papan(s); g1, e2 = titik(chess.G1), titik(chess.E2); L = garis([(g1[0], g1[1]+.45, .10), (g1[0], g1[1]+1., .10), (e2[0]+.38, e2[1], .10)], '#1fd6c8', 9.)
    cc = putaran([(0, 0), (.30, 0), (.33, .02), (.33, .07), (.30, .09), (0, .09)], Bahan('lencana', '#0fb5aa', .25, 0., Emission_Color='#0fb5aa', Emission_Strength=.7).m, 48); G = kosong((g1[0]-.05, g1[1], 1.86)); taruh(cc, (0, 0, 0), (90, 0, 0), induk=G); huruf('!!', .46, (0, -.10, -.16), (90, 0, 0), 1., 'BebasNeue-Regular', .012, warna_='#ffffff', nyala='#ffffff').parent = G; kl = lampu('POINT', (g1[0], g1[1]-1.2, 1.3), 0, '#d8fffa', .3); rs = np.random.RandomState(5); D = [(taruh(B._butir('emas'), sk=rs.uniform(.6, 1.8)), rs.rand()*TAU, rs.uniform(.6, 2.2), rs.uniform(.8, 2.6)) for _ in range(70)]; k = kamera(38); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 4.
    def gerak(t):
        R = P.gerak(t); u = (t-27.061)/(29.429-27.061); b = keluar((t-28.0)/.6, 3) if t > 28 else 0; w = max(0, t-28.); L.data.bevel_factor_end = halus((t-28.48)/.30); G.scale = (.78*letup(t, 28.0),)*3
        c = halus((t-28.35)/1.05); a = halus((t-27.061)/.94); k.location = (3.6-.8*a-.1*b+1.3*c, -7.5+1.0*a-1.2*b+.55*c, 3.3-1.0*a-.35*b-.35*c); hadap(k, (1.75+.30*b, -2.9, .55+.20*b), 11-9*a-3*b+7*c); G.rotation_euler = (0, 0, math.atan2(k.location.x-G.location.x, -(k.location.y-G.location.y))); k.data.dof.focus_distance = (Vector(k.location)-Vector((2.2, -3.3, .6))).length; kl.data.energy = 260*math.exp(-w/.10)*(t >= 27.99)
        for o, a, r, v in D: o.location = (g1[0]+(.25+r*w*.7)*math.cos(a), g1[1]+(.25+r*w*.7)*math.sin(a), max(.03, .2+v*w-2.4*w*w)) if w > 0 else (0, 0, -4)
        return R+[G, (kl.data, 'energy'), (L.data, 'bevel_factor_end')]+[q[0] for q in D]
    return gerak

@film.bidikan(29.429, 31.317)
def bid_papan4(s):
    suasana_papan(s); P = pasang_papan(s); g4, d1 = titik(chess.G4), titik(chess.D1); L = garis([(g4[0]-.3, g4[1]-.3, .34), (d1[0]-.2, d1[1]-.2, .34)], '#ff2a1a', 22., .035); g1 = titik(chess.G1); kl = lampu('POINT', (2.2, -2.6, 1.6), 0, '#ffd0b0', .3); ga = film.kata('garpu').rsplit(' ', 1); h = huruf(ga[0], .62, (.1, 1.55, 3.05), (78, 0, 0), 1.2, alas=.85, lebar=3.1); hb = huruf(ga[1], .78, (.1, 1.5, 2.25), (78, 0, 0), 1.2, alas=.85, lebar=3.4); lampu('SPOT', (-1.8, -7.5, 5.5), 700, '#ffe0c0', .3, (.2, -3, .8), 34); k = kamera(40); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.
    def gerak(t):
        R = P.gerak(t); u = (t-29.429)/(31.317-29.429); w = t-29.41; P.kuda.scale = (1,)*3
        if w > 0: x = .35*keluar(w/.2, 2)+w*1.0; P.kuda.location = (g1[0]+1.9*x, g1[1]-1.5*x, .15+2.3*x-1.35*x*x); P.kuda.rotation_euler = (2.0*x, 2.6*x, math.radians(-38)+1.2*x)
        b = halus((t-29.80)/.55); e = math.exp(-w/.08)*(w > 0)+1.3*math.exp(-(t-30.368)/.10)*(t >= 30.368); kl.data.energy = 260*e; g = .04*(math.exp(-abs(w)/.12)*(w > 0)+math.exp(-(t-30.368)/.13)*(t >= 30.368)); L.data.bevel_factor_end = halus((t-30.368)/.22)
        c = halus((t-30.368)/.95); k.location = (3.3-3.9*b+1.3*c, -7.7-.9*b+.5*c+g*math.sin(t*90), 2.0+1.3*b-.25*c+g*math.cos(t*80)); hadap(k, (2.0-1.75*b, -3.0+.65*b, .85+.62*b), 6-10*b+6*c); k.data.dof.focus_distance = (Vector(k.location)-Vector((.4, -2.6, .7))).length; return R+[(kl.data, 'energy'), (L.data, 'bevel_factor_end'), muncul(h, t, 30.368), muncul(hb, t, 30.848)]
    return gerak

@film.bidikan(31.317, 33.205)
def bid_akhir(s):
    """Kuda rebah, syalnya masih berkibar. Pertanyaan untuk penonton."""
    suasana(s, '#050b18', .085); ye = katedral(4); n = kuda((-.60, .42, .43), 0, arah=(.55, -.70, .42), panjang=1.15, lebar=.2, simpul=(-.2, -.9), laju=4.5, ayun=.7); n.rotation_euler = (math.radians(-101), 0, math.radians(-118)); n.scale = (1.12,)*3; m = mahkota(); m.location = (-.50, -.75, .0); m.rotation_euler = (0, 0, .5); m.scale = (.92,)*3
    for y in (1.2, 4.4, 7.6):
        for sx in (-1, 1): kandelabra((sx*2.2, y, 0), 1.5, 5, 9., 30*y)
    lampu('SPOT', (.2, -.2, 6.), 900, '#ffe2b4', .15, (0, .1, 0), 26); lampu('AREA', (0, ye-.7, 5), 620, '#7fb0ff', (3.4, 5), (0, 0, .4)); lampu('AREA', (-1.8, -2.4, 1.4), 28, '#ffc58a', 1., (0, 0, .3)); berkas_cahaya((.1, .3, 7), (0, .1, 0), .25, 1.15, '#ffe0a8', .30); debu(170, ((-1.5, -1.8, .05), (1.5, 3, 3.6)), '#ffdcaa', 7., (.002, .006), -.07); kelopak(26, ((-1.4, -1.6, .05), (1.4, 2, 3.2)), 4)
    h1 = huruf(film.kata('kenapa'), .66, (-.05, 1.7, 2.62), (90, 0, 0), 2.2, 'GreatVibes-Regular', .018, nyala='#ffe9c4', warna_='#f0d8a8', alas=.88); h2 = huruf(film.kata('tanya'), .62, (.0, 1.72, 1.92), (90, 0, 0), 2.2, alas=.92, lebar=2.2); k = kamera(38); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.
    def gerak(t):
        u = (t-31.317)/(33.205-31.317); a = keluar(u/.5, 2); k.location = (-1.7+1.6*a+.45*u, -5.7+.5*a+.55*u, 1.15+.75*a-.35*u); hadap(k, (.0, 0, 1.05), -9+8*a+3*u); k.data.dof.focus_distance = 5.3-.8*u; return [muncul(h1, t, 31.317), muncul(h2, t, 31.787)]
    return gerak

@film.bidikan(33.205, 34.95)
def bid_putar(s):
    """Partai diputar mundur sampai susunan awal, berhenti persis di gambar pertama film."""
    suasana_papan(s); P = pasang_papan(s); h1, h2 = judul_papan(); T = np.array([-.4]+[d-.10 for d in DETIK]+[DETIK[-1]+.3]); k = kamera(50); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 11.
    def gerak(t):
        u = min(1, (t-33.205)/(34.70-33.205)); x = (1-(u*u*(3-2*u)*.55+u*.45))*(len(T)-1); tv = float(np.interp(x, range(len(T)), T)); R = P.gerak(tv); a = halus(u*1.02); q = 1-a
        k.location = (-1.9+2.2*q, -7.6-.2*q, 14.6-8.6*q); hadap(k, (-.1+.5*q, 1.15-2.65*q, 0), -11+82*q*q); k.data.dof.focus_distance = 16.4-8*q; return R+[muncul(h1, 0., .0), muncul(h2, 0., .139)]
    return gerak


# ---------- kilat dan bunyi ----------
for t, k in ((4.587, .55), (6.752, .15), (8.64, .15), (10.53, .30), (12.416, .15), (15.253, .70), (15.723, .45), (19.98, .30), (20.93, .10), (21.87, .10), (23.755, .85), (24.704, .30), (25.653, .26), (26.581, .75), (28.0, .22), (29.429, .30), (30.368, .50)): film.kilat(t, k)
for t, k in ((10.53, .35), (11.47, .40), (17.611, .25), (21.87, .20), (24.704, .30), (25.653, .55), (28.0, .60)): film.hentak(t, k)
film.guncang(10.45, 11.6, .8); film.guncang(4.6, 5.3, .5)
for t, a in ((2.027, 'atas'), (8.64, 'kiri'), (12.416, 'kanan'), (17.141, 'bawah'), (21.87, 'kiri'), (29.429, 'kanan'), (33.205, 'atas')): film.sapu(t, a)
film.redup(18.80, 19.08, .15)              # gelap di bagian sepi lagu
for t in DETIK: film.bunyi(t, 'ketuk', .5)
for t, n, k in ((4.587, 'dentum', .7), (10.53, 'air', .7), (15.253, 'kaca', .8), (15.253, 'hantam', .8), (15.723, 'hantam', .7), (19.98, 'lonceng', .6), (23.755, 'kaca', .9), (25.653, 'hantam', .8), (26.581, 'hantam', .9), (28.0, 'dentum', .8), (30.368, 'hantam', .8), (31.317, 'lonceng', .5)): film.bunyi(t, n, k)
