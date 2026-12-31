"""susun: naskah panjang yang memperlihatkan SEMUA langkah partai, bergantian dengan cerita, dan ujungnya menyambung ke awal. Jalan tanpa Blender.

Aturannya: tiap langkah harus mendarat saat papannya tampil. Paling sedikit separuh video ada di papan. Pertempuran berlangsung di dunia
yang sama dengan adegan ceritanya. Gambar terakhir sama dengan gambar pertama, begitu juga lagunya."""
from .catur import papan_dari
import random
import numpy as np, chess
from . import motif as MO, cerita as CE, mainan as MA, cocok as CO
from . import rancang as R
KAMERA_ = R.DUNIA['kamera']+('sumur', 'jungkir', 'susul', 'tegak', 'intip'); AKSI_ = R.DUNIA['aksi']+('seberang', 'muncul', 'goyah')
PAPAN = ('papan_atas', 'papan_dekat', 'papan_kunci', 'laga', 'kurungan', 'putar', 'hitung', 'buka_akhir', 'tutup_akhir')
def _blok(a, b):
    """Dua cerita lalu dua papan, terus begitu. Iramanya lain dari selang seling."""
    a, b, o = list(a), list(b), []
    while a or b: o += b[:2]+a[:2]; a, b = a[2:], b[2:]
    return o
def _kelompok(W, n, cap):
    """Bagi deret bobot jadi n kelompok berurutan. cap = kelonggaran tiap kelompok."""
    m = len(W); C = np.r_[0, np.cumsum(W)]; B = np.full((n+1, m+1), 1e9); P = np.zeros((n+1, m+1), int); B[0, 0] = 0
    for g in range(1, n+1):
        for j in range(g, m+1):
            for i in range(g-1, j):
                v = B[g-1, i]+((C[j]-C[i])/cap[g-1])**2+(9 if (j-i) > (9 if cap[g-1] > 1.5 else 6) else 0)
                if v < B[g, j]: B[g, j], P[g, j] = v, i
    if B[n, m] >= 1e8: return None
    o = []; j = m
    for g in range(n, 0, -1): i = P[g, j]; o.append((i, j)); j = i
    return o[::-1]
def _cocok(ka, b):
    """Kamera dari atas cuma masuk akal kalau bendanya ada di tanah."""
    return ka not in ('tegak', 'sumur') or any(' %s ' % q in b+' ' for q in ('ladang', 'lingkaran', 'barisan', 'ombak', 'tumpukan', 'busur'))
def _terang(ca):
    import re; return max(sum(int(h[i:i+2], 16)*w for i, w in ((1, .3), (3, .6), (5, .1))) for h in re.findall(r'#[0-9a-fA-F]{6}', ca)[:2])
def _selang(a, b):
    """Selang seling dua daftar serata mungkin, urutan masing masing tetap. a didahulukan."""
    n = len(a)+len(b); o = []; x = y = 0
    for i in range(n):
        if y >= len(b) or (x < len(a) and (x+.5)/len(a) <= (y+.5)/len(b)): o.append(a[x]); x += 1
        else: o.append(b[y]); y += 1
    return o
