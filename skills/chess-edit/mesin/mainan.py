"""mainan: cara main yang berbeda tiap video. Partai penuh bukan satu satunya cara memperlihatkan catur. Jalan tanpa Blender.

Tiga yang terakhir di MAIN dibuat baru oleh mesin tiap kali: papannya dikarang, jawabannya dicari, lalu dibuktikan sah."""
import math, random
import chess
from .catur import papan_dari, PapanSatu
MAIN = dict(
    penuh='partai penuh dari langkah pertama sampai akhir',
    mundur='mulai dari gambar terakhir, waktunya ditarik mundur, lalu diceritakan bagaimana sampai ke situ',
    tebak='posisi mendekati akhir, hitungan mundur supaya penonton menebak, satu tebakan yang salah, lalu jawabannya',
    andai='partai penuh, tapi di saat genting ditunjukkan dulu apa jadinya kalau ia salah langkah',
    ikut='kamera hampir selalu menempel di satu tokoh, partainya dilihat dari matanya',
    labirin='BUATAN MESIN. Satu buah menyelinap ke sasaran tanpa menginjak petak yang dijaga lawan, lalu pulang lewat jalan yang sama',
    borong='BUATAN MESIN. Satu buah memakan semua lawan, tiap langkah harus makan',
    tur='BUATAN MESIN. Kuda menginjak tiap petak pulau tepat satu kali, lalu pulang')
BUATAN = ('labirin', 'borong', 'tur')
PAPAN_ = dict(rata='papan kayu biasa', bundar='papan di atas meja bundar', pulau='tiap petak pulau batu yang melayang', pilar='tiap petak puncak tiang, tingginya beda beda', kaca='lempeng bertepi cahaya', garis='hanya garis cahaya di udara', ubin='lempeng lempeng yang tidak rapi')
GERAK_ = dict(geser='meluncur seperti digeser tangan', lompat='melompat dan memantul', sulap='hilang lalu muncul di petak tujuan', terbang='naik tinggi lalu menghantam', guling='berguling', selam='tenggelam lalu muncul di petak tujuan', layang='terangkat dan melayang pelan')
MAKAN_ = dict(pecah='pecah berkeping', pental='terpental keluar papan', hisap='terhisap masuk ke pemakannya', gepeng='gepeng terinjak', lubang='jatuh ke lubang di bawahnya', balon='melayang pergi seperti balon', pengikut='tidak hilang, tapi ikut berbaris di belakang yang mendatanginya. Hanya untuk labirin dan borong')
TUTUP_ = dict(mundur='partainya diputar mundur', pulang='semua buah terbang pulang bersamaan', rakit='papannya meledak lalu tersusun lagi', balik='papannya terbalik, di baliknya susunan awal', hujan='buah buah baru berjatuhan ke tempatnya')
def cek(m):
    import difflib
    for k, D in (('cara', MAIN), ('papan', PAPAN_), ('gerak', GERAK_), ('makan', MAKAN_), ('tutup', TUTUP_)):
        if k in m and m[k] not in D: q = difflib.get_close_matches(str(m[k]), D, 1, .5); raise ValueError('main %s=%r tidak ada.%s Pilih: %s' % (k, m[k], ' Maksudmu %r?' % q[0] if q else '', ', '.join(D)))
    return m
_J = dict(p=chess.PAWN, n=chess.KNIGHT, b=chess.BISHOP, r=chess.ROOK, q=chess.QUEEN, k=chess.KING)
NM = dict(p='pion', n='kuda', b='gajah', r='benteng', q='ratu', k='raja')
def _dari(b): b.turn = chess.WHITE; b.clear_stack(); return 'satu:'+b.fen()
def _main(fen, J):
    """Ubah deret petak jadi SAN sambil membuktikan tiap langkahnya sah."""
    b = papan_dari(fen); L = []
    for a, z in zip(J, J[1:]):
        m = chess.Move(a, z)
        if m not in b.legal_moves: return None
        L.append(b.san(m)); b.push(m)
    return L
