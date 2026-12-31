"""panggung: mengubah satu peristiwa di papan jadi susunan adegan peran. Jalan tanpa Blender.

Letak para pemain diambil dari letak buahnya di papan, geraknya dari jenis peristiwanya, dan kostum, ruang, cahaya, kamera dari pilihan penulis cerita.
Hasilnya dimainkan lakon.main."""
import math, random, chess
HIDUP = dict(p=.97, n=1.35, b=1.41, r=1.12, q=1.65, k=1.83)
CAHAYA = dict(lilin=('#ffc890', '#8fb0ff'), bulan=('#cfe0ff', '#7fa8ff'), bara=('#ff8a4a', '#ff3a22'), emas=('#ffd89a', '#c8a060'), racun=('#b8ffb0', '#3fd0a0'), dingin=('#e4f2ff', '#6fb8ff'), darah=('#ffd8c8', '#ff2a1c'), ungu=('#ffd0e8', '#8a5cff'))
ARTI_CAHAYA = dict(lilin='hangat, akrab', bulan='biru pucat, sunyi', bara='jingga menyala, bahaya', emas='mewah, menang', racun='hijau, curiga', dingin='putih beku, sendirian', darah='merah, akhir', ungu='mimpi buruk, tidak nyata')
KAMERA = dict(dorong='mendekat lurus dan rendah', geser='menyamping dari kiri ke kanan', atas='tinggi menunduk, semua letak terlihat', bahu='dari balik bahu lawan', kaki='serendah lantai, menengadah', putar='mengitari tokohnya', mundur='mulai di wajah lalu menjauh')
RUANG = dict(senja='ladang ilalang dan bunga merah, matahari terbenam', badai='karang di tengah laut badai, petir', bara='medan perang yang masih membara, abu beterbangan', awan='puncak di atas lautan awan, bulan raksasa', balairung='ruang dansa berjendela malam, tirai beludru, lilin', singgasana='anak tangga dan kursi raja, panji, pilar', lorong='lorong istana berpilar, bulan dari samping', katedral='gereja batu, kaca patri biru', hujan='medan becek, petir, panji', salju='padang salju penuh buah yang gugur', air='air hitam setenang cermin, bulan besar', galeri='potret tua berbingkai emas')
KAIN = ('merah', 'hitam', 'biru', 'gading', 'hijau', 'ungu', 'abu', 'emas')
PAPAN = ('abu', 'biru', 'anggur', 'zamrud', 'gading', 'ungu')
SAAT = dict(sebelum='detik detik sebelum langkahnya, hantamannya di ujung adegan', tepat='tepat saat langkahnya terjadi', sesudah='baru saja terjadi, akibatnya kelihatan', lama='sudah lama selesai, sunyi')
PAKAIAN = dict(gaun='gaun lebar, hanya ratu', mantel='mantel berkerah tinggi', tudung='mantel bertudung', mahkota='mahkota emas berpermata, hanya raja dan ratu', syal='syal panjang tertiup angin', lentera='membawa lentera menyala')
NAMA_BUAH = dict(pion='p', kuda='n', gajah='b', benteng='r', ratu='q', raja='k')
def kostum(K):
    """{'q': 'gaun mahkota merah'} atau {'putih k': 'mantel biru'} menjadi {kunci: (pakaian, warna)}. Kata yang tidak dikenal ditolak."""
    import difflib; R = {}
    for k, v in K.items():
        p = k.lower().split(); b = NAMA_BUAH.get(p[-1], p[-1]) if p else ''; b2 = NAMA_BUAH.get(p[0], p[0]) if len(p) == 2 else ''; b, si = (b, p[0]) if len(p) == 2 and p[0] in ('putih', 'hitam') else (b2, p[1]) if len(p) == 2 and p[1] in ('putih', 'hitam') else (b, '') if len(p) == 1 else ('', '')
        if b not in tuple('pnbrqk'): raise ValueError('Kostum untuk %r tidak dimengerti. Tulis nama buah: pion kuda gajah benteng ratu raja, boleh ditambah putih atau hitam' % k)
        W = [q for q in v.lower().split() if q in KAIN]; A = [q for q in v.lower().split() if q not in KAIN]
        for q in A:
            if q not in PAKAIAN: d = difflib.get_close_matches(q, list(PAKAIAN)+list(KAIN), 1, .5); raise ValueError('Kostum %r tidak ada.%s Pakaian: %s. Warna: %s' % (q, ' Maksudmu %r?' % d[0] if d else '', ', '.join(PAKAIAN), ', '.join(KAIN)))
        if 'gaun' in A and b != 'q': raise ValueError('Gaun hanya pas di ratu. Untuk %s pakai mantel, tudung, atau syal' % k)
        if 'mahkota' in A and b not in 'qk': raise ValueError('Mahkota hanya untuk raja dan ratu')
        R[(si+' '+b).strip()] = (' '.join(A), W[0] if W else 'merah')
    return R
