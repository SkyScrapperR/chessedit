"""wujud: tokoh boleh APA SAJA. Benda apa pun dari daftar atau buatan sendiri, ditambah mata, kaki, telinga, ekor, dan sayap,
jadi seekor hewan, robot, atau makhluk yang belum pernah ada. Bagian pembacanya jalan tanpa Blender.

    payung kain #e04020 mata=2 kaki=2
    telur beludru #f0a030 kepala=bulat telinga=runcing mata=2 kaki=4 ekor=panjang sikap=rebah"""
import re, math, difflib
from . import kosakata as KO
TAMBAH = dict(
    kepala=dict(bulat='kepala bola', kotak='kepala balok seperti robot', runcing='kepala meruncing ke depan seperti rubah', pipih='kepala gepeng lebar seperti kodok'),
    mata={k: v for k, v in (('1', 'satu mata besar'), ('2', 'sepasang'), ('3', 'tiga berjejer'), ('4', 'dua besar dua kecil'))},
    pandang=dict(bulat='mata bulat hitam putih', lelah='kelopaknya turun separuh', tajam='mata miring marah', nyala='mata menyala tanpa bola hitam', kancing='mata kancing hitam kecil'),
    mulut=dict(senyum='garis senyum', cemberut='garis cemberut', paruh='paruh', moncong='moncong dengan hidung', belalai='belalai', gigi='deret gigi'),
    telinga=dict(runcing='telinga kucing', panjang='telinga kelinci', bulat='telinga beruang', tanduk='sepasang tanduk', cabang='tanduk rusa', antena='antena menyala'),
    kaki={k: v for k, v in (('2', 'dua kaki'), ('4', 'empat kaki'), ('6', 'enam kaki serangga'), ('8', 'delapan kaki laba laba'), ('roda', 'sepasang roda'), ('akar', 'akar yang menjalar'))},
    tangan=dict(biasa='dua tangan', panjang='dua tangan panjang sampai lantai', capit='dua capit', ranting='dua tangan ranting'),
    ekor=dict(panjang='ekor panjang melengkung', pendek='ekor bulat pendek', ikal='ekor melingkar', kipas='ekor kipas', kilat='ekor zigzag'),
    sayap=dict(burung='sayap bulu', kelelawar='sayap kelelawar', capung='empat sayap bening', kecil='sayap mungil'),
    punggung=dict(duri='deret duri', tempurung='tempurung di punggung', layar='sirip layar'),
    sikap=dict(tegak='berdiri', rebah='badannya memanjang ke belakang seperti hewan berkaki empat'))
def baca(teks, bentuk=()):
    """Baris tokoh jadi dict. ValueError dengan petunjuk kalau ada yang tidak dikenal."""
    d = {}; asing = []
    for w in re.findall(r'[A-Za-z_0-9]+=\S+|#[0-9a-fA-F]{6}\b|[A-Za-z_]+', str(teks)):
        if '=' in w:
            k, v = w.lower().split('=', 1)
            if k == 'warna' or k == 'warna2':
                if not re.fullmatch(r'#[0-9a-f]{6}', v): raise ValueError('%s harus seperti #e04020' % k)
                d[k] = v; continue
            if k not in TAMBAH:
                q = difflib.get_close_matches(k, TAMBAH, 1, .7)
                if not q: raise ValueError('Tokoh tidak kenal "%s=". Yang ada: %s' % (k, ', '.join(TAMBAH)))
                k = q[0]
            if v in ('tidak', 'tanpa', '0', '-'): continue
            if k == 'kaki' and v in ('1', '3', '5', '7'): v = str(int(v)+1)
            if v not in TAMBAH[k]:
                q = difflib.get_close_matches(v, TAMBAH[k], 1, .6)
                if not q: raise ValueError('%s=%s tidak ada. Pilih: %s' % (k, v, ', '.join(TAMBAH[k])))
                v = q[0]
            d[k] = v
        elif w[0] == '#': d.setdefault('warna' if 'warna' not in d else 'warna2', w.lower())
        else:
            w = w.lower(); w = KO._LAIN.get(w, w)
            if w in bentuk and 'apa' not in d: d['apa'] = w; continue
            if w in KO.BAHAN: d['bahan'] = w; continue
            if w not in KO.APA:
                q = difflib.get_close_matches(w, list(KO.APA)+list(KO.BAHAN), 1, .79)   # salah ketik satu huruf dimaafkan
                if q and q[0] in KO.BAHAN: d['bahan'] = q[0]; continue
                w = q[0] if q else asing.append(w)
            if w: d['apa'] = w if 'apa' not in d else d['apa']
    if 'apa' not in d: raise ValueError('Badan tokohnya belum ada%s. Tulis satu benda dari "python buat.py benda", atau nama benda buatanmu' % (', "%s" tidak dikenal' % asing[0] if asing else ''))
    if asing: raise ValueError('Di tokoh ada kata yang tidak dikenal: '+', '.join(asing))
    return d
