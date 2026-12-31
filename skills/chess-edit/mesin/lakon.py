"""Lakon: adegan gelap dan megah tempat buah catur memerankan apa yang baru terjadi di papan.
Satu adegan = ruang + pemain + sinar + kamera. Pemainnya selalu buah catur, dibedakan kostum: gaun, mantel, kerudung, mahkota, syal, lentera."""
from .dunia import *
from . import benda as B, dasar as A
from .adegan import _lensa, LEHER, TINGGI
from .dunia import langit as _langit
WARNA_KAIN = dict(merah=('#8e0a14', '#33030a'), hitam=('#15161c', '#050508'), biru=('#142a66', '#050c24'), gading=('#d8c8a6', '#8a7450'), hijau=('#0e4a38', '#04140f'), ungu=('#3e1560', '#12041e'), abu=('#5a5f68', '#1e2126'), emas=('#a8772a', '#3a240a'))
def _kain(w):
    n = 'kainlakon_'+w
    if n not in A._RESEP: a, g = WARNA_KAIN[w]; A._RESEP[n] = lambda: kain(n, a, g, 1.6)
    return n
TERANG = dict(merah=('#ff1626', '#b00612'), hitam=('#2a2c36', '#0c0d12'), biru=('#1f5cff', '#0a2a9a'), gading=('#fff0cc', '#c9a868'), hijau=('#12c480', '#06614a'), ungu=('#a03cff', '#4c1590'), abu=('#aab2c0', '#5a606c'), emas=('#ffb52e', '#a5620c'))
def kain_tokoh(w):
    """Kain tokoh utama: warnanya paling menyala di layar, sedikit berpendar supaya tetap terlihat di tempat gelap."""
    n = 'kaintokoh_'+w
    if n not in A._RESEP:
        def f(): a, g = TERANG[w]; b = kain(n, a, g, 1.2); b.atur('Emission Color', hexa(a)); b.atur('Emission Strength', .16); return b
        A._RESEP[n] = f
    return n
# ---------- kostum ----------
def mantel(induk, z=1.05, r=.17, warna='hitam', kaki=.50, tudung=False, trim='emas'):
    """Jubah panjang berlipat yang terbuka di depan (arah -y), dengan kerah berdiri atau tudung."""
    bh = _kain(warna); a0, a1 = math.radians(-90+34), math.radians(270-34)
    def fn(u, w):
        a = a0+(a1-a0)*w; zz = z*(1-u)+.012*u; R = r*1.08+(kaki-r)*(.30*u+.70*u**1.7); R = R+(.008+.052*u**1.1)*np.sin(15*a+1.4*np.sin(a*3)+u*1.1)+.02*u*np.sin(a*4+1); y = R*np.sin(a); y = y+.22*u**2*np.maximum(0, np.sin(a)); return np.stack([R*np.cos(a), y, zz], -1)
    taruh(permukaan(fn, 50, 300, bh, 'mantel'), induk=induk)
    for w in (0., 1.): P = fn(np.linspace(0, 1, 50), np.full(50, w)); taruh(pipa(P, .010, trim), induk=induk)
    P = fn(np.full(300, .99), np.linspace(0, 1, 300)); taruh(pipa(P+[0, 0, .01], .009, trim), induk=induk)
    def kr(u, w): a = a0+(a1-a0)*w; h = .20*np.sin(np.pi*np.clip(w, 0, 1))**.45; R = r*1.08+.075*u+.010*np.sin(a*9)*u; return np.stack([R*np.cos(a), R*np.sin(a)+.01, z-.01+h*u], -1)
    if not tudung: taruh(permukaan(kr, 14, 160, bh, 'kerah'), induk=induk); P = kr(np.ones(160), np.linspace(0, 1, 160)); taruh(pipa(P, .007, trim), induk=induk)
    P = [(.05*math.cos(q)*.9, -r*1.12, z-.05+.05*math.sin(q)*.6) for q in np.linspace(0, TAU, 20)]; taruh(pipa(P, .009, trim, putus=True), induk=induk)
