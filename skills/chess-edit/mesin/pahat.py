"""Kepala kuda dipahat dari medan jarak (gabungan halus), lengkap dengan surai, mata, dan kekang."""
import tempfile
from .dasar import *
from .dasar import _RESEP
_K = {}
def _pahat(st=.0085):
    from skimage.measure import marching_cubes
    x0, x1, y1, z0, z1 = -.62, .56, .30, .24, 1.50; X, Y, Z = np.meshgrid(np.arange(x0, x1, st), np.arange(-y1, y1+st/2, st), np.arange(z0, z1, st), indexing='ij'); X, Y, Z = (q.astype('f4') for q in (X, Y, Z)); A = np.abs(Y); sh = X.shape
    def smin(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b+(a-b)*h-k*h*(1-h)
    def kap(p, q, r0, r1, pipih=1., Y=Y):   # kapsul meruncing, dipipihkan di sumbu y
        d = np.array(q, 'f4')-np.array(p, 'f4'); h = np.clip(((X-p[0])*d[0]+(Y-p[1])*d[1]+(Z-p[2])*d[2])/(d@d), 0, 1); r = r0+(r1-r0)*h; return (np.sqrt((X-p[0]-d[0]*h)**2+((Y-p[1]-d[1]*h)/pipih)**2+(Z-p[2]-d[2]*h)**2)-r)*min(1, pipih)
    def elp(c, r, Y=Y): k = np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2); return (k-1)*min(r)
    # leher melengkung
    N = [(-.02, .26, .25, .84), (-.075, .42, .235, .80), (-.115, .58, .212, .74), (-.115, .74, .188, .70), (-.085, .90, .160, .68), (-.03, 1.04, .128, .70)]; f = None
    for a, b in zip(N, N[1:]): q = kap((a[0], 0, a[1]), (b[0], 0, b[1]), a[2], b[2], (a[3]+b[3])/2); f = q if f is None else smin(f, q, .05)
    f = smin(f, elp((.12, 0, .42), (.15, .13, .15)), .08)                                  # dada
    # kepala
    kp = kap((.0, 0, 1.085), (.20, 0, .945), .108, .096, .72); kp = smin(kp, kap((.20, 0, .945), (.400, 0, .775), .094, .070, .72), .03); kp = smin(kp, kap((.03, .0, 1.15), (.38, 0, .845), .045, .030, .8), .035)
    kp = smin(kp, elp((.085, .040, .935), (.125, .052, .125), A), .035)                     # rahang
    kp = smin(kp, elp((.418, 0, .755), (.072, .056, .070)), .03); kp = smin(kp, elp((.385, 0, .690), (.048, .038, .030)), .02)   # moncong, dagu
    kp = smin(kp, elp((.452, .030, .772), (.030, .022, .026), A), .015)
    f = smin(f, kp, .045)
    f = smin(f, elp((.145, .070, 1.030), (.052, .022, .020), A), .018)                      # tulang alis
    f = -smin(-f, elp((.150, .088, .998), (.034, .022, .021), A), .012)                     # rongga mata
    f = -smin(-f, elp((.472, .044, .777), (.017, .014, .012), A), .008)                     # lubang hidung
    mt = np.maximum(np.abs(Z-(.722+.42*(X-.40)*-.2)-.0)-.0015, .375-X); f = -smin(-f, np.maximum(mt, -(f+.012)), .005)   # mulut
    f = -smin(-f, kap((.20, .066, .955), (.34, .046, .835), .012, .010, 1., A), .022)          # lekuk pipi
    f = smin(f, kap((.19, .068, .925), (.33, .050, .805), .008, .006, 1., A), .015)
    tl = kap((-.015, .052, 1.150), (.005, .074, 1.335), .046, .008, .62, A); tl = -smin(-tl, kap((.030, .066, 1.175), (.022, .078, 1.300), .024, .006, .8, A), .010); f = smin(f, tl, .018)   # telinga
    f = -smin(-f, kap((.02, .11, .84), (-.03, .165, .60), .018, .012, 1., A), .05)             # otot leher
    # surai: helai melengkung dari punuk leher
    rs = np.random.RandomState(8); C = [(.045, 1.215), (-.045, 1.205), (-.13, 1.125), (-.205, 1.0), (-.262, .86), (-.295, .72), (-.305, .57), (-.290, .44)]; T = np.linspace(0, 1, len(C)); g = None
    for i in range(30):
        u = i/29; cx = np.interp(u, T, [q[0] for q in C]); cz = np.interp(u, T, [q[1] for q in C]); sg = 1 if i % 2 else -1; L = rs.uniform(.24, .34)*(1-.25*u); P = []
        for v in np.linspace(0, 1, 6): P.append((cx-.055*v-.10*v*v*(1-.3*u)+.030*math.sin(v*5.5+i), sg*(.018+.105*v**.8*(1+.2*math.sin(i*2.1)))*(1-.25*v*v), cz-L*v**1.25+.02*math.sin(v*4+i)))
        for a, b, v in zip(P, P[1:], np.linspace(0, 1, 5)): q = kap(a, b, .034*(1-v*.62), .034*(1-(v+.2)*.80), .75); g = q if g is None else smin(g, q, .007)
    for i in range(5):   # jambul di dahi
        sg = (i-2)*.018; P = [(.03+.13*v, sg*(1+1.2*v)+.01*math.sin(v*5+i), 1.215-.03*v-.15*v*v+.02*math.sin(v*4)) for v in np.linspace(0, 1, 5)]
        for a, b, v in zip(P, P[1:], np.linspace(0, .8, 4)): g = smin(g, kap(a, b, .022*(1-v), .022*(1-v-.2), .8), .006)
    f = smin(f, g, .010); f = np.maximum(f, .27-Z); vv, ff, _, _ = marching_cubes(f, 0.); v = vv*st+[x0, -y1, z0]; return v, ff[:, ::-1]
