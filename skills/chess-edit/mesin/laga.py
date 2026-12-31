"""Laga: partai SUNGGUHAN dimainkan di dalam dunia cerita. Papannya berdiri di gurun, angkasa, atau dasar laut, dan tiap langkah
mendarat tepat di ketukan dengan ekor cahaya, notasi, cincin hantaman, dan buah yang pecah saat dimakan. Jadi penonton melihat catur dan cerita sekaligus."""
from .gagasan import *
from .gagasan import _tempat, _cek, _tetap, _lensa, _papan, _ketuk
from .adegan import _bebas, _ikut
from . import adegan as _D
import chess
SUDUT = dict(kejar='rendah di belakang buah yang bergerak', orbit='memutari pusat kejadian', elang='tinggi miring, papan utuh terlihat', atas='tegak lurus dari atas, paling mudah dibaca, untuk banyak langkah', rendah='setinggi mata buah, memandang sepanjang papan', sisi='dari samping papan', sambar='menukik dari langit ke petak tujuan', mahkota='dari balik bahu raja lawan', siluet='jauh dan rendah dengan lensa panjang, buah jadi bayangan', pusar='berputar turun mengitari papan', bahu='menempel di belakang bahu tokohnya')
def _luar(be, c):
    """Gugus yang sama dengan dunia ceritanya, disesuaikan supaya tidak menutupi papan."""
    from . import kosakata as KO; H = KO.baca(be, getattr(c.film, 'bentuk', {}))
    for d in H:
        if d['susun'] in ('lingkaran', 'busur', 'dua', 'lorong', 'undakan', 'tumpukan'): d['ukuran'] = {'mungil': 'kecil', 'kecil': 'sedang', 'sedang': 'besar'}.get(d['ukuran'], d['ukuran'])
    return H
def _panggung(c, s, papan=True):
    """Lingkungan di sekeliling papan. Tanpa tempat= memakai katedral malam."""
    te, ca = c.o.get('tempat'), c.o.get('cahaya')
    if not te: suasana_papan(s); return dict(ut='#ffe3bd', bl='#7fa8ff', polos=True)
    te = _cek('tempat', te, TEMPAT); ca = ca or 'malam'; lama = set(s.objects); sk = 2.1; E = kosong((0, 0, -.32)); q = _tempat(c, s, te, ca, np.random.RandomState(_tetap((te, ca))), 1, luas=6.4/sk, inti=False, kabut={'atas': .10, 'elang': .22}.get(c.o.get('kamera'), .34 if papan else .12)); be = c.o.get('benda')
    if be and be not in BENDA:   # benda ciptaan sendiri berdiri di sekeliling papan
        from .cipta import sebar; sebar(_luar(be, c), getattr(c.film, 'bentuk', {}), q['ut'], q['bl'], q['f'], np.random.RandomState(_tetap(be)), c.m, *((99., 0., 0.) if c.a < .01 or c.z > c.film.lama-.05 else (c.pukul if c.pukul is not None else c.a+.4*(c.z-c.a), c.a, c.z)), list(c.K), 6.2, papan=True, tetap=c.a < .01 or c.z > c.film.lama-.05)
    for o in [o for o in s.objects if o not in lama and o is not E and o.parent is None]:
        o.parent = E; n = o.name.split('.')[0]
        if n in ('cipta', 'dinding', 'medan', 'tanah', 'langit', 'langitgua', 'debu', 'berkas', 'hujan', 'daun') or o.type == 'LIGHT': continue
        if abs(o.location.x*sk) < 5.3 and abs(o.location.y*sk) < 5.6: o.hide_render = True
        elif o.location.y*sk < -4 and abs(o.location.x*sk) < 9: o.hide_render = True
    E.scale = (sk, sk, sk*(1.9 if te == 'gua' else 1.))   # langit gua lebih tinggi supaya kamera atas tidak menembusnya
    for o in lama ^ set(s.objects):
        if o.type == 'LIGHT': o.data.energy *= sk*sk*.55
    l1 = lampu('AREA', (-4, -3.5, 9), 1500, q['ut'], 2.4, (0, 0, 0)); l1.visible_glossy = c.o.get('kamera') not in ('atas', 'elang') and papan is not False and 'awal' not in c.o; l2 = lampu('AREA', (5, 7.5, 6), 1500, q['bl'], 4, (0, 0, 0)); l2.visible_glossy = l1.visible_glossy; lampu('SPOT', (4.5, -7.5, 5), 900, q['ut'], .5, (0, -.5, 0), 70); lampu('AREA', (0, 0, 13), 620, '#ffffff', 6, (0, 0, 0)) if c.o.get('kamera') in ('atas', 'elang') or not papan else 0; return q