def kerudung(induk, atas, warna='hitam', jatuh=1., lebar=.27):
    """Kain tipis dari puncak kepala jatuh ke punggung."""
    def fn(u, w):
        a = math.pi*(.02+.96*w); q = np.clip(u*3.2, 0, 1); R = lebar*np.sin(q*math.pi/2)*(1+.35*u)+.018*np.sin(a*13+u*2)*u; z = atas+.03-.10*q**2-jatuh*np.clip(u-.18, 0, 1)*1.2; return np.stack([R*np.cos(a), R*np.sin(a)*1.05+.03+.16*u**2, z], -1)
    taruh(permukaan(fn, 40, 130, _kain(warna), 'kerudung'), induk=induk)
def lentera(induk, x, y, z, warna='#ffb45a', kuat=40.):
    L = kosong((x, y, z), induk=induk)
    for P in ([(0, 0), (.066, 0), (.068, .012), (.05, .02)], [(.07, .15), (.05, .18), (.018, .205), (0, .21)]): taruh(putaran(P, 'emas', 6, sudut=10), induk=L)
    taruh(putaran([(0, .03), (.024, .045), (.032, .08), (.014, .125), (0, .145)], pijar('nyalalentera', warna, 26.).m, 14), induk=L)
    for i in range(6): a = i/6*TAU; taruh(pipa([(.055*math.cos(a), .055*math.sin(a), .015), (.062*math.cos(a), .062*math.sin(a), .155)], .0045, 'emas'), induk=L)
    taruh(pipa([(0, 0, .21), (-x*.35, -y*.2, .30), (-x*.8, -y*.7, .28)], .010, 'besi'), induk=L); l = lampu('POINT', (0, -.02, .09), kuat, warna, .05); l.parent = L; B._HIDUP.append(lambda t: [(setattr(L, 'rotation_euler', (.12*math.sin(t*3.1), .12*math.sin(t*2.3+1), 0)), L), (setattr(l.data, 'energy', kuat*(1+.10*math.sin(t*12)+.06*math.sin(t*27))), ('energy', l.data))]); return L