def susun(peta, L, asal, tanda=None, kunci=None, fen=None, ciri=None, warna=None, benih=0, bahasa='en', lawan=None, hindari=(), ide=None, main=None):
    """ide = hasil ide.baca: dunia, kata, rupa, dan tokoh buatan model. Tanpa ide memakai dunia dan kata cadangan.
    main = dict(cara=, papan=, gerak=, makan=, tutup=, petak=, bahaya=, nyala=) dari mainan.py."""
    main = dict(main or {}); cara = main.get('cara', 'penuh'); buatan = cara in MA.BUATAN
    if main.get('makan') == 'pengikut' and cara not in ('labirin', 'borong'): main['makan'] = 'hisap'
    rd = random.Random(benih); rng = np.random.default_rng(benih); H = R.kisah(L, asal, kunci, fen); H['lawan'] = lawan or H['lawan']; T = peta['lama']; K = [q for q in peta['ketukan'] if q <= T+.01]; E = np.array(peta['energi']); bi = np.array(peta['birama']); k = H['kunci']; per = float(np.median(np.diff(K))); x = 0 if bahasa == 'en' else 1
    if not 28 <= T <= 95: raise ValueError('Lagunya %.0f detik. Panjangkan dulu: python buat.py panjang lagu.mp3' % T)
    def naik(t): i = int(t*10); a = E[max(0, i-7):max(1, i)].mean() if i > 0 else 0; return float(E[i:i+5].mean()-a+.30*(np.min(np.abs(bi-t)) < .06)) if i < len(E) else 0.
    M = MO.baca(L, H, fen); urut = [q for q, _ in M]; H['motif'] = M; A_ = CE.alur(urut, R.NAMA[H['jadi'] if False else H['buah']][x], bahasa); H['alur'] = A_['nama']; ide = ide or {}; W0 = [dict(w) for w in ide.get('dunia', [])]; RP = dict(ide.get('rupa', {})); acara = {int(q): v for q, v in ide.get('acara', {}).items()}; H['nama'] = ide.get('nama', '')
    if ide.get('kata', {}).get('buka'): A_ = dict(ide['kata'], sambung=(ide['kata']['sambung'] or [''])[0]); H['alur'] = 'sendiri'
    SL = MA.salah(L, k, fen, asal) if cara in ('tebak', 'andai') else None
    if cara in ('tebak', 'andai') and SL is None: cara = 'penuh'
    irama = RP.get('irama', 'sedang'); awal = RP.get('awal', 'langit'); BK = dict(selang=rd.random() < .6, kilas=False, ulang=rd.random() < .6, kurungan=rd.random() < .55, gagasan=0 if W0 else 9)
    # ---- bobot langkah: tokoh, makanan, dan skak dapat waktu lebih ----
    b = papan_dari(fen); W = []; sifat = []
    for i, s in enumerate(L): m = b.parse_san(s); mk = b.is_capture(m); b.push(m); hr = i in H['gerak']; W.append(1.+.5*mk if buatan else 1.+1.3*hr+.8*mk+.6*b.is_check()); sifat.append((hr, mk, b.is_check()))
    # ---- dunia: tiap babak satu tempat dan satu cahaya, dipakai cerita DAN papannya ----
    pakai = set(hindari); lama_ = [q for q in pakai if isinstance(q, tuple) and len(q) == 5]; DN = []
    def dunia_baru(i):
        d = dict(zip(R.DUNIA, MO.MOTIF[urut[i % len(urut)]][1])); sudah = lambda f, v: sum(q[list(R.DUNIA).index(f)] == v for q in lama_)
        for f in R.DUNIA:
            dl = [q[f] for q in DN]
            if i >= len(urut) or W0 or d[f] in dl or sudah(f, d[f]): p = list(R.DUNIA[f]); rd.shuffle(p); d[f] = min(p, key=lambda q: dl.count(q)*9+sudah(f, q))
        if d['tempat'] == 'perpustakaan' and d['benda'] in ('patung', 'mahkota'): d['benda'] = 'pasukan'
        if W0:   # dunia buatan model: tempat, warna, dan bendanya tetap, aksi dan kameranya berganti tiap kali muncul lagi
            w = W0[i % len(W0)]; d.update(w); pu = [q['kamera'] for q in DN[-3:]]; pa = [q['aksi'] for q in DN[-2:]]; d['kamera'] = rd.choice([q for q in KAMERA_ if q not in pu and not (q == 'tegak' and ide.get('tokoh', {}).get('wujud')) and _cocok(q, w['benda'])]); d['aksi'] = rd.choice([q for q in AKSI_ if q not in pa])
        DN.append(d); return d
    kand = []
    for i, m_ in enumerate(urut):
        for j, n in enumerate(MO.MOTIF[m_][0]): kand.append((i+1.6*j+(2.5 if n in pakai else 0)+rd.random()*.9, n))
    kand += [(6+3*rd.random()+(3 if n in pakai else 0), n) for n in R.GAGASAN if n not in [q[1] for q in kand]]; U = []
    for _, n in sorted(kand):
        if n not in U and n != 'kurungan': U.append(n)
    if W0:   # dunia sendiri didahulukan, adegan gagasan paling banyak dua dan bukan yang baru dipakai
        U = [n for n in U if n not in pakai][:BK['gagasan']]
    akhir = k == len(L)-1; mat = 'mat' in urut or (H['penutup'] or {}).get('mat')
    C = sorted((q for q in K if (.52 if k > 5 else .40)*T <= q <= (.80 if k > 5 else .70)*T), key=lambda q: -(naik(q)-(.9*abs(q/T-.74) if k == len(L)-1 else .22*abs(q/T-.62))+(.45 if E[max(0, int(q*10)-12):max(1, int(q*10)-1)].min() < .22 and naik(q) > .15 else 0)))   # paling mahal: hentakan yang datang sesudah hening; hasil = None
    cad_ = None
    for pc in C[:10]:
        KA = [q for q in K if q < pc-.05]+[pc]; KB = [q for q in K if q >= pc-.01]
        if KA[0] > .02: KA[0] = 0.
        while T-KB[-1] > .5*per: KB.append(KB[-1]+per)
        if abs(KB[-1]-T) <= .6*per: KB[-1] = T
        DN.clear(); [dunia_baru(i) for i in range(8)]
        if not W0: DN[0]['tempat'] = DN[0]['tempat'] if DN[0]['tempat'] in ('gurun', 'es', 'awan', 'angkasa', 'bawah_laut') else rd.choice(('gurun', 'es', 'awan'))
        if not W0: DN[0]['cahaya'] = DN[0]['cahaya'] if DN[0]['cahaya'] in ('senja', 'emas', 'fajar') else rd.choice(('senja', 'emas', 'fajar'));   # gambar pertama harus terang dan berwarna
        ay = dict(menanjak=lambda i, n: 1.25-.5*i/max(1, n-1), cepat=lambda i, n: (1.15, .8)[i % 2]).get(irama if W0 else '', lambda i, n: 1.); nA = max(4, round(pc/dict(cepat=1.95, sedang=2.2, lambat=2.3, menanjak=2.25)[irama if irama in ('cepat', 'sedang', 'lambat', 'menanjak') else 'sedang'])); bA = max(1, min(k, max(int(np.ceil(.56*nA)), int(np.ceil(k/5))))) if k else 1; g = None
        while bA <= nA-1 and k:
            g = _kelompok(W[:k], bA, [2.4]+[1.]*(bA-1))
            if g and all(j-i <= (9 if n == 0 else 6) for n, (i, j) in enumerate(g)): break
            bA += 1; g = None
        if k and not g: continue
        g = g or [(0, 0)]; sA = nA-len(g); UU = list(U); tegang = next((n for n in UU if n in ('rantai', 'bola_kaca', 'bayangan', 'jatuh')), UU[0] if UU else None); (UU.remove(tegang) if tegang else None); S1 = []
        for i in range(max(0, sA-1)): S1.append(('G', UU.pop(0)) if (i % 2 == rd.randint(0, 1) and len(UU) > 3 if not W0 else bool(UU) and i > 0 and rd.random() < .5) else ('M', None))
        buka = [('buka_akhir', None), ('laga', g[0])] if cara == 'mundur' else [('papan_atas', g[0])]
        atur = [('laga', (g[0][1],)*2)] if W0 and (buatan or cara == 'tebak') and len(S1) > 1 else []; (S1.pop() if atur and len(S1) > 3 else None)   # permainannya diterangkan di papan sebelum dimulai
        A = buka+S1[:1]+(atur or S1[1:2])+(_selang if BK['selang'] else _blok)(S1[1 if atur else 2:], [('laga', q) for q in g[1:]])+([('G', tegang) if tegang else ('M', None)] if sA > 0 else [])   # adegan kedua selalu memperkenalkan tokohnya dari dekat
        ck = [i for i, e in enumerate(A) if e[0] in ('M', 'G')]   # terlalu banyak cerita berturut turut bikin papannya terlupa: sisanya jadi papan yang diamati
        for i in ck[5:-1][::2] if W0 and len(ck) > 6 else ():
            j = max([e[1][1] for e in A[:i] if e[0] in ('laga', 'papan_atas') and e[1]] or [0]); A[i] = ('laga', (j, j))
        if cara == 'tebak': A += [('hitung', None), ('salah', None)]
        if cara == 'andai': A += [('salah', None)]
        if W0 and BK['kilas'] and sA > 2: A.insert(1, ('kilas', None)); A.remove(('M', None)) if ('M', None) in A[2:-1] else None
        # sesudah puncak
        sisa = list(range(k+1, len(L))); u_ = H['penutup']; pt = u_ is not None; r_ = sisa[:-1] if pt else sisa; wB = T-pc; Bt = [('kunci', None)]; pr = 2.5
        nr = int(np.ceil(len(r_)/5)) if r_ else 0; gr = _kelompok([W[i] for i in r_], nr, [1.]*nr) if nr else []; wajib = 2.5*2+2.3*nr+(2.4 if pt else 0)+(2.4 if mat and (BK['kurungan'] or not W0) else 0)
        lebih = wB-pr-wajib; ex = []; bl = [('ulang', None), ('G', 'gelombang' if 'gelombang' in UU else UU[0]) if UU else ('M', None), ('M', None), ('G2', None), ('M', None), ('G2', None), ('M', None)]
        if W0: bl = ([('ulang', None)] if BK['ulang'] else [])+[('G', UU[0]) if UU else ('M', None)]+[('M', None)]*8
        for e in bl:
            if lebih > 1.5: ex.append(e); lebih -= 2.2
        Bt += [e for e in ex if e[0] == 'ulang']; ce = [e for e in ex if e[0] != 'ulang']; pp = [('laga', (r_[i], r_[j-1]+1)) for i, j in gr]+([('penutup', None)] if pt else [])+([('kurungan', None)] if mat and (BK['kurungan'] or not W0) else [])
        if W0 and len(ce) > len(A_['balik'])+1:   # cerita tanpa kata tidak menambah apa apa: sisanya kembali ke papan
            for i in range(len(A_['balik'])+1, len(ce)): ce[i] = ('laga', (len(L),)*2)
        Bt += (_selang(pp, ce) if pp else ce)+[('tanya', None), ('tutup_akhir' if cara == 'mundur' else 'putar', None)]
        if mat and len(Bt) > 2 and Bt[-3][0] == 'kurungan' and len(ce) > 1: i = max(i for i, e in enumerate(Bt) if e[0] in ('G', 'G2', 'M')); Bt[i], Bt[-3] = Bt[-3], Bt[i]
        P_ = dict(hitung=2.6, salah=2.7, buka_akhir=2.9, tutup_akhir=2.4, kilas=1.6, kunci=2.4, papan_atas=2.5, putar=2.4, tanya=2.5, kurungan=2.3, ulang=2.2); lp = lambda e: P_.get(e[0], 1.9+.16*(e[1][1]-e[1][0]) if e[0] == 'laga' else 2.0); nm = lambda e: 'papan_kunci' if e[0] == 'kunci' else 'laga' if e[0] == 'salah' else e[0]
        a, z = R._bagi([(nm(e), 0, min(2.95, max(1.45 if not W0 or i not in (1, 2) else 2.2, lp(e)*ay(i, len(A))))) for i, e in enumerate(A)], KA, rng, naik), R._bagi([(nm(e), 0, min(2.95, lp(e))) for e in Bt], KB, rng, naik)
        if a and z and W0 and len(a) > 3 and min(a[2]-a[1], a[3]-a[2]) < 1.4: cad_ = cad_ or (pc, A+Bt, a+z[1:], len(A), [dict(q) for q in DN]); continue   # dua adegan perkenalan harus sempat dibaca
        if a and z: hasil = (pc, A+Bt, a+z[1:], len(A)); break
    if hasil is None and cad_: hasil = cad_[:4]; DN[:] = cad_[4]
    if hasil is None: raise ValueError('Tidak ketemu susunan yang pas untuk partai dan lagu ini. Coba --benih lain, atau mulai dari tengah partai dengan --fen')
    pc, S, B, nA = hasil; D = [None]*len(L); tk = lambda p, q: [t for t in K if p-.01 <= t < q-.01]
    def taruh(I, p, q, buka=False):
        """Langkah di I mendarat di ketukan antara p dan q, atau setengah ketukan kalau banyak."""
        n = len(I); w = [t for t in tk(p+.34, q-.30)]; h = sorted(set(w+[round(t+per/2, 3) for t in w+[p+.1] if p+.30 <= t+per/2 <= q-.22]))
        if n == 1 and w: v = [max(w[:-1] or w, key=lambda t: naik(t)-.25*abs((t-p)/(q-p)-.45))]
        elif n <= len(w): v = w[-n:] if not buka else [w[i] for i in np.linspace(0, len(w)-1, n).round().astype(int)]
        elif n <= len(h): v = [h[i] for i in np.linspace(0, len(h)-1, n).round().astype(int)]
        else: v = list(np.linspace(p+.24, q-.20, n))
        for i, t in zip(I, v): D[i] = float(t)
    for i, e in enumerate(S):
        if e[0] in ('laga', 'papan_atas') and e[1][1] > e[1][0]: taruh(range(*e[1]), B[i], B[i+1], e[0] == 'papan_atas')
        elif e[0] == 'kunci': D[k] = B[i]+.04
        elif e[0] == 'penutup': w = tk(B[i]+.3, B[i+1]-.6); D[-1] = w[0] if w else B[i]+.4
    if any(q is None for q in D) or any(q-p < .10 for p, q in zip(D, D[1:])): raise ValueError('susunan: langkah terlalu rapat')
    # ---- isi tiap adegan ----
    O = []; di = 0; bb1 = None; naikk = list(A_['naik']); nS = sum(1 for e in S[:nA] if e[0] in ('M', 'G'))-1; nS = max(1, nS); lebihan = [] if len(naikk) <= nS else naikk[max(2, nS):] if nS >= 2 else naikk[1:]; naikk = naikk if len(naikk) <= nS else naikk[:max(2, nS)] if nS >= 2 else naikk[:1]; balik = list(A_['balik']); lalu = [None]; D0 = DN[0]; kini = DN[1 % len(DN)]; idn = 1
    pp_ = lambda q: 'fajar' if q == 'pucat' else q   # pucat terlalu datar untuk papan
    for q in DN: q['cahaya'] = pp_(q['cahaya'])
    def kata(o, q): kc, bs = q; o.update({n: v for n, v in (('kecil', kc), ('besar', bs)) if v})
    tk_ = [CO.tingkat(peta, B[i], B[i+1]) for i in range(len(S))]
    def sudut(I, tl='sedang'):
        if not I: q = rd.choice([q for q in ('orbit', 'pusar', 'siluet', 'elang') if q not in lalu[-2:]]); lalu.append(q); return q
        n = len(I); hr, mk, sk = sifat[I[-1]]; p = ['elang', 'orbit', 'atas', 'sisi'] if W0 and n >= 4 else ['atas', 'elang'] if n >= 4 else ['elang', 'orbit', 'sisi', 'atas'] if n > 1 else ['sambar', 'kejar', 'sisi'] if hr and mk else ['kejar', 'rendah', 'sambar'] if hr else ['sisi', 'rendah', 'orbit'] if mk or sk else ['orbit', 'rendah', 'elang', 'sisi']; p += (['mahkota', 'siluet', 'pusar'] if n < 4 and not buatan else ['pusar', 'siluet'] if n < 4 else ['pusar']) if W0 else []
        if cara == 'ikut' and hr: p = ['bahu', 'bahu', 'kejar', 'rendah', 'sambar', 'orbit']
        elif W0 and n < 4 and tl != 'sedang': p = [q for q in p if q in (CO.TENANG_LAGA if tl == 'sepi' else CO.KERAS_LAGA)] or (['elang', 'siluet', 'sisi'] if tl == 'sepi' else ['kejar', 'sambar', 'pusar', 'rendah'])
        if buatan and cara != 'tur' and n > 1: p = ['elang', 'orbit', 'pusar', 'sisi', 'atas']
        rd.shuffle(p) if W0 else None; p = [q for q in p if q not in lalu[-2:]] or p; q = p[0] if W0 or rd.random() < .7 else rd.choice(p); lalu.append(q); return q
    lt = [i for i in range(nA) if S[i][0] in ('M', 'G')]; bw = lambda q: {'benda': q['benda']} if W0 else {}; D0a = {'awal': awal} if awal != 'langit' else {}
    if W0: ur = max(range(len(W0)), key=lambda i: _terang(W0[i]['cahaya'])); D0 = dict(D0, **W0[ur])
    def akibat(q):
        """Sesudah puncak, benda di dunia yang sama ikut berubah nasibnya."""
        from . import kosakata as KO; H_ = KO.baca(q['benda'], ide.get('bentuk', {})); g_ = rd.choice(('runtuh', 'pecah', 'naik')); [h.update(gerak=g_) for h in H_ if h['susun'] not in ('hujan',)]; return KO.tulis(H_)
    # tiap kata kejadian mendapat bidikan papannya sendiri. Yang langkahnya jatuh di pembuka yang cepat, atau berebut bidikan, digeser ke bidikan papan berikutnya
    LG = [(i, e[1]) for i, e in enumerate(S) if e[0] == 'laga' and e[1][1] > e[1][0]]; isi_ = {}
    for j in sorted(acara):
        c_ = [(i, v) for i, v in LG if v[1] > j and i not in isi_ and (i > nA) == (j > k)]
        c_ = [q for q in c_ if B[q[0]+1]-B[q[0]] >= 1.35] or c_
        if c_: i, v = c_[0]; isi_[i] = (j if v[0] <= j < v[1] else max(range(*v), key=lambda q: W[q]), acara[j])
    kt = lambda q: len(' '.join(filter(None, q)).split()); jk = sum(kt(q) for n_ in ('buka', 'naik', 'tegang', 'balik', 'tanya', 'puncak') for q in A_.get(n_) or [])+4+(8 if cara == 'tebak' else 4 if cara == 'andai' else 0)
    while W0 and len(isi_) > 2 and jk+sum(kt(q) for _, q in isi_.values()) > 1.2*B[-1]: isi_.pop(min(isi_, key=lambda i: B[i+1]-B[i]))   # terlalu banyak kata: yang bidikannya paling pendek mengalah
    akhir_ = max([i for i in isi_ if i > nA] or [0]); sisa_ = lambda i: sum(j > max(i, akhir_) and (e[0] in ('M', 'G', 'G2') or bool(W0) and e[0] in ('laga', 'ulang', 'kurungan')) for j, e in enumerate(S))
    for i, e in enumerate(S):
        n, v = e; p, q = B[i], B[i+1]; w = tk(p, q); o = {}; pukul = lambda a=.3, z=.45: round(max([t for t in w if p+a <= t <= q-z] or [t for t in w if t > p+.2] or [p+.5*(q-p)], key=naik), 2)
        if n in ('papan_atas', 'buka_akhir'): o.update(tempat=D0['tempat'], cahaya=D0['cahaya'], **bw(D0), **D0a); kata(o, A_['buka'][0]); f = n
        elif n in ('putar', 'tutup_akhir'): o.update(tempat=D0['tempat'], cahaya=D0['cahaya'], **bw(D0), **D0a, kecil=A_['sambung'], **({'tutup': main['tutup']} if n == 'putar' and main.get('tutup', 'mundur') != 'mundur' else {})); f = n
        elif n in ('M', 'tanya'):
            idn += 1; kini = DN[idn % len(DN)] if idn < len(DN) else dunia_baru(idn)
            if W0 and n == 'tanya' and (kini['tempat'], kini['benda']) == (D0['tempat'], D0['benda']): idn += 1; kini = DN[idn % len(DN)] if idn < len(DN) else dunia_baru(idn)   # jangan sama dengan pembuka yang langsung menyusul
            kini['cahaya'] = pp_(kini['cahaya']); o.update({q: kini[q] for q in R.DUNIA}); f = 'dunia'; pakai.add(tuple(kini.values()))
            if W0 and tk_[i] != 'sedang':   # geraknya mengikuti lagu: sepi pelan, keras liar
                ta, tq = (CO.TENANG_AKSI, CO.TENANG_KAMERA) if tk_[i] == 'sepi' else (CO.KERAS_AKSI, CO.KERAS_KAMERA); lk = [r[3].get('kamera') for r in O[-3:]]; la = [r[3].get('aksi') for r in O[-2:]]; o['aksi'] = o['aksi'] if o['aksi'] in ta else rd.choice([q for q in ta if q not in la] or list(ta)); o['kamera'] = o['kamera'] if o['kamera'] in tq else rd.choice([q for q in tq if q not in lk and _cocok(q, o['benda']) and not (q == 'tegak' and ide.get('tokoh', {}).get('wujud'))] or ['orbit'])
            if W0 and i >= nA and rd.random() < .7: o['benda'] = akibat(o)
            if W0 and any(' %s' % q in o['benda'] for q in ('pecah', 'runtuh')) and o['aksi'] not in ('hantam', 'goyah'): o['pukul'] = pukul(.4, .8)
            if o['aksi'] in ('hantam', 'goyah'): o['pukul'] = pukul(.35, max(.45, q-p-1.05))   # jatuh cepat, jangan biarkan layar kosong menunggu
        elif n in ('G', 'G2'):
            if n == 'G2': v = next((u for u in UU if u not in [r[0] for r in O] and ('G', u) not in S), 'kota')
            f = v; (o.update(pukul=pukul()) if v in R.PUKUL else None)
        elif n == 'laga':
            o.update(tempat=kini['tempat'], cahaya=kini['cahaya'], **bw(kini), kamera=sudut(list(range(*v)), tk_[i])); f = 'laga'
            if v[0] == v[1] and W0 and i == next((j for j, e_ in enumerate(S) if e_[0] == 'laga' and e_[1][0] == e_[1][1]), -1) and (buatan or cara == 'tebak') and len(A_['naik']) > 1 and naikk: hl = A_['naik'][1]; kata(o, hl); (naikk.remove(hl) if hl in naikk else lebihan.remove(hl) if hl in lebihan else None); o['kamera'] = 'elang'
            if i in isi_: j, kt_ = isi_[i]; kata(o, kt_); o['pukul'] = round(min([t for t in w if p+.15 <= t <= q-.35] or [D[j]], key=lambda t: abs(t-D[j])), 2)   # langkah cepat bisa jatuh di antara ketukan, katanya tetap di ketukan
            elif i < nA and lebihan: kata(o, lebihan.pop(0))
            if W0 and ide.get('tokoh', {}).get('wujud') and o['kamera'] == 'atas' and o.get('besar'): o['kamera'] = 'elang'
            if buatan and v[1]-v[0] > 3: o['kamera'] = {'kejar': 'elang', 'sambar': 'pusar', 'rendah': 'orbit'}.get(o['kamera'], o['kamera'])
        elif n == 'kunci':
            t_ = ('CHECKMATE', 'SKAKMAT')[x] if H['mat'] else ('THE FORK', 'GARPU')[x] if len(H['ke']) > 1 else ('CHECK', 'SKAK')[x] if H['skakkunci'] else ('THE MOVE', 'INI DIA')[x]; pu = A_.get('puncak') or []; t_ = pu[0][1] if pu else t_; idn += 1; kini = DN[idn % len(DN)]; o.update(besar=t_, **({'kecil': pu[0][0]} if pu and pu[0][0] else {}), pukul=round(D[k], 2), tempat=kini['tempat'], cahaya=kini['cahaya'], **bw(kini))
            if H['ke'] and not H['mat'] and not buatan: o['ke'] = ' '.join(H['ke']); f = 'papan_kunci'
            else: o['kamera'] = rd.choice(('sambar', 'kejar', 'rendah', 'orbit')) if W0 else 'sambar' if sifat[k][1] else 'kejar'; lalu.append(o['kamera']); f = 'laga'
            if f == 'papan_kunci' and tanda and tanda.get(k): o['tanda'] = tanda[k]
        elif n == 'ulang': c = [t for t in w if p+.7 <= t <= q-.6]; o.update(tempat=kini['tempat'], cahaya=kini['cahaya'], **bw(kini), kamera=rd.choice([s for s in ('sisi', 'orbit', 'rendah')+(('siluet', 'pusar') if W0 else ()) if s not in lalu[-1:]]), ulang=k+1, pukul=round(c[0] if c else p+.55*(q-p), 2)); f = 'laga'
        elif n == 'hitung': o.update(tempat=kini['tempat'], cahaya=kini['cahaya'], **bw(kini)); kata(o, (ide.get('kata', {}).get('tebak') or [(('your', 'MOVE?'), ('langkahmu', 'APA?'))[x]])[0]); f = 'hitung'
        elif n == 'salah':
            c1 = [t for t in w if p+.35 <= t <= p+.45*(q-p)]; t1 = c1[-1] if c1 else p+.55; c2 = [t for t in w if t1+.35 <= t <= q-.85]; t2 = c2[0] if c2 else t1+.6; bb1 = dict(langkah=L[:k]+[SL[0], SL[1]], detik=[round(-9+6.*j/max(1, k), 3) for j in range(k)]+[round(t1, 2), round(t2, 2)], asal=asal, fen=fen)
            o.update(tempat=kini['tempat'], cahaya=kini['cahaya'], **bw(kini), kamera=rd.choice(('orbit', 'elang', 'sisi')), babak=1, batal=round(t2+.42, 2), pukul=round(t2, 2)); kata(o, (ide.get('kata', {}).get('salah') or [(('not', 'THIS'), ('bukan', 'INI'))[x]])[0]); f = 'laga'
        elif n == 'kilas': c = [t for t in w if p+.5 <= t <= q-.4]; o.update(tempat=DN[2 % len(DN)]['tempat'], cahaya=DN[2 % len(DN)]['cahaya'], **bw(DN[2 % len(DN)]), kamera=rd.choice(('siluet', 'rendah', 'sambar')), ulang=k+1, pukul=round(c[0] if c else p+.5*(q-p), 2)); f = 'laga'
        elif n == 'penutup':
            if W0 and kini is DN[idn % len(DN)] and not any(q[0] in ('M', 'G', 'G2') for q in S[nA+1:i]): idn += 1; kini = DN[idn % len(DN)]
            u = H['penutup']; o.update(ikut=u['asal'], besar=(('CHECKMATE', 'SKAKMAT') if u['mat'] else ('CHECK', 'SKAK'))[x], pukul=round(D[-1], 2), ke=u['raja'], tempat=kini['tempat'], cahaya=kini['cahaya'], **bw(kini)); f = 'papan_kunci'
        elif n == 'kurungan': c = [t for t in w if t >= max(p, D[-1]+.1)]; o.update(pukul=round(c[0] if c else p+.1, 2), tempat=kini['tempat'], cahaya=kini['cahaya'], **bw(kini)); f = 'kurungan'
        if n in ('M', 'G', 'G2'):
            if i == (lt[-1] if lt else -1): kata(o, A_['tegang'][0])
            elif i < nA and naikk: kata(o, naikk.pop(0))
            elif i >= nA and balik and (i > akhir_ or len(balik) == len(A_['balik']) or sisa_(i) < len(balik)): kata(o, balik.pop(0))   # akibat terakhir diceritakan sesudah semua kejadian di papan
        elif W0 and i > nA and i not in isi_ and n in ('laga', 'ulang', 'kurungan') and balik and (i > akhir_ or len(balik) == len(A_['balik'])) and len(balik) > sum(q[0] in ('M', 'G', 'G2') for q in S[i:]): kata(o, balik.pop(0))   # babak akhir pendek: kata pembalikannya ikut di papan
        if f == 'dunia' and ide.get('tokoh', {}).get('wujud_lawan'):   # lawannya ikut tampil saat ia diceritakan
            bs = o.get('besar')
            if bs and len(A_['naik']) > 1 and bs == A_['naik'][1][1] or bs == A_['tegang'][0][1]: o['lawan'] = 'besar'; o['kamera'] = rd.choice(('dorong', 'naik', 'mundur', 'intip')) if o['kamera'] not in ('dorong', 'naik', 'mundur', 'intip', 'orbit') else o['kamera']
            elif bs and bs in [q[1] for q in A_['balik']]: o['lawan'] = ide.get('sesudah', 'hadap'); o['aksi'] = o['aksi'] if o['aksi'] in ('diam', 'lompat', 'muncul', 'terbang') else 'lompat'; o['kamera'] = rd.choice(('dorong', 'orbit', 'mundur', 'naik'))
        if n == 'tanya':
            kata(o, A_['tanya'][0])
            if W0 and buatan and ide.get('tokoh', {}).get('wujud_lawan') and ide.get('sesudah') == 'hadap': o['lawan'] = 'hadap'; o['aksi'] = 'lompat'; o['kamera'] = o['kamera'] if o['kamera'] in ('dorong', 'mundur', 'orbit') else 'mundur' if O[-1][3].get('kamera') != 'mundur' else 'dorong'   # yang ditanyakan ke penonton adalah mereka berdua
        if f == 'laga' and O and O[-1][0] == 'laga' and O[-1][3].get('kamera') == o.get('kamera') and n in ('laga', 'kunci'): o['kamera'] = rd.choice([q for q in (('orbit', 'elang', 'pusar') if v and n == 'laga' and v[1]-v[0] > 1 else ('orbit', 'sambar', 'rendah', 'kejar', 'pusar')) if q != o['kamera']])   # dua bidikan berurutan tidak memakai sudut yang sama
        if n == 'laga' and i and S[i-1][0] in ('M', 'G', 'G2') and rd.random() < .55: o['masuk'] = rd.choice(['kiri', 'kanan', 'atas', 'bawah'])
        elif n in ('M', 'G', 'G2') and i and rd.random() < .4: o['masuk'] = R.SAPU.get(f, 'kiri')
        if f in ('dunia', 'kota', 'terbalik', 'tangga', 'domino', 'jatuh', 'gelombang', 'rantai', 'bayangan') and rd.random() < .4: o['balik'] = True
        O.append((f, round(p, 2), round(q, 2), o))
    ciri = ciri or ide.get('tokoh', {}).get('ciri') or rd.choice(dict(p=['syal', 'lentera', 'panji'], n=['jubah', 'lentera', 'syal'], b=['jubah', 'lentera'], r=['panji', 'syal'], q=['jubah', 'lentera'], k=['jubah', 'panji'])[H['buah']]); warna = warna or ide.get('tokoh', {}).get('warna') or rd.choice(['#d3141a', '#1f6fe0', '#e08a12', '#12a37a', '#8a2be0'])
    TK = ide.get('tokoh', {}); mn = {q: main[q] for q in ('papan', 'gerak', 'makan', 'petak', 'bahaya', 'nyala') if main.get(q)}
    return dict(tokoh=dict(buah=H['buah'], sisi=H['sisi'], ciri=ciri, warna=warna, lawan=TK.get('jadi_lawan') or H['lawan'], jadi=H['jadi'], **{q: TK[q] for q in ('wujud', 'wujud_lawan', 'pasukan', 'nama') if TK.get(q)}), main=mn, cara=cara, babak1=bb1, salah=SL, langkah=L, detik=[round(q, 2) for q in D], asal=asal, fen=fen, tanda=tanda or {}, adegan=O, lama=round(B[-1], 2), puncak=round(pc, 2), kisah=H, putaran=True, rupa={q: RP[q] for q in ('buah', 'huruf', 'gaya') if RP.get(q)}, bentuk={n: v for n, v in ide.get('bentuk', {}).items() if any(n in str(o.get('benda', '')).split() for *_, o in O) or n in str(TK.get('wujud', '')).split() or n in str(TK.get('wujud_lawan', '')).split() or n in TK.get('pasukan', {}).values()}, cerita=ide.get('cerita', ''))
