"""sutradara: dari lagu dan partai jadi urutan adegan. Papan dan adegan peran bergantian, semua langkah tampil, langkah penentu jatuh di hentakan terbesar,
dan partainya mundur ke awal supaya ujungnya menyambung. Jalan tanpa Blender."""
import random, numpy as np, chess
from .catur import papan_dari
from . import peristiwa as PE, panggung as PG, juru as JR
def _naik(E, bi, t): i = int(t*10); a = E[max(0, i-7):max(1, i)].mean() if i > 0 else 0; return float(E[i:i+5].mean()-a+.30*(np.min(np.abs(bi-t)) < .06)) if i < len(E) else 0.
def _tenang(E, a, z): return float(E[int(a*10):max(int(a*10)+1, int(z*10))].mean()) < .45
def urutkan(peta, langkah, fen=None, benih=0, n=None):
    """Dari 40 cara membagi waktu dipilih yang langkah langkah pentingnya jatuh di hentakan terkeras lagunya."""
    E = np.array(peta['energi']); bi = np.array(peta['birama']); C = []
    for k in range(40):
        U = _susun(peta, langkah, fen, benih, n, k); v = sum(min(e['bobot'], 9)*min(.6, _naik(E, bi, U['detik'][e['ke']-1])) for e in U['peristiwa'][:-1]); C.append((-v, k, U))
    return min(C, key=lambda q: q[:2])[2]
