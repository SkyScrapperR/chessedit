"""Adegan gagasan: tiap adegan menerjemahkan SATU kejadian catur jadi satu gambar yang mustahil di papan sungguhan.

Pin jadi rantai, promosi jadi bayangan yang lebih besar dari pemiliknya, mat jadi kurungan cahaya di petak yang benar benar tertutup.
Yang mana cocok untuk partai mana ditentukan motif.py. Semua menerima pilihan yang sama dengan adegan lain."""
from .adegan import *
from .adegan import _lensa, _tanah, _papan, _Ruang
from . import adegan as _D
import chess

def _ubin(lok, putih, sk=1., tebal=.16, induk=None, me_={}):
    """Satu petak papan. Jalanya dipakai bersama supaya ratusan petak tetap ringan."""
    k = ('ubinputih' if putih else 'ubinhitam')
    if k not in A._RESEP: A._RESEP[k] = (lambda: _marmer_('ubinputih', '#e9dfcb', '#b9a98b')) if putih else (lambda: _marmer_('ubinhitam', '#0b0c10', '#2c3340'))
    h, b = .485, .045; v = [(x*h, y*h, z) for z in (-tebal, -b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]+[(x*(h-b), y*(h-b), 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(3, 2, 1, 0), (8, 9, 10, 11)]+[(a+i, a+(i+1) % 4, a+4+(i+1) % 4, a+4+i) for a in (0, 4) for i in range(4)]
    m = bpy.data.meshes.get('ubin_'+k) or jala('ubin_'+k, v, f, k, False)
    return taruh(m, lok, sk=sk, induk=induk, nama='ubin')
def _marmer_(n, a, b_): b = Bahan(n, a, .16, 0., Coat_Weight=.5); d = b.derau(3.2, 9, .62, 1.4); b.ke(b.campur(b.rentang(d, .46, .62), a, b_), 'Base Color'); return b
def _bintang(n=420, jauh=60, benih=3, warna_='#e6efff'):
    rs = np.random.RandomState(benih); m = pijar('bintang'+warna_, warna_, 6.).m; me = putaran([(0, -1), (.8, 0), (0, 1)], m, 5)
    for _ in range(n):
        a, e = rs.uniform(-1.3, 1.3), rs.uniform(-1.2, 1.25); q = jauh*rs.uniform(.8, 1.1); taruh(me, (q*math.sin(a)*math.cos(e), q*math.cos(a)*math.cos(e), q*math.sin(e)), sk=rs.uniform(.03, .11)*rs.choice([1, 1, 1, 1.9]), nama='debu').visible_shadow = False
def _bumi(lok, r, terang='#cfe0ff', gelap='#20304e', kuat=1.4):
    """Bulan atau planet besar bercahaya di latar."""
    b = Bahan('planet', '#000000', 1., kabut=0); d = b.derau(2.4/r, 10, .6, .4); e = b.n('ShaderNodeEmission'); b.nt.links.new(b.campur(b.rentang(d, .38, .62), terang, gelap), e.inputs[0]); e.inputs[1].default_value = kuat; b.nt.links.new(e.outputs[0], b.o.inputs[0]); o = taruh(putaran([(r*math.sin(a), -r*math.cos(a)) for a in np.linspace(0, math.pi, 40)], b.m, 72), lok, nama='langit'); o.visible_shadow = False; return o
def _anak(o): return [q for a in o.children for q in [a]+_anak(a)]
def _ketuk(c, mulai=None): return [k for k in c.K if (c.a if mulai is None else mulai)-.02 <= k <= c.z+.3]

@adegan(.5)
@pilihan('baris')
def terbalik(c, s):
    """Dua papan saling berhadapan: tokoh di lantai, seluruh pasukan musuh menggantung di langit langit. Kamera berguling sampai atas jadi bawah. Untuk masuk wilayah musuh atau keadaan yang berbalik."""
    suasana(s, '#0a1230', .030); langit(s, '#050817', '#1b2c66', .6); H = 4.9; T0 = c.pukul if c.pukul is not None else c.a+.45*(c.z-c.a); T = c.T
    for x in range(-5, 6):
        for y in range(-3, 10): _ubin((x, y, 0), (x+y) % 2 == 0); _ubin((x, y, H), (x+y) % 2 == 1).rotation_euler = (math.pi, 0, 0)
    L = kosong((0, 0, H)); J = 'rnbqkbnr'
    for i in range(8):
        for y, j in ((4.2, J[i]), (3.0, 'p'), (6.6, J[i]), (5.4, 'p')): g = kosong((i-3.5, y, 0), (180, 0, 0), induk=L); T.badan(j, T.musuh, g)
    p = T.buat((0, .2, 0), 0, (.9*c.m, .1, .3), (.7*c.m, -.8)); lampu('AREA', (0, 2.6, H-.25), 260, '#8fa8ff', (7, 4), (0, 2.6, 0)); lampu('AREA', (0, 2.2, .3), 420, '#ff8a4a', (6, 3), (0, 4.2, H)); lampu('SPOT', (-2.6*c.m, -2.6, 2.6), 420, '#ffe2b8', .3, (0, .2, .6), 40); lampu('AREA', (0, 9.5, 2.4), 900, '#5f7dff', (9, 4), (0, 0, 2.4)); debu(260, ((-3, -3, .1), (3, 7, H-.2)), '#cfe0ff', 6., (.003, .008), .5); k = _lensa(52, 5.); m = c.m; kl = lampu('POINT', (0, 1, H/2), 0, '#ffffff', .6)
    def gerak(t):
        u = c.u(t); g = halus((t-T0+.28)/.62); kl.data.energy = 500*c.nyala(t); p.location.z = c.lompat(t, .2)*(1-g); k.location = (m*(1.1-1.5*u), -5.6+1.1*u, 1.5+1.9*halus(u*1.2)+c.getar(t)); hadap(k, (0, 2.4, 2.15+.45*g), m*(4+180*g-8*u)); k.data.dof.focus_distance = 5.4; return [p, (kl.data, 'energy')]
    return gerak
@adegan(.35)
def tangga(c, s):
    """Petak papan melayang di angkasa dan mengunci satu per satu jadi tangga, tepat sebelum tokoh mendarat di tiap ketukan. Untuk pion yang berjalan jauh atau tokoh yang terus naik."""
    suasana(s, '#0b0f2a', .012); langit(s, '#03040d', '#23204f', .7); _bintang(); m = c.m; K = _ketuk(c); per = c.film.jarak_ketukan(); K = [K[0]-per if K else c.a-per]+(K or [c.a]); K += [K[-1]+per*i for i in range(1, 7)]; _bumi((9*m, 46, 15), 9.5, '#ffd9b0', '#7a4a6a', 1.5)
    P = [np.array([.95*i*m, .12*math.sin(i*1.3), .52*i]) for i in range(len(K))]; U = []
    for i, q in enumerate(P): U.append((_ubin(tuple(q), i % 2 == 0, 1.15, .2), q, i))
    rs = np.random.RandomState(4); R = []
    for _ in range(34): i = rs.randint(0, len(P)); q = P[i]+[rs.uniform(-4, 4), rs.uniform(1.6, 9), rs.uniform(-3.5, 4.5)]; o = _ubin(tuple(q), rs.rand() < .5, rs.uniform(.5, 1.4)); R.append((o, q, rs.randn(3), rs.rand()*6))
    for _ in range(9): i = rs.randint(0, len(P)); q = P[i]+[rs.uniform(-4, 4), rs.uniform(3., 10), rs.uniform(-3, 4)]; g = kosong(tuple(q)); c.T.badan('pnbrqp'[rs.randint(6)], c.T.musuh, g); g.scale = (rs.uniform(.8, 1.7),)*3; R.append((g, q, rs.randn(3), rs.rand()*6))
    p = c.T.buat(tuple(P[0]), 0, (-.95*m, .1, .15), (-.7*m, -.8), 1.6, tinggi=1.3); f1 = lampu('AREA', (0, 0, 0), 330, '#ffd9b0', 1.2); f2 = lampu('AREA', (0, 0, 0), 420, '#7f8dff', 2.); f3 = lampu('POINT', (0, 0, 0), 0, '#fff0d0', .2); k = _lensa(40, 3.4)
    def gerak(t):
        n = max(0, sum(1 for q in K if q <= t)-1); n = min(n, len(P)-2); d = K[n+1]-K[n]; w = max(0, min(1, (t-K[n]-.38*d)/(.62*d))); q = P[n]+(P[n+1]-P[n])*w; h = .55*math.sin(math.pi*w); p.location = tuple(q+[0, 0, h]); p.rotation_euler = (0, m*.24*math.sin(math.pi*w), 0); j = P[0]+(P[-1]-P[0])*max(0, min(1, (t-K[0]-.3*d)/(K[-1]-K[0]))); u = c.u(t); O = [p]
        for o, a, i in U: x = keluar((t-(K[i]-1.55*per))/(1.1*per), 3) if i > 1 else 1.; dn = math.exp(-(t-K[i])/.12)*.07 if t >= K[i] else 0; o.location = tuple(a+np.array([(1-x)*2.2*(-1)**i, (1-x)*3., -(1-x)*3.-dn])); o.rotation_euler = ((1-x)*2.4, (1-x)*1.7, 0); O.append(o)
        for o, a, r, f in R: o.location = tuple(a+np.array([0, 0, .25*math.sin(t*.9+f)])); o.rotation_euler = tuple(f+r*t*.25); O.append(o)
        f1.location = tuple(j+[-2.2*m, -2.8, 2.6]); f2.location = tuple(j+[2.6*m, 2.4, 1.6]); f3.location = tuple(q+[0, -.6, .1]); f3.data.energy = 60*math.exp(-(t-K[n])/.1)
        for l, e in ((f1, .6), (f2, .7)): hadap(l, tuple(j+[0, 0, e]))
        k.location = tuple(j+[m*(-2.4+3.4*u), -7.9+.9*u, 2.7-2.6*u]); hadap(k, tuple(j+[.35*m, 0, 1.0]), m*(-7+11*u)); k.data.dof.focus_distance = (Vector(k.location)-Vector(tuple(q))).length; return O+[f1, f2, f3, (f3.data, 'energy')]
    return gerak
@adegan(.6)
def domino(c, s):
    """Barisan musuh raksasa roboh berantai seperti domino, dimulai dari satu sentuhan tokoh di pukulan. Untuk korban beruntun atau satu langkah yang meruntuhkan semuanya. Wajib ada pukul."""
    suasana(s, '#3a1c10', .034); langit(s, '#140807', '#c0562a', .9, '#ff9a5a'); b = Bahan('lantaidomino', '#1a0f0c', .12); d = b.derau(1.4, 8, .6); b.ke(b.rentang(d, .3, .7, .06, .34), 'Roughness'); _tanah(b.m, 40, -10, 70); T0 = c.pukul if c.pukul is not None else c.a+.3; m = c.m; N = 15; me = 2.35; B_ = []; q, a = np.array([.2*m, .9]), math.radians(90-24*m)
    for i in range(N):
        a += math.radians(8.5*m*math.sin(i*.55+.6)); q = q+1.12*np.array([math.cos(a), math.sin(a)]); g = kosong((*q, 0), (0, 0, math.degrees(a)-90)); r = kosong(induk=g); o = kosong((0, .36, 0), induk=r); r.location = (0, .0, 0); o.location = (0, -.36, 0); g.location = (q[0]+.36*math.cos(a), q[1]+.36*math.sin(a), 0); j = 'prpnpbprpq'[i % 10]; sk = me/TINGGI[j]*(.86 if j == 'p' else 1); d_ = kosong(induk=o); d_.scale = (sk,)*3; c.T.badan(j, c.T.musuh, d_); B_.append((r, i, q.copy()))
    p = c.T.buat((-.35*m, -.55, 0), 90 if m > 0 else 0, (-.6*m, -.4, .3), (-.7*m, -.8), 1.4, tinggi=.95); p['tokoh'] = 0; lampu('AREA', (0, 16, 5), 3800, '#ff9a5a', (16, 6), (0, 3, 1)); lampu('AREA', (-3.5*m, -3, 4.5), 620, '#ffd8b0', 1.6, (0, 2, 1)); lampu('AREA', (4.5*m, 4, 3.5), 520, '#6f8cff', 2., (0, 5, 1)); debu(260, ((-4, -3, .05), (4, 14, 3.5)), '#ffb070', 7., (.003, .009), .3); rs = np.random.RandomState(2); ds = putaran([(0, -1), (.8, -.4), (.8, .4), (0, 1)], Bahan('kepul', '#caa890', 1., Emission_Color='#ff9a5a', Emission_Strength=.15).m, 6); S = [(taruh(ds, sk=rs.uniform(.008, .03), nama='serbuk'), rs.randint(0, N), rs.randn(3), rs.uniform(.6, 2.)) for _ in range(150)]; k = _lensa(46, 5.); dt = min(.16, (c.z-T0)*.78/N)
    def gerak(t):
        u = c.u(t); w = t-T0; O = [p]
        for r, i, _ in B_: x = max(0, (w-i*dt)/.42); r.rotation_euler = (-math.radians(72 if i < N-1 else 88)*min(1, x*x)*(1+.0*x), 0, 0); O.append(r)
        for o, i, r, v in S: x = max(0, w-i*dt-.36); q = B_[i][2]; o.location = (q[0]+r[0]*x*v, q[1]+1.2+r[1]*x*v, .05+abs(r[2])*v*x-1.6*x*x) if x > 0 else (0, 0, -3); O.append(o)
        j = halus((w+.12)/.2)*(1-.6*halus((w-.1)/.5)); p.location = (-.35*m+.28*m*j, -.55+.42*j, .12*math.sin(math.pi*min(1, max(0, (w+.2)/.2)))); f = max(0, min(1, w/(N*dt+.3))); f = f*f*(3-2*f); k.location = (m*(-1.9+1.5*f+.4*u), -3.9+4.0*f, .55+2.5*f+c.getar(t)); hadap(k, (m*(.15+.8*f), 2.2+5.6*f, 1.25-.35*f), m*(-7+10*u)); k.data.dof.focus_distance = 4.2+1.6*f; return O
    return gerak
@adegan(.4)
@pilihan('wujud')
def bayangan(c, s):
    """Tokoh kecil di depan tembok tua, tapi bayangannya buah yang jauh lebih besar (wujud='q'). Di pukulan bayangan aslinya membesar dan berubah. Untuk promosi, langkah yang diremehkan, atau niat tersembunyi."""
    suasana(s, '#1a1008', .02); m = c.m; w = Bahan('tembok', '#8a7258', .9); d = w.derau(1.1, 10, .68, .5); e = w.derau(9, 6, .7); w.ke(w.campur(w.rentang(d, .35, .68), '#a98d6b', '#57422f'), 'Base Color'); w.tonjol(w.mat('ADD', d, w.mat('MULTIPLY', e, .3)), .5, .06); taruh(jala('dinding', [(-9, 3.4, -1), (9, 3.4, -1), (9, 3.4, 11), (-9, 3.4, 11)], [(0, 1, 2, 3)], w.m, False)); f = Bahan('lantaitua', '#4a3828', .45); g = f.derau(2.2, 9, .65); f.ke(f.campur(f.rentang(g, .35, .65), '#5e4833', '#2a1f17'), 'Base Color'); f.tonjol(g, .3, .03); _tanah(f.m, 9, -8, 3.4)
    T0 = c.pukul if c.pukul is not None else c.a+.45*(c.z-c.a); p = c.T.buat((0, 0, 0), 0, (.8*m, .1, .15), (.7*m, -.8), 1.2, tinggi=.8); S = (-.25*m, -2.7, .34); B2 = {}
    for q in _anak(p): q.visible_shadow = False
    def siluet(j, tinggi):
        g = kosong((0, -.85, 0)); d = kosong(induk=g); d.scale = (tinggi/TINGGI[j],)*3
        if j == 'n': d.rotation_euler.z = math.radians(-8*m)
        c.T.badan(j, c.T.sisi, d)
        for o in _anak(g): o.visible_camera = o.visible_glossy = False
        return g
    A1, A2 = siluet(c.T.buah, .74), siluet(c.o.get('wujud') or (c.T.jadi if c.T.jadi != c.T.buah else 'q' if c.T.buah != 'q' else 'k'), 1.12); l = lampu('SPOT', S, 3400, '#ffb464', .035, (0, 3.4, 2.4), 96); lampu('AREA', (2.6*m, -1.4, 2.2), 34, '#7f9cff', 1.4, (0, 0, .5)); lampu('AREA', (-1.7*m, -2.2, 1.6), 26, '#ffd0a0', .7, (0, 0, .5)); debu(150, ((-2, -2.4, .1), (2, 3, 3.6)), '#ffcf90', 6., (.0025, .006)); k = _lensa(44, 4.5)
    for sx in (-1, 1): kandelabra((sx*2.35, 2.5, 0), 1.35, 5, 3., 10*sx)
    def gerak(t):
        u = c.u(t); x = halus((t-T0+.06)/.30); A1.scale = (max(.001, 1-x),)*3; y = max(.001, x*(1+.16*math.exp(-max(0, t-T0-.2)/.10)*math.sin((t-T0)*26))); A2.scale = (y,)*3; l.data.energy = 3400*(1+.06*math.sin(t*13)+.04*math.sin(t*29))*(1+.8*c.nyala(t)); l.location = (S[0]+.04*math.sin(t*9), S[1], S[2]+.02*math.sin(t*11)); k.location = (m*(1.2-1.5*u), -5.9+.9*u, .75+.65*u+c.getar(t)); hadap(k, (0, 1.2, 1.62+.2*u), m*(5-7*u)); k.data.dof.focus_distance = -k.location.y+.6; return [A1, A2, l, (l.data, 'energy')]
    return gerak
@adegan(.55)
def bola_kaca(c, s):
    """Tokoh terkurung di bola salju di atas meja, musuh raksasa menatap dari luar, kacanya retak di pukulan. Untuk mat sesak, buah yang terjebak, atau tidak ada jalan keluar."""
    suasana(s, '#120a06', .03); m = c.m; me = Bahan('meja', '#2a140a', .22, 0., Coat_Weight=.4); d = me.derau(1.1, 8, .6, 1.8, me.koor('Object', (1, 9, 1))); me.ke(me.campur(me.rentang(d, .35, .65), '#5a2c14', '#2a120a'), 'Base Color'); _tanah(me.m, 14, -8, 14); R = 1.28; zc = 1.42; T0 = c.pukul if c.pukul is not None else c.z-.6; G = kosong((0, 0, 0))
    taruh(putaran([(0, 0), (1.02, 0), (1.06, .05), (1.0, .12), (.94, .20), (.98, .30), (.90, .36), (0, .36)], 'emas', 72), induk=G); a0 = math.asin(.86/R)
    b = Bahan('bola', '#ffffff', .0, kabut=0); lw = b.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .32; gl = b.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; tr = b.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.93, .97, 1, 1); fr = b.n('ShaderNodeMixShader'); b.nt.links.new(b.mat('ADD', b.mat('MULTIPLY', lw.outputs['Facing'], .62), .03), fr.inputs[0]); b.nt.links.new(tr.outputs[0], fr.inputs[1]); b.nt.links.new(gl.outputs[0], fr.inputs[2]); b.nt.links.new(fr.outputs[0], b.o.inputs[0]); o = taruh(putaran([(R*math.sin(q), zc-R*math.cos(q)) for q in np.linspace(a0, math.pi, 60)], b.m, 96), induk=G, nama='kaca'); o.visible_shadow = False
    sj = Bahan('saljubola', '#eef4ff', .7, Subsurface_Weight=.1); sj.tonjol(sj.derau(9, 7, .6), .3, .02); taruh(putaran([(0, .62), (.35, .60), (.7, .52), (.92, .40), (.9, .37)], sj.m, 48), induk=G); rs = np.random.RandomState(5)
    for i in range(7): a = rs.uniform(.3, math.pi-.3) if i < 6 else 0; x, y = .72*math.cos(a), .62*math.sin(a); g = kosong((x, y, .47), (rs.uniform(-20, 20), rs.uniform(-20, 20), 0), induk=G); g.scale = (rs.uniform(.30, .42),)*3; c.T.badan('ppnbr'[i % 5], c.T.sisi, g)
    p = c.T.buat((0, -.12, .58), 0, (.8*m, .1, .2), (.7*m, -.8), 1.5, tinggi=.95); p.parent = G
    raja = kosong((1.0*m, 5.2, -.6), (0, 0, 0)); c.T.badan('k', c.T.musuh, raja); raja.scale = (3.5,)*3
    fl = putaran([(0, -1), (.8, 0), (0, 1)], pijar('serpihsalju', '#ffffff', 1.6).m, 5); F = [(taruh(fl, sk=rs.uniform(.006, .016), nama='debu'), rs.uniform(0, TAU), rs.uniform(.15, 1.05), rs.uniform(-.7, 1.), rs.uniform(.5, 1.6)) for _ in range(260)]
    rt = pijar('retak', '#e9f6ff', 5.).m; Q = []   # retakan menjalar dari satu titik di sisi kamera
    def di_bola(a, e): return np.array([R*1.004*math.sin(a)*math.cos(e), -R*1.004*math.cos(a)*math.cos(e), zc+R*1.004*math.sin(e)])
    for i in range(11):
        a, e, h = .42*m, .42, i/11*TAU+rs.uniform(-.2, .2); L = [di_bola(a, e)]
        for _ in range(9): h += rs.normal(0, .33); a += .085*math.cos(h); e += .085*math.sin(h); L.append(di_bola(a, e))
        g = taruh(pipa(L, .0038, rt, res=1), nama='retak'); g.data.bevel_factor_end = 0.; g.parent = G; Q.append(g)
    lampu('AREA', (-2.6*m, -2.6, 3.4), 170, '#ffd9ac', .8, (0, 0, 1.2)); lampu('AREA', (2.8*m, 1.6, 2.6), 240, '#7fb0ff', 1., (0, 0, 1.2)); lampu('SPOT', (-3*m, 1.4, 4.6), 1100, '#ff9a5a', .4, (1.*m, 5.2, 4.), 46); lampu('POINT', (0, -.2, 2.35), 14, '#ffffff', .2)
    for sx in (-1, 1): kandelabra((sx*3.0, 3.4, 0), 1.9, 5, 9., 20*sx)
    k = _lensa(40, 2.8)
    def gerak(t):
        u = c.u(t); w = t-T0; g = math.exp(-w/.12)*(w >= 0); G.location = (.03*g*math.sin(t*90), 0, .0); G.rotation_euler = (0, .03*g*math.cos(t*80), 0); O = [G, p, raja]; raja.rotation_euler = (math.radians(9*halus(u*1.3)), 0, 0); p.location.z = .58+.30*c.lompat(t, .5)
        for o, a, r, z, v in F: q = a+t*v*1.5; h = ((z+t*.22*v+1) % 1.85)-.95; x = min(r, .98*math.sqrt(max(.01, R*R-h*h))-.05); o.location = (x*math.cos(q), x*math.sin(q), zc+h) if h > -.78 else (0, 0, -3); O.append(o)
        for i, o in enumerate(Q): o.data.bevel_factor_end = keluar((w+.01)/(.16+.02*i), 3)*(.55 if w < .45 else 1.) if w > -.01 else 0.; O.append((o.data, 'bevel_factor_end'))
        k.location = (m*(-1.5+1.7*u), -6.0+1.5*u, 1.35+.5*u+.02*g*math.sin(t*95)); hadap(k, (.12*m, 0, 1.75-.1*u), m*(-6+7*u)); k.data.dof.focus_distance = -k.location.y-.6; return O
    return gerak
@adegan(.6)
@pilihan('ikut', 'tempat', 'cahaya', 'benda')
def kurungan(c, s):
    """Raja musuh di papan sungguhan, tiang cahaya jatuh menutup petak larinya satu per satu di tiap ketukan. Petaknya dihitung dari posisi sebenarnya. Untuk mat dan penutup serangan."""
    _D._alas(c, s); P = _papan(c); G = c.film.permainan; B0 = papan_dari(G['fen']); g = -1 if G['balik'] else 1; lawan = c.T.sisi == 'hitam'   # warna raja musuh
    for x, d in zip(G['langkah'], G['detik']):
        if d <= c.z-.2: B0.push_san(x)
    kr = B0.king(lawan); X = np.array(titik(kr)[:2])*g; tutup = [q for q in chess.SquareSet(chess.BB_KING_ATTACKS[kr]) if B0.attackers(not lawan, q) or (B0.piece_at(q) and B0.piece_at(q).color == lawan)]; serang = [q for q in tutup if B0.attackers(not lawan, q)]; pusat = [q for q in serang if B0.piece_at(q) is None]; pusat = pusat if len(pusat) >= 3 or not B0.is_check() else tutup; K = _ketuk(c); T0 = c.pukul if c.pukul is not None else (K[0] if K else c.a); K = [q for q in K if q >= T0-.02] or [T0]; w_ = c.T.warna if c.T.warna.lower() not in ('#000000', '#ffffff') else '#ff2a1a'; mt = pijar('tiang', w_, 9.).m; O_ = []
    if not pusat: raise ValueError('kurungan: raja musuh belum terkurung di detik %.2f. Pakai sesudah langkah skak atau mat oleh sisi tokoh' % c.z)
    n = max(1, len(pusat)); tiap = [K[min(len(K)-1, i*len(K)//n)]+.05*(i % 2) for i in range(n)]
    h_ = 2.9 if any(B0.piece_at(q) is None for q in pusat) else 1.75
    for q, t0 in zip(pusat, tiap):
        x, y = np.array(titik(q)[:2])*g; e = kosong((x, y, 0)); r = np.array([(-.43, -.43), (.43, -.43), (.43, .43), (-.43, .43)])
        for a, b in r: taruh(pipa([(a, b, .02), (a, b, h_)], .016, mt, res=1), induk=e, nama='cahaya')
        for z in (.03,): taruh(pipa([(*v, z) for v in r], .022, mt, putus=True, res=1), induk=e, nama='cahaya')
        O_.append((e, t0))
    l = lampu('POINT', (*X, 1.9), 0, w_, .5); lampu('SPOT', (X[0]-2, X[1]-5, 5.5), 900, '#ffe0c0', .3, (*X, .7), 34); k = _lensa(42, 4.5); m = c.m if 'balik' in c.o else (1 if X[0] < .6 else -1)
    if P.tokoh is not None: P.tokoh['tokoh'] = 0
    rj = next(P.obj[i] for i, J in P.jejak.items() if P.jenis[i] == 'k' and np.allclose(np.array([q[1] for q in J if q[1] is not None and q[0] <= c.z-.2][-1][:2]), titik(kr)[:2], atol=.02)); rj['tokoh'] = 1
    def gerak(t):
        u = c.u(t); O = P.gerak(t); e = 0
        for o, t0 in O_: w = t-t0; o.location.z = 6*(1-keluar((w+.10)/.10, 2)) if w > -.11 else 40; o.scale.z = 1; e = max(e, math.exp(-w/.12) if w >= 0 else 0); O.append(o)
        l.data.energy = 30+300*e; a = math.radians(-90+m*(38-64*u)); r = 5.6-1.3*u; k.location = (X[0]+r*math.cos(a), X[1]+r*math.sin(a), 3.9-1.3*u+.03*e*math.sin(t*93)); hadap(k, (X[0], X[1], .95+.25*u), m*(7-10*u)); k.data.dof.focus_distance = (Vector(k.location)-Vector((*X, .7))).length; return O+[(l.data, 'energy')]
    return gerak
@adegan(.7)
def rantai(c, s):
    """Tokoh ditahan empat rantai raksasa di bengkel besi yang membara, rantainya tegang tiap ketukan lalu putus di pukulan. Untuk pin, buah yang tertahan, atau serangan yang akhirnya lepas. Wajib ada pukul."""
    suasana(s, '#2a0f08', .045); langit(s, '#0a0403', '#5a1c0c', .6); m = c.m; b = Bahan('besilantai', '#1b1a1c', .38, .9); d = b.derau(1.6, 9, .66); b.ke(b.rentang(d, .3, .7, .2, .6), 'Roughness'); b.tonjol(b.derau(14, 6), .25, .02); _tanah(b.m); T0 = c.pukul if c.pukul is not None else c.a+.55*(c.z-c.a); me = []; ob = c.T.buah; z, r = LEHER[ob]; q0 = np.array([0, 0, z*1.05/TINGGI[ob]]); rs = np.random.RandomState(6)
    a = np.linspace(0, TAU, 24, endpoint=False); L_ = [(.105*math.cos(x)*(1 if abs(math.cos(x)) < .72 else .94), 0, .068*math.sin(x)) for x in a]; mt = pipa(L_, .022, 'besi', putus=True, res=2); J = []
    for i, (x, y, h) in enumerate(((-3.4, 1.8, 3.3), (3.4, 1.8, 3.3), (-2.6, -1.4, .15), (2.6, -1.4, .15))):
        A_ = np.array([x, y, h]); D = q0-A_; n = int(np.linalg.norm(D)/.165); uu = D/np.linalg.norm(D)
        taruh(putaran([(0, 0), (.16, 0), (.17, .04), (.10, .12), (0, .13)], 'besi', 24), tuple(A_-uu*.05), nama='besi').rotation_euler = Vector(tuple(uu)).to_track_quat('Z', 'Y').to_euler()
        for k_ in range(n):
            f = (k_+.5)/n; o = taruh(mt, nama='rantai'); J.append((o, A_, f, i, k_, rs.randn(3), rs.uniform(.5, 1.6), np.linalg.norm(D)))
    taruh(pipa([(r*1.22*1.05/TINGGI[ob]*math.cos(x), r*1.22*1.05/TINGGI[ob]*math.sin(x), q0[2]) for x in a], .034, 'besi', putus=True), nama='gelang'); p = c.T.buat((0, 0, 0), 0, (.8*m, .1, .4), (.7*m, -.8), 1.5); g = bpy.data.objects['gelang']
    for sx in (-1, 1):
        for y in (3.4, 7.2, 11.): taruh(putaran([(0, 0), (.62, 0), (.62, .3), (.46, .4), (.42, 4.6), (.6, 4.8), (.6, 5.2), (0, 5.2)], 'besi', 28), (sx*3.0, y, 0)); lampu('AREA', (sx*2.2, y+1.2, .4), 220, '#ff7a3c', .8, (sx*3., y+1., 3))
    lampu('AREA', (0, 5.5, 3.2), 1500, '#ff6a24', (5, 3), (0, 0, .7)); lampu('AREA', (0, 2.2, 5.5), 1600, '#ff7a34', (6, 2), (0, 9, 1.8)); taruh(putaran([(0, 0), (1.15, 0), (1.2, .1), (1.2, .5), (1.05, .5), (1.0, .3), (0, .3)], 'besi', 48), (0, 7.4, 0)); taruh(putaran([(0, .42), (1.0, .42)], pijar('leburan', '#ff8a2a', 14.).m, 40), (0, 7.4, 0)); berkas_cahaya((0, 7.4, .5), (0, 7.4, 6.), 1., 1.6, '#ff7a2a', .5); lampu('SPOT', (-2.2*m, -3.2, 3.2), 420, '#ffd6a8', .3, (0, 0, .6), 36); lampu('AREA', (2.6*m, -1.6, 2.), 70, '#7f9cff', 1., (0, 0, .7)); debu(300, ((-2.6, -3, .02), (2.6, 7, 4)), '#ff7a28', 20., (.003, .008), 1., 7); kl = lampu('POINT', (0, -.8, 1.), 0, '#fff0d0', .3); k = _lensa(40, 3.4)
    def gerak(t):
        w = t-T0; u = c.u(t); tg = halus((t-c.a)/max(.2, T0-c.a)); ge = .028*tg*math.sin(t*61)*(w < 0); j = c.lompat(t, .10)*(w < 0)+(.62*math.sin(math.pi*min(1, w/.5)) if 0 <= w < .5 else 0); ps = np.array([ge, 0, j]); p.location = tuple(ps); p.rotation_euler = (0, ge*2, 0); O = [p, g, (kl.data, 'energy')]; kl.data.energy = 560*c.nyala(t); g.location = tuple(ps) if w < 0 else (0, -.4*w, max(-1.2*w, -.9)); g.scale = (1,)*3 if w < .02 else (.001,)*3
        for o, A_, f, i, n_, r_, v, pj in J:
            B_ = q0+ps; D = B_-A_; q = A_+D*f; q = q+np.array([0, 0, -.22*(1-tg)*4*f*(1-f)+.012*tg*math.sin(t*70+f*30)]); uu = Vector(tuple(D)).normalized()
            if w > 0: x = min(w, .22)+.55*max(0, w-.22); q = q+(-np.array(uu)*1.9+r_*.55)*v*x*(.35+f)+np.array([0, 0, 1.2*x-2.1*x*x]); q[2] = max(.03, q[2])
            o.location = tuple(q); e = uu.to_track_quat('X', 'Z').to_euler(); o.rotation_euler = e; o.rotation_euler.x += (math.pi/2 if n_ % 2 else 0)+(r_[0]*w*5 if w > 0 else 0); o.rotation_euler.y += r_[1]*w*4 if w > 0 else 0; O.append(o)
        k.location = (m*(1.7-2.5*u), -4.3-.5*halus(w/.3)+.5*u, .55+.55*u+c.getar(t, .05)); hadap(k, (0, 0, .98), m*(8-12*u)); k.data.dof.focus_distance = -k.location.y; return O
    return gerak
@adegan(.45)
def jatuh(c, s):
    """Tokoh jatuh di lorong tanpa dasar yang dindingnya papan catur penuh buah. Kamera ikut jatuh dari atas. Untuk pengorbanan, buah yang lepas, atau taruhan yang nekat."""
    suasana(s, '#0a1636', .038); langit(s, '#02040c', '#0a1430', .3); W = 2.5; m = c.m; Z = 30; rs = np.random.RandomState(9)
    for z in range(-Z, 4):
        for i in range(5):
            x = i-2.
            for rot, lok in (((90, 0, 0), (x, W, z)), ((90, 0, 180), (x, -W, z)), ((90, 0, 90), (-W, x, z)), ((90, 0, -90), (W, x, z))): o = _ubin(lok, (i+z) % 2 == 0, 1.); o.rotation_euler = [math.radians(q) for q in rot]
    for _ in range(64):
        z = rs.uniform(-Z, 2); sd = rs.randint(4); x = rs.randint(-2, 3); j = 'pppnbrq'[rs.randint(7)]; lok, rot = (((x, W, z), (90, 0, 0)), ((x, -W, z), (-90, 0, 0)), ((-W, x, z), (0, 90, 0)), ((W, x, z), (0, -90, 0)))[sd]; g = kosong(lok, rot); c.T.badan(j, 'putih' if rs.rand() < .5 else 'hitam', g)
    v = (Z-9)/max(1.2, c.z-c.a); p = c.T.buat((0, 0, 0), 0, (.1, -.2, .95), (.3, -.9), 2.2, tinggi=1.15); R_ = [(taruh(pipa([(0, 0, 0), (0, 0, rs.uniform(.5, 1.5))], .006, pijar('garisangin', '#bcd4ff', 2.2).m, res=1), nama='hujan'), rs.uniform(-1.9, 1.9), rs.uniform(-1.9, 1.9), rs.uniform(0, 7)) for _ in range(70)]
    dasar = pijar('dasarcahaya', c.T.warna, 4.5).m; taruh(jala('cahaya', [(-W, -W, -Z), (W, -W, -Z), (W, W, -Z), (-W, W, -Z)], [(0, 1, 2, 3)], dasar, False)); l1 = lampu('AREA', (0, 0, 0), 330, '#ffe0b8', 1.2); l2 = lampu('AREA', (0, 0, 0), 420, '#6f9cff', 1.6); l3 = lampu('POINT', (0, 0, 0), 60, '#ffffff', .5); k = _lensa(62, 3.6)
    def gerak(t):
        w = t-c.a; u = c.u(t); z = -2.-v*w*(.72+.28*u); lepas = c.pukul is not None and t >= c.pukul; p.location = (.18*math.sin(t*1.7), .16*math.cos(t*2.1), z); p.rotation_euler = (math.radians(38+30*math.sin(t*1.3)), math.radians(26*math.sin(t*1.9)), m*t*1.1); O = [p, l1, l2, l3]
        for o, x, y, q in R_: o.location = (x, y, z-5+((q+t*9) % 9)); O.append(o)
        l1.location = (1.6*m, -1.5, z+2.4); l2.location = (-1.7*m, 1.6, z-.8); l3.location = (0, 0, z+3.6)
        for l in (l1, l2): hadap(l, tuple(p.location))
        a = m*(t*.55); k.location = (.9*math.cos(a), .9*math.sin(a)-.4, z+4.4-1.4*u+c.getar(t)); hadap(k, (p.location.x*.9, p.location.y*.9+.02, z-.1), m*(20+75*u)); k.data.dof.focus_distance = 4.1-1.2*u; return O
    return gerak
@adegan(.55)
def gelombang(c, s):
    """Papan hidup: tiap pendaratan tokoh mengirim gelombang kejut, petak naik turun seperti laut dan buah musuh terlempar. Untuk langkah diam yang mengubah segalanya atau hentakan lagu."""
    suasana(s, '#081a2a', .035); langit(s, '#030912', '#14506a', .7); T = c.T; U = []; n = 9; rs = np.random.RandomState(3); m = c.m; K = _ketuk(c); K = ([c.pukul]+[q for q in K if q > c.pukul+.2]) if c.pukul is not None else K; me = {}
    for x in range(-n, n+1):
        for y in range(-4, 2*n-2):
            o = _ubin((x, y, 0), (x+y) % 2 == 0, 1., 1.6); r = math.hypot(x, y); U.append((o, r)); 
    L = []
    for i, (x, y) in enumerate((x, y) for y in range(3, 13, 2) for x in range(-5, 6, 2)): g = kosong((x, y, 0), (0, 0, 0)); T.badan('pprnpbpq'[i % 8], T.musuh, g); L.append((g, x, y, math.hypot(x, y), rs.randn(3)))
    p = T.buat((0, 0, 0), 0, (.8*m, .1, .35), (.7*m, -.8), 1.5); lampu('AREA', (0, 15, 6), 3000, '#3fd0e8', (16, 6), (0, 3, 0)); lampu('SPOT', (-3*m, -3.4, 4.4), 900, '#ffe0b8', .4, (0, .4, .4), 44); lampu('AREA', (4*m, 2, 3.5), 420, '#4f7dff', 2., (0, 2, 0)); kl = lampu('POINT', (0, -.3, .7), 0, T.warna, .3); debu(260, ((-4, -3, .1), (4, 10, 4)), '#9fe8ff', 7., (.003, .008), .6); k = _lensa(46, 4.5)
    def tinggi(r, t):
        z = 0
        for q in K:
            w = t-q
            if w > 0: d = r-w*8.5; z += .62*math.exp(-w/.75)*math.exp(-(d/1.15)**2)*(1 if r > .4 else 0)
        return z
    def gerak(t):
        u = c.u(t); O = [p, (kl.data, 'energy')]; e = max([math.exp(-(t-q)/.12) for q in K if t >= q] or [0]); kl.data.energy = 130*e; nx = [q for q in K if q > t]; d = nx[0]-t if nx else 9; j = min(.62, .92*c.film.jarak_ketukan()); p.location = (0, 0, .75*math.sin(math.pi*d/j)**1.0 if 0 < d < j else 0)
        for o, r in U: o.location.z = tinggi(r, t)-.10*e*(r < .5); O.append(o)
        for g, x, y, r, q in L:
            z = tinggi(r, t); h = tinggi(r, t-.13); g.location = (x, y, max(z, h*1.75)); g.rotation_euler = tuple(.55*q*max(0, h*1.75-z)); O.append(g)
        k.location = (m*(2.3-2.9*u), -5.4+.9*u, 1.1+1.5*u+.035*e*math.sin(t*91)); hadap(k, (0, 1.6, .95), m*(8-11*u)); k.data.dof.focus_distance = -k.location.y; return O
    return gerak
@adegan(.4)
def kota(c, s):
    """Kota malam yang gedungnya buah catur raksasa berjendela menyala, tokoh kecil di jalan basah. Kamera naik dari aspal ke pucuk gedung. Untuk pembuka, orang kecil lawan dunia besar, atau partai pemain modern."""
    suasana(s, '#1a1238', .030); langit(s, '#05040f', '#4a2a6a', .75, '#c05a8a'); m = c.m; b = Bahan('aspal', '#0a0b10', .16); d = b.derau(1.3, 8, .6); b.ke(b.rentang(d, .42, .6, .03, .42), 'Roughness'); b.tonjol(b.derau(30, 4), .12, .01); _tanah(b.m, 40, -10, 80); rs = np.random.RandomState(8); g_ = []
    for i, (wr, ps) in enumerate((('#ffb45a', 9.), ('#7fc8ff', 7.), ('#ff7ab0', 7.))):
        q = Bahan('gedung%d' % i, '#141420', .32, .1); t = q.n('ShaderNodeTexBrick'); t.offset = 0.; q.nt.links.new(q.koor('Generated', (1, 1, 1)), t.inputs['Vector'])
        co = q.n('ShaderNodeTexCoord'); sp = q.n('ShaderNodeSeparateXYZ'); q.nt.links.new(co.outputs['Object'], sp.inputs[0]); an = q.mat('ARCTAN2', sp.outputs[1], sp.outputs[0]); fx = q.mat('FRACT', q.mat('MULTIPLY', an, 46/TAU)); fz = q.mat('FRACT', q.mat('MULTIPLY', sp.outputs[2], 52.)); wn = q.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); cb = q.n('ShaderNodeCombineXYZ'); q.nt.links.new(q.mat('FLOOR', q.mat('MULTIPLY', an, 46/TAU)), cb.inputs[0]); q.nt.links.new(q.mat('FLOOR', q.mat('MULTIPLY', sp.outputs[2], 52.)), cb.inputs[1]); q.nt.links.new(cb.outputs[0], wn.inputs['Vector']); hd = q.mat('GREATER_THAN', wn.outputs['Value'], .52); kt = q.mat('MULTIPLY', q.mat('MULTIPLY', q.mat('GREATER_THAN', fx, .32), q.mat('GREATER_THAN', fz, .42)), hd); q.atur('Emission Color', hexa(wr)); q.ke(q.mat('MULTIPLY', kt, ps*.26), 'Emission Strength'); g_.append(q.m)
    def gedung(j, x, y, h, i):
        me = bidak(j, 'hitam').copy(); me.materials.clear(); me.materials.append(g_[i % 3]); o = taruh(me, (x, y, 0), sk=h/TINGGI[j]); return o
    for i in range(26):
        sx = -1 if i % 2 else 1; y = 2.2+1.45*(i//2); x = sx*(2.7+rs.uniform(0, .6)+(i//2 % 3)*.55); gedung('rbqkpr'[rs.randint(6)] if i > 1 else 'rq'[i], x, y*1.35, rs.uniform(5, 10.5), rs.randint(3))
    gedung('k', .3*m, 27, 19, 1); p = c.T.buat((0, 0, 0), 0, (.9*m, .15, .22), (.7*m, -.8), 1.4)
    for i in range(10): sx = -1 if i % 2 else 1; taruh(pipa([(sx*1.55, 1.2+2.3*(i//2), 0), (sx*1.55, 1.2+2.3*(i//2), 2.2), (sx*1.2, 1.2+2.3*(i//2), 2.35)], .025, 'besi')); lampu('POINT', (sx*1.15, 1.2+2.3*(i//2), 2.25), 34, '#ffc27a' if i % 4 < 2 else '#8fc8ff', .08); taruh(putaran([(0, -.05), (.06, 0), (0, .05)], pijar('lampujalan', '#ffe2b0', 24.).m, 10), (sx*1.15, 1.2+2.3*(i//2), 2.28))
    lampu('AREA', (-2.2*m, -2.8, 2.2), 90, '#ffb0d0', .9, (0, 0, .6)); lampu('AREA', (2.2*m, 1.8, 2.4), 420, '#7fa8ff', 1., (0, 0, .7)); lampu('SPOT', (-1.6*m, 2.4, 3.4), 520, '#ff9ac8', .3, (0, .2, .7), 40); hujan(300, ((-3, -4, 0), (3, 7, 6)), 4, (.06, 0)); k = _lensa(50, 5.)
    def gerak(t): u = c.u(t); a = halus(u); h = c.lompat(t, .16); p.location = (0, .5*u, h); k.location = (m*(.9-1.1*a), -3.6-.9*a, .28+1.15*a); hadap(k, (0, 3., .85+1.15*a), m*(-8+10*u)); k.data.dof.focus_distance = -k.location.y+.4; return [p]
    return gerak

# ================= perakit: dunia baru dari kata biasa =================
TEMPAT = dict(gurun='bukit pasir dan reruntuhan', es='danau beku yang memantul', hutan='hutan mati berkabut dengan kunang kunang', angkasa='lempeng batu melayang di antara bintang', bawah_laut='dasar laut dengan sinar matahari dari atas', gua='gua kristal yang menyala', awan='di atas lautan awan', perpustakaan='lorong rak buku setinggi langit')
CAHAYA = dict(fajar=('#2a3f78', '#ffb48a', '#ffc08a', '#6f8cff'), senja=('#3a1038', '#ff7a3a', '#ff9a5a', '#7a5cff'), malam=('#040814', '#1c3470', '#a8c4ff', '#ffb070'), merah=('#160305', '#a01c14', '#ff6a3a', '#5f7dff'), hijau=('#04140e', '#1f7a58', '#8fffc8', '#ffc27a'), ungu=('#0c0420', '#6a2aa8', '#d89aff', '#5fc8ff'), emas=('#2a1804', '#e0a040', '#ffd48a', '#5f7dff'), pucat=('#7f93a8', '#d8e2ea', '#ffffff', '#8fb4e0'))
TEMPAT.update(__import__('mesin.kosakata', fromlist=['x']).TEMPAT_BARU)
def _cahaya(ca):
    """(langit atas, cakrawala, lampu utama, lampu lawan). ca nama di CAHAYA, atau 2 sampai 4 warna sendiri: '#1b0a2e,#ff6a3a,#ffd08a'."""
    if isinstance(ca, str) and '#' not in ca: return CAHAYA[_cek('cahaya', ca, CAHAYA)]
    import re, colorsys; q = re.findall(r'#[0-9a-fA-F]{6}', ' '.join(ca) if isinstance(ca, (list, tuple)) else ca)
    if not 2 <= len(q) <= 4: raise ValueError('cahaya buatan sendiri butuh 2 sampai 4 warna, misalnya langit, cakrawala, lampu')
    hsv = lambda h: colorsys.rgb_to_hsv(*(int(h[i:i+2], 16)/255 for i in (1, 3, 5))); ke = lambda h, s_, v: '#%02x%02x%02x' % tuple(int(255*x+.5) for x in colorsys.hsv_to_rgb(h % 1, min(1, max(0, s_)), min(1, max(0, v)))); a, b = hsv(q[0]), hsv(q[1]); u = hsv(q[2]) if len(q) > 2 else (b[0], b[1]*.55, 1.); l = hsv(q[3]) if len(q) > 3 else ((u[0]+.5) % 1, .55, 1.)
    if b[2] < .34: b = (b[0], b[1], .34)   # cakrawala tidak boleh hitam, nanti tokohnya hilang
    if abs(a[2]-b[2]) < .12: a = (a[0], a[1], b[2]*.55)
    return ke(*a), ke(*b), ke(u[0], min(u[1], .62), max(.92, u[2])), ke(l[0], min(l[1], .70), max(.88, l[2]))
BENDA = dict(patung='buah musuh raksasa yang setengah terkubur', gerbang='deretan gerbang batu', lentera='ratusan lentera terbang', nisan='buah catur yang sudah gugur', pasukan='barisan musuh', pilar='pilar patah', mahkota='mahkota raksasa jatuh miring', jam='roda gigi raksasa', kosong='tidak ada, cuma tokoh dan alam')
AKSI = dict(lompat='melompat di tiap ketukan', maju='meluncur maju', terbang='terangkat pelan dari tanah', hantam='jatuh dari langit dan menghantam tanah di pukul', berputar='berputar mendaki', diam='diam menunggu', seberang='menyeberang layar', muncul='naik dari dalam tanah', goyah='gemetar lalu melenting di pukul')
KAMERA = dict(dorong='mendekat rendah', orbit='memutari tokoh', naik='naik dari tanah ke langit', turun='turun dari atas', mundur='mundur sampai dunianya terlihat', samping='menyusur dari samping', sumur='dari lantai menatap ke atas', jungkir='dunia terbalik lalu tegak', susul='melewati tokoh lalu menoleh', tegak='tegak lurus dari atas, berputar turun', intip='mengintip dari balik benda di depan')
def _cek(n, v, D_):
    if v in D_: return v
    import difflib; q = difflib.get_close_matches(str(v), D_, 1, .5); raise ValueError('%s=%r tidak ada.%s Pilih salah satu: %s' % (n, v, ' Maksudmu %r?' % q[0] if q else '', ', '.join(D_)))
def _tetap(x): import zlib; return zlib.crc32(repr(x).encode()) % 100000
def _tempat(c, s, te, ca, rs, m, luas=1.6, inti=True, kabut=1.):
    """Membangun lingkungan satu tempat dengan satu cahaya. luas: jari jari tanah datar di tengah. inti=False: tanpa petak di tengah, untuk papan sungguhan."""
    at, bw, ut, bl = _cahaya(ca); rg = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)])/255; hx = lambda v: '#%02x%02x%02x' % tuple(int(255*max(0, min(1, q))) for q in v); kb = hx(rg(bw)*.62+rg(at)*.38); dasar = {}; suasana = lambda s_, w_, r_: _D.suasana(s_, w_, r_*kabut)
    def medan(fn, bh, n=110): dasar['f'] = fn; return taruh(permukaan(lambda u, w: np.stack([(u-.5)*44, -9+w*52, fn((u-.5)*44, -9+w*52)], -1), n, n, bh, 'medan'))
    datar = lambda x, y: np.clip((np.hypot(x, y)-luas)/3.5, 0, 1)
    if te == 'gurun':
        suasana(s, kb, .026); langit(s, at, bw, .95, hx(rg(bw)*1.1)); b = Bahan('pasir', hx(rg('#d8a468')*.75+rg(ut)*.2), .95); g = b.n('ShaderNodeTexWave'); g.inputs['Scale'].default_value = 2.6; g.inputs['Distortion'].default_value = 5.; b.nt.links.new(b.koor('Object', (1, 1.6, 1)), g.inputs['Vector']); b.tonjol(g.outputs[0], .5, .05); medan(lambda x, y: datar(x, y)*(1.1*np.sin(x*.32+y*.16)+.7*np.sin(x*.13-y*.29+2)+.25*np.sin(x*.9+y*.4)-.2), b.m); debu(260, ((-4, -4, .05), (4, 8, 2.2)), hx(rg(ut)), 3., (.004, .012), .15); _bumi((-7*m, 60, 13), 5.5, hx(rg(ut)*1.1), hx(rg(ut)*.9), 5.)
    elif te == 'es':
        suasana(s, kb, .022); langit(s, at, bw, .9, hx(rg(ut))); b = Bahan('es', hx(rg('#9fd0e8')*.35), .05, 0., Coat_Weight=.6); v = b.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value = .55; b.nt.links.new(b.koor('Object'), v.inputs['Vector']); r = b.rentang(v.outputs[0], .0, .02, 1., 0.); b.ke(b.campur(r, hx(rg('#0c2438')+rg(bw)*.05), '#dff4ff'), 'Base Color'); b.ke(b.rentang(b.derau(1.3, 8, .6), .45, .7, .03, .35), 'Roughness'); _tanah(b.m, 40, -12, 80); dasar['f'] = lambda x, y: x*0; debu(320, ((-4, -4, 0), (4, 7, 4)), '#ffffff', 2., (.004, .012), -.5)
        for i in range(12): a = rs.uniform(-1.1, 1.1); taruh(putaran([(1, 0), (.75, .32), (.4, .62), (.12, .9), (0, 1)], _D._salju(), 7, sudut=15, fr=lambda T_, Z_, R_, i=i: 1+.2*np.sin(T_*3+i)), (34*math.sin(a), 36+rs.uniform(0, 12), -.6), sk=(rs.uniform(6, 11), 6, rs.uniform(6, 15)))
    elif te == 'hutan':
        suasana(s, kb, .075); langit(s, at, bw, .7); b = Bahan('tanahhutan', '#1c1510', .95); b.tonjol(b.derau(3.5, 9, .7), .8, .12); medan(lambda x, y: .25*datar(x, y)*np.sin(x*.7+y*.5)*np.sin(y*.6), b.m); w = Bahan('kulitkayu', '#1a1412', .9); w.tonjol(w.derau(7, 8, .7, 2., w.koor('Object', (3, 3, .4))), .9, .06)
        for i in range(60):
            x, y = rs.uniform(-9, 9), rs.uniform(1.6, 26)
            if abs(x) < 1.0+.05*y: continue
            r = rs.uniform(.12, .34); h = rs.uniform(8, 13); g = kosong((x, y, -.1), (rs.uniform(-4, 4), rs.uniform(-4, 4), rs.uniform(0, 360))); taruh(putaran([(r*1.7, 0), (r*1.1, .35), (r, 1.2), (r*.55, h)], w.m, 12), induk=g)
            for _ in range(5): z = rs.uniform(2.2, h*.8); a = rs.uniform(0, TAU); L_ = rs.uniform(.7, 1.9); taruh(pipa([(0, 0, z), (L_*.5*math.cos(a), L_*.5*math.sin(a), z+.25), (L_*math.cos(a+.3), L_*math.sin(a+.3), z+.8)], r*.22, w.m, res=1), induk=g)
        debu(120, ((-4, -3, .2), (4, 12, 3)), hx(rg(ut)), 26., (.008, .020), .1, 5)
    elif te == 'angkasa':
        suasana(s, at, .006); langit(s, hx(rg(at)*.5), hx(rg(bw)*.35), .5); _bintang(380); _bumi((8*m, 48, 12), 10, hx(rg(ut)), hx(rg(bw)*.6), 1.3); dasar['f'] = lambda x, y: x*0
        for x in range(-3, 4):
            for y in range(-2, 9):
                if inti and math.hypot(x, y*.7-1.2) < 2.9+rs.rand()*.8: _ubin((x, y, 0), (x+y) % 2 == 0, 1., rs.uniform(.3, 1.8))
        ly = [(_ubin((rs.uniform(-6, 6), rs.uniform(2, 16), rs.uniform(-4, 7)), rs.rand() < .5, rs.uniform(.4, 1.5)), rs.randn(3), rs.rand()*6) for _ in range(40)]; B._HIDUP.append(lambda t: [(setattr(q, 'rotation_euler', tuple(f+r*t*.3)), q) for q, r, f in ly])
    elif te == 'bawah_laut':
        suasana(s, hx(rg(kb)*.6+rg('#0a5a78')*.4), .095); langit(s, hx(rg('#5fd8ff')*.5+rg(ut)*.3), hx(rg('#04283c')), .5); b = Bahan('pasirlaut', '#7a7a62', .95); b.tonjol(b.derau(4, 8, .6), .6, .08); medan(lambda x, y: datar(x, y)*(.5*np.sin(x*.5+1)*np.sin(y*.4)+.2), b.m)
        for i in range(7): x = rs.uniform(-4.5, 4.5); y = rs.uniform(.5, 9); berkas_cahaya((x+1.8, y, 10), (x, y, 0), .12, rs.uniform(.4, 1.), hx(rg('#8fe8ff')*.7+rg(ut)*.3), .30)
        debu(300, ((-4, -4, 0), (4, 9, 6)), '#dff8ff', 4., (.006, .018), .9, 3); lampu('SUN', (0, 0, 9), 2.4, '#a8f0ff', .2).rotation_euler = (math.radians(-22), math.radians(14), 0); hj = Bahan('ganggang', '#0f4a34', .7, Subsurface_Weight=.1).m; G_ = []
        for i in range(46):
            x, y = rs.uniform(-5, 5), rs.uniform(1.2, 12); h = rs.uniform(.8, 2.8); g = taruh(permukaan(lambda u, w: np.stack([(w-.5)*.13*(1-u*.7)+.12*np.sin(u*5), .05*np.sin(u*7+w), u*h], -1), 14, 3, hj, 'daun'), (x, y, 0), (0, 0, rs.uniform(0, 180))); G_.append((g, rs.rand()*6))
        B._HIDUP.append(lambda t: [(setattr(g, 'rotation_euler', (.14*math.sin(t*1.6+f), .14*math.cos(t*1.3+f), f)), g) for g, f in G_])
    elif te == 'gua':
        suasana(s, kb, .05); langit(s, hx(rg(ut)*.95), hx(rg(ut)*.8+rg(bw)*.2), .6); b = Bahan('batugua', '#1a1c24', .75); b.tonjol(b.derau(1.6, 10, .7), 1., .25); medan(lambda x, y: datar(x, y)*(.35*np.abs(np.sin(x*.8+y*.3))+.3), b.m); taruh(permukaan(lambda u, w: np.stack([5.2*np.cos(u*math.pi)*(1+.14*np.sin(w*22+u*9)), -8+w*40, 6.4*np.sin(u*math.pi)*(1+.12*np.sin(w*17+u*13))-.3], -1), 60, 90, b.m, 'langitgua'))
        for i in range(46):
            q = i % 3; n_ = 'kristal%d%s' % (q, ca); w_ = (ut, bl, hx(rg(bw)*1.1))[q]
            if n_ not in A._RESEP: A._RESEP[n_] = lambda w_=w_, n_=n_: Bahan(n_, w_, .06, 0., Emission_Color=w_, Emission_Strength=1.7, Coat_Weight=1.)
            a = rs.uniform(0, math.pi); y = rs.uniform(1.2, 17); x = 4.4*math.cos(a)*rs.uniform(.7, 1.); z = 0 if abs(x) > 1.7 and rs.rand() < .75 else 5.6*math.sin(a); g = kosong((x, y, z), (rs.uniform(-32, 32)+(180 if z else 0), rs.uniform(-32, 32), 0))
            for _ in range(4): h = rs.uniform(.5, 2.1); r = h*.11; taruh(putaran([(r, 0), (r*1.1, h*.75), (0, h)], n_, 6, sudut=5), (rs.uniform(-.25, .25), rs.uniform(-.25, .25), -.1), (rs.uniform(-24, 24), rs.uniform(-24, 24), 0), induk=g)
        for i in range(6): lampu('POINT', ((-1)**i*2.8, 1.8+i*2.4, 1.5), 210, (ut, bl)[i % 2], .3)
        debu(160, ((-2.5, -3, .1), (2.5, 9, 4)), hx(rg(ut)), 9., (.003, .008))
    elif te in ('hampa', 'kabut', 'laut', 'ruang', 'salju'):
        dasar['f'] = lambda x, y: x*0; rapat = dict(hampa=.018, kabut=.085, laut=.022, ruang=.030, salju=.045)[te]; suasana(s, kb, rapat); langit(s, at, bw, 1. if te != 'ruang' else .45, hx(rg(bw)*.6+rg(ut)*.4) if te in ('laut', 'salju') else None)
        if te == 'hampa': b = Bahan('lantaihampa', hx(rg(at)*.45+rg(bw)*.12), .10, 0., Coat_Weight=.7); b.ke(b.rentang(b.derau(2.2, 8, .6, .5), .35, .7, .05, .24), 'Roughness'); _tanah(b.m, 60, -14, 120)
        elif te == 'kabut': b = Bahan('lantaikabut', hx(rg(kb)*.5), .9); b.tonjol(b.derau(3, 8, .6), .4, .05); _tanah(b.m, 60, -14, 120); lampu('SUN', (0, 0, 9), 1.6, ut, .3).rotation_euler = (math.radians(38), math.radians(20*m), 0)
        elif te == 'laut':
            b = Bahan('air', hx(rg(at)*.25+rg('#02080e')*.5), .06, 0., IOR=1.33); v = b.koor('Object', (1, 1, 1)); mp = b.nt.nodes[-1]; h = b.mat('ADD', b.derau(1.1, 6, .55, .6, v), b.mat('MULTIPLY', b.derau(5.5, 5, .6, .4, v), .35)); b.tonjol(h, .55, .22); _tanah(b.m, 70, -14, 150); _bumi((-5*m, 70, 8), 4.6, hx(rg(ut)*1.1), hx(rg(ut)*.8), 4.); B._HIDUP.append(lambda t: [(setattr(mp.inputs['Location'], 'default_value', (0, -.35*t, .22*t)), ('default_value', mp.inputs['Location']))])
            for x in range(-1, 2) if inti else ():
                for y in range(-1, 2): _ubin((x, y, .03), (x+y) % 2 == 0, 1., .3)
        elif te == 'ruang':
            b = Bahan('dindingruang', hx(rg(bw)*.42+rg(at)*.25), .92); b.tonjol(b.derau(2.2, 9, .65), .35, .05); q = Bahan('lantairuang', hx(rg(at)*.4+rg(bw)*.2), .28, Coat_Weight=.4); _tanah(q.m, 7, -12, 16)
            for a, z in (((-7.2, -12, 0), (-6.6, 16, 11)), ((6.6, -12, 0), (7.2, 16, 11)), ((-7.2, 15.6, 0), (7.2, 16.2, 11))): balok(a, z, b.m, 0, 'dinding')
            lampu('SPOT', (.6*m, 3.2, 10.5), 5200, ut, .5, (0, .8, 0), 44); lampu('AREA', (0, 9, 9.5), 700, bl, 5, (0, 13, 3)); lampu('AREA', (-5.5*m, 1, 5), 420, bl, 2, (0, 2, 1))
        else:
            b = Bahan('saljuputih', '#e9f0f8', .8, 0., Subsurface_Weight=.25); b.tonjol(b.derau(6, 9, .6), .25, .05); medan(lambda x, y: datar(x, y)*(.55*np.sin(x*.4+1)*np.sin(y*.3)+.3), b.m); debu(420, ((-5, -4, 0), (5, 10, 7)), '#ffffff', 2.2, (.007, .022), -1.3, 4)
    elif te == 'awan':
        suasana(s, kb, .020); langit(s, at, bw, 1.05, hx(rg(ut))); b = Bahan('awan', '#f4f2f6', 1., Subsurface_Weight=.3); b.tonjol(b.derau(1.6, 9, .65), .6, .2); _bumi((5*m, 60, 7), 6., hx(rg(ut)*1.2), hx(rg(ut)), 7.); me = [taruh(putaran([(0, -1), (.75, -.62), (1, 0), (.75, .62), (0, 1)], b.m, 20, fr=lambda T_, Z_, R_, i=i: 1+.16*np.sin(T_*3+i)+.1*np.sin(T_*7+Z_*5+i)), (0, 0, -50)).data for i in range(5)]
        for i in range(210): x, y = rs.uniform(-16, 16), rs.uniform(-5, 40); r = rs.uniform(1., 2.6)*(1+y*.02); taruh(me[i % 5], (x, y, -1.5-.3*r-.7*rs.rand()), (rs.uniform(0, 360),)*3, (r, r, r*.62), nama='awan')
        for x in range(-1, 2) if inti else ():
            for y in range(-1, 2): _ubin((x, y, 0), (x+y) % 2 == 0, 1., .5)
        dasar['f'] = lambda x, y: x*0
    else:
        suasana(s, kb, .034); langit(s, '#030305', hx(rg(bw)*.3), .3); _tanah('lantai', 14, -10, 50); dasar['f'] = lambda x, y: x*0; ky = Bahan('rakkayu', '#3a1d0e', .5); kt = [Bahan('buku%d' % i, w_, .75).m for i, w_ in enumerate(('#6a1a16', '#1c3a5a', '#2a4a2c', '#7a5a22', '#3a2442', '#8a7a5a'))]; mb = [jala('buku', [(x, y, z) for x in (0, .5) for y in (0, .09) for z in (0, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], q, False) for q in kt]
        for sx in (-1, 1):
            for z in np.arange(.1, 8.2, .72): balok((sx*2.62, .4, z-.05), (sx*3.3, 22, z), ky.m, .0)
            for y in np.arange(.4, 22, 4.8): balok((sx*2.66, y-.05, 0), (sx*3.3, y+.05, 8.2), ky.m, .0)
            lampu('AREA', (sx*.6, 4, 5.6), 420, ut, 2.5, (sx*3, 6, 2.4))
            for z in np.arange(.1, 5.6, .72):
                y = .55
                while y < 15:
                    h = rs.uniform(.42, .62); w_ = rs.uniform(.6, 1.7)
                    if rs.rand() < .93: q = taruh(mb[rs.randint(6)], (2.60 if sx > 0 else -3.10, y, z), sk=(1, w_, h), nama='buku')
                    y += .092*w_+.004
        for q in jendela(4.2, 6.2, .8): taruh(q, (0, 21.5, 0))
        for i in range(8): sx = -1 if i % 2 else 1; kandelabra((sx*1.9, 1.6+2.6*(i//2), 0), 1.5, 5, 16., 20*i)
        debu(220, ((-2, -3, .1), (2, 9, 5)), hx(rg(ut)), 7., (.003, .007))
    return dict(f=dasar['f'], ut=ut, bl=bl, kb=kb, at=at, bw=bw, rg=rg, hx=hx)
@adegan(.5)
@pilihan('tempat', 'cahaya', 'benda', 'aksi', 'kamera', 'lawan')
def dunia(c, s):
    """PERAKIT. Dunia baru dari lima kata: tempat, cahaya, benda, aksi, kamera. Ribuan gabungan, jadi tiap video punya tempat yang belum pernah ada. python buat.py dunia mencetak semua katanya. lawan: besar (menjulang di belakang tokoh), hadap (berhadapan), kalah (terguling kecil di sampingnya)."""
    o = c.o; te, ak, ka = (_cek(n, o.get(n, d), D_) for n, d, D_ in (('tempat', 'gurun', TEMPAT), ('aksi', 'lompat', AKSI), ('kamera', 'dorong', KAMERA))); ca = o.get('cahaya', 'senja'); be = o.get('benda', 'patung'); T = c.T; m = c.m; rs = np.random.RandomState(_tetap((te, ca, be, T.buah))); at, bw, ut, bl = _cahaya(ca); rg = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)])/255; hx = lambda v: '#%02x%02x%02x' % tuple(int(255*max(0, min(1, q))) for q in v); kb = hx(rg(bw)*.62+rg(at)*.38); T0 = c.pukul if c.pukul is not None else c.a+.45*(c.z-c.a); _t = _tempat(c, s, te, ca, rs, m); dasar = _t
    f = dasar['f']; Zt = lambda x, y: float(f(np.array(float(x)), np.array(float(y)))); lebar = 1.75 if te == 'perpustakaan' else 4.4 if te == 'ruang' else 5.; j = T.lawan if T.lawan != 'p' else 'k'
    if be not in BENDA:
        from .cipta import sebar; SB = sebar(be, getattr(c.film, 'bentuk', {}), ut, bl, f, rs, m, T0, c.a, c.z, [q for q in c.K], lebar)
        g_ = 1.6 if te in ('hutan', 'gua', 'angkasa', 'ruang') else .8; lampu('AREA', (-3.4*m, .2, 5.6), 620*g_, ut, 3., (.3*m, 5., .7)); lampu('AREA', (4.2*m, 9.5, 5.), 900*g_, bl, 3., (0, 4., .8))   # benda buatan harus terbaca, bukan cuma siluet
    elif be == 'patung':
        x, y, sk = (.85*m, 7.2, 3.3) if te != 'perpustakaan' else (.5*m, 8.5, 2.6); g = kosong((x, y, Zt(x, y)-.8), (rs.uniform(-9, -3), 10*m, 0)); T.badan(j, T.musuh, g); g.scale = (sk,)*3; lampu('SPOT', (x-3*m, y-5, 1.), 1500, ut, .4, (x, y, 3.2), 50); lampu('AREA', (x+3*m, y+3, 5), 900, bl, 2., (x, y, 3.))
    elif be == 'gerbang':
        for i in range(6): y = 2.2+2.7*i; P = [(1.55*math.cos(a), 0, 2.1+1.55*math.sin(a)) for a in np.linspace(0, math.pi, 20)]; P = [(1.55, 0, -.4)]+P+[(-1.55, 0, -.4)]; g = taruh(pipa(P, .20, 'pilar', res=2), (0, y, min(0, Zt(0, y))), (rs.uniform(-3, 3), rs.uniform(-3, 3), 0)); lampu('POINT', (0, y+.5, 3.2), 60, (ut, bl)[i % 2], .3)
    elif be == 'lentera':
        ml = Bahan('kertas', '#ffcf8a', .8, Emission_Color='#ff9a3a', Emission_Strength=5.).m; me = putaran([(.0, -.02), (.10, 0), (.14, .16), (.13, .30), (.05, .36), (0, .36)], ml, 14); E = []
        for i in range(90): x, y, z = rs.uniform(-6, 6), rs.uniform(1.5, 20), rs.uniform(.6, 9); E.append((taruh(me, (x, y, z), sk=rs.uniform(.7, 1.5)), z, rs.uniform(.25, .7), rs.rand()*6, x))
        for x, y in ((-1.6, 1.4), (1.7, 2.2), (0, 4)): lampu('POINT', (x, y, 2.), 60, '#ffab5a', .2)
        B._HIDUP.append(lambda t: [(setattr(q, 'location', (x+.15*math.sin(t+f_), q.location.y, z+v*(t-c.a))), q) for q, z, v, f_, x in E])
    elif be in ('nisan', 'pasukan'):
        for i in range(34 if be == 'nisan' else 40):
            if be == 'nisan': x, y = rs.uniform(-lebar, lebar), rs.uniform(1., 13); rt = (rs.uniform(-60, 60), rs.uniform(-60, 60), rs.uniform(0, 360)); tz = -.12
            else: x, y = ((i % 8)-3.5)*min(1.15, lebar/3.6), 3.4+1.2*(i//8); rt = (0, 0, 0); tz = 0
            if abs(x) < .8 and y < 2.2: continue
            jj = 'pppnbr'[rs.randint(6)]; g = kosong((x, y, Zt(x, y)+tz), rt); T.badan(jj, T.musuh if be == 'pasukan' or rs.rand() < .5 else T.sisi, g); g.scale = (rs.uniform(.9, 1.2),)*3
    elif be == 'pilar':
        for i in range(14): sx = -1 if i % 2 else 1; y = 1.6+1.7*(i//2); x = sx*(1.7 if te == 'perpustakaan' else rs.uniform(1.9, 3.)); h = rs.uniform(1.2, 5.4); taruh(putaran([(0, 0), (.42, 0), (.42, .16), (.30, .26), (.27, h), (.2, h+.1), (0, h-.05)], 'pilar', 24, fr=lambda T_, Z_, R_: 1-.05*np.abs(np.sin(T_*7))), (x, y, Zt(x, y)-.15), (rs.uniform(-7, 7), rs.uniform(-7, 7), 0))
    elif be == 'mahkota': g = mahkota(); g.scale = (6.5,)*3; g.location = (.7*m, 6.4, Zt(.7, 6.4)-.4); g.rotation_euler = (math.radians(-24), math.radians(-17*m), 0); lampu('SPOT', (-3*m, .5, 4), 1600, ut, .4, (.7*m, 6.4, 1.6), 50); lampu('AREA', (3*m, 9, 5), 800, bl, 2., (.7*m, 6.4, 1.5))
    elif be == 'jam':
        gg = []
        for i, (x, y, z, r, n_, v) in enumerate(((-2.4, 7.5, 2.6, 2.5, 28, 1), (2.1, 8.6, 4.4, 1.9, 22, -1.27), (.4, 9.6, 7., 2.4, 26, 1.1))): g = kosong((x*m, y, z), (90, 0, 0)); taruh(_D._gigi(r, n_, .3, 'emas'), induk=g); [taruh(pipa([(0, 0, .15), (r*.76*math.cos(a), r*.76*math.sin(a), .15)], r*.05, 'emas'), induk=g) for a in np.arange(5)/5*TAU]; gg.append((g, v))
        def putar_(t): n_ = sum(1 for q in c.K if q <= t); w = t-max([q for q in c.K if q <= t] or [t]); return [(setattr(g, 'rotation_euler', (math.radians(90), 0, (n_-1+keluar(w/.16, 3))*.2*v)), g) for g, v in gg]
        B._HIDUP.append(putar_)
    p = T.buat((0, 0, 0), 0, (.9*m, .15, .22), (.7*m, -.8), 1.5); lampu('AREA', (-2.3*m, -2.5, 2.3), 130, ut, .9, (0, 0, .65)); lampu('AREA', (2.3*m, 1.7, 2.3), 280, bl, 1.1, (0, 0, .7)); lampu('SPOT', (.4*m, 2.8, 3.6), 340, ut, .3, (0, 0, .7), 40); kl = lampu('POINT', (0, -.5, .5), 0, ut, .3); sr = []
    if ak in ('hantam', 'goyah'): ms = Bahan('serpihtanah', kb, .9).m; mb_ = putaran([(0, -1), (.8, -.4), (.9, .4), (0, 1)], ms, 6); sr = [(taruh(mb_, sk=rs.uniform(.015, .06), nama='serbuk'), rs.uniform(0, TAU), rs.uniform(.8, 2.9), rs.uniform(1., 4.)) for _ in range(110)]
    k = _lensa(44, 4.2); lw = o.get('lawan')
    if lw:
        _cek('lawan', lw, dict(besar='', hadap='', kalah='')); lx, ly, lh, lr = dict(besar=(.62*m, 3.5, 2.75, 8*m), hadap=(.62*m, .30, 1.22, 26*m), kalah=(.66*m, -.10, .62, 20*m))[lw]; mu = T.musuhnya((lx, ly, Zt(lx, ly)), -lr, tinggi=lh)
        if lw == 'kalah': mu.rotation_euler.y = math.radians(78*m); mu.location.z += .20
        for q in (SB if be not in BENDA else []):   # tempat berdiri lawan dikosongkan
            if math.hypot(q.location.x-lx, q.location.y-ly) < .35*lh+.55*q.scale.x or lw == 'besar' and abs(q.location.x-lx) < 1.1 and q.location.y < ly+.3 and q.location.y > .4: q.hide_render = True
        lampu('SPOT', (lx-1.6*m, ly-3.4, 1.2+.6*lh), 260*max(1., lh*lh*.42), ut, .5, (lx, ly, .5*lh), 48); mz0 = mu.location.z; mr0 = tuple(mu.rotation_euler)
    def gerak(t):
        if lw == 'besar': mu.location.z = mz0+.06*math.sin(t*1.7); mu.rotation_euler = (mr0[0]+.10+.05*c.u(t), mr0[1], mr0[2])   # menunduk ke tokohnya
        elif lw == 'hadap': mu.location.z = mz0+c.lompat(t+.24, .07)
        O = gerak_(t)
        if lw: p.location.x -= .50*m   # berdua dalam satu gambar
        return O+([mu] if lw else [])
    def gerak_(t):
        u = c.u(t); w = t-T0; x = y = h = 0.; r = [0, 0, 0]; L = max(.1, c.z-c.a)
        if ak == 'lompat': h = c.lompat(t, .26)
        elif ak == 'maju': y = -.7+1.4*halus(u)+0; r[0] = -.10*math.sin(math.pi*u); h = .02
        elif ak == 'terbang': h = 1.15*halus(u)+.05*math.sin(t*3); r = [.10*math.sin(t*2), .10*math.cos(t*1.7), .5*u*m]
        elif ak == 'berputar': h = .9*halus(u); r[2] = m*2.6*halus(u)
        elif ak == 'hantam': q = max(0, min(1, (T0-t)/.42)); h = 3.1*q**1.7 if t < T0 else .10*abs(math.sin(min(math.pi, w/.22*math.pi)))*(w < .22); r[0] = .5*q
        elif ak == 'seberang': x = m*(-1.05+2.1*u); h = c.lompat(t, .20); r[1] = .10*math.sin(t*7)
        elif ak == 'muncul': h = -1.25*(1-keluar(u*1.9, 3)); r[2] = m*.7*(1-keluar(u*1.6, 3))
        elif ak == 'goyah': h = 0 if w < 0 else 1.0*math.sin(min(math.pi, w/.55*math.pi)); q = max(0, 1+w/.9) if w < 0 else 0; r = [.05*q*math.sin(t*46), .06*q*math.sin(t*39+1), 0 if w < 0 else m*TAU*halus(w/.55)]
        p.location = (x, y, h); p.rotation_euler = tuple(r); O = [p, (kl.data, 'energy')]; e = c.nyala(t) if c.pukul is not None or ak in ('hantam', 'goyah') else 0; e = math.exp(-w/.12) if ak in ('hantam', 'goyah') and w >= 0 else e if w >= 0 else 0; kl.data.energy = 110*e
        for q, a, v, z in sr: xx = max(0, w); q.location = (v*xx*math.cos(a), v*xx*math.sin(a), max(.02, z*xx-4.4*xx*xx)) if xx > 0 else (0, 0, -3); O.append(q)
        a = c.masuk(t, .5); g = .04*e*math.sin(t*91); z0 = .55*h if ak in ('terbang', 'berputar') else 0
        if ka == 'dorong': K, S, mi = (m*(1.1-1.2*a-.3*u), -6.4+.6*a+1.6*u, .55+.30*u), (.1*m, 2., 1.55-.15*u), m*(-6+8*u)
        elif ka == 'orbit': q = math.radians(-90+m*(42-84*u)); K, S, mi = (5.*math.cos(q), 5.*math.sin(q), .9+.5*u), (0, .3, 1.25), m*(8-14*u)
        elif ka == 'naik': K, S, mi = (m*(.6-.4*u), -4.4-1.*u, .22+2.6*halus(u)), (0, 2.2, .9+1.05*halus(u)), m*(-5+8*u)
        elif ka == 'turun': K, S, mi = (m*(-1.2+1.2*u), -4.4-.9*u, 5.2-4.4*halus(u*1.1)), (0, 1.0+.8*u, .3+1.15*u), m*(9-10*u)
        elif ka == 'mundur': K, S, mi = (m*(.3+.3*u), -2.8-3.6*halus(u), .75+.7*u), (0, .4+2.*halus(u), 1.0+.55*halus(u)), m*(5-9*u)
        elif ka == 'sumur': q = halus(u); K, S, mi = (m*(.55-.2*u), -2.0-.7*q, .16+.10*u), (0, .35, 1.55-.25*q), m*(12-22*u)
        elif ka == 'jungkir': q = halus(min(1, u*1.7)); K, S, mi = (m*(.4-.5*u), -5.2+.5*u, 1.2-.4*q), (0, 1.4, 1.35), m*(180*(1-q)-5*u)
        elif ka == 'susul': q = halus(u); K, S, mi = (m*(1.55+.5*math.sin(q*math.pi)), -4.6+(7.2 if not T.wujud else 2.9)*q, .85+.5*q), (0, .1+.5*(1-q), .95), m*(8-14*u)
        elif ka == 'tegak': q = halus(u); K, S, mi = (m*(.5-.4*u), -1.9-1.6*q, 6.6-3.0*q), (0, .5+.4*q, .35), m*(-38+44*u)
        elif ka == 'intip': K, S, mi = (m*(2.9-2.5*keluar(u*1.3, 2)), -4.3+.3*u, .55+.25*u), (m*.15*(1-u), .8, 1.25), m*(-4+7*u)
        else: K, S, mi = (m*(2.4-4.*u), -5.2, .6+.2*u), (m*(.45-.9*u), 1.2, 1.3), m*(4-8*u)
        if ak == 'seberang': K, S = (K[0]+.62*x, *K[1:]), (S[0]+.62*x, *S[1:])   # kamera ikut menyeberang, tokohnya tidak keluar layar
        k.location = (K[0], K[1], max(K[2]+z0+g, Zt(K[0], K[1])+.25)); hadap(k, (S[0], S[1], S[2]+z0), mi); k.data.dof.focus_distance = (Vector(k.location)-Vector((x, y, .6+h))).length; return O+[q for q in ()]
    return gerak