def _jalur(P, c, tm):
    """fokus(t): tempat yang harus dilihat kamera. Mengikuti buah yang sedang bergerak, lalu pindah halus ke buah berikutnya."""
    m = -1 if c.film.permainan['balik'] else 1; w0, w1 = tm(c.a), tm(c.z); E = [(t, np.array(titik(a)[:2])*m, np.array(titik(z)[:2])*m, i) for i, (t, a, z, _) in enumerate(P.ev)]; D = [e for e in E if w0-.02 < e[0] < w1+.02]; K = []
    if not D:
        e = max((e for e in E if e[0] <= w0), key=lambda e: e[0], default=None); q = np.array(P.tempat(w0)) if e is None else e[2]; return (lambda t: q), []
    lalu = None
    for t, a, z, i in D:
        g = t-lalu if lalu is not None else 1.2
        if lalu is not None: K.append((lalu+.30*g, K[-1][1]))
        K += [(t-min(P.lama+.04, .42*g), a), (t-.01, z)]; lalu = t
    T = [k[0] for k in K]
    def satu(t):
        if t <= T[0]: return K[0][1]
        for (t0, p), (t1, q) in zip(K, K[1:]):
            if t < t1: u = (t-t0)/max(1e-6, t1-t0); return p+(q-p)*(u*u*(3-2*u))
        return K[-1][1]
    n = len(D); sendiri = all(any(abs(q[0]-d[0]) < 1e-6 for q in P.jalan[1:]) for d in D); red = 1 if n <= 3 or sendiri else 3/n; W_ = np.linspace(-.14, .14, 5) if n <= 3 else np.linspace(-.42, .42, 9)
    return (lambda t: red*sum(satu(t+d) for d in W_)/len(W_)), D