def _susun(peta, langkah, fen, benih, n, goyang):
    """Kembalikan dict(adegan=[...], detik=[detik tiap langkah], puncak=detik). Tiap adegan: ('papan'|'peran'|'mundur', a, z, isi)."""
    rd = random.Random(benih); L = langkah.split() if isinstance(langkah, str) else list(langkah); T = peta['lama']; K = [q for q in peta['ketukan'] if q <= T+.01]; per = float(np.median(np.diff(K))); E = np.array(peta['energi']); bi = np.array(peta['birama']); R = PE.baca(L, fen); N = len(L)
    n = n or max(4, min(8, round(T/8.5))); EV = PE.pilih(R, min(n, max(3, N//2))); ak = EV[-1]
    C = sorted((i for i, q in enumerate(K) if .60*T <= q <= .84*T), key=lambda i: -(_naik(E, bi, K[i])+(.45 if E[max(0, int(K[i]*10)-12):max(1, int(K[i]*10)-1)].min() < .22 else 0)-.5*abs(K[i]/T-.72)))
    ip = C[0]; m2 = max(1, round(2.05/per)); bt = lambda s: max(1, round(s/per))
    # ---- sebelum puncak: tiap peristiwa = blok papan lalu (atau didahului) satu atau dua adegan peran ----
    B = []; lalu = 0
    for e in EV:
        i = e['ke']; mv = list(range(lalu, i)); lalu = i; pre = e is not ak and e['jenis'] in ('korban', 'susup', 'garpu') and rd.random() < .45
        B.append(dict(e=e, mv=mv, pre=pre))
    S = []   # (jenis, berat, isi)
    for k, b in enumerate(B):
        mv = b['mv']; e = b['e']
        if b['pre'] and len(mv) > 1: S += [['papan', 1.6+.38*(len(mv)-1), mv[:-1]], ['peran', 2.1, dict(e=e, siap=True)], ['papan', 1.7, mv[-1:]]]
        elif e is ak: S += ([['papan', 1.6+.38*(len(mv)-1), mv[:-1]]] if len(mv) > 1 else [])+[['peran', 2.3, dict(e=e, siap=True)]]
        else: S += [['papan', 1.7+.40*len(mv), mv], ['peran', 2.2, dict(e=e)]]
    if len(S[0][2]) > 1 and S[0][0] == 'papan': pass
    pc = K[ip]; tot = ip+(1 if K[0] > .02 else 0); KA = ([0.]+K[1:ip+1]) if K[0] > .02 else K[:ip+1]; nb = len(KA)-1
    # sisa waktu diisi sudut kedua untuk peristiwa terkuat, bukan adegan kosong
    while sum(s[1] for s in S) < .86*nb*per:
        c = [i for i, s in enumerate(S) if s[0] == 'peran' and not s[2].get('dua')]
        if not c: break
        i = max(c, key=lambda q: S[q][2]['e']['bobot']); S[i][2]['dua'] = 1; S.insert(i+1, ['peran', 1.9, dict(e=S[i][2]['e'], siap=S[i][2].get('siap'), dua=2)])
    O = []
    for s in S:   # tidak ada bidikan papan lebih dari 3 detik
        if s[0] == 'papan' and s[1] > 3.0 and len(s[2]) > 1: h = int(np.ceil(s[1]/2.9)); q = np.array_split(s[2], h); O += [['papan', 1.0+.40*len(x), [int(y) for y in x]] for x in q]
        else: O.append(s)
    gy = random.Random(goyang*31+benih); S = O; w = np.array([s[1]*(gy.uniform(.72, 1.38) if goyang else 1.) for s in S]); c = np.r_[0, np.cumsum(w)]/w.sum()*nb; P = [0]
    mn = [max(2, bt(1.65 if q[0] == 'peran' else 1.35 if len(q[2]) > 1 else 1.0)) for q in S]
    if sum(mn) > nb: mn = [max(1, min(2, nb//len(S)))]*len(S)
    for i in range(1, len(S)): lo = P[-1]+mn[i-1]; hi = nb-sum(mn[i:]); q = int(round(c[i])); q = min(hi, max(lo, q)); cd = [x for x in (q-1, q, q+1) if lo <= x <= hi] or [lo]; P.append(max(cd, key=lambda x: _naik(E, bi, KA[min(x, nb)])-.12*abs(x-c[i])))
    P.append(nb); AD = []; D = [None]*N
    for s, i, j in zip(S, P, P[1:]):
        a, z = KA[i], KA[j]
        if s[0] == 'papan':
            m = s[2]; slot = [KA[x] for x in range(i, j)]; lang = 1
            if len(m) > len(slot)-1: slot = sorted(slot+[(KA[x]+KA[x+1])/2 for x in range(i, j)])   # setengah ketukan
            if len(m) > len(slot)-1: slot = list(np.linspace(a+.12, z-.25, len(m)+1))
            aw = 1 if len(slot) > len(m)+1 else 0; pk = [slot[min(len(slot)-1, aw+int(round(x*max(1, (len(slot)-1-aw)/max(1, len(m))))))] for x in range(len(m))]
            for x in range(1, len(pk)): pk[x] = max(pk[x], pk[x-1]+.16)
            for x, d in zip(m, pk): D[x] = round(max(.10, min(z-.20, d)), 2)
        AD.append((s[0], round(a, 2), round(z, 2), s[2]))
    # ---- puncak dan sesudahnya ----
    D[N-1] = round(pc, 2); KB = [q for q in K if q >= pc-.01]
    while T-KB[-1] > .5*per: KB.append(KB[-1]+per)
    if abs(KB[-1]-T) <= .6*per: KB[-1] = T
    X = [['papan', 2.2, [N-1]], ['peran', 2.3, dict(e=ak, usai=True)], ['papan', 2.0, []], ['peran', 2.1, dict(e=max(EV[:-1] or [ak], key=lambda q: q['bobot']), kilas=True)], ['peran', 2.0, dict(e=ak, usai=True, dua=2)], ['papan', 1.9, []]]; wB = T-pc; rw = max(2.0, min(2.8, .07*N+1.2)); keep = X[:2]; r = wB-rw-sum(x[1] for x in keep)
    for x in X[2:]:
        if r > 1.2: keep.append(x); r -= x[1]
    w = np.array([x[1] for x in keep]+[rw]); c = np.r_[0, np.cumsum(w)]/w.sum()*(len(KB)-1); q = [0]
    for i in range(1, len(w)): q.append(max(q[-1]+2, min(len(KB)-1-2*(len(w)-i), int(round(c[i])))))
    q.append(len(KB)-1)
    for x, i, j in zip(keep+[['mundur', rw, []]], q, q[1:]): AD.append((x[0], round(KB[i], 2), round(KB[j], 2), x[2]))
    AD = _pecah(AD, K, KB, D); return dict(adegan=AD, detik=D, puncak=round(pc, 2), peristiwa=EV, semua=R)
def _pecah(AD, K, KB, D):
    """Tidak ada bidikan lebih dari 3 detik: yang panjang dibelah di ketukan, dan belahan keduanya memakai sudut lain."""
    KK = sorted(set(round(q, 2) for q in list(K)+list(KB))); O = []; kerja = list(AD)
    while kerja:
        n, a, z, x = kerja.pop(0)
        if z-a <= 3.02: O.append((n, a, z, x)); continue
        c = [q for q in KK if a+1. <= q <= z-1.] or [round((a+z)/2, 2)]; m = min(c, key=lambda q: abs(q-(a+z)/2))
        if n == 'papan': kerja = [(n, a, m, [i for i in x if D[i] < m-.08]), (n, m, z, [i for i in x if D[i] >= m-.08])]+kerja
        elif n == 'peran': y = dict(x, siap=False, belah=x.get('belah', 0)); kerja = [(n, a, m, dict(y, siap=x.get('siap')) if not x.get('siap') else dict(y, siap=True, dini=True)), (n, m, z, dict(x, belah=x.get('belah', 0)+1))]+kerja
        else: kerja = [(n, a, z, x)]+kerja; O.append(kerja.pop(0))
    return O
def rinci(U, langkah, fen, K, benih=0):
    """Melengkapi tiap adegan dengan gaya kamera papan, sudut pandang, ancaman, dan sorotan. Mengembalikan [(jenis, a, z, pilihan)]."""
    # sesudah pengorbanan terbesar papannya pindah ke ruang peristiwa terakhir, dan kembali ke ruang awal saat partainya mundur
    rd = random.Random(benih*7+3); K = dict(K); K['jejak'] = PE.jejak(langkah, K['tokoh'].split()[0], fen) if K.get('tokoh') else []; L = langkah.split() if isinstance(langkah, str) else list(langkah); D = U['detik']; R = U['semua']; pn = K['papan']; O = []; lalu = ''; utama = K.get('pandang', 'putih'); sisi = utama; sel = 0; AD = U['adegan']; ak = U['peristiwa'][-1]; seri = {}; EV = U['peristiwa']; rumah = K.get('adegan', {}).get(str(ak['ke']), pn)['ruang']; bl = max(EV[:-1] or EV, key=lambda e: (e['bobot']+2*(e['ke'] > .5*len(L)))); balik = max([z for n, a, z, x in AD if n == 'peran' and x['e'] is bl and z <= D[-1]] or [D[-1]]); mat = ak['jenis'].startswith('mat'); T = max(z for _, _, z, _ in AD)
    potret_ = {}; bab = _bab(AD, K, pn['ruang'], D[-1])   # papan dan peran satu bab berdiri di dunia yang sama
    for k, (n, a, z, x) in enumerate(AD):
        if n == 'peran':
            e = x['e']; w = K.get('adegan', {}).get(str(e['ke']), {}); m = seri.get(e['ke'], 0); seri[e['ke']] = m+1; km = w.get('kamera')
            if m and km: sisa = [q for q in PG.KAMERA if q != km]; km = sisa[(benih+5*m+3*e['ke']) % len(sisa)]
            o = dict(langkah=e['ke'], saat='lama' if x.get('usai') and x.get('dua') else 'sesudah' if x.get('usai') or x.get('kilas') else 'sebelum' if x.get('siap') else 'sesudah' if m else 'tepat', benih=1+benih % 5+3*x.get('dua', 0)+7*x.get('belah', 0))
            ptr = K.get('tokoh') and not x.get('usai') and not x.get('siap') and potret_.get('n', 0) < 3 and (x.get('dua') == 2 and potret_.get('ke') != e['ke'] or not m and e['bobot'] < 2 and x.get('dua') != 2)
            if ptr and K['jejak'][e['ke']] and K['jejak'][e['ke']] != e['pelaku'][2]: o['jenis'] = 'potret'; potret_['n'] = potret_.get('n', 0)+1; potret_['ke'] = e['ke']   # sudut keduanya wajah tokoh utama yang menyaksikan
            if w: o.update(ruang=w['ruang'], cahaya=w['cahaya'], kamera=km, kostum=K.get('kostum') or {}, kain=K.get('kain_', {}).get(str(e['ke']), pn['kain']))
            if x.get('usai') and x.get('dua') == 2:   # gambar terakhir sebelum kembali: bukan raja jatuh yang sama, tapi tokohnya sesudah semuanya selesai
                lp = [q for q in ('awan', 'senja', 'hujan', 'salju', 'badai', 'air') if q not in (o.get('ruang'), O[-1][3].get('ruang'))]; o.update(jenis='potret' if K.get('tokoh') and K['jejak'][-1] else 'pemenang', saat='sesudah', ruang=lp[benih % 3], cahaya='emas' if lp[benih % 3] == 'senja' else 'dingin', kamera=('mundur', 'putar', 'geser')[benih % 3])
            O.append(('peran', a, z, o)); sisi = utama if rd.random() < .7 else sisi; continue
        o = dict(ruang=bab[k], warna=pn['warna'], kain=pn['kain']); m = x if n == 'papan' else []; E = [R[i] for i in m if R[i]['bobot'] >= 4 or i == len(L)-1]; e = max(E, key=lambda q: q['bobot']) if E else None; dep = AD[k+1] if k+1 < len(AD) else None
        if n == 'mundur': O.append(('papan', a, z, dict(o, gaya=O[0][3]['gaya'], pandang=O[0][3]['pandang'], mundur=True, benih=benih % 7))); continue
        if k == 0: g = K['buka_gaya']
        elif not m and D[-1] < a+.05: g = rd.choice([q for q in ('dekat', 'atas', 'putar') if q != lalu])
        elif m and m[-1] == len(L)-1: g = rd.choice([q for q in ('rebah', 'dekat', 'tarik') if q != lalu])   # langkah terakhir: rajanya wajib kelihatan utuh
        elif dep and dep[0] == 'peran' and len(m) <= 1 and sel < 3 and rd.random() < .5 and z-a < 2.4: g = 'selam'; sel += 1
        elif len(m) >= 3: g = rd.choice([q for q in ('ayun', 'dekat', 'atas', 'tarik', 'ayun') if q != lalu])
        else: g = rd.choice([q for q in ('dekat', 'rebah', 'putar', 'tarik', 'ayun') if q != lalu])
        lalu = g; o.update(gaya=g, benih=(benih+k) % 7); pt = []; w = True
        if e:
            t = D[e['ke']-1]; ps = e['pelaku'][2]
            if z-t > .45:
                S = [ps+q for _, q in e['sasaran']] if e['jenis'] in ('garpu', 'pin') else [ps+e['raja']] if e['jenis'].startswith(('mat', 'skak')) else []
                S = [q for q in S if chess.square_distance(chess.parse_square(q[:2]), chess.parse_square(q[2:])) > 1][:2]
                if S and not e['jenis'].startswith('mat'): o['panah'] = [(round(t+.10+.12*i, 2), q) for i, q in enumerate(S)]; pt += [q[2:] for q in S]
                if e['bobot'] >= 5: o['padam'] = [(round(t+.08, 2), round(z+.3, 2), ' '.join([ps]+[q[2:] for q in S[:1]]), .45, 900)]
            if e['bobot'] >= 6: o['lensa'] = t
            o['pukul'] = t; o['kuat'] = .55 if e['ke'] == len(L) else .3
        if D[-1] < a+.05 or (m and m[-1] == len(L)-1):
            kr = ak['raja']; pt += [kr]+([ak['pelaku'][2]] if mat else [])
            if mat: o['jaring'] = round(max(D[-1]+.24, a-.6 if not m else 0), 2)
            sisi = 'putih' if ak['pelaku'][1] else 'hitam'
        if g == 'selam': o['akhir'] = dep[3]['e']['pelaku'][2] if dep and dep[3]['e']['ke'] <= max([i+1 for i in m] or [0]) else (e or ak)['pelaku'][2] if m else ak['raja']
        if pt: o['petak'] = ' '.join(dict.fromkeys(pt))
        if n == 'papan' and m and g != 'selam':   # gaya yang membuat langkahnya kecil, tertutup, atau di luar layar diganti
            def nilai(gy, bn, kt=bool(K.get('kata')) and k == 0):
                q = JR.rancang(L, D, fen, a, z, gy, sisi, o.get('petak', '').split(), kt, bn, None, o['ruang'] in JR.LAPANG); return sum(w_ for _, _, w_ in JR.cacat(JR.ukur(L, D, fen, a, z, q['jalur'], sisi)))
            v0 = nilai(g, o['benih'])
            for bn, gy in [((o['benih']+d) % 7, gy) for d in (0, 1, 3) for gy in ('ayun', 'dekat', 'tarik', 'rebah', 'atas', 'utuh')]:
                if v0 <= 0: break
                v_ = nilai(gy, bn)
                if v_ < v0-1e-6: v0 = v_; o.update(gaya=gy, benih=bn); g = lalu = gy
        c = {}
        for s_ in ('putih', 'hitam'):
            try: q = JR.rancang(L, D, fen, a, z, g, s_, o.get('petak', '').split(), bool(K.get('kata')) and (k == 0 or D[-1] < z), o['benih'], o.get('akhir'), o['ruang'] in JR.LAPANG); c[s_] = q['tutup']-(.20 if s_ == sisi else 0)+.8*sum(w_ for _, _, w_ in JR.cacat(JR.ukur(L, D, fen, a, z, q['jalur'], s_)))
            except (ValueError, AttributeError): c[s_] = 9
        o['pandang'] = min(c, key=c.get) if O and O[-1][0] == 'peran' or not O else (O[-1][3].get('pandang') or sisi) if c[O[-1][3].get('pandang', sisi)] < .45 else min(c, key=c.get); O.append(('papan', a, z, o))
    if K.get('kata'): _kata(O, K['kata'], ak['ke'], len(L), D)
    return O
def _bab(AD, K, awal, tm):
    """Ruang papan tiap adegan: papan pertama dan pemutaran balik di ruang awal, sisanya di ruang peristiwa yang sedang dituju."""
    W = K.get('adegan', {}); R = []
    for k, (n, a, z, x) in enumerate(AD):
        if n == 'mundur' or k == 0: R.append(awal); continue
        dep = [str(q[3]['e']['ke']) for q in AD[k:] if q[0] == 'peran' and not q[3].get('kilas')]; blk = [str(q[3]['e']['ke']) for q in AD[:k] if q[0] == 'peran']; c = (dep[:1] if a < tm+.01 else blk[-1:]) or blk[-1:] or dep[:1]; r = W.get(c[0], {}).get('ruang') if c else None; R.append(r if r and r not in ('meja', 'kosong') else awal)
    return R
def _kata(O, W, ak, N, D):
    """Menaruh kata di adegannya. Peristiwa dengan dua adegan sebelum puncak: kata kecil dulu, kata besar di adegan berikutnya."""
    def isi(i, a, b): O[i][3].update({k: v for k, v in (('kecil', a), ('besar', b)) if v})
    isi(0, *W['buka']); isi(len(O)-1, *W['sambung']); pc = next(i for i, (n, a, z, _) in enumerate(O) if n == 'papan' and a-.05 <= D[N-1] < z)
    for k, (a, b) in W.items():
        if not k.isdigit() or int(k) == ak: continue
        I = [i for i, q in enumerate(O) if q[0] == 'peran' and q[3]['langkah'] == int(k) and i < pc]
        if I and I[0]+1 in I and a: isi(I[0], a, ''); isi(I[0]+1, '', b)
        elif I: isi(I[0], a, b)
    a, b = W[str(ak)]; I = [i for i, q in enumerate(O[:pc]) if q[0] == 'peran' and q[3]['langkah'] == ak]
    if a and I: isi(I[-1], a, '')
    isi(pc, '' if a and I else a, b); S = [i for i in range(pc+1, len(O)-1) if O[i][0] == 'papan'] or [len(O)-2]; isi(S[-1], *W['tanya'])
def tulis(judul, lagu, lama, partai, U, R, K, bahasa='en'):
    """Naskah Python lengkap: satu baris satu adegan."""
    B = ['"""%s. Partai: %s. Sumber: %s"""' % (judul.replace('"', ''), partai['judul'], partai.get('sumber', 'dari pengguna')), 'from mesin import *', 'from mesin import adegan as D', 'film = Film(%r, %.2f, lagu=%r, bahasa=%r, putaran=True)' % (judul, lama, lagu, bahasa), 'film.rupa = %r' % (K['rupa'],)]
    if K.get('cerita'): B.insert(1, '# Cerita: '+K['cerita'].replace('\n', ' '))
    B.append('film.main(%r, %r%s%s)' % (partai['langkah'], U['detik'], ', fen=%r' % partai['fen'] if partai.get('fen') else '', ', tanda=%r' % partai['tanda'] if partai.get('tanda') else ''))
    for n, a, z, o in R: B.append('D.%s(film, %.2f, %.2f%s)' % (n, a, z, ''.join(', %s=%r' % q for q in o.items() if q[1] not in (None, ''))))
    return '\n'.join(B)+'\n'