class Pemain:
    """dict(buah='q', sisi='hitam', kostum='gaun mahkota', warna='merah', di=(x, y), hadap=derajat, besar=1.,
    jalan=[(detik, (x, y)), ...], putar=[(detik, derajat), ...], pecah=detik, jatuh=(detik, derajat arah), z=0.)"""
    def __init__(b, d):
        b.d = d; j = b.j = d['buah']; si = d.get('sisi', 'hitam'); K = d.get('kostum', '').split(); w = d.get('warna', 'hitam'); b.g = kosong((*d['di'], d.get('z', 0.)), (0, 0, d.get('hadap', 0))); b.g.scale = (d.get('besar', 1.),)*3; b.b = kosong(induk=b.g); b.n0 = {o.name for o in bpy.context.scene.objects}
        if j == 'n': e = kosong(rot=(0, 0, -90), induk=b.b); kuda_mewah(e, si)
        elif 'mahkota' in K and j == 'q': b.t = taruh(bidak(j, si, True), induk=b.b)
        else: b.t = buah_mewah(b.b, j, si)
        H = TINGGI[j]; z, r = LEHER[j]
        if 'gaun' in K: gaun(b.b, bh=_kain(w), kerah=not d.get('warna_tokoh'))
        if 'mantel' in K or 'tudung' in K: mantel(b.b, z*.99, r*1.0, w)
        if 'mahkota' in K: m = mahkota(b.b, .175 if j == 'q' else .15); m.location = (0, 0, 1.40 if j == 'q' else H-.30); m.scale = (1.0 if j == 'q' else 1.16,)*3; b.mk = m
        if 'kerudung' in K: kerudung(b.b, 1.52 if j == 'q' else H, w, H*.62)
        if d.get('warna_tokoh') and 'syal' in K:   # tokoh utama: syal yang sama dengan yang dipakainya di papan
            if j == 'n': e_ = kosong(rot=(0, 0, -90), induk=b.b); syal(e_, .45, bh=kain_tokoh(d['warna_tokoh']), tebal=.052, panjang=1.6, lebar=.26, arah=(-.86, .42, .20), r=(.225, .19), simpul=(-.6, -.8), ayun=1.)
            else: syal(b.b, z, bh=kain_tokoh(d['warna_tokoh']), tebal=.060, panjang=1.6, lebar=.26, arah=d.get('angin', (.85, .45, .14)), r=(r, r), simpul=(.6, -.8), ayun=1.)
        elif 'syal' in K: syal(b.b, z, bh=_kain(w), tebal=.045, panjang=1.1, lebar=.17, arah=d.get('angin', (.8, .5, .1)), r=(r, r), simpul=(.6, -.8), ayun=1.)
        if 'lentera' in K: lentera(b.b, .42, -.22, .62)
        b.K = []
        if d.get('pecah') is not None:
            rs = np.random.RandomState(5); me = bidak(j, si, 'mahkota' in K and j == 'q')
            for o, q in pecah_bidak(me, d.get('keping', 26), 3): o.parent = b.g; o.scale = (.001,)*3; a = math.atan2(q[1], q[0]); v = rs.uniform(.5, 1.7); ar = d.get('dorong', (0, 0)); b.K.append((o, np.array(q), np.array([math.cos(a)*v+ar[0]*rs.uniform(.6, 1.6), math.sin(a)*v+ar[1]*rs.uniform(.6, 1.6), rs.uniform(.6, 2.6)]), rs.randn(3)*6))
            if 'mahkota' in K: b.mk.parent = b.g
        b.cepat = d.get('laju', 1.)
    def titik(b, t): J = b.d.get('jalan'); return kunci(t, *J) if J else b.d['di']
    def gerak(b, t):
        d = b.d; x, y = b.titik(t); z = d.get('z', 0.); r = kunci(t, *d['putar']) if d.get('putar') else d.get('hadap', 0); x2, y2 = b.titik(t+.05); v = math.hypot(x2-x, y2-y)/.05; b.g.location = (x, y, z); mir = min(.16, .05*v); arah = math.atan2(y2-y, x2-x)-math.radians(r); rx, ry = -mir*math.sin(arah)*-1*(-1), mir*math.cos(arah); q = (rx, ry); O = [b.g, b.b]
        if d.get('jatuh'): t0, a = d['jatuh']; w = max(0., t-t0); u = min(1., (w/.42)**2.2); g = u*math.radians(86)-(.10*math.exp(-(w-.42)/.10)*abs(math.sin((w-.42)*26)) if w > .42 else 0); a = math.radians(a-r); q = (-math.sin(a)*-g, math.cos(a)*g); q = (g*math.sin(a)*-1, g*math.cos(a)); b.b.location = (0, 0, .12*u)
        if d.get('muncul') is not None: w = (t-d['muncul'])/.30; b.g.scale = tuple(d.get('besar', 1.)*(.001 if w <= 0 else min(1., keluar(w, 3))*(1+(.35*(1-min(1, w))*q))) for q in (-1, -1, 1))
        b.g.rotation_euler = (0, 0, math.radians(r)); b.b.rotation_euler = (q[0], q[1], 0)
        if b.K:
            t0 = d['pecah']; w = t-t0; b.b.scale = (1,)*3 if w < 0 else (.001,)*3
            for o, p, s, k in b.K:
                m = max(0., w); f = p+s*m+np.array([0, 0, -4.9*m*m]); lt = f[2] < .05; f[2] = max(.05, f[2]); o.location = tuple(f); o.rotation_euler = tuple(k*min(m, .75)); o.scale = (1,)*3 if w >= 0 else (.001,)*3; O.append(o)
            if hasattr(b, 'mk'): b._mahkota(w); O.append(b.mk)
        return O
    def _mahkota(b, w):
        """Mahkota lepas, jatuh, memantul, lalu menggelinding ke arah yang ditentukan."""
        m = b.mk; h0 = 1.40; ar = b.d.get('guling', (.5, -1.)); L = math.hypot(*ar)
        if w <= 0: m.location = (0, 0, h0); m.rotation_euler = (0, 0, 0); return
        T = math.sqrt(2*h0/9.); k = .9
        if w < T: z = h0-4.5*w*w; u = w/T; x = .30*u; ti = math.radians(88)*u
        else: v = w-T; z = .19+.34*abs(math.sin(v*6.2))*math.exp(-v/.26); x = .30+k*(1-math.exp(-v/1.1))*1.1; ti = math.radians(88)
        z = max(z, .19); a = math.atan2(ar[1], ar[0]); m.location = (math.cos(a)*x*L, math.sin(a)*x*L, z); m.rotation_euler = (Matrix.Rotation(a+math.pi/2, 3, 'Z') @ Matrix.Rotation(0, 3, 'Y') @ Matrix.Rotation(-ti, 3, 'X') @ Matrix.Rotation(max(0, x-.1)*L/.19*.9, 3, 'Z')).to_euler('XYZ', m.rotation_euler)