def potong_bidang(v, titik, arah, r=None):
    """Garis tepi irisan jala dengan bidang, diurutkan memutar. Untuk tali kekang."""
    n = np.array(arah, float); n /= np.linalg.norm(n); d = (v-np.array(titik))@n; q = v[np.abs(d) < .006]
    if r: q = q[np.linalg.norm(q-np.array(titik), axis=1) < r]
    e2 = np.array([0, 1., 0]); e1 = np.cross(e2, n); w = q-np.array(titik); a = np.arctan2(w@e2, w@e1); R = np.hypot(w@e2, w@e1); B = np.linspace(-math.pi, math.pi, 57)[:-1]; o = []
    for b in B:
        m = np.abs((a-b+math.pi) % TAU-math.pi) < .09
        if m.any(): o.append((b, R[m].max()))
    o = np.array(o); rr = np.interp(B, o[:, 0], o[:, 1], period=TAU); rr = (rr+np.roll(rr, 1)+np.roll(rr, -1))/3+.004; return [np.array(titik)+e1*rr[i]*math.cos(b)+e2*rr[i]*math.sin(b) for i, b in enumerate(B)]
def _jala_kuda(v, f, bh):
    k = 'jala_%s' % (bh if isinstance(bh, str) else bh.name)
    if k in _HM:
        try: _HM[k].name; return _HM[k]
        except ReferenceError: pass
    _HM[k] = jala('kuda', v, f, bh, True); return _HM[k]
def kuda_mewah(induk=None, bh='hitam'):
    """Kuda catur utuh menghadap +x, alas di z=0, tinggi sekitar 1,35."""
    if 'v' not in _K:
        p = os.path.join(tempfile.gettempdir(), 'chessedit-kuda-2.npz')
        if os.path.exists(p): z = np.load(p); _K['v'], _K['f'] = z['v'], z['f']
        else: _K['v'], _K['f'] = _pahat(); np.savez(p, v=_K['v'], f=_K['f'])
    v, f = _K['v'], _K['f']; g = kosong(induk=induk); me = _jala_kuda(v, f, bh); o = taruh(me, induk=g); m = o.modifiers.new('h', 'SMOOTH'); m.factor = .5; m.iterations = 3
    taruh(putaran([(0, 0), (.37, 0), (.385, .015), (.385, .07), (.37, .09), (.345, .10), (.355, .12), (.345, .16), (.31, .19), (.285, .215), (.27, .235), (.275, .26), (.268, .29), (.24, .31), (0, .31)], bh, 72, sudut=50), induk=g)
    for z, r in ((.095, .358), (.248, .276)): taruh(pipa([(r*math.cos(a), r*math.sin(a), z) for a in np.linspace(0, TAU, 73)[:-1]], .009, 'emas', putus=True), induk=g)
    H = np.array([.78, 0, -.63])
    for t, ar, r in (((.315, 0, .835), (.80, 0, -.60), .14), ((.075, 0, 1.0), (.93, 0, .36), .24)):
        P = potong_bidang(v, t, ar, r); taruh(pipa(P, .0105, 'emas', putus=True), induk=g)
    P1 = potong_bidang(v, (.315, 0, .835), (.80, 0, -.60), .14); P2 = potong_bidang(v, (.075, 0, 1.0), (.93, 0, .36), .24)
    for sg in (-1, 1):
        a = max(P1, key=lambda q: q[1]*sg); b = max(P2, key=lambda q: q[1]*sg)
        for q in (a, b): taruh(putaran([(0, .012), (.012, .011), (.022, .004), (.024, -.004), (0, -.006)], 'emas', 20), tuple(q), (-90*sg, 0, 0), induk=g)
        ax = np.linspace(0, 1, 14); taruh(pipa([tuple(a+(b-a)*u+np.array([0, sg*.010*math.sin(u*math.pi), 0])) for u in ax], .008, 'emas'), induk=g)
        e = putaran([(0, -1)]+[(math.cos(q), math.sin(q)) for q in np.linspace(-1.3, 1.3, 12)]+[(0, 1)], bahan('mata'), 20); taruh(e, (.150, sg*.072, .998), sk=(.026, .017, .019), induk=g)
    return g
