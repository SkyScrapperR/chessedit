"""rancang: dari lagu + partai jadi naskah lengkap yang langsung lolos cek. Jalan tanpa Blender.

Yang diputuskan mesin: panjang tiap adegan dalam hitungan ketukan, hantaman paling keras untuk adegan pecah, urutan dunia,
petak yang diserang, dan detik tiap langkah. Yang diputuskan pembuatnya: partai, tokoh, ciri, warna, dan KATA."""
from .catur import papan_dari
import os, re, json, random
import numpy as np, chess, chess.pgn, io
from . import motif as MO
NAMA = dict(p=('PAWN', 'PION'), n=('KNIGHT', 'KUDA'), b=('BISHOP', 'GAJAH'), r=('ROOK', 'BENTENG'), q=('QUEEN', 'RATU'), k=('KING', 'RAJA'))
HARGA = dict(p=1, n=3, b=3, r=5, q=9, k=99)
# (kecil, besar) bahasa Inggris lalu Indonesia. NAMA diganti nama buah.
KATA = dict(
    papan_atas=[('only a', 'NAMA', 'cuma', 'NAMA'), ('just one', 'NAMA', 'satu', 'NAMA'), ('nobody saw the', 'NAMA', 'tak ada yang lihat', 'NAMA')],
    barisan=[('born to', 'MARCH', 'lahir untuk', 'MAJU'), ('one of', 'MANY', 'satu dari', 'RIBUAN'), ('told to', 'OBEY', 'disuruh', 'PATUH')],
    salju=[('so many', 'FELL', 'sudah banyak', 'GUGUR'), ('nobody', 'CAME BACK', 'tak ada yang', 'KEMBALI')],
    laut=[('one move', 'AT A TIME', 'selangkah', 'DEMI LANGKAH'), ('all', 'ALONE', 'benar benar', 'SENDIRI')],
    jam=[('running out of', 'TIME', 'kehabisan', 'WAKTU'), ('every second', 'COUNTS', 'tiap detik', 'BERARTI')],
    raksasa=[(None, 'RUN', None, 'LARI'), (None, 'TOO BIG', None, 'RAKSASA')],
    ladang=[('no way', 'BACK', 'tak bisa', 'MUNDUR'), ('face to', 'FACE', 'saling', 'TATAP')],
    aula=[(None, 'KNEEL', None, 'TUNDUK'), (None, 'WHO ARE YOU', None, 'SIAPA KAMU')],
    katedral=[('they offered', 'THE CROWN', 'ditawari', 'MAHKOTA'), ('one step from', 'THE CROWN', 'selangkah dari', 'MAHKOTA')],
    cermin=[('be a', 'BAYANG?', 'jadi', 'BAYANG?')],
    bangkit=[(None, 'NEVER', None, 'TIDAK'), (None, 'MY TURN', None, 'GILIRANKU'), (None, 'WATCH ME', None, 'LIHAT AKU')],
    bara=[('let it', 'BURN', 'biar', 'TERBAKAR'), ('nothing', 'LEFT', 'tak ada', 'SISA')],
    rebah=[('would you', 'PLAY IT?', 'kamu berani', 'MAIN INI?'), ('was it', 'WORTH IT?', 'apa ini', 'SEPADAN?')])