def labirin(rd, buah=None, n=(6, 10)):
    """Satu buah menyelinap ke sasaran. Tiap petak yang dilewati tidak dijaga siapa pun, dan jalannya yang terpendek."""
    baik = None; JP = [buah] if buah else ['n', 'n', 'b', 'r', 'k', 'q']
    for ke in range(9000):   # dihitung per percobaan, bukan per detik, supaya benih yang sama selalu memberi papan yang sama
        j = rd.choice(JP); b = PapanSatu(None); pt = rd.sample(range(64), 11); asal = rd.choice([q for q in range(16)])
        for q, k in zip([q for q in pt if q != asal], [rd.choice('qnbr')]+[rd.choice('ppppnbrq') for _ in range(rd.randint(5, 8))]):
            if k == 'p' and chess.square_rank(q) in (0, 7): continue
            b.set_piece_at(q, chess.Piece(_J[k], chess.BLACK))
        if sum(p.piece_type == chess.QUEEN for p in b.piece_map().values()) > 2: continue
        jaga = {q for q in range(64) if b.attackers(chess.BLACK, q)}
        if asal in jaga or b.piece_at(asal): continue
        JN = [p.piece_type for p in b.piece_map().values()]; sas = [q for q, p in b.piece_map().items() if q not in jaga and p.piece_type != chess.PAWN and JN.count(p.piece_type) == 1 and chess.square_distance(asal, q) >= 4]
        if not sas: continue
        b.set_piece_at(asal, chess.Piece(_J[j], chess.WHITE)); dari = {asal: None}; A = [asal]
        while A:
            B = []
            for q in A:
                c = b.copy(stack=False); c.remove_piece_at(asal); c.set_piece_at(q, chess.Piece(_J[j], chess.WHITE))
                for z in c.attacks(q):
                    if z in dari or z in jaga or (b.piece_at(z) and z != asal and z not in sas): continue
                    dari[z] = q
                    if z not in sas: B.append(z)
            A = B
        for z in sas:
            if z not in dari: continue
            P = [z]
            while P[-1] != asal: P.append(dari[P[-1]])
            P = P[::-1]; d = len(P)-1
            if not n[0] <= d <= n[1]: continue
            f = _dari(b.copy(stack=False)); L = _main(f, P+P[-2::-1])
            if L and (baik is None or d+len(jaga)*.04 > baik[0]): baik = (d+len(jaga)*.04, f, L, chess.square_name(asal), sorted(chess.square_name(q) for q in jaga if not b.piece_at(q)), j, b.piece_at(z).symbol())
        if baik and ke > 1600: break
    if not baik: raise ValueError('labirin tidak ketemu, kocok lagi')
    _, f, L, asal, bh, j, s = baik; n_ = len(L)//2; return dict(cara='labirin', lawan=s.lower(), kunci=n_-1, fen=f, langkah=L, asal=asal, bahaya=bh, fakta=['%s harus sampai ke %s lawan dalam %d langkah, itu jalan terpendeknya' % (NM[j].capitalize(), NM[s], n_), 'Sesudah itu ia pulang lewat jalan yang sama, %d langkah lagi' % n_, 'Tidak satu pun petak yang diinjaknya dijaga lawan. %d petak kosong dijaga dan ditandai silang merah' % len(bh)])
def borong(rd, buah=None, n=(9, 14)):
    """Satu buah memakan semua lawan, tiap langkah harus memakan. Ratunya jatuh di dua pertiga jalan."""
    for ke in range(20000):
        j = buah or rd.choice('nnbrq'); N = rd.randint(*n); P = [rd.randrange(16)]; b = PapanSatu(None)
        for i in range(N):
            c = PapanSatu(None); c.set_piece_at(P[-1], chess.Piece(_J[j], chess.WHITE)); K = [z for z in c.attacks(P[-1]) if z not in P]
            if j in 'brq' and len(P) > 1: K = [z for z in K if not (set(chess.SquareSet(chess.between(P[-1], z))) & set(P))] or K
            if not K: break
            P.append(rd.choice(K))
        if len(P) < N+1: continue
        iq = int(.68*N)
        for i, q in enumerate(P[1:]):
            k = 'q' if i == iq else rd.choice('ppnbr') if i > 1 else 'p'; k = rd.choice('nbr') if k == 'p' and chess.square_rank(q) in (0, 7) else k; b.set_piece_at(q, chess.Piece(_J[k], chess.BLACK))
        b.set_piece_at(P[0], chess.Piece(_J[j], chess.WHITE)); f = _dari(b); L = _main(f, P)
        if L and all('x' in s for s in L): return dict(cara='borong', lawan='q', kunci=iq, fen=f, langkah=L, asal=chess.square_name(P[0]), fakta=['%s sendirian memakan %d buah berturut turut, tidak pernah melangkah tanpa makan' % (NM[j].capitalize(), N), 'Ratunya dimakan urutan ke %d. Di akhir papannya kosong, tinggal dia' % (iq+1)])
    raise ValueError('borong tidak ketemu, kocok lagi')