# ---------- ruang ----------
def _jendela_malam(W, h, z0, y, x=0., langit_='#1b3a78', kuat=1.1):
    P = lengkung_runcing(W, h, 14, z0); v = [(0, 0, h)]+[(px, 0, pz) for px, pz in P]; n = len(P); g = kosong((x, y, 0)); b = Bahan('kacamalam', '#000000', .2, kabut=0); e = b.n('ShaderNodeEmission'); k = b.koor('Object'); s = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(k, s.inputs[0]); d = b.derau(1.1, 7, .6, .6, k); q = b.mat('ADD', b.rentang(s.outputs[2], z0, h+W, .35, 1.1), b.rentang(d, .4, .75, -.18, .30)); b.nt.links.new(b.campur(q, '#050a18', langit_), e.inputs[0]); e.inputs[1].default_value = kuat; b.nt.links.new(e.outputs[0], b.o.inputs[0])
    taruh(jala('kaca', v, [(0, i+1, i+2) for i in range(n-1)]+[(0, n, 1)], b.m, False), induk=g); taruh(pipa([(px, -.05, pz) for px, pz in P], .075, 'pilar', putus=True), induk=g); taruh(pipa([(px*1.10, -.10, h+(pz-h)*1.10 if pz > h else pz) for px, pz in P], .06, 'pilar', putus=True), induk=g)
    for i in range(1, 4): xx = -W/2+W*i/4; zt = h+math.sqrt(max(0, W*W-(abs(xx)+W/2)**2)); taruh(pipa([(xx, -.03, z0), (xx, -.03, zt)], .022, 'besi'), induk=g)
    for z in np.arange(z0+.55, h+W*.5, .55): hw = W/2 if z < h else math.sqrt(max(0, W*W-(z-h)**2))-W/2; (taruh(pipa([(-hw, -.03, z), (hw, -.03, z)], .016, 'besi'), induk=g) if hw > .05 else 0)
def _bulan(lok, r=.55, kuat=5.):
    b = Bahan('bulan', '#000000', 1., kabut=0); e = b.n('ShaderNodeEmission'); d = b.derau(1.6, 8, .6, .3); b.nt.links.new(b.campur(b.rentang(d, .42, .62), '#fff6e2', '#b9b6b0'), e.inputs[0]); e.inputs[1].default_value = kuat; b.nt.links.new(e.outputs[0], b.o.inputs[0]); taruh(putaran([(r*math.cos(a), r*math.sin(a)) for a in np.linspace(-math.pi/2, math.pi/2, 24)], b.m, 40), lok)
def _tirai(x0, x1, y, h, warna='merah', ikat=.55, sisi=1):
    """Tirai panjang yang diikat ke samping. sisi=1 diikat ke kanan."""
    def fn(u, w): z = h*(1-u); q = 1-.62*np.exp(-((u-ikat)/.16)**2)-.25*np.clip(u-ikat, 0, 1); a = w if sisi < 0 else 1-w; x = (x0 if sisi < 0 else x1)+(x1-x0)*q*a*(1 if sisi < 0 else -1); return np.stack([x, y-.09*np.sin(w*46+.5*np.sin(u*4))-.03*np.sin(w*19), z], -1)
    taruh(permukaan(fn, 60, 260, _kain(warna), 'tirai')); a = fn(np.full(30, ikat), np.linspace(0, 1, 30)); taruh(pipa(a+[0, -.03, 0], .028, 'emas'))