def tulis(d): return ' '.join([d['apa']]+[d[k] for k in ('bahan', 'warna', 'warna2') if d.get(k)]+['%s=%s' % (k, d[k]) for k in TAMBAH if d.get(k)])
def acak(rd, benda=None, warna=None):
    """Makhluk acak, untuk memancing gagasan dan untuk mode tanpa model."""
    d = dict(apa=benda or rd.choice([k for k in KO.APA if k not in ('petak', 'pion', 'kuda', 'gajah', 'benteng', 'ratu', 'raja', 'senar', 'rel', 'panggung', 'jembatan', 'tangga')]), mata=rd.choice(('1', '2', '2', '2', '3')), kaki=rd.choice(('2', '2', '4', '6', '8', 'roda')))
    for k, p in (('telinga', .5), ('ekor', .4), ('sayap', .3), ('tangan', .45), ('mulut', .5), ('punggung', .2), ('pandang', .6)):
        if rd.random() < p: d[k] = rd.choice(list(TAMBAH[k]))
    if warna: d['warna'] = warna
    return d
# ================= pembuat, butuh Blender =================
def buat(d, bentuk, ut, induk, K=()):
    """Bangun tokoh di bawah induk: tinggi 1,1, alas di z=0, wajah menghadap -y. Bagian yang bergerak didaftarkan sendiri."""
    import numpy as np, bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    from . import cipta as C, benda as B, dasar as A
    from .dasar import jala, taruh, kosong, pijar, TAU
    _pj = lambda n, w, k: pijar(n, w, k).m
    BL = lambda x, y, z, r, sk=(1, 1, 1), n=22: C._bl(r, x, y, z, n, sk)
    bh = C.bahan_cipta(d.get('bahan') or C.BAHAN_BAKU.get(d['apa'], 'kain' if d['apa'] in bentuk else 'marmer'), d.get('warna'), ut); w2 = d.get('warna2') or _senada(d.get('warna') or '#c8b8a0')
    b2 = C.bahan_cipta('karet', w2, ut); hitam = C.bahan_cipta('karet', '#08080a', ut); putih = C.bahan_cipta('karet', '#fbf8f0', ut)
    me = C.benda_cipta(dict(apa=d['apa'], bahan=d.get('bahan') or ('kain' if d['apa'] in bentuk and '@' not in bentuk[d['apa']] else None), warna=d.get('warna')), bentuk, ut).copy(); v = np.array([q.co[:] for q in me.vertices]); f = [tuple(p.vertices) for p in me.polygons]
    ls = np.ptp(v, axis=0); reb = d.get('sikap') == 'rebah'; kp = d.get('kepala'); kk = d.get('kaki'); lk = {None: 0., 'roda': .10, 'akar': .05, '6': .17, '8': .20}.get(kk, .19); hb = (.50 if kp and not reb else .44 if reb else .80)
    sk = min(hb/ls[2], (.62 if kp or reb else .74)/max(ls[0], .01), .70/max(ls[1], .01)); S = np.array([sk, sk*(1.55 if reb and ls[1] < 1.3*ls[0] else 1.), sk]); v = v*S; v[:, 2] += lk; me.vertices.foreach_set('co', v.ravel()); me.update(); taruh(me, induk=induk, nama='wujud')
    P = {}; T = lambda bh_, *q: P.setdefault(bh_, []).extend(q); pohon = BVHTree.FromPolygons([tuple(q) for q in v], f); lo, hi = v.min(0), v.max(0)
    def kena(o, a, baku):
        r = pohon.ray_cast(Vector(o), Vector(a)); return np.array(r[0]) if r[0] is not None else np.array(baku, float)
    cx = 0.; tz = hi[2]; W = hi-lo
    pohon0 = pohon
    if kp:   # kepala sendiri: di atas badan, atau di depan kalau badannya memanjang
        r = .235 if not reb else .21; hy = lo[1]+.03 if reb else (lo[1]+hi[1])/2; hz = (hi[2]+.10) if reb else hi[2]+r*.72; bt = dict(bulat=BL(0, hy, hz, r, (1.08, .98, 1)), kotak=C._kt(0, hy, hz-r*.85, r*2.0, r*1.75, r*1.7), pipih=BL(0, hy, hz, r, (1.35, 1., .72)), runcing=BL(0, hy, hz, r, (1., 1., .95)))[kp]; T(bh, bt)
        if kp == 'runcing': T(bh, _kerucut((0, hy-r*.55, hz-.05), (0, hy-r*1.95, hz-.10), .15, .035)); T(hitam, BL(0, hy-r*1.95, hz-.09, .04, n=12))
        if reb: T(bh, C._pp([(0, hy+.12, hz-.22), (0, hy+.02, hz-.08)], [.13, .12], 12))
        pohon = BVHTree.FromPolygons([tuple(q) for q in bt[0]], [tuple(int(i) for i in q) for q in bt[1]]); fz = hz+.02; fw = r*(1.3 if kp == 'pipih' else 1.); tz = hz+r*(.72 if kp == 'pipih' else 1.); cy = hy; al, ah = bt[0].min(0), bt[0].max(0)
    else:   # wajah ditaruh di bagian badan yang paling maju dan paling lebar, bukan di pinggang yang ramping
        def maju_(z): A = [pohon.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))[0] for x in (-.09, 0, .09)]; return -9. if any(q is None for q in A) else -max(q[1] for q in A)-.25*abs((z-lo[2])/W[2]-.62)
        fz = max((lo[2]+W[2]*u for u in np.linspace(.42, .86, 12)), key=maju_); fw = min(.30, W[0]/2); cy = (lo[1]+hi[1])/2; al, ah = lo, hi
    muka = lambda x, z: kena((x, -4, z), (0, 1, 0), (x, al[1], z))
    # ---- mata ----
    n = int(d.get('mata', 0) or 0); kd = []; gm = d.get('pandang', 'bulat')
    if n:
        X = {1: [(0, 0, 1.55)], 2: [(-1, 0, 1), (1, 0, 1)], 3: [(-1.25, 0, .85), (0, .25, 1.05), (1.25, 0, .85)], 4: [(-1, 0, 1), (1, 0, 1), (-1.9, .75, .55), (1.9, .75, .55)]}[n]; rm = max(.055, min(.105, fw*.36)); jr = min(fw*.46, rm*1.18)
        for i, (x, dz, k) in enumerate(X):
            q = muka(x*jr, fz+dz*rm); r = rm*k; q2 = muka(x*jr*.6, fz+dz*rm); y = min(q[1], q2[1]+.05); e = kosong((x*jr, y+r*.12, fz+dz*rm), induk=induk); kd.append((e, i))
            if gm == 'kancing': taruh(jala('mata', *BL(0, 0, 0, r*.62, (1, .5, 1), 16), hitam), induk=e); taruh(jala('kilap', *BL(-.18*r, -.30*r, .2*r, r*.15, n=8), _pj('kilapmata', '#ffffff', 2.5)), induk=e); continue
            taruh(jala('mata', *BL(0, 0, 0, r, (1, .62, 1.08), 20), putih if gm != 'nyala' else _pj('mata'+(d.get('warna2') or ut), d.get('warna2') or ut, 6.)), induk=e)
            if gm == 'nyala': continue
            taruh(jala('manik', *BL(-.10*r*np.sign(x), -.42*r, -.05*r, r*.56, (1, .5, 1.1), 16), hitam), induk=e); taruh(jala('kilap', *BL(-.28*r, -.72*r, .22*r, r*.15, n=8), _pj('kilapmata', '#ffffff', 2.5)), induk=e)
            if gm in ('lelah', 'tajam'): o = taruh(jala('kelopak', *_kelopak(r*1.10), bh), (0, 0, 0), (0, 0 if gm == 'lelah' else 24*np.sign(x or 1), 0), induk=e); o.scale = (1, .70, 1.10)
    # ---- mulut ----
    ml = d.get('mulut'); mz = fz-(.150 if kp else max(.11, .17*W[2])); ym = pohon.ray_cast(Vector((0, -4, fz)), Vector((0, 1, 0)))[0]
    while ml and mz < fz-.06 and (lambda q: q is None or (ym is not None and q[1] > ym[1]+.16))(pohon.ray_cast(Vector((0, -4, mz)), Vector((0, 1, 0)))[0]): mz += .015   # mulut selalu menempel di badan
    if ml in ('senyum', 'cemberut'):
        a = -1 if ml == 'senyum' else 1; T(hitam, C._pp([q+[0, -.012, 0] for x in np.linspace(-1, 1, 9) for q in [muka(x*fw*.42, mz+a*.045*(1-x*x))]], .013, 8))
    elif ml == 'paruh': q = muka(0, mz+.06); T(b2, _kerucut(q+[0, .03, .02], q+[0, -.20, -.03], .085, .008), _kerucut(q+[0, .03, -.02], q+[0, -.13, -.06], .06, .008))
    elif ml == 'moncong': q = muka(0, mz+.04); T(b2, BL(0, q[1]-.02, q[2], .105, (1.15, .9, .78))); T(hitam, BL(0, q[1]-.115, q[2]+.045, .036, (1.3, .8, .9), 12))
    elif ml == 'belalai': q = muka(0, mz+.05); T(bh, C._pp([q+[0, .04, 0], q+[0, -.10, -.01], q+[0, -.17, -.12], q+[.02, -.18, -.25], q+[.05, -.24, -.31]], [.075, .065, .052, .042, .036], 12))
    elif ml == 'gigi':
        for i in range(5): x = (i-2)*fw*.22; q = muka(x, mz); T(putih, _kerucut(q+[0, .01, .03], q+[0, -.02, -.055], .028, .004))
        T(hitam, C._pp([muka(x*fw*.52, mz+.028)+[0, -.006, 0] for x in np.linspace(-1, 1, 7)], .014, 8))
    # ---- telinga ----
    tl = d.get('telinga'); atas = lambda x: kena((x, cy, 5), (0, 0, -1), (x, cy, tz)); wx = min(fw*.62, .17)
    for m in (-1, 1) if tl else ():
        q = atas(m*wx); dl = np.array([m, 0, 0.])
        if tl == 'runcing': T(bh, _kerucut(q+[0, 0, -.05], q+[m*.05, 0, .19], .085, .008, (1, .55))); T(b2, _kerucut(q+[0, -.025, -.03], q+[m*.045, -.018, .145], .055, .006, (1, .5)))
        elif tl == 'panjang': T(bh, _lonjong(q+[m*.03, 0, .17], (.060, .035, .22), m*10)); T(b2, _lonjong(q+[m*.03, -.024, .17], (.034, .020, .17), m*10))
        elif tl == 'bulat': T(bh, BL(q[0]+m*.03, cy, q[2]+.03, .085, (1, .55, 1))); T(b2, BL(q[0]+m*.03, cy-.035, q[2]+.03, .05, (1, .5, 1)))
        elif tl == 'tanduk': T(putih, C._pp([q+[0, 0, -.04], q+[m*.07, 0, .06], q+[m*.10, -.01, .15], q+[m*.05, -.04, .24]], [.048, .042, .028, .006], 12))
        elif tl == 'cabang':
            T(b2, C._pp([q+[0, 0, -.03], q+[m*.05, 0, .10], q+[m*.14, 0, .20], q+[m*.13, 0, .33]], [.024, .022, .018, .007], 8), C._pp([q+[m*.05, 0, .10], q+[m*.01, -.05, .20]], [.016, .006], 8), C._pp([q+[m*.13, 0, .20], q+[m*.23, 0, .27]], [.015, .006], 8))
        else: T(b2, C._pp([q+[-m*.05, 0, -.02], q+[m*.02, 0, .13], q+[m*.08, 0, .22]], .011, 8)); taruh(jala('antena', *BL(*(q+[m*.08, 0, .22]), .034, n=14), _pj('antena'+(d.get('warna2') or ut), d.get('warna2') or ut, 8.)), induk=induk)
    # ---- kaki ----
    bx, by = max(.10, min(.22, W[0]*.30)), max(.06, min(.30 if reb else .12, W[1]*.33)); by0 = (lo[1]+hi[1])/2; dasar = lambda x, y: kena((x, y, -3), (0, 0, 1), (x, y, lk+.04))[2]
    if kk in ('2', '4'):
        for x, y in ([(-bx, by0), (bx, by0)] if kk == '2' else [(sx*bx, by0+sy*by) for sx in (-1, 1) for sy in (-1, 1)]):
            for sm in (1., .75, .5, .25, .08):   # badan yang ramping: kakinya berpangkal lebih ke tengah
                r_ = pohon0.ray_cast(Vector((x*sm, y, -3)), Vector((0, 0, 1)))[0]
                if r_ is not None and r_[2] < lk+.30*W[2]: break
            z = r_[2] if r_ is not None else lk+.02; tb = .055 if W[0] > .3 else .040; T(bh if kp or reb else b2, C._pp([(x*sm*.96, y, z+.05), (x, y, .05)], [tb, tb*.8], 12))
            T(b2, BL(x, y-.035, .038, .062, (.95, 1.35, .62), 14))
    elif kk in ('6', '8'):
        for i in range(int(kk)//2):
            for m in (-1, 1): a = (i/(int(kk)//2-1)-.5)*1.7; q = kena((m*3, by0+.14*(i-(int(kk)//2-1)/2), lk+.08), (-m, 0, 0), (m*bx, by0, lk+.08)); T(b2, C._pp([q+[-m*.03, 0, 0], q+[m*.13*math.cos(a), .13*math.sin(a), .17], q+[m*.27*math.cos(a), .27*math.sin(a), -q[2]+.01]], [.030, .024, .010], 8))
    elif kk == 'roda':
        for m in (-1, 1): T(hitam, _roda(m*(bx+.10), by0, .12, .12, .07)); T(b2, _roda(m*(bx+.10), by0, .12, .06, .085))
    elif kk == 'akar':
        for i in range(7): a = i/7*TAU+.3; T(bh, C._pp([(.10*math.cos(a), by0+.10*math.sin(a), .16), (.24*math.cos(a), by0+.24*math.sin(a), .05), (.40*math.cos(a+.25), by0+.40*math.sin(a+.25), .012)], [.05, .035, .010], 8))
    # ---- tangan ----
    tg = d.get('tangan'); sz = lo[2]+W[2]*(.60 if kp else .42)
    for m in (-1, 1) if tg else ():
        q = kena((m*3, by0-.02, sz), (-m, 0, 0), (m*W[0]/2, by0, sz)); bh_ = b2 if not kp else bh
        if tg == 'biasa': T(bh_, C._pp([q+[-m*.03, 0, 0], q+[m*.10, -.03, -.06], q+[m*.13, -.10, -.15]], [.040, .036, .032], 10)); T(b2, BL(*(q+[m*.13, -.12, -.17]), .050, n=14))
        elif tg == 'panjang': T(bh_, C._pp([q+[-m*.03, 0, 0], q+[m*.14, 0, -.02], q+[m*.20, -.05, -.5*q[2]], q+[m*.17, -.10, -q[2]+.05]], [.036, .032, .028, .026], 10)); T(b2, BL(*(q+[m*.17, -.11, -q[2]+.05]), .050, n=14))
        elif tg == 'capit': T(bh_, C._pp([q+[-m*.03, 0, 0], q+[m*.13, -.05, .02], q+[m*.16, -.14, .07]], [.035, .03, .03], 10), _lonjong(q+[m*.13, -.20, .13], (.034, .075, .05), 0), _lonjong(q+[m*.21, -.19, .11], (.030, .07, .04), 0))
        else: T(b2, C._pp([q+[-m*.03, 0, 0], q+[m*.14, 0, .07], q+[m*.27, -.02, .20]], [.020, .016, .008], 8), C._pp([q+[m*.16, 0, .09], q+[m*.27, 0, .08]], [.012, .005], 6), C._pp([q+[m*.21, 0, .14], q+[m*.20, -.02, .24]], [.011, .005], 6))
    # ---- punggung ----
    pg = d.get('punggung'); py = lambda z: kena((0, 4, z), (0, -1, 0), (0, hi[1], z))
    if pg == 'duri':
        for i in range(5): z = lo[2]+W[2]*(.28+.15*i); q = kena((0, lo[1]+W[1]*(.25+.17*i), 4), (0, 0, -1), (0, 0, hi[2])) if reb else py(z); a = np.array([0, .3, 1.]) if reb else np.array([0, 1, .45]); T(b2, _kerucut(q-a*.03, q+a*(.11-.012*abs(i-2)), .045, .004))
    elif pg == 'tempurung': T(b2, _lonjong((0, by0+(.04 if reb else W[1]*.42), (hi[2]-.02 if reb else lo[2]+W[2]*.52)), (max(.2, W[0]*.56), max(.16, W[1]*.55) if reb else .15, .17 if reb else max(.2, W[2]*.48)), 0))
    elif pg == 'layar': Q = [(lo[1]+W[1]*u, hi[2]-.05+.26*math.sin(math.pi*u)) for u in np.linspace(0, 1, 12)] if reb else [(hi[1]-.03+.22*math.sin(math.pi*u), lo[2]+W[2]*u) for u in np.linspace(0, 1, 12)]; V_ = np.array([(sx*.012, a, b) for sx in (-1, 1) for a, b in Q]); T(b2, (V_, [tuple(range(12)), tuple(range(23, 11, -1))]+[(i, i+12, (i+1) % 12+12, (i+1) % 12) for i in range(12)]))
    for bh_, Q in P.items(): q, g, _ = C._gabung(Q); taruh(jala('wujud', q, g, bh_, True, None, 50), induk=induk)
    # ---- bagian yang bergerak: ekor dan sayap ----
    H = []; ek = d.get('ekor'); ez = lo[2]+W[2]*(.60 if reb else .26)
    if ek:
        q = py(ez); e = kosong(tuple(q+[0, -.02, 0]), induk=induk); pk = dict(panjang=[(0, 0, 0), (0, .14, .02), (.05, .24, .16), (.09, .27, .34), (.04, .25, .46)], ikal=[(0, 0, 0), (0, .09, .03)]+[(.10*math.sin(a)*(1-a/16), .16+.02*a/6, .12-.10*math.cos(a)*(1-a/16)) for a in np.linspace(0, 9, 22)], kilat=[(0, 0, 0), (.02, .10, .10), (.14, .13, .10), (.10, .17, .26), (.24, .20, .27), (.20, .24, .46)]).get(ek)
        if pk: taruh(jala('ekor', *C._pp(pk, list(np.linspace(.040, .022 if ek != 'kilat' else .030, len(pk))), 10), bh), induk=e)
        elif ek == 'pendek': taruh(jala('ekor', *BL(0, .05, .02, .085), putih), induk=e)
        else:
            for i in range(7): a = (i-3)*.30; taruh(jala('ekor', *_lonjong((.24*math.sin(a), .10, .24*math.cos(a)), (.045, .014, .20), math.degrees(a)), b2 if i % 2 else bh), induk=e)
        H.append(('ekor', e, 0, 0.))
    sy = d.get('sayap')
    for m in (-1, 1) if sy else ():
        q = py(lo[2]+W[2]*.66); e = kosong((m*min(.07, W[0]*.2), q[1]-.02, q[2]), induk=induk); s_ = .52 if sy == 'kecil' else 1.
        if sy in ('burung', 'kecil'):
            Q = [_lonjong((m*(.10+.105*i)*s_, .03+.006*i, (.09+.05*i-.10*(i > 2)*(i-2))*s_), ((.060, .014, .17+.02*i) if i < 4 else (.05, .012, .20)), m*(48+13*i)) for i in range(5)]; v_, f_, _ = C._gabung([(np.asarray(a)*1., b) for a, b in Q]); o = jala('sayap', v_, f_, C.bahan_cipta('karet', d.get('warna2') or '#f4efe6', ut), True, None, 40)
        elif sy == 'kelelawar': Q = [(0, 0), (.12, .20), (.34, .27), (.52, .16), (.44, .06), (.36, -.03), (.27, .03), (.19, -.07), (.10, .0)]; o = jala('sayap', *C._bd([(m*x, z) for x, z in Q], .014, .03), b2, False)
        else: v_, f_, _ = C._gabung([_lonjong((m*.27, .03, .13), (.26, .008, .065), -m*24), _lonjong((m*.23, .04, -.03), (.21, .008, .05), m*12)]); o = jala('sayap', v_, f_, C.bahan_cipta('kaca', d.get('warna2') or '#dff4ff', ut), True)
        o = taruh(o, induk=e); o.scale = (s_,)*3 if sy == 'kecil' else (1.,)*3; H.append(('sayap', e, m, 0.))
    K = sorted(K or [])
    def hidup(t):
        R = []; nk = [q for q in K if q <= t+1e-6]; w = t-nk[-1] if nk else 9.; ke = len(nk)
        for j, e, m, _ in H:
            if j == 'ekor': e.rotation_euler = (.10*math.sin(t*2.3), 0, .34*math.sin(t*3.1)+.25*math.exp(-w/.18)*(1 if ke % 2 else -1))
            else: a = (.9 if sy != 'capung' else .45)*math.exp(-w/.16)+.16*math.sin(t*(4 if sy != 'capung' else 34)); e.rotation_euler = (0, m*a*.8, -m*(.18+.25*a))
            R.append((None, e))
        for e, i in kd: b_ = (t+.13*0) % 2.7; e.scale = (1, 1, 1-.92*math.exp(-((b_-.12)/.045)**2)); R.append((None, e))
        return R
    if H or kd: B._HIDUP.append(hidup)
    return induk
def _senada(h):
    import colorsys; r, g, b = (int(h[i:i+2], 16)/255 for i in (1, 3, 5)); H, S, V = colorsys.rgb_to_hsv(r, g, b); return '#%02x%02x%02x' % tuple(int(255*q) for q in colorsys.hsv_to_rgb((H+.06) % 1, S*.55, min(1, V*1.25+.12) if V < .62 else V*.52))
def _kerucut(a, b, r0, r1, gepeng=(1, 1), n=14):
    """Kerucut dari a ke b, jari jari r0 mengecil jadi r1."""
    import numpy as np; a, b = np.array(a, float), np.array(b, float); t = (b-a)/np.linalg.norm(b-a); u = np.cross(t, [0, 1., 0]) if abs(t[1]) < .9 else np.array([1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(t, u); L = [(0, r0), (.55, r0*.52+r1*.48), (1, r1)]; V = [a+(b-a)*s+r*(math.cos(q)*u*gepeng[0]+math.sin(q)*w*gepeng[1]) for s, r in L for q in np.arange(n)/n*2*math.pi]
    F = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(2) for k in range(n)]+[tuple(range(n))[::-1], tuple(2*n+k for k in range(n))]; return np.array(V), F
def _lonjong(p, r, miring=0.):
    """Bola yang dipipihkan ke r=(x, y, z), miring derajat di bidang layar."""
    import numpy as np; from . import cipta as C; v, f = C._bl(1., n=16); v = v*np.array(r); a = math.radians(miring); c, s = math.cos(a), math.sin(a); return np.c_[v[:, 0]*c+v[:, 2]*s, v[:, 1], -v[:, 0]*s+v[:, 2]*c]+np.array(p, float), f
def _kelopak(r):
    import numpy as np; from . import cipta as C; return C._lt([(r*math.sin(a), r*math.cos(a)) for a in np.linspace(1.35, 0, 8)], 18)
def _roda(x, y, z, r, t):
    from . import cipta as C; return C._lt([(0, -t/2), (r*.85, -t/2), (r, -t/3), (r, t/3), (r*.85, t/2), (0, t/2)], 24, x, y, z, sumbu='x')