def _aksi(c, P, D, L, atas):
    """Ekor cahaya, cincin, debu, notasi, dan pecahan untuk tiap langkah di bidikan ini. Mengembalikan fungsi(w, kamera)."""
    G = c.film.permainan; m = -1 if G['balik'] else 1; B0 = papan_dari(G['fen']); lk = {i: (t, a, z) for t, a, z, i in D}; F = []; rs = np.random.RandomState(8); kl = lampu('POINT', (0, 0, 1.2), 0, '#ffffff', .3); kr = lampu('POINT', (0, 0, 1.), 0, '#ff2a1a', .3); kl.visible_glossy = kr.visible_glossy = False; hero = {i for i, e in enumerate(P.ev) if any(abs(q[0]-e[0]) < 1e-6 for q in P.jalan[1:]+(P.jejak_jadi[1:] if P.jadi else []))}; w_ = c.T.warna; an = pijar('notasi', '#fff6e6', 1.6).m
    for i, x in enumerate(G['langkah']):
        mv = B0.parse_san(x); b4 = B0.piece_at(mv.to_square); jn = chess.piece_symbol(B0.piece_at(mv.from_square).piece_type); B0.push(mv)
        if i not in lk: continue
        t, a, z = lk[i]; zh = P.H.get((float(z[0]*m), float(z[1]*m)), 0.); n = np.linalg.norm(z-a); tg = P.puncak_loncat(jn); wn = w_ if i in hero else L['ut'] if L['ut'] != w_ else '#ffffff'; u = np.linspace(0, 1, 28); ge = P.cara.get('gerak', 'geser'); tg = {'geser': tg, 'lompat': max(tg, .55+.16*n), 'terbang': 2.1+.12*n, 'layang': .75, 'guling': .42}.get(ge, .05); Q = np.c_[a[0]+(z[0]-a[0])*u, a[1]+(z[1]-a[1])*u, .16+zh+tg*np.sin(math.pi*u)]; ek = taruh(pipa(Q, .035 if not atas else .06, pijar('ekor%d' % i, wn, 9.).m, res=2), nama='cahaya'); ek.data.bevel_factor_mapping_end = ek.data.bevel_factor_mapping_start = 'SPLINE'; ek.visible_shadow = False
        ci = taruh(pipa([(math.cos(v), math.sin(v), 0) for v in np.linspace(0, TAU, 48, endpoint=False)], .022, pijar('cincin%d' % i, wn, 7.).m, putus=True, res=1), (z[0], z[1], .05+zh), nama='cahaya'); ci.visible_shadow = False
        sb = [(taruh(putaran([(0, -1), (.8, 0), (0, 1)], an, 5), sk=.001, nama='serbuk'), rs.uniform(0, TAU), rs.uniform(.6, 2.2), rs.uniform(.8, 2.6), rs.uniform(.008, .022)) for _ in range(22)]
        pc = []
        if b4 and not c.o.get('utuh') and P.cara.get('makan', 'pecah') == 'pecah':
            jm = b4.symbol().lower(); wr = 'putih' if b4.color else 'hitam'; me = bidak(jm, wr); g = kosong((z[0], z[1], 0), (0, 0, 90*m*(1 if b4.color else -1))); ar = np.array([(z-a)[0], (z-a)[1], 0])/max(n, .1)
            for o, q in pecah_bidak(me, 15, 3): o.parent = g; o.scale = (.001,)*3; R = np.array(g.matrix_basis.to_3x3().inverted() @ Vector(tuple(ar))); v = R*rs.uniform(1.4, 3.6)+np.array([q[0], q[1], 0])*rs.uniform(1.5, 4.5)+[0, 0, rs.uniform(1.2, 3.8)]; pc.append((o, np.array(q), v, rs.randn(3)*7))
        tx = huruf(x+(G['tanda'].get(i, '') if x[-1] != '#' else ''), .62, (0, 0, 0), font='', tebal=.012, warna_='#ff4a36' if x[-1] in '#+' else '#fff6e6', nyala='#ff4a36' if x[-1] in '#+' else '#fff6e6', pijarnya=1.1, alas=.85); lb = max(.2, max(v[0] for v in tx.bound_box)-min(v[0] for v in tx.bound_box)); kg = B0.king(B0.turn) if B0.is_check() else None; F.append((t, a, z, tg, ek, ci, sb, pc, tx, (TINGGI[jn], lb), None if kg is None else np.array(titik(kg)[:2])*m, i in hero))
    tl = [f[0] for f in F]+[99.]
    def jalan(w, k):
        O = [kl, kr]; e0 = e1 = 0.; bl = k.matrix_basis
        for j, (t, a, z, tg, ek, ci, sb, pc, tx, tj, kg, hr) in enumerate(F):
            v = w-t; u = (v+P.lama)/P.lama; ek.data.bevel_factor_end = max(0., min(1., u*u*(3-2*u) if 0 < u < 1 else float(u >= 1))); ek.data.bevel_factor_start = max(0., min(1., v/.42)); ek.scale = (1,)*3 if -.3 < v < .42 else (.001,)*3; O += [(ek.data, 'bevel_factor_end'), (ek.data, 'bevel_factor_start'), ek, ci]
            ci.scale = (.35+.85*keluar(v/.4, 3),)*2+(max(.01, 1-v/.4),) if 0 <= v < .4 else (.001,)*3
            for o, q, r, h, uk in sb: o.location = (z[0]+(.3+r*v)*math.cos(q), z[1]+(.3+r*v)*math.sin(q), max(.02, h*v-3.6*v*v)); o.scale = (uk*max(.02, 1-v/.7),)*3 if 0 <= v < .7 else (.001,)*3; O.append(o)
            for o, q, r, s_ in pc: x = max(0., v+.03); p = q+r*x+np.array([0, 0, -4.9*x*x]); p[2] = max(.05, p[2]); o.location = tuple(p); o.rotation_euler = tuple(s_*min(x, .8)); o.scale = (1.,)*3 if v > -.03 else (.001,)*3; O.append(o)
            hd = min(tl[j+1]-t-.06, 1.6); s1 = keluar(v/.14, 3)*(1-halus((v-hd)/.10)) if v > 0 else 0.; R = k.rotation_euler; dp = Vector((z[0], z[1], tj[0]+(.42 if not atas else .5))); tx.rotation_euler = R; dz = max(.8, (dp-k.location).dot(-k.rotation_euler.to_matrix().col[2])); tg_ = math.tan(k.data.angle_y/2) if k.data.sensor_fit == 'VERTICAL' else math.tan(k.data.angle/2); bs = min(2*dz*tg_*(.078 if j == len(F)-1 or not atas else .06)/.62, 1.5*dz*tg_*.5625/tj[1]); tx.scale = (max(.001, s1*bs),)*3; L_ = _dalam_layar(k, dp, tj[1]*bs/2, c); tx.location = k.location+(L_-k.location)*.80; bs *= .80; tx.scale = (max(.001, s1*bs),)*3; tx['ukur'] = bs; O.append(tx)
            if v >= 0: e = math.exp(-v/.13); kl.location = (z[0], z[1]-.5, .9) if e > e0 else kl.location; e0 = max(e0, e)
            if kg is not None and v >= .05: kr.location = (kg[0], kg[1]-.35, .9); e1 = max(e1, .35+.65*math.exp(-((v-.05) % .24)/.1))
        if P.cara.get('gerak') in ('sulap', 'selam'):
            for f_ in F: f_[4].scale = (.001,)*3
        kl.data.energy = 190*e0; kr.data.energy = 170*e1; return O+[(kl.data, 'energy'), (kr.data, 'energy')]
    return jalan