def _lantai(b='lantai'):
    if A.KABUT.get('skala', 1.) > 1.5:   # di sekeliling papan catur lantainya polos, supaya tidak dikira papan kedua
        from .papan import _marmer
        b = _marmer('mlantai', '#17131a', '#6a5648', '#08070b', .10, .30)
    taruh(jala('lantai', [(-14, -10, 0), (14, -10, 0), (14, 30, 0), (-14, 30, 0)], [(0, 1, 2, 3)], b, False))
def _dinding(y, x=9, h=9, bh='batu'): taruh(jala('dinding', [(-x, y, 0), (x, y, 0), (x, y, h), (-x, y, h)], [(0, 1, 2, 3)], bh, False))
def r_balairung(c, s, w):
    """Ruang dansa: jendela malam berbulan, tirai beludru, meja panjang berlilin."""
    suasana(s, '#0a0a14', .030); _lantai(); yb = 4.6; _dinding(yb+.10, 9, 9, 'batu')
    for x in (-2.55, 0, 2.55): _jendela_malam(1.55, 3.5, .75, yb, x)
    _bulan((.42, yb+.02, 3.62), .24, 9.); [ _tirai(x-.62, x+.62, yb-.35, 5.6, w, .56, sg) for x, sg in ((-1.28, -1), (1.28, 1), (-3.85, 1), (3.85, -1))]
    for x, y, a in ((-1.75, 2.6, 10), (1.85, 3.0, 40), (-2.5, .4, 70), (2.55, .9, 20)): kandelabra((x, y, 0), 1.55, 5, 15., a)
    M = _kain(w); mx, my = 2.9, 2.2
    lampu('AREA', (0, yb-.5, 3.4), 210, '#6f9cff', (5., 3.), (0, 0, .4)); return dict(ut='#ffcf94', bl='#7fa8ff')
def r_singgasana(c, s, w):
    """Ruang takhta: anak tangga, kursi raja, panji, dan deretan lilin."""
    suasana(s, '#080a10', .035); _lantai(); yt = 3.2; _dinding(yt+3.2, 9, 10)
    for i in range(4): balok((-2.6+.22*i, yt-1.5+.42*i, i*.15), (2.6-.22*i, yt+3., (i+1)*.15), 'pilar', .02)
    z = .60; k = kosong((0, yt+.75, z))
    for P in ((-.52, -.36, .0, .52, .30, .42), (-.52, .16, .42, .52, .30, 2.05), (-.62, -.40, .0, -.46, .30, .82), (.46, -.40, .0, .62, .30, .82)): balok(P[:3], P[3:], 'kayu', .02).parent = k
    balok((-.43, -.40, .42), (.43, .16, .50), _kain(w), .04).parent = k; balok((-.38, .12, .62), (.38, .17, 1.86), _kain(w), .02).parent = k
    P = [(x, .2, 2.05+q) for x, q in ((-.52, 0), (-.36, .30), (-.2, .16), (0, .62), (.2, .16), (.36, .30), (.52, 0))]; taruh(pipa(P, .045, 'emas'), induk=k)
    for x, h in ((-.52, 2.12), (.52, 2.12), (0, 2.72)): taruh(putaran([(0, -.08), (.06, -.05), (.08, 0), (.06, .05), (0, .10)], 'emas', 20), (x, .2, h), induk=k)
    sh = lambda T, Z, R: 1+.10*np.abs(np.cos(T*5))
    for sx in (-1, 1):
        for y in (-1.6, 1.4, 4.4): taruh(putaran([(.50, 0), (.52, .14), (.42, .24), (.34, .40), (.33, 6.8), (.46, 7.1), (.5, 7.4)], 'pilar', 48, fr=lambda T, Z, R: np.where((Z > .4) & (Z < 6.8), sh(T, Z, R), 1.)), (sx*2.75, y, 0)); panji((sx*2.35, y+.3, 0), 4.0, _kain(w), y+sx, (-sx, .05, 0)) if y > 0 else 0
    for sx in (-1, 1): kandelabra((sx*1.55, yt-.35, .45), 1.35, 5, 18., 30*sx); kandelabra((sx*1.95, .2, 0), 1.6, 5, 14., 50*sx)
    lampu('AREA', (0, yt+2.6, 6.5), 260, '#86a8ff', (4., 1.), (0, yt, 1.)); return dict(ut='#ffd39a', bl='#86a8ff', yt=yt, zt=z)