def _bentuk(rd):
    """Pulau petak untuk tur kuda."""
    F, R = chess.square_file, chess.square_rank; x0, y0 = rd.randint(0, 2), rd.randint(0, 2)
    return rd.choice([
        {q for q in range(64) if x0 <= F(q) < x0+6 and y0 <= R(q) < y0+6}, {q for q in range(64) if 1 <= F(q) < 7 and 1 <= R(q) < 6},
        {q for q in range(64) if (F(q)-3.5)**2+(R(q)-3.5)**2 < 13}, {q for q in range(64) if abs(F(q)-3.5)+abs(R(q)-3.5) < 5.2 and not (F(q) in (3, 4) and R(q) in (3, 4))},
        {q for q in range(64) if 2 <= F(q) <= 5 or 2 <= R(q) <= 5} - {q for q in range(64) if F(q) in (0, 7) or R(q) in (0, 7)}, {q for q in range(64) if 1.5 < max(abs(F(q)-3.5), abs(R(q)-3.5)) and max(abs(F(q)-3.5), abs(R(q)-3.5)) < 3.6 and rd.random() < .92}])
def tur(rd, buah=None, n=(24, 40)):
    """Tur kuda di pulau petak: tiap petak diinjak tepat satu kali. Kalau bisa pulang ke petak awal, ujungnya menyambung sendiri."""
    cad = None
    for ke in range(400):
        A = _bentuk(rd)
        if not n[0] <= len(A) <= n[1]: continue
        N = {q: [z for z in chess.SquareSet(chess.BB_KNIGHT_ATTACKS[q]) if z in A] for q in A}
        if min(map(len, N.values())) < 1: continue
        for _ in range(60):
            s = rd.choice(sorted(A)); P = [s]; S = {s}
            while len(P) < len(A):
                K = [z for z in N[P[-1]] if z not in S]
                if not K: break
                z = min(K, key=lambda z: (sum(w not in S for w in N[z]), rd.random())); P.append(z); S.add(z)
            if len(P) < len(A): continue
            tut = s in N[P[-1]]
            if tut or cad is None: cad = (P+([s] if tut else []), A, tut)
            if tut: break
        if cad and (cad[2] or ke > 60): break
    if not cad: raise ValueError('tur tidak ketemu, kocok lagi')
    P, A, tut = cad; b = PapanSatu(None); b.set_piece_at(P[0], chess.Piece(chess.KNIGHT, chess.WHITE)); f = _dari(b); L = _main(f, P); return dict(cara='tur', kunci=int(.62*len(L)), fen=f, langkah=L, asal=chess.square_name(P[0]), petak=sorted(chess.square_name(q) for q in A), nyala=True, fakta=['Pulaunya %d petak. Kuda menginjak semuanya tepat satu kali, %d langkah' % (len(A), len(L)), 'Di langkah terakhir ia pulang ke petak awal' if tut else 'Di petak terakhir tidak ada lagi tempat melompat'])
def buat(cara, benih=None, buah=None):
    if cara not in BUATAN: raise ValueError('%s bukan permainan buatan mesin' % cara)
    rd = random.Random(benih); q = dict(labirin=labirin, borong=borong, tur=tur)[cara](rd, buah if cara != 'tur' else None); periksa(q); return q
def periksa(q):
    """Bukti ulang dari nol: langkah sah, dan aturan permainannya benar benar dipenuhi."""
    b = papan_dari(q['fen']); p = chess.parse_square(q['asal']); injak = [p]
    for s in q['langkah']:
        m = b.parse_san(s)
        if m.from_square != p: raise ValueError('Yang bergerak bukan tokohnya di '+s)
        if q['cara'] == 'borong' and not b.is_capture(m): raise ValueError('%s tidak memakan' % s)
        b.push(m); p = m.to_square; injak.append(p)
        if q['cara'] == 'labirin' and b.attackers(chess.BLACK, p): raise ValueError('%s mendarat di petak yang dijaga' % s)
    if q['cara'] == 'borong' and any(x.color == chess.BLACK for x in b.piece_map().values()): raise ValueError('Masih ada lawan tersisa')
    if q['cara'] == 'tur':
        D = injak[:-1] if injak[-1] == injak[0] else injak
        if len(set(D)) != len(D) or {chess.square_name(x) for x in D} != set(q['petak']): raise ValueError('Turnya tidak menginjak tiap petak tepat satu kali')
    return True