def _dalam_layar(k, p, h, c):
    """Geser titik p sejajar layar secukupnya supaya tulisan setinggi h di sana tetap utuh."""
    M = k.rotation_euler.to_matrix(); kn, at, bl = (M.col[i] for i in range(3)); v = p-k.location; dz = max(.5, -v.dot(bl)); tg = math.tan(k.data.angle/2) if k.data.sensor_fit != 'VERTICAL' else math.tan(k.data.angle_y/2); rx = c.film.rasio[0]/c.film.rasio[1]; X, Y = v.dot(kn), v.dot(at); bx = max(0., dz*tg*rx*.90-h); return p+kn*(max(-bx, min(bx, X))-X)+at*(max(-dz*tg*.55, min(dz*tg*(.27 if c.H or c.o.get('besar') else .60), Y))-Y)
@adegan(.45)
@pilihan('tempat', 'cahaya', 'benda', 'kamera', 'ulang', 'utuh', 'batal')
def laga(c, s):
    """Partai sungguhan di dunia cerita: langkah yang jatuh di rentang ini dimainkan di depan mata, lengkap dengan ekor cahaya, notasi, dan buah yang pecah saat dimakan. tempat, cahaya sama dengan dunia. kamera: kejar, orbit, elang, atas, rendah, sisi, sambar. ulang=14 memutar ulang langkah ke 14 dalam gerak lambat, mendarat di pukul. batal=12.4 menarik langkahnya kembali sesudah detik itu, untuk jalan yang salah (babak=1)."""
    L = _panggung(c, s); P = _papan(c); P.lama = .26; ka = _cek('kamera', c.o.get('kamera', 'kejar'), SUDUT); atas = ka == 'atas'; ul = c.o.get('ulang'); f = c.film.permainan
    if ul:
        td = f['detik'][int(ul)-1]; tp = c.pukul if c.pukul is not None else c.a+.55*(c.z-c.a); g0 = (f['detik'][int(ul)]-td-.05) if int(ul) < len(f['detik']) else 9.
        def tm(t): x = t-tp; return td+x*(P.lama+.12)/max(.3, tp-c.a) if x < 0 else td+min(g0, .55*x)
    elif c.o.get('batal'): bt = c.o['batal']; ta_ = min([d for d in f['detik'] if d > c.a-.05] or [c.a])-.5; tm = lambda t: t if t < bt else max(ta_, bt-(t-bt)*max(1.5, (bt-ta_)/max(.2, c.z-bt-.12)))
    else: tm = lambda t: t
    P.loncat = {i: P.puncak_loncat(j) for i, j in P.jenis.items()}; fokus, D = _jalur(P, c, tm); A_ = _aksi(c, P, D, L, atas); T = [c.a+(c.z-c.a)*q for q in (.1, .35, .6, .9)]; asli = P.tempat; P.tempat = lambda t: tuple(fokus(tm(t)))
    def kam(t, m, h):
        u = c.u(t); a = c.masuk(t, .5); x, y = fokus(tm(t))
        if ka == 'kejar': return (x*.86+m*(2.5-.9*a-1.7*u), y-(4.3-.5*a-.3*u-.25*h), 1.9-.5*a+h)
        if ka == 'orbit': q = math.radians(-90+m*(58-20*a-62*u)); r = 6.0-.6*u-.3*h; return (x*.7+r*math.cos(q), y*.7+r*math.sin(q), 2.5-.5*u+h)
        if ka == 'elang': return (x*.72+m*(2.6-2.2*u), -8.2+1.2*u+.35*(y+3 if y > -3 else 0), 8.6-2.2*halus(u))
        if ka == 'atas': return (.0, .45, 18.4-1.6*halus(u))
        if ka == 'rendah': return (x*.8+m*(1.2-1.9*u), y-(5.0-.8*u), .62+.25*a+.8*h)
        if ka == 'sisi': return (m*(6.4-.7*u), y-3.0+1.6*u, 1.7+.3*u+h)
        if ka == 'bahu': return (x+m*(.95-.25*u), y-(2.7-.35*u), 1.75-.15*a+.6*h)
        if ka == 'mahkota': q = halus(u); return (x*.55+m*(1.5-.9*q), y+6.6-1.0*q, 2.5-.5*q+h)
        if ka == 'siluet': return (x+m*(7.5-2.4*u), y-11.5+.8*u, 1.05+.25*u+.7*h)
        if ka == 'pusar': q = math.radians(-90+m*(115-150*halus(u))); r = 8.4-2.6*u; return (x*.5+r*math.cos(q), y*.5+r*math.sin(q), 7.4-4.2*halus(u)+h)
        q = halus(u*1.25); return (x*.8+m*(3.0-2.0*q), y-6.4+2.3*q, 8.2-6.6*q+h*q)
    fk, P.fokus = P.fokus, None; m, h = c.m, 0.; calon = [ka]+[q for q in ('orbit', 'sisi', 'sambar', 'kejar') if q != ka]; nl = []
    if ka not in ('atas', 'elang'):   # sudut yang tertutup buah lain diganti sudut terdekat yang lapang
        for q in calon:
            ka = q; m, h = _bebas(c, P, kam, T); nl.append((P.halang+.35*(q != calon[0]), q, m, h))
            if P.halang < .9: break
        _n, ka, m, h = min(nl)
    P.fokus = fk; k = _lensa({'atas': 52, 'bahu': 50, 'elang': 46, 'rendah': 42, 'orbit': 44, 'siluet': 20}.get(ka, 46), {'atas': 12., 'elang': 9., 'rendah': 3.2}.get(ka, 4.2))
    for q in (fk, P.jadi):   # yang harus terlihat di layar adalah buah yang bergerak, bukan selalu tokohnya
        if q is not None: q['tokoh'] = 0
    if D and not atas and ka != 'elang':
        t_, _a, _z, i_ = D[-1]; sq = titik(P.ev[i_][2])[:2]
        for i, J in P.jejak.items():
            if any(abs(q[0]-t_) < 1e-6 and q[1] is not None and tuple(q[1][:2]) == tuple(sq) and q[2] for q in J[1:]): P.obj[i]['tokoh'] = 1
    ht = [d[0] for d in D]
    def gerak(t):
        w = tm(t); u = c.u(t); a = c.masuk(t, .5); x, y = fokus(w); K = kam(t, m, h); e = max([math.exp(-(w-q)/.13) for q in ht if w >= q] or [0.]); g = .045*e*math.sin(t*92)
        S = {'atas': (0, .75, 0), 'elang': (x*.86, y*.72+.3, 0), 'rendah': (x, y, .95), 'sisi': (x*.75, y+.2, .75), 'bahu': (x*.9, y+2.6, .35), 'sambar': (x*.9, y+.2, .4+.35*halus(u*1.25))}.get(ka, (x*.94, y+.25, .80-.04*h)); mi = m*({'atas': -4+8*u, 'elang': -8+12*u, 'rendah': 6-10*u}.get(ka, 9-6*a-8*u)); k.location = (K[0], K[1], K[2]+g); hadap(k, S, mi); k.data.dof.focus_distance = (Vector(k.location)-Vector((x, y, .5))).length; return P.gerak(w)+A_(w, k)
    return gerak