def r_lorong(c, s, w):
    """Lorong istana malam: bulan dari jendela samping jatuh jadi belang di lantai basah."""
    suasana(s, '#0b1630', .055); _lantai(); L = 7
    for i in range(L):
        y = i*2.4-2.4
        for sx in (-1, 1):
            taruh(putaran([(.36, 0), (.38, .12), (.30, .2), (.235, .34), (.23, 4.0), (.33, 4.2), (.36, 4.5)], 'pilar', 32), (sx*2.35, y, 0)); taruh(pipa([(px*.0+sx*2.35, y+1.2+px, pz) for px, pz in lengkung_runcing(2.4, 4.4, 12, 4.4)], .10, 'pilar'))
        taruh(pipa([(px, y, pz) for px, pz in lengkung_runcing(4.7, 4.4, 16, 4.4)], .11, 'pilar'))
        l = lampu('SPOT', (-6.2, y+1.2, 5.6), 1500, '#86b0ff', .10, (.6, y+1.0, 0), 24); berkas_cahaya((-3.4, y+1.2, 4.6), (.9, y+1.1, 0), .16, .62, '#7fa6ff', .16)
    _dinding(L*2.4-1.8, 6, 9); _jendela_malam(2.6, 3.4, .5, L*2.4-1.9, 0., '#3f74d8', 2.2); return dict(ut='#cfe0ff', bl='#86b0ff')
def r_kosong(c, s, w):
    """Kegelapan: hanya lantai papan catur yang memantul dan sinar yang kamu taruh."""
    suasana(s, '#050508', .06); _lantai(); return dict(ut='#ffffff', bl='#9fb8ff')
def r_katedral(c, s, w):
    """Gereja batu dengan kaca patri biru dan deretan lilin."""
    suasana(s); ye = B.katedral(4); karpet(-4, 7)
    for y in (1.2, 4.4, 7.6):
        for sx in (-1, 1): kandelabra((sx*2.3, y, 0), 1.5, 5, 13., 30*y)
    lampu('AREA', (0, ye-.6, 5.2), 700, '#7fb0ff', (3.4, 5.), (0, 1, .6)); berkas_cahaya((0, 6.5, 8.6), (0, 1.4, 0), .4, 1.6, '#9cbcff', .3); return dict(ut='#ffc890', bl='#8fb8ff')
def r_hujan(c, s, w):
    """Medan becek di tengah hujan malam, panji berkibar, petir di pukulan."""
    suasana(s, '#16294a', .050); _langit(s, '#070c18', '#27426e', .55); taruh(jala('tanah', [(-30, -12, 0), (30, -12, 0), (30, 60, 0), (-30, 60, 0)], [(0, 1, 2, 3)], lumpur(), False)); T = [c.pukul if c.pukul is not None else c.a+.2]; petir((-5.5, 30, 15), (-6.5, 30, .5), T, 3, 50., .07)
    for x, y, b in ((-3.4, 3.6, 0), (3.1, 4.2, 1), (-1.9, 7., 2), (4.6, 8., 3)): panji((x, y, 0), 3.2, _kain(w), b)
    hujan(360, ((-3.2, -4.2, 0), (3.2, 6, 5))); lampu('AREA', (0, 12, 7), 2600, '#8fb4ff', (12, 5), (0, 0, .4)); return dict(ut='#ffc48a', bl='#8fb4ff')
def _salju():
    b = Bahan('salju', '#dfe9f5', .7, Subsurface_Weight=.15); d = b.derau(1.2, 9, .6); b.ke(b.campur(b.rentang(d, .35, .7), '#e8f0fa', '#9db4d0'), 'Base Color'); b.tonjol(b.derau(9, 8, .7), .35, .03); return b.m