# ---------- partai sungguhan ----------
HG = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 100}
def tebak(L, asal, kunci=None, fen=None, sebelum=9):
    """Mulai beberapa langkah sebelum langkah kunci tokohnya: (langkah sisa, asal baru, fen baru)."""
    from . import rancang as R; H = R.kisah(L, asal, kunci, fen); k = H['kunci']; b = papan_dari(fen); p = chess.parse_square(asal); s0 = max(0, k-sebelum); s0 -= s0 % 2 if fen is None and s0 < 2 else 0
    for i, s in enumerate(L[:s0]):
        m = b.parse_san(s); p = (chess.square(5 if b.is_kingside_castling(m) else 3, chess.square_rank(p)) if b.is_castling(m) and p == chess.square(7 if b.is_kingside_castling(m) else 0, chess.square_rank(m.from_square)) else m.to_square if m.from_square == p else p); b.push(m)
    return L[s0:], chess.square_name(p), b.fen(), s0
def salah(L, k, fen=None, asal=None):
    """Langkah lain di saat genting yang kelihatan bagus tapi merugikan, dan balasannya. (san, balasan, kalimat fakta) atau None."""
    b = papan_dari(fen)
    for s in L[:k]: b.push_san(s)
    w = b.turn; benar = b.parse_san(L[k]); hasil = []; b.push(benar); mat = b.is_checkmate(); b.pop(); nilai = lambda c: sum(HG[q.piece_type]*(1 if q.color == w else -1) for q in c.piece_map().values() if q.piece_type != 6)
    v0 = nilai(b)
    for m in b.legal_moves:
        if m == benar or m.promotion: continue
        s = b.san(m); x = b.is_capture(m); b.push(m)
        if b.is_checkmate() or b.is_stalemate(): b.pop(); continue
        sk = b.is_check(); jw = None
        for r in list(b.legal_moves):
            t = b.san(r); mk = b.is_capture(r); b.push(r)
            if b.is_checkmate(): v = -99
            elif mk: v = nilai(b); c = b; bls = min((HG[c.piece_type_at(q)] for q in c.attackers(w, r.to_square)), default=None); v += HG[b.piece_type_at(r.to_square)] if bls is not None and not (bls == 100 and c.attackers(not w, r.to_square)) else 0
            else: v = None
            b.pop()
            if v is not None and (jw is None or v < jw[0]): jw = (v, t)
        b.pop(); rugi = v0-(jw[0] if jw else v0)
        if jw and rugi >= 3: hasil.append((3*sk+2*x+min(9, rugi)*.35+(6 if jw[0] == -99 else 0)+(1.5 if asal is not None and m.from_square == benar.from_square else 0), s, jw[1], jw[0] == -99))
    if hasil: n, s, r, mt = max(hasil); return s, r, 'Kalau %s, dibalas %s%s' % (s, r, ' dan skakmat' if mt else ', kehilangan buah besar')
    if mat:   # tidak ada yang merugikan, pakai skak yang rajanya masih bisa lari
        for m in b.legal_moves:
            if m == benar or m.promotion or not b.gives_check(m): continue
            s = b.san(m); b.push(m); R_ = list(b.legal_moves)
            if R_ and not b.is_checkmate(): t = b.san(R_[0]); b.pop(); return s, t, 'Kalau %s, rajanya masih bisa lari dengan %s' % (s, t)
            b.pop()
    return None
def cetak():
    for j, D in (('CARA MAIN (cara=)', MAIN), ('PAPAN (papan=)', PAPAN_), ('CARA BERGERAK (gerak=)', GERAK_), ('NASIB YANG DIMAKAN (makan=)', MAKAN_), ('CARA PULANG KE AWAL (tutup=)', TUTUP_)): print('\n%s:' % j); [print('   %-8s %s' % q) for q in D.items()]