@adegan(.4)
@pilihan('tempat', 'cahaya', 'benda', 'angka')
def hitung(c, s):
    """Papan diam, angka 3 2 1 jatuh di ketukan, penonton disuruh menebak langkahnya. Taruh tepat sebelum jawabannya."""
    _panggung(c, s); P = _papan(c); K = _ketuk(c); K = [q for q in K if q < c.z-.25] or [c.a]; n = max(1, min(3, int(c.o.get('angka', 3)))); lg = max(1, len(K)//n) if len(K) >= n else 1; A = [K[min(len(K)-1, i*lg)] for i in range(n)]; k = _lensa(44, 9.); m = c.m; x, y = P.tempat(c.a); O = []
    for i, t0 in enumerate(A): h = huruf(str(n-i), 1., (0, 0, 0), font='BebasNeue-Regular', tebal=.03, warna_=c.T.warna, nyala=c.T.warna, pijarnya=2.4, alas=.8); O.append((h, t0, A[i+1] if i+1 < n else c.z+1))
    for q in (P.tokoh, P.jadi):
        if q is not None: q['tokoh'] = 0
    def gerak(t):
        u = c.u(t); e = max(math.exp(-(t-a)/.12) if t >= a else 0. for a in A); a_ = math.radians(-90+m*(30-60*u)); r = 9.6-1.5*u-.35*e; k.location = (x*.35+r*math.cos(a_), .3+r*math.sin(a_), 9.0-1.5*u); hadap(k, (x*.35, .55, 0), m*(5-10*u)); k.data.dof.focus_distance = r+2; R = P.gerak(t); M = k.rotation_euler.to_matrix(); tg = math.tan(k.data.angle_y/2) if k.data.sensor_fit == 'VERTICAL' else math.tan(k.data.angle/2); D = 3.4
        for h, a, z in O: v = t-a; sk = 0. if v < 0 or t >= z-.02 else 1.+.8*math.exp(-v/.06); q = D*tg*.60*sk; h.location = k.location-M.col[2]*D+M.col[1]*(-D*tg*.62); h.rotation_euler = k.rotation_euler; h.scale = (max(.0005, q),)*3; h['ukur'] = D*tg*.60; R.append(h)
        return R
    return gerak