_HM = {}
def _hiasan(j):
    """Hiasan emas satu jenis buah sebagai satu jala, dipakai bersama oleh semua buah sejenis."""
    if j in _HM:
        try: _HM[j].name; return _HM[j]
        except ReferenceError: pass
    V, F = [], []
    def tambah(v, f): n = sum(len(q) for q in V); V.append(np.asarray(v, float)); F.extend([tuple(n+i for i in q) for q in f])
    def cincin(z, R, r=.011, n=64, m=10): a, b = np.meshgrid(np.arange(n)/n*TAU, np.arange(m)/m*TAU, indexing='ij'); tambah(np.stack([(R+r*np.cos(b))*np.cos(a), (R+r*np.cos(b))*np.sin(a), z+r*np.sin(b)], -1).reshape(-1, 3), [(i*m+k, ((i+1) % n)*m+k, ((i+1) % n)*m+(k+1) % m, i*m+(k+1) % m) for i in range(n) for k in range(m)])
    def bola(c, r, n=20, m=12): a, b = np.meshgrid(np.arange(n)/n*TAU, np.linspace(0, math.pi, m), indexing='ij'); tambah(np.stack([c[0]+r*np.sin(b)*np.cos(a), c[1]+r*np.sin(b)*np.sin(a), c[2]+r*np.cos(b)], -1).reshape(-1, 3), [(i*m+k, i*m+k+1, ((i+1) % n)*m+k+1, ((i+1) % n)*m+k) for i in range(n) for k in range(m-1)])
    kaki = dict(p=.33, r=.37, b=.36, q=.40, k=.41)[j]; cincin(.097, kaki*.965, .010)
    for z, R in dict(p=((.615, .218),), r=((.76, .277), (.88, .272)), b=((.76, .237), (.8175, .176)), q=((.925, .267), (.9825, .201)), k=((.995, .277), (1.0525, .211)))[j]: cincin(z, R, .010)
    if j == 'b': bola((0, 0, 1.352), .068)
    if j == 'q':
        bola((0, 0, 1.585), .075); cincin(1.437, .266, .009)
        for i in range(9): a = i/9*TAU; bola((.272*math.cos(a), .272*math.sin(a), 1.562), .031, 14, 9)
    if j == 'k':
        cincin(1.52, .259, .009); P = [(-34, 0), (-24, 190), (-24, 220), (-142, 188), (-142, 332), (-24, 300), (-54, 462), (54, 462), (24, 300), (142, 332), (142, 188), (24, 220), (24, 190), (34, 0)]; q = .28/520; n = len(P); g = .043
        tambah([(x*q, y, 1.585+z*q) for y in (-g, g) for x, z in P], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
    me = jala('hiasan_'+j, np.concatenate(V), F, 'emas', True, sudut=40); _HM[j] = me; return me
def buah_mewah(induk, j, bh='hitam'):
    """Buah catur dengan hiasan emas di alas, kerah, dan mahkotanya. Kudanya dipahat utuh. Menghadap +x."""
    if j == 'n': return kuda_mewah(induk, bh)
    g = kosong(induk=induk); taruh(bidak(j, bh), induk=g); taruh(_hiasan(j), induk=g); return g
def _mata():
    b = Bahan('mata', '#e08a1c', .05, .2, Coat_Weight=1.); b.atur('Emission Color', hexa('#ff9a20')); b.atur('Emission Strength', 1.2); return b
_RESEP['mata'] = _mata