# nama, urutan penting (0 wajib), panjang ideal
DEPAN = [('papan_atas', 0, 2.2), ('W1', 0, 2.3), ('maju', 4, 1.4), ('papan_dekat', 1, 2.0), ('W2', 2, 2.1), ('raksasa', 3, 2.0), ('ladang', 2, 1.9), ('tebas', 2, 1.4), ('aula', 3, 2.0), ('bahu_raja', 5, 1.9), ('W3', 6, 2.1), ('katedral', 1, 1.9), ('turun', 5, 1.0), ('wajah', 4, 1.5), ('cermin', 1, 1.9)]
BELAKANG = [('pecah', 0, 1.0), ('bangkit', 1, 1.9), ('papan_kunci', 0, 2.3), ('injak', 2, 1.5), ('bara', 3, 2.0), ('papan_dekat', 3, 1.9), ('rebah', 0, 2.5), ('putar', 0, 2.2)]
HANTAM = {'penutup', 'raksasa', 'aula', 'pecah', 'papan_kunci', 'bara'}
GAGASAN = ('terbalik', 'tangga', 'domino', 'bayangan', 'bola_kaca', 'kurungan', 'rantai', 'jatuh', 'gelombang', 'kota')
PUKUL = {'terbalik', 'domino', 'bayangan', 'bola_kaca', 'rantai', 'gelombang'}
DUNIA = dict(tempat=('gurun', 'es', 'hutan', 'angkasa', 'bawah_laut', 'gua', 'awan', 'perpustakaan'), cahaya=('fajar', 'senja', 'malam', 'merah', 'hijau', 'ungu', 'emas', 'pucat'), benda=('patung', 'gerbang', 'lentera', 'nisan', 'pasukan', 'pilar', 'mahkota', 'jam', 'kosong'), aksi=('lompat', 'maju', 'terbang', 'hantam', 'berputar', 'diam'), kamera=('dorong', 'orbit', 'naik', 'turun', 'mundur', 'samping'))
SAPU = dict(barisan='kiri', maju='kanan', ladang='kanan', katedral='atas', papan_dekat='kiri', jam='bawah', salju='kanan', laut='atas', dunia='kiri', kota='bawah', terbalik='atas', jatuh='bawah', domino='kanan', tangga='kiri', gelombang='atas')

def langkah_dari(pgn, fen=None):
    """(daftar SAN, {nomor: tanda}). Menerima PGN penuh atau deretan langkah, dengan atau tanpa !! ?? di belakangnya."""
    t = re.sub(r'\{[^}]*\}|\[[^\]]*\]|\$\d+', ' ', pgn); b = papan_dari(fen); L, T = [], {}
    if '(' in t: raise ValueError('Buang dulu variasi dalam kurung dari partainya')
    for q in re.sub(r'\d+\.+', ' ', t).split():
        if q in ('1-0', '0-1', '1/2-1/2', '*'): break
        m = re.match(r'^(.*?)([!?]{0,2})$', q); s = m[1]
        if not s: continue
        try: mv = b.parse_san(s)
        except ValueError: raise ValueError('Langkah %s (nomor %d) tidak sah di posisi itu' % (s, len(L)+1))
        if m[2]: T[len(L)] = m[2]
        L.append(b.san(mv)); b.push(mv)
    if not L: raise ValueError('Tidak ada langkah yang terbaca')
    return L, T