def pukul(a, z, saat='tepat', detik=None, K=()):
    """Detik kejadiannya di dalam adegan a sampai z."""
    if detik is not None: return detik
    if saat == 'sesudah': return a-.06
    if saat == 'lama': return a-3.
    P = [q for q in K if a+.30*(z-a) <= q <= a+.72*(z-a)]
    if saat == 'sebelum': Q = [q for q in K if z-.75 <= q <= z-.22]; return Q[-1] if Q else z-.30
    return P[len(P)//2] if P else a+.5*(z-a)
def _xy(q, z, w, x0=0.): s = 1 if w else -1; a, b = chess.parse_square(q), chess.parse_square(z); return (chess.square_file(a)-chess.square_file(b))*s*1.02+x0, (chess.square_rank(a)-chess.square_rank(b))*s*1.02
def susun(e, a, z, pukul, ruang='kosong', cahaya='lilin', kamera='dorong', kostum=None, warna=None, benih=1, dekat=True, tokoh=None):
    """e = peristiwa dari peristiwa.baca. a sampai z rentang detik, pukul detik kejadiannya. kostum = {'q': 'gaun mahkota', ...} atau {'putih q': ...}."""
    rd = random.Random(benih); KS = globals()['kostum'](kostum or {}); j, w, pz = e['pelaku']; J = e['jenis']; ut, bl = CAHAYA[cahaya]; P = []; S = []; si = lambda c: 'putih' if c else 'hitam'; yt = {'singgasana': 0., 'meja': .75}.get(ruang, .4)
    def orang(buah, c, di, pt=None, **k):
        ks, wk = KS.get('%s %s' % (si(c), buah), KS.get(buah, ('', ''))); d = dict(buah=buah, sisi=si(c), di=tuple(round(v, 2) for v in di), hadap=k.pop('hadap', 0), **k); (d.update(kostum=ks, warna=wk) if ks else None)
        if tokoh and pt == tokoh[0]: d.update(kostum=((ks+' ') if ks else '')+tokoh[1], warna_tokoh=tokoh[2])
        if buah == 'n' and abs(d['hadap']) < 30 and 'putar' not in d: d['hadap'] = 58 if d['di'][0] <= 0 else -58   # wajah kuda baru terbaca dari samping
        P.append(d); return d
    def sekitar(pusat, n=4, kecuali=(), jauh=1.):
        """Buah lain di tempatnya masing masing, menghadap pusat kejadian. Yang menutupi kamera digeser ke tepi."""
        m = 0
        for b_, c, q in e['pemeran']:
            if q in kecuali or m >= n: continue
            x, y = _xy(q, pusat, w); x *= jauh; y = y*.9*jauh+yt
            if y < yt-.2 and abs(x) < 1.05: x = math.copysign(1.05+.1*m, x or rd.choice((-1, 1))); y = max(y, yt-1.2)
            if abs(x) > 2.4 or y > 5 or y < yt-1.6 or any(math.hypot(x-p['di'][0], y-p['di'][1]) < .72 for p in P): continue
            orang(b_, c, (x, y), pt=q, hadap=round(math.degrees(math.atan2(-(x), (y-yt) or .01)))*(1 if y > yt else 0)); m += 1
    kr = e['raja']; tk = (0., yt); fokus = 0; lm = z-a; lihat = 1.12
    if J in ('mat', 'mat_cekik', 'lari', 'skak', 'skak_ganda'):
        rj = orang('k', w if J == 'lari' else not w, tk, pt=kr if J != 'lari' else pz, hadap=0); pusat = kr if J != 'lari' else pz; kx, ky = _xy(pz, pusat, not w if J != 'lari' else w); L = max(.1, math.hypot(kx, ky)); d = max(1.05, min(1.75, L)); kx, ky = kx/L*d, ky/L*d*.9
        if ky < -.1: kx, ky = math.copysign(max(1.0, abs(kx)), kx or 1), max(ky, -1.1)
        if ky > 0 and abs(kx) < .82: kx = math.copysign(.82, kx or rd.choice((-1, 1)))   # penyerangnya tidak bersembunyi di belakang raja
        if J != 'lari': orang(j, w, (kx, yt+ky), pt=pz, jalan=[(a, (kx*2.3, yt+ky*2.1+.4)), (pukul-.05, (kx, yt+ky))], hadap=0)
        sekitar(pusat, 5 if J.startswith('mat') else 3, (pusat, pz), .95 if J == 'mat_cekik' else 1.05)
        for p in P[2:]:
            if p['sisi'] == si(w) and J.startswith('mat'): p['jalan'] = [(a, (p['di'][0]*1.35, yt+(p['di'][1]-yt)*1.35)), (z, p['di'])]
        if J == 'mat': rj['jatuh'] = (pukul+.10, 207 if kx > 0 else -27)
        elif J == 'lari': rj['jalan'] = [(a, (.5, yt+1.5)), (z, (-.1, yt-.2))]
        else: rj['putar'] = [(a, 0), (pukul, 0), (pukul+.35, round(math.degrees(math.atan2(kx, -ky)))/2)]
        S += [((kx*3+.1, yt+ky*3+1.4, 4.2), (0, yt, 0), 2300, bl if cahaya in ('bulan', 'dingin') else '#ff3226', 15, pukul-.02)]
        if J == 'skak_ganda': S += [((-kx*3-.1, yt+abs(ky)*3+1.4, 4.2), (0, yt, 0), 2300, '#ff3226', 15, pukul+.18)]
    elif J in ('umpan', 'rebut', 'tukar') and e['korban']:
        kb, kc = e['korban']; sx = rd.choice((-1, 1)); q = orang(kb, kc, (.05*sx, yt), pt='x'+pz, pecah=pukul, dorong=(-1.5*sx, -.5), guling=(-.42*sx, -1.25)); (q.update(kostum=(q.get('kostum', '')+' mahkota').strip()) if kb in 'qk' and 'mahkota' not in q.get('kostum', '') else None); (q.update(kostum='mahkota') if 'gaun' in q.get('kostum', '') else None)
        orang(j, w, (sx*1.6, yt), pt=pz, jalan=[(a, (sx*1.9, yt+.05)), (pukul-.22, (sx*1.35, yt+.05)), (pukul+.02, (sx*.12, yt)), (z, (-.10*sx, yt))]); fokus = 1; S += [((0, 3.4, 4.8), (0, yt, .6), 1700, '#ff2f22', 36, -9)]
    elif J in ('garpu', 'korban', 'susup', 'pin', 'diam', 'tukar', 'rokade', 'promosi'):
        t = orang(j, w, tk, pt=pz, hadap=0); lihat = HIDUP[j]*.62+.10
        if J == 'garpu':
            for k, (b_, q) in enumerate(e['sasaran'][:2]): sx = (-1, 1)[k]; orang(b_, not w, (sx*1.05, yt+1.5), pt=q, hadap=-14*sx); S += [((sx*.2, yt-.4, 4.6), (sx*1.05, yt+1.5, .3), 1500, '#ff3226', 13, pukul+.16*k)]
            t['jalan'] = [(a, (0, yt-1.4)), (pukul, tk)]
        elif J == 'susup': t['jalan'] = [(a, (0, yt+2.6)), (z, (0, yt+.1))]; [orang(b_, not w, (sx*1.12, yt-.7+1.12*i), hadap=-90*sx) for i, b_ in enumerate('pnbrp') for sx in (-1, 1)]
        elif J == 'promosi': S += [((0, yt+.3, 7.), tk+(0.,), 3200, '#fff2c8', 14, pukul-.3)]; P.clear(); orang('p', w, tk, pecah=pukul, keping=22); orang(j, w, tk, pt=pz, muncul=pukul); lihat = HIDUP[j]*.62+.10; sekitar(pz, 4, (pz,))
        elif J == 'korban':
            pm = e.get('pemakan'); br = [q for q in e['beri'] if q[1] != pz and (not pm or q[1] == pm[2])] or ([] if pm and pm[2] == pz else [q for q in e['beri'] if q[1] != pz]); sx = rd.choice((-1, 1))
            if pm: tk = (-.36*sx, yt); t['di'] = tk
            if br: t['di'] = (-1.0*sx, yt+1.6); orang(br[0][0], w, tk, pt=br[0][1], putar=[(a, 150), (z-.1, 352)]); P.reverse(); lihat = HIDUP[br[0][0]]*.62+.10
            if pm: orang(pm[0], not w, (.50*sx, yt-.30), pt=pm[1], hadap=-62*sx, jalan=[(a, (.98*sx, yt-.55)), (z, (.50*sx, yt-.30))]); lihat = max(lihat, HIDUP[pm[0]]*.58)   # yang tergoda mendekat
            sekitar(pz, 2 if pm else 3, (pz,)+tuple(q for _, q in e['beri'])+((pm[1],) if pm else ())); [p.update(putar=[(a, p['hadap']+50), (pukul, p['hadap'])]) for p in P[1:] if p['sisi'] == si(not w) and 'jalan' not in p]
        else: sekitar(pz, 4, (pz,)); t['jalan'] = [(a, (0, yt+.5)), (z, tk)]
    y = yt; S = [((1.7, y-2.3, 3.4), (tk[0], y, .95), 330, ut, 36), ((-1.8, y+2.2, 3.4), (tk[0], y, 1.15), 560, bl, 40)]+S
    for p in [q for q in P if q['sisi'] == 'hitam'][:3]:   # buah hitam di ruang gelap digambar oleh cahaya tepinya, dari dua sisi belakang dan satu dari depan
        x, q = p['jalan'][-1][1] if p.get('jalan') else p['di']; h = HIDUP[p['buah']]; kr_ = 2.0 if cahaya in ('bara', 'darah', 'ungu') else 1.; S += [((x+1.5, q+1.7, h+1.3), (x, q, h*.62), 620*kr_, ut, 24), ((x-1.5, q+1.5, h+1.1), (x, q, h*.62), 620, bl, 24), ((x+.7, q-2.4, h+.7), (x, q, h*.6), 520*kr_, ut, 26), ((x-1.1, q-2.2, .7), (x, q, h*.7), 260, bl, 26)]
    H = max(HIDUP[p['buah']]*p.get('besar', 1.) for p in P[:3 if e.get('pemakan') else 2]); T = (0, y, lihat+.16); D = 5.2 if H > 1.5 else 4.7; m = sx if kamera == 'bahu' and J == 'korban' and e.get('pemakan') else rd.choice((-1, 1)); jt = J == 'mat' and pukul < a+.1; kamera = 'mundur' if ruang == 'air' and kamera == 'atas' else kamera   # dari atas, air hanya memantulkan bulan
    if jt:   # rajanya sudah rebah ke arah kamera, mahkotanya paling dekat, pemenangnya menjulang di belakang
        gx = -1 if kx > 0 else 1; T = (gx*.50, y-.1, .78); S += [((gx*2.2, y-3.4, 3.2), (gx*1.0, y-.5, .3), 1150, ut, 36), ((gx*2.6, y+2.2, 2.4), (gx*.7, y-.2, .35), 1300, bl, 36)]; P[2:] = [p for p in P[2:] if p['di'][1] > y+.9]; P[1].update(di=(gx*.18, y+1.0), jalan=[(a, (gx*.18, y+1.0))]); S += [((gx*.2-1.5, y+2.6, 2.8), (gx*.18, y+1.0, .8), 1000, bl, 26), ((gx*.2+1.3, y-1.8, 3.0), (gx*.18, y+1.0, .9), 520, ut, 24)]
        if P[1]['buah'] == 'n': P[1]['hadap'] = 40*gx
        if kamera not in ('atas', 'geser', 'dorong'): kamera = 'geser' if benih % 2 else 'dorong'
    K = dict(dorong=[(a, (.55*m, y-D-.4-(1.4 if jt else 0), .62+(.8 if jt else 0)), T, 6*m), (z, (-.12*m, y-D+.5-(1. if jt else 0), .92+(.7 if jt else 0)), T, -3*m)], geser=[(a, (1.5*m, y-D+.1-(.9 if jt else 0), 1.05+(.7 if jt else 0)), T, 5*m), (z, (-1.25*m, y-D+.2-(.9 if jt else 0), .95+(.6 if jt else 0)), T, -5*m)], atas=[(a, (-.9*m, y-5.0, 5.6) if not jt else (gx*.4-1.2*m, y-5.6, 3.9), (0, y+.7, .75) if not jt else T, 7*m), (z, (.35*m, y-5.3, 3.8) if not jt else (gx*.4+.3*m, y-6.1, 2.2), (0, y+.7, 1.0) if not jt else T, -4*m)], bahu=[(a, (.95*m, y-3.7, 1.75), (0, y, 1.25), 4*m), (z, (.6*m, y-3.2, 1.65), (0, y, 1.25), -3*m)], kaki=[(a, (.7*m, y-3.7, .14), T if jt else (0, y, lihat+.28), -8*m), (z, (.2*m, y-3.3, .18), T if jt else (0, y, lihat+.30), 4*m)], putar=[(a+(z-a)*u, (D*math.sin(q), y-D*math.cos(q), 1.0+.2*u), T, m*(6-12*u)) for u in (0, .25, .5, .75, 1.) for q in [m*(.75-1.15*u)]], mundur=[(a, (.25*m, y-2.3, H*.82), (0, y, H*.80), 5*m), (z, (-.1*m, y-D-.7, 1.15), T, -3*m)])[kamera]
    lt = []; sb = si(w); lw = si(not w)   # barisan yang menonton di belakang: pasukan yang sedang diuntungkan, atau yang mengepung
    if ruang in ('senja', 'bara', 'hujan', 'salju'): lt = [('ppnppb', sb if J not in ('mat', 'mat_cekik', 'skak', 'lari') else sb, 5, 13, y+3.6, 0, 0, 0.), ('pprpn', lw, 3, 6, y+4.2, -7.5, 60, 0.)][:1 if ruang == 'salju' else 2]
    elif ruang == 'katedral': lt = [('p', sb, 4, 5, y+2.6, 0, 0, .95)]
    elif ruang == 'balairung': lt = [('ppbp', lw, 2, 7, y+2.0, 0, 0, .9)]
    return dict(latar=lt, fov=41 if e.get('pemakan') and J == 'korban' else 36, ruang=ruang, pemain=P, sinar=S, kamera=K, fokus=fokus, utama=0 if pukul > a+.1 else fokus)