def r_salju(c, s, w):
    """Padang salju dini hari, buah buah yang gugur jadi nisan."""
    suasana(s, '#4d6c92', .040); _langit(s, '#071426', '#4f7da3', .7, '#2fd6a0'); bs = _salju(); rs = np.random.RandomState(7); taruh(permukaan(lambda u, v: np.stack([(u-.5)*24, (v-.25)*24, .07*np.sin(u*17+v*4)*np.sin(v*11)+.03*np.sin(u*41)-.03], -1), 90, 90, bs, 'gundukan'))
    for i in range(16): X, Y = rs.uniform(-4.5, 4.5), rs.uniform(3.4, 12); taruh(bidak('ppnbr'[rs.randint(5)], 'hitam' if rs.rand() < .5 else 'putih'), (X, Y, -.25), (rs.uniform(-26, 26), rs.uniform(-26, 26), rs.uniform(0, 360)))
    lampu('AREA', (-3, 6, 5), 700, '#9fd0ff', (6, 3), (0, 0, .5)); return dict(ut='#ffdcb0', bl='#a8d8ff')
def r_air(c, s, w):
    """Air hitam setenang cermin di bawah bulan. Semua yang berdiri di sana punya bayangan terbalik."""
    suasana(s, '#060a14', .035); b = Bahan('airhitam', '#01030a', .03, 0., IOR=1.33); d = b.derau(2.2, 5, .55, .4, b.koor('Object', (1, 2.4, 1))); b.tonjol(d, .22, .03); taruh(jala('air', [(-30, -12, 0), (30, -12, 0), (30, 50, 0), (-30, 50, 0)], [(0, 1, 2, 3)], b.m, False)); _bulan((2.3, 26, 5.0), 1.5, 2.6)   # cukup rendah supaya tidak di belakang kata
    _langit(s, '#02040a', '#12264a', .5); debu(60, ((-2.4, -2, .05), (2.4, 5, 2.6)), '#ffcf8a', 14., (.003, .007), .05, 5)
    lampu('AREA', (2, 14, 6), 1500, '#a9c4ff', (4, 4), (0, 0, .5)); return dict(ut='#ffd7a4', bl='#a9c4ff')
def r_meja(c, s, w):
    """Ruang interogasi: satu lampu gantung di atas meja, sekelilingnya gelap."""
    suasana(s, '#060504', .05); _lantai(); balok((-1.25, -.75, .30), (1.25, .15, .40), 'kayu', .02); balok((-1.25, -.74, .0), (1.25, -.70, .32), 'kayu', .01)
    for X in (-1.12, 1.02): balok((X, -.68, 0), (X+.1, -.58, .3), 'kayu', .01); balok((X, 0, 0), (X+.1, .1, .3), 'kayu', .01)
    taruh(putaran([(.05, .30), (.07, .28), (.34, .02), (.36, 0), (.33, .01), (.06, .26)], 'besi', 40), (0, -.25, 2.55)); taruh(pipa([(0, -.25, 2.8), (0, -.25, 7)], .012, 'besi')); taruh(putaran([(0, -.05), (.05, 0), (0, .06)], pijar('bohlam', '#ffdba0', 40.).m, 16), (0, -.25, 2.62)); lampu('SPOT', (0, -.25, 2.60), 520, '#ffcf8a', .06, (0, -.25, 0), 96); berkas_cahaya((0, -.25, 2.6), (0, -.25, .4), .20, 1.05, '#ffcf8a', .22); return dict(ut='#ffcf8a', bl='#8fa8d8', meja=.40)