def kisah(L, asal, kunci=None, fen=None):
    """Ikuti satu buah dari petak asal: jenisnya, langkahnya, korbannya, promosinya, dan langkah kuncinya."""
    b = papan_dari(fen); p = chess.parse_square(asal); q = b.piece_at(p)
    if q is None: raise ValueError('Petak %s kosong di posisi awal' % asal)
    r = dict(asal=asal, buah=q.symbol().lower(), sisi='putih' if q.color else 'hitam', gerak=[], makan=[], jadi=None, gugur=None, skak=False, warna=q.color); P = []
    for i, s in enumerate(L):
        m = b.parse_san(s); v = b.piece_at(m.to_square); ke = m.to_square
        if b.is_castling(m) and p == (chess.square(7 if b.is_kingside_castling(m) else 0, chess.square_rank(m.from_square))): r['gerak'].append(i); p = chess.square(5 if b.is_kingside_castling(m) else 3, chess.square_rank(p)); b.push(m); P.append(p); continue
        if m.from_square == p and r['gugur'] is None:
            r['gerak'].append(i); p = ke
            if v or b.is_en_passant(m): r['makan'].append(v.symbol().lower() if v else 'p')
            if m.promotion: r['jadi'] = chess.piece_symbol(m.promotion)
        elif r['gugur'] is None and (ke == p or (b.is_en_passant(m) and chess.square(chess.square_file(ke), chess.square_rank(m.from_square)) == p)): r['gugur'] = i
        b.push(m); P.append(p); r['skak'] |= b.is_check() and b.turn == q.color
    if not r['gerak']: raise ValueError('Buah di %s tidak pernah bergerak di partai ini. Pilih tokoh lain' % asal)
    if kunci:
        k = kunci.rstrip('!?'); c = [i for i in r['gerak'] if L[i].rstrip('+#') == k.rstrip('+#')]
        if not c: raise ValueError('%s bukan langkah tokohmu. Langkah tokohmu: %s' % (kunci, ', '.join(L[i] for i in r['gerak'])))
        k = c[0]
    else: k = r['gerak'][-1]
    b = papan_dari(fen)
    for s in L[:k+1]: b.push_san(s)
    # sesudah tokohnya gugur: langkah mat atau skak penutup oleh buah lain, dan dari petak mana buah itu berangkat di awal
    r['penutup'] = None; z = len(L)-1
    if r['gugur'] is not None and z > k and L[z][-1] in '+#':
        c = papan_dari(fen); A = {q: q for q in c.piece_map()}
        for s in L:
            m = c.parse_san(s)
            if c.is_en_passant(m): A.pop(chess.square(chess.square_file(m.to_square), chess.square_rank(m.from_square)), None)
            if c.is_castling(m): kn = c.is_kingside_castling(m); g = chess.square_rank(m.from_square); A[chess.square(5 if kn else 3, g)] = A.pop(chess.square(7 if kn else 0, g))
            A[m.to_square] = A.pop(m.from_square); c.push(m)
        if chess.square_name(A[m.to_square]) != asal: r['penutup'] = dict(asal=chess.square_name(A[m.to_square]), mat=c.is_checkmate(), raja=chess.square_name(c.king(c.turn)))
    p = P[k]; w = b.piece_at(p); S = sorted(((HARGA[v.symbol().lower()], chess.square_name(t)) for t in b.attacks(p) for v in [b.piece_at(t)] if v and v.color != w.color), reverse=True); mahal = [t for h, t in S if h >= 3][:3]
    r.update(kunci=k, ke=mahal, mat=b.is_checkmate(), skakkunci=b.is_check()); m = r['makan']+[b.piece_at(chess.parse_square(t)).symbol().lower() for t in mahal]; m = [q for q in m if q != 'k']; r['lawan'] = max(m, key=HARGA.get) if m else 'p'; r['jadi'] = r['jadi'] or r['buah']; return r

def _pilih(A, ruang):
    """Ambil adegan menurut pentingnya sampai ruangnya penuh, urutan cerita tetap."""
    I = sorted(range(len(A)), key=lambda i: A[i][1]); dapat, n = [], 0.
    for i in I:
        if A[i][1] == 0 or n+A[i][2] <= ruang*1.06: dapat.append(i); n += A[i][2]
    return [A[i] for i in sorted(dapat)]
def _bagi(A, K, rng, naik, awal=None):
    """Batas tiap adegan di ketukan K[0] sampai K[-1]. Adegan hantaman dicarikan ketukan yang naik paling tajam."""
    N = len(K)-1; b = (K[-1]-K[0])/N; d = np.array([q[2] for q in A]); mn = np.array([max(1 if q[0] in ('pecah', 'turun', 'wajah', 'maju') else 2, round(.85/b)) for q in A]); mx = int(3.05/b); terbaik = None
    if mn.sum() > N or mx*len(A) < N: return None
    for _ in range(500):
        n = np.clip(np.round(d*N*b/d.sum()/b+rng.normal(0, .8, len(A))), mn, mx).astype(int)
        for _ in range(200):
            s = N-n.sum()
            if not s: break
            i = rng.integers(len(A)); n[i] = np.clip(n[i]+np.sign(s), mn[i], mx)
        if n.sum() != N: continue
        c = np.concatenate([[0], np.cumsum(n)]); v = -.25*np.sum((n*b-d)**2)+sum(1.5*naik(K[c[i]]) for i, q in enumerate(A) if q[0] in HANTAM)+sum(.35*naik(K[c[i]]) for i in range(1, len(A)))
        if terbaik is None or v > terbaik[0]: terbaik = (v, c)
    return None if terbaik is None else [K[i] for i in terbaik[1]]