def periksa_catur(adegan, langkah, detik, lama):
    """Langkah yang jatuh saat papan tidak tampil, bagian waktu di papan, dan putaran. adegan = [(nama, dari, sampai, pilihan)]."""
    M = []; pp = [(n, a, z, o) for n, a, z, o in adegan if n in PAPAN]; tampil = [(a, z) for n, a, z, o in pp if n not in ('putar', 'kurungan', 'buka_akhir') and not o.get('ulang') and not o.get('babak')]
    for i, (s, t) in enumerate(zip(langkah, detik)):
        if not any(a+.015 <= t <= z-.10 for a, z in tampil): M.append('Langkah %d (%s) di detik %.2f jatuh saat papannya tidak tampil, jadi penonton tidak melihatnya' % (i+1, s, t))
    bg = sum(z-a for _, a, z, _ in pp)/lama
    if bg < .42: M.append('Papan caturnya cuma tampil %d persen. Paling sedikit 42' % (100*bg))
    a, z = adegan[0], adegan[-1]
    if (a[0], z[0]) not in (('papan_atas', 'putar'), ('buka_akhir', 'tutup_akhir')) or any(a[3].get(q) != z[3].get(q) for q in ('tempat', 'cahaya', 'benda', 'awal')): M.append('Ujungnya tidak menyambung. Adegan pertama harus papan_atas dan terakhir putar, atau buka_akhir dan tutup_akhir, dengan tempat, cahaya, benda, dan awal yang sama')
    return M, bg