def r_galeri(c, s, w):
    """Ruang lukisan: potret buah buah tua berbingkai emas di dinding kayu gelap."""
    suasana(s, '#0a0605', .03); _lantai(); yb = 3.6; _dinding(yb, 9, 8, _kain(w)); balok((-9, yb-.08, 0), (9, yb, .95), 'kayu', .01); balok((-9, yb-.12, .93), (9, yb, 1.02), 'emas', .01); rs = np.random.RandomState(4)
    for i, (X, Z, W, H, j) in enumerate(((-1.75, 2.35, 1.1, 1.5, 'q'), (0, 2.55, 1.35, 1.9, 'k'), (1.75, 2.35, 1.1, 1.5, 'b'), (-3.4, 2.4, 1.1, 1.5, 'n'), (3.4, 2.4, 1.1, 1.5, 'r'))):
        kanvas = Bahan('kanvas%d' % i, '#2a2018', .8); kanvas.ke(kanvas.campur(kanvas.rentang(kanvas.derau(1.4, 8, .6), .3, .7), '#3a2c1e', '#0e0a08'), 'Base Color'); balok((X-W/2, yb-.04, Z-H/2), (X+W/2, yb-.02, Z+H/2), kanvas.m, 0); taruh(bidak(j, 'putih' if i % 2 else 'hitam'), (X, yb-.10, Z-H*.44), (0, 0, 90 if j == 'n' else 0), (H*.52, .10, H*.52))
        for t in (0, .07): P = [(X-W/2-t, yb-.09, Z-H/2-t), (X+W/2+t, yb-.09, Z-H/2-t), (X+W/2+t, yb-.09, Z+H/2+t), (X-W/2-t, yb-.09, Z+H/2+t)]; taruh(pipa(P, .05, 'emas', putus=True))
        lampu('SPOT', (X, yb-1.1, Z+H/2+.9), 20, '#ffd08a', .08, (X, yb, Z), 60)
    for X in (-2.6, 2.6): kandelabra((X, 2.6, 0), 1.5, 5, 12., 20)
    return dict(ut='#ffd08a', bl='#9fb4e8')
from .alam import r_senja, r_badai, r_bara, r_awan, pasukan
RUANG = dict(senja=r_senja, badai=r_badai, bara=r_bara, awan=r_awan, balairung=r_balairung, singgasana=r_singgasana, lorong=r_lorong, kosong=r_kosong, katedral=r_katedral, hujan=r_hujan, salju=r_salju, air=r_air, meja=r_meja, galeri=r_galeri)
def main(c, s, o, kain_='merah'):
    """Memainkan susunan dari panggung.susun: o = dict(ruang, pemain, sinar, kamera, fokus)."""
    R = RUANG[o.get('ruang', 'kosong')](c, s, kain_); c.ut, c.bl = R['ut'], R['bl']; P = [Pemain(d) for d in o['pemain']]; [pasukan(q[0], q[1], q[2], q[3], y0=q[4], x0=q[5], hadap=q[6], bolong=q[7]) for q in o.get('latar', [])]; L = []; fk = o.get('fokus', 0); P[o.get('utama', fk)].g['tokoh'] = 1
    for q in o.get('sinar', []): l = lampu('SPOT', q[0], q[2], q[3], .12, q[1], q[4]); l.visible_glossy = not (q[2] >= 1400 and q[3].startswith('#ff')); L.append((l, q[2], q[5] if len(q) > 5 else -9, q[6] if len(q) > 6 else 1e9))
    k = _lensa(o.get('fov', 36), o.get('bukaan', 3.2)); KM = o['kamera']
    def gerak(t):
        O = []
        for p in P: O += p.gerak(t)
        for l, e, a, z in L: l.data.energy = e*halus((t-a)/.10)*(1-halus((t-z)/.10)); O.append((l.data, 'energy'))
        k.location = kunci(t, *[(q[0], q[1]) for q in KM]); k.location.z += c.getar(t, .03) if c.pukul is not None else 0.; hadap(k, kunci(t, *[(q[0], q[2]) for q in KM]), kunci(t, *[(q[0], float(q[3]) if len(q) > 3 else 0.) for q in KM]))
        bl_ = getattr(c, 'bulan', None)
        if bl_ is not None: v_ = Vector((*P[fk].titik(t), o['pemain'][fk].get('z', 0.)+TINGGI[P[fk].j]*.80))-Vector(k.location); bl_.location = Vector(k.location)+v_.normalized()*54.; O.append(bl_)   # bulannya selalu tepat di belakang kepala tokohnya
        x = P[fk].titik(t); u_ = o.get('utama', fk); y_ = P[u_].titik(t); s['fokus'] = (float(y_[0]), float(y_[1]), .25+P[u_].d.get('z', 0.), P[u_].d.get('z', 0.)+TINGGI[P[u_].j]*P[u_].d.get('besar', 1.), .30*P[u_].d.get('besar', 1.)); k.data.dof.focus_distance = max(.4, (Vector(k.location)-Vector((x[0], x[1], 1.0))).length); return O
    return gerak