def rancang(peta, L, asal, lama=None, tanda=None, kunci=None, fen=None, ciri=None, warna=None, benih=0, bahasa='en', lawan=None, hindari=(), gaya=None):
    """Kembalikan dict: tokoh, main, adegan [(nama, dari, sampai, pilihan)], lama."""
    rd = random.Random(benih); rng = np.random.default_rng(benih); H = kisah(L, asal, kunci, fen); H['lawan'] = lawan or H['lawan']; T = lama or peta['lama']; K = [q for q in peta['ketukan'] if q <= T+.01]; E = np.array(peta['energi']); bi = np.array(peta['birama'])
    if not 14 <= T <= 46: raise ValueError('Lagunya %.0f detik. Pakai potongan 20 sampai 40 detik: python buat.py bagian lagu.mp3' % T)
    if len(K) < 24: raise ValueError('Ketukan lagu ini terlalu sedikit untuk dipasangi adegan')
    def naik(t): i = int(t*10); a = E[max(0, i-7):max(1, i)].mean() if i > 0 else 0; return float(E[i:i+5].mean()-a+.12*(np.min(np.abs(bi-t)) < .06)) if i < len(E) else 0.
    W = ['salju', 'laut', 'jam']; rd.shuffle(W); W = (['barisan']+W) if H['buah'] == 'p' or rd.random() < .35 else W; Q = dict(W1=W[0], W2=W[1], W3=W[2]); isi = lambda A: [(Q.get(n, n), p, d) for n, p, d in A if n != 'maju' or W[0] == 'barisan']
    if not H['makan'] and not H['ke']: DP = [q for q in DEPAN if q[0] not in ('ladang', 'tebas')]
    else: DP = DEPAN
    DP = [(n, 1 if n == 'aula' and H['skak'] else p, d) for n, p, d in DP]; BL = [('penutup', 0, 2.1) if n == 'papan_dekat' and H['penutup'] else (n, 9 if n == 'papan_dekat' and H['kunci'] >= len(L)-1 else p, d) for n, p, d in BELAKANG if n != 'injak' or H['buah'] != 'k']
    ubah = H['jadi'] != H['buah'] or rd.random() < .5   # puncak: cermin pecah dan tokoh berubah, atau langkah kuncinya sendiri yang jatuh di hentakan
    if not ubah:
        DP = [(n, 9 if n == 'cermin' else 1 if n in ('wajah', 'turun') else p, d) for n, p, d in DP]; dd = dict((q[0], q) for q in BL); BL = [dd[n] for n in ('papan_kunci', 'bara', 'bangkit', 'injak', 'papan_dekat', 'penutup', 'rebah', 'putar') if n in dd]
    elif rd.random() < .5: i, j = (next((i for i, q in enumerate(BL) if q[0] == n), None) for n in ('injak', 'bara')); BL[j], BL[i or j] = BL[i or j], BL[j]
    G = [['W2'], ['raksasa'], ['ladang', 'tebas'], ['aula', 'bahu_raja'], ['W3']]; rd.shuffle(G); dd = dict((q[0], q) for q in DP); awal = [q for q in DP if q[0] in ('papan_atas', 'W1', 'maju', 'papan_dekat')]; akhir = [q for q in DP if q[0] in ('katedral', 'turun', 'wajah', 'cermin')]
    if W[0] != 'barisan' and rd.random() < .5: awal = [awal[0], awal[3], awal[1], awal[2]]
    DP = awal+[dd[n] for g in G for n in g if n in dd]+akhir
    M = MO.baca(L, H, fen); urut = [k for k, _ in M]; resep = {}; H['motif'] = M; H['unik'] = {}
    if gaya != 'istana' and not (gaya is None and H['jadi'] != H['buah'] and rd.random() < .35):   # gaya gagasan: tiap adegan luar papan menerjemahkan kejadian partai ini
        ubah = False; pakai_ = set(hindari); kand = []
        for i, k_ in enumerate(urut):
            for j, n in enumerate(MO.MOTIF[k_][0]): kand.append((i+1.6*j+(2.5 if n in pakai_ else 0)+rd.random()*.9, n, k_))
        for n in GAGASAN:
            if n not in [q[1] for q in kand] and n != 'kurungan': kand.append((6+3*rd.random()+(3 if n in pakai_ else 0), n, None))
        U = []; [U.append((n, k_)) for _, n, k_ in sorted(kand) if n not in [q[0] for q in U]]; mat = 'mat' in urut and (H['kunci'] == len(L)-1 or H['penutup']); U = [q for q in U if q[0] != 'kurungan']
        def racik(i):   # dunia baru: dua dari motif partai, sisanya bebas asal tempat dan cahayanya belum dipakai
            d = dict(zip(DUNIA, MO.MOTIF[urut[i % len(urut)]][1])); lama_ = [q for q in pakai_ if isinstance(q, tuple)]+[tuple(q.values()) for q in resep.values()]
            for f in ('tempat', 'cahaya', 'benda', 'kamera', 'aksi'):
                a_ = list(DUNIA).index(f); sudah = [q[a_] for q in lama_]; dalam = [q[f] for q in resep.values()]
                if i >= len(urut) or d[f] in dalam or (f in ('tempat', 'cahaya') and d[f] in sudah): p_ = list(DUNIA[f]); rd.shuffle(p_); d[f] = min(p_, key=lambda q: (q in dalam)*9+sudah.count(q))
            if d['tempat'] == 'perpustakaan' and d['benda'] in ('patung', 'mahkota'): d['benda'] = 'pasukan'
            return d
        for i in range(5): resep['M%d' % (i+1)] = racik(i)
        dep = [q for q in U if q[0] not in ('gelombang',)][:4]; [H['unik'].__setitem__(n, k_) for n, k_ in U]; tegang = next((n for n, _ in dep if n in ('rantai', 'bola_kaca', 'bayangan', 'jatuh')), dep[0][0]); tengah = [n for n, _ in dep if n != tegang]; klasik = rd.choice([['raksasa'], ['ladang', 'tebas'] if H['makan'] or H['ke'] else ['salju'], ['laut'], ['salju'], ['jam']])
        DP = [('papan_atas', 0, 2.1), (tengah[0], 0, 2.2), ('papan_dekat', 1, 1.9), ('M1', 1, 2.1)]+[(n, 2+i, 2.0) for i, n in enumerate(tengah[1:])]+[('M4', 5, 2.0)]+[(n, 6, 1.7) for n in klasik]+[(n, 7, 2.0) for n in ('laut', 'salju', 'jam') if n not in klasik][:2]+[(tegang, 0, 2.2)]
        if rd.random() < .5: DP[1], DP[3] = (DP[3][0], 0, 2.2), (DP[1][0], 1, 2.1)
        sisa = [n for n, _ in U if n not in dict((q[0], 1) for q in DP)]; ledak = 'gelombang' if 'gelombang' in sisa else sisa[0]; sisa2 = next((n for n in sisa if n != ledak), None)
        BL = [('papan_kunci', 0, 2.3), (ledak, 1, 2.1), ('M2', 2, 2.0)]+([(sisa2, 5, 2.0)] if sisa2 else [])+[('M5', 6, 2.0)]+([('penutup', 0, 2.1)] if H['penutup'] else [('papan_dekat', 4, 1.8)] if H['kunci'] < len(L)-1 else [])+([('kurungan', 0, 2.2)] if mat else [])+([('rebah', 0, 2.5)] if H['gugur'] is not None else [('M3', 0, 2.6)])+[('putar', 0, 2.1)]
    b = float(np.median(np.diff(K))); C = sorted((q for q in K if .40*T <= q <= .74*T), key=lambda q: -(naik(q)-.35*abs(q/T-.58))); hasil = None
    for puncak in C[:12]:   # puncak = hentakan paling keras di tengah lagu
        Kd = [q for q in K if q < puncak-.05]+[puncak]; Kb = [q for q in K if q >= puncak-.01]
        if Kd[0] > .02: Kd = [0.]+[q for q in Kd if q > .45*b]
        while T-Kb[-1] > .5*b: Kb.append(Kb[-1]+b)
        if len(Kb) > 1 and abs(Kb[-1]-T) <= .6*b: Kb[-1] = T
        A, B = _pilih(isi(DP), puncak), _pilih(isi(BL), T-puncak); a, z = _bagi(A, Kd, rng, naik), _bagi(B, Kb, rng, naik)
        if a and z: hasil = (puncak, A+B, a+z[1:]); break
    if hasil is None: raise ValueError('Tidak ketemu susunan yang pas untuk lagu ini. Coba --benih lain atau potongan lagu lain')
    puncak, S, B = hasil; S = [q[0] for q in S]
    # ---- detik tiap langkah ----
    papan = [i for i, n in enumerate(S) if n.startswith('papan')]; ik = S.index('papan_kunci'); k = H['kunci']; D = [None]*len(L); tk = lambda x, y: [q for q in K if x-.01 <= q < y-.01]
    pk = tk(B[ik], B[ik+1]); D[k] = pk[1] if ubah and len(pk) > 1 and pk[1] < B[ik+1]-.9 else B[ik]+.04; dk = [i for i in papan if 0 < i < ik]; calon = [i for i in H['gerak'] if i < k]
    if dk and calon:   # langkah tokoh yang diperlihatkan dari dekat sebelum puncak
        j = calon[-1] if len(calon) < 3 else calon[len(calon)//2]; q = tk(B[dk[0]], B[dk[0]+1]); D[j] = q[len(q)//2] if len(q) > 1 else B[dk[0]]+.6
    if 'penutup' in S: i = S.index('penutup'); q = tk(B[i], B[i+1]); D[-1] = q[1] if len(q) > 1 and q[1] < B[i+1]-.7 else B[i]+.04
    db = [i for i in papan if i > ik]
    if db and k+1 < len(L): q = tk(B[db[0]], B[db[0]+1]); D[k+1] = q[len(q)//2] if len(q) > 1 else B[db[0]]+.5
    n1 = next(i for i, q in enumerate(D) if q is not None); a = .28; z = B[1]-.15; m = min(n1, max(2, int((z-a)/.2)))
    for i in range(m): D[i] = a+(z-a)*(i+.5)/m
    isi_ = [(-1, 0.)]+[(i, q) for i, q in enumerate(D) if q is not None]+[(len(L), B[-2]-.3 if S[-1] == 'putar' else T-.3)]
    for (i, x), (j, y) in zip(isi_, isi_[1:]):
        for w in range(i+1, j): D[w] = x+(y-x)*(w-i)/(j-i)
    if any(y-x < .02 for x, y in zip(D, D[1:])): raise ValueError('Terlalu banyak langkah (%d) untuk lagu ini. Potong partainya sampai sekitar 40 langkah, mulai dari --fen kalau perlu' % len(L))
    # ---- pilihan tiap adegan ----
    x = 0 if bahasa == 'en' else 1; nm = lambda j: NAMA[j][x]; bay = 'q' if H['buah'] in 'pnbr' else 'k' if H['buah'] == 'q' else 'q'; R = []; pakai = 0
    kt = [q for k_ in urut for q in MO.MOTIF[k_][2]]; rd.shuffle(kt); kpakai = set()
    for i, n in enumerate(S):
        o = {}
        if n in resep:
            o.update(resep[n]); tanya = n == 'M3'; n = 'dunia'
            if tanya: q = rd.choice(KATA['rebah']); o.update(kecil=q[2*x], besar=q[2*x+1])
        if n in GAGASAN or (n == 'dunia' and 'besar' not in o):
            k_ = H['unik'].get(n) or ('mat' if n == 'kurungan' else urut[i % len(urut)]); p_ = [q for q in MO.MOTIF[k_][2] if q not in kpakai] or [q for q in kt if q not in kpakai]
            if p_: q = rd.choice(p_); kpakai.add(q); o.update(kecil=q[2*x], besar=q[2*x+1])
        if n in KATA:
            q = rd.choice(KATA[n]); kc, bs = q[2*x], q[2*x+1]
            if n == 'aula' and H['skak']: kc, bs = None, 'CHECK' if x == 0 else 'SKAK'
            if kc: o['kecil'] = kc
            o['besar'] = bs.replace('NAMA', nm(H['buah'])).replace('BAYANG', nm(bay))
        if n == 'cermin' and bay != 'q': o['bayangan'] = bay
        if n == 'papan_kunci':
            o['besar'] = ('CHECKMATE', 'SKAKMAT')[x] if H['mat'] else ('THE FORK', 'GARPU')[x] if len(H['ke']) > 1 else ('CHECK', 'SKAK')[x] if H['skakkunci'] else ('THE MOVE', 'INI DIA')[x]; o['pukul'] = round(D[k], 2)
            if H['ke']: o['ke'] = ' '.join(H['ke'])
            if tanda and tanda.get(k): o['tanda'] = tanda[k]
        if n == 'penutup': u = H['penutup']; n = 'papan_kunci'; o.update(ikut=u['asal'], besar=(('CHECKMATE', 'SKAKMAT') if u['mat'] else ('CHECK', 'SKAK'))[x], pukul=round(D[-1], 2), ke=u['raja'])
        q = tk(B[i], B[i+1])
        if n in ('raksasa', 'aula', 'pecah', 'bara'): o['pukul'] = round(B[i], 2)
        elif n in ('tebas', 'injak', 'bangkit', 'barisan') or n in PUKUL or (n == 'dunia' and o['aksi'] == 'hantam'):
            c = [w for w in q if B[i]+(.3 if n != 'tebas' else .5*(B[i+1]-B[i])) <= w <= B[i+1]-(.45 if n != 'barisan' else .8)] or [w for w in q if w > B[i]+.2]; o['pukul'] = round(max(c, key=naik) if c else B[i]+.5*(B[i+1]-B[i]), 2)
            if not c: o['kuat'] = .3   # bagian lagu tanpa ketukan, pukulannya dilembutkan
        if n == 'kurungan': c = [w for w in q if w >= max(B[i], D[-1]+.1)]; o['pukul'] = round(c[0] if c else B[i]+.1, 2)
        if i and n in SAPU and n not in ('papan_kunci',) and (i % 2 or n in ('barisan', 'ladang')) and S[i-1] not in ('pecah',): o['masuk'] = SAPU[n]
        if n in ('barisan', 'maju', 'laut', 'salju', 'bara', 'jam', 'aula', 'katedral', 'wajah', 'bangkit', 'dunia', 'kota', 'terbalik', 'tangga', 'domino', 'jatuh', 'gelombang', 'rantai', 'bayangan') and rd.random() < .4: o['balik'] = True
        R.append((n, round(B[i], 2), round(B[i+1], 2), o))
    ciri = ciri or rd.choice(dict(p=['syal', 'lentera', 'panji'], n=['jubah', 'lentera', 'syal'], b=['jubah', 'lentera'], r=['panji', 'syal'], q=['jubah', 'lentera'], k=['jubah', 'panji'])[H['buah']]); warna = warna or rd.choice(['#d3141a', '#1f6fe0', '#e08a12', '#12a37a', '#8a2be0'])
    return dict(tokoh=dict(buah=H['buah'], sisi=H['sisi'], ciri=ciri, warna=warna, lawan=H['lawan'], jadi=H['jadi']), langkah=L, detik=[round(q, 2) for q in D], asal=asal, fen=fen, tanda=tanda or {}, adegan=R, lama=round(B[-1], 2), puncak=round(puncak, 2), kisah=H)
def lolos(r, peta):
    """Masalah hitungan sebuah rancangan, daftar kosong kalau lulus."""
    from .film import Film
    f = Film('x', r['lama'], lagu='x')
    for n, a, z, o in r['adegan']:
        def fn(s): pass
        fn.__name__ = n; f.bidikan(a, z)(fn)
        if 'pukul' in o: f.kilat(o['pukul'], o.get('kuat', .5))
    return f.periksa(peta)[0]
def tanda_tangan(n, o):
    """Pengenal satu adegan untuk riwayat: dunia dikenali dari kelima katanya, adegan lain dari namanya."""
    return tuple(o.get(k) for k in DUNIA) if n == 'dunia' else n
def tulis(r, judul, lagu, bpm, bahasa='en', balik=None):
    t, H = r['tokoh'], r['kisah']; a = lambda o: ''.join(', %s=%r' % q for q in o.items()); balik = (t['sisi'] == 'hitam') if balik is None else balik; bagi = lambda L, n: ',\n    '.join(', '.join(map(str, L[i:i+n])) for i in range(0, len(L), n))
    b = ['"""%s. Susunan awal dari "buat.py rancang". Ubah kata, urutan, dan adegannya sampai ceritanya jadi milik video ini."""' % (judul+(' '+r['cerita'].replace('"', '').rstrip('.') if r.get('cerita') else '')), 'from mesin import *', 'from mesin import adegan as D', '', 'film = Film(%r, %s, lagu=%r, bahasa=%r, musik=dict(bpm=%.1f, ledakan=(%s,))%s)' % (judul, r['lama'], lagu, bahasa, bpm, r['puncak'], ', putaran=True' if r.get('putaran') else ''), 'film.tokoh = D.Tokoh(%r, %r%s, warna=%r, lawan=%r, jadi=%r%s)' % (t['buah'], t['sisi'], '' if t.get('wujud') else ', ciri=%r' % t['ciri'], t['warna'], t['lawan'], t['jadi'], ''.join(',\n    %s=%r' % (q, t[q]) for q in ('nama', 'wujud', 'wujud_lawan', 'pasukan') if t.get(q))),
        *(['film.rupa = %r' % r['rupa']] if r.get('rupa') else []), *(['film.bentuk = %r' % r['bentuk']] if r.get('bentuk') else []),
         'film.main(%r, asal=%r%s, balik=%s%s%s, detik=[\n    %s])' % (' '.join(r['langkah']), r['asal'], ', fen=%r' % r['fen'] if r['fen'] else '', balik, ', tanda=%r' % r['tanda'] if r['tanda'] else '', ''.join(',\n    %s=%r' % q for q in r.get('main', {}).items()), bagi(r['detik'], 14)), '', '# Hentakan terbesar lagu di detik %s. Langkah kunci: %s.' % (r['puncak'], r['langkah'][H['kunci']])]
    b[-1] += '\n'+'\n'.join('# Yang istimewa: %s.' % f for _, f in H.get('motif', []))
    q = r.get('babak1')
    if q: b.append('# Jalan yang salah, cuma tampil di adegan babak=1. %s.\nfilm.main(%r, asal=%r%s, balik=%s, babak=1, detik=[\n    %s])' % (r['salah'][2], ' '.join(q['langkah']), q['asal'], ', fen=%r' % q['fen'] if q['fen'] else '', balik, bagi(q['detik'], 14)))
    b.append('# Cara main: %s.' % r['cara']) if r.get('cara') else 0
    for n, x, z, o in r['adegan']: b.append('D.%s(film, %.2f, %.2f%s)' % (n, x, z, a(o)))
    return '\n'.join(b)+'\n'
