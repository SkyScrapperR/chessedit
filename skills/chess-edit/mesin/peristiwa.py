"""peristiwa: membaca partai dan menemukan saat saat yang pantas jadi adegan. Jalan tanpa Blender.

Tiap peristiwa membawa jenisnya, kalimat biasa, dan buah buah yang BENAR BENAR berdiri di sekitarnya, lengkap dengan letaknya di papan.
Susunan panggung diambil dari situ, jadi partai yang berbeda menghasilkan adegan yang berbeda."""
import chess
from .catur import papan_dari
NILAI = {1: 1, 2: 3, 3: 3, 4: 5, 5: 9, 6: 99}; NM = {1: 'pion', 2: 'kuda', 3: 'gajah', 4: 'benteng', 5: 'ratu', 6: 'raja'}; W = {True: 'putih', False: 'hitam'}; HR = {1: 'p', 2: 'n', 3: 'b', 4: 'r', 5: 'q', 6: 'k'}
JENIS = dict(mat='raja tidak punya jalan keluar', mat_cekik='raja mati dikurung buahnya sendiri', korban='buah mahal sengaja diberikan', umpan='umpannya dimakan', garpu='satu buah mengancam dua sekaligus', skak_ganda='dua buah memberi skak bersamaan', skak='raja diserang', pin='satu buah tidak boleh bergerak karena melindungi yang di belakangnya', susup='satu buah masuk sendirian jauh ke wilayah lawan', promosi='pion berubah wujud', lari='raja terpaksa keluar dari bentengnya', rebut='buah mahal dimakan', diam='langkah tenang yang mengubah segalanya', tukar='satu buah dimakan', rokade='raja bersembunyi di balik benteng')
BOBOT = dict(mat=9, mat_cekik=10, korban=8, umpan=6, garpu=5, skak_ganda=7, skak=2.2, pin=3, susup=4.5, promosi=8, lari=3.5, rebut=4, diam=.5, tukar=1., rokade=1.5)
def _rugi(b, z):
    """Nilai yang bisa hilang di petak z kalau lawan memakannya dengan buah termurah, dikurangi balasannya."""
    p = b.piece_at(z)
    if not p or p.piece_type == 6 or p.color == b.turn: return 0
    L = [m for m in b.legal_moves if m.to_square == z]
    if not L: return 0
    m = min(L, key=lambda q: NILAI[b.piece_at(q.from_square).piece_type]); v = NILAI[p.piece_type]; a = NILAI[b.piece_at(m.from_square).piece_type]; b.push(m); bl = any(q.to_square == z for q in b.legal_moves); b.pop(); return v-(a if bl and a < 99 else 0)
def jejak(langkah, petak, fen=None):
    """Letak satu buah sesudah tiap langkah: daftar petak, None sesudah ia dimakan. Isi pertama letak awalnya."""
    b = papan_dari(fen); q = chess.parse_square(petak); O = [petak]
    for s in (langkah.split() if isinstance(langkah, str) else langkah):
        m = b.parse_san(s)
        if q is not None:
            if m.from_square == q: q = m.to_square
            elif m.to_square == q or b.is_en_passant(m) and chess.square(chess.square_file(m.to_square), chess.square_rank(m.from_square)) == q: q = None
            elif b.is_castling(m) and b.piece_at(q).piece_type == 4 and chess.square_rank(q) == chess.square_rank(m.to_square) and (chess.square_file(q) == 7) == (chess.square_file(m.to_square) == 6): q = chess.square(5 if chess.square_file(m.to_square) == 6 else 3, chess.square_rank(q))
        b.push(m); O.append(None if q is None else chess.square_name(q))
    return O
def potret(E, langkah, petak, fen=None):
    """Peristiwa E dilihat dari satu buah lain: ia berdiri sendiri di petaknya sesudah langkah itu, dikelilingi tetangganya yang sungguhan."""
    b = papan_dari(fen); [b.push_san(s) for s in (langkah.split() if isinstance(langkah, str) else langkah)[:E['ke']]]; q = chess.parse_square(petak); p = b.piece_at(q)
    if p is None: return None
    dekat = sorted((x for x in b.piece_map() if x != q), key=lambda x: (chess.square_distance(x, q), x))[:7]
    return dict(E, jenis='diam', pelaku=(HR[p.piece_type], p.color, petak), korban=None, pemakan=None, beri=[], sasaran=[], pemeran=[(HR[b.piece_at(x).piece_type], b.piece_at(x).color, chess.square_name(x)) for x in dekat], potret=True)
def tokoh_utama(langkah, fen=None):
    """Calon tokoh utama, terkuat dulu: [(petak awal, buah, putih, alasan)]. Yang banyak terlibat di kejadian penting dan paling lama hidup."""
    L = langkah.split() if isinstance(langkah, str) else list(langkah); b = papan_dari(fen); R = baca(L, fen); nil = []; aw = {q: b.piece_at(q) for q in b.piece_map()}
    for q, p in aw.items():
        J = jejak(L, chess.square_name(q), fen); n = 0.; al = []; g = 0
        for e, (x, y) in zip(R, zip(J, J[1:])):
            if x and y != x: g += 1; n += e['bobot'] if y else .8*e['bobot']; al.append((e['bobot'], ('langkah %d: ' % e['ke'])+(e['kalimat'].split('. Artinya')[0] if y else 'dimakan')))
            elif y and any(y == s for _, s in e['beri']): n += .7*e['bobot']; al.append((e['bobot']*.7, 'langkah %d: ditinggal untuk dimakan' % e['ke']))
        if g >= 1 or al: nil.append((n+.5*g-(3. if p.piece_type == 1 and g < 3 else 0)-(1.5 if g < 2 else 0), chess.square_name(q), HR[p.piece_type], p.color, '; '.join(t for _, t in sorted(al, key=lambda v: -v[0])[:2])))
    return [q[1:] for q in sorted(nil, key=lambda q: -q[0])[:4]]
def baca(langkah, fen=None):
    """[dict(ke, san, jenis, bobot, kalimat, pelaku, korban, raja, pemeran=[(buah, putih, petak)])], satu untuk tiap langkah yang berarti."""
    L = langkah.split() if isinstance(langkah, str) else list(langkah); b = papan_dari(fen); R = []; beri = {}; akhir = papan_dari(fen)
    for s in L: akhir.push_san(s)
    menang = None if not akhir.is_checkmate() else (not akhir.turn)
    for i, s in enumerate(L):
        m = b.parse_san(s); a, z = m.from_square, m.to_square; p = b.piece_at(a); x = b.piece_at(z); no = i+1; w = p.color; rk = b.is_castling(m); b.push(m); J = []; kg = b.king(not w); c = b.checkers(); jl = b.is_checkmate()
        if jl: J.append('mat_cekik' if p.piece_type == 2 and all(b.piece_at(q) and b.piece_at(q).color == b.turn for q in chess.SquareSet(chess.BB_KING_ATTACKS[kg])) else 'mat')
        elif len(c) > 1: J.append('skak_ganda')
        elif c: J.append('skak')
        if m.promotion: J.append('promosi')
        gt = [q for q in b.pieces(chess.QUEEN, w) | b.pieces(chess.ROOK, w) if not jl and _rugi(b, q) >= 5]; r0 = _rugi(b, z) if not jl else 0
        if not jl and i+1 < len(L) and (r0-(NILAI[x.piece_type] if x else 0) >= 3 or gt) and (menang is None or w == menang): J.append('korban'); beri = {q: i for q in gt+[z]}
        if x and beri.get(z) == i-1: J.append('umpan')
        if x and x.piece_type >= 4 and NILAI[p.piece_type] < 9: J.append('rebut')
        sr = [q for q in b.attacks(z) if b.piece_at(q) and b.piece_at(q).color != w and (NILAI[b.piece_at(q).piece_type] > NILAI[p.piece_type] or b.piece_at(q).piece_type == 6)]
        if len(sr) > 1 and not jl: J.append('garpu')
        if p.piece_type in (3, 4, 5) and not jl:
            for q in chess.SQUARES:
                y = b.piece_at(q)
                if y and y.color != w and y.piece_type not in (1, 6) and q in b.attacks(z) and b.is_pinned(not w, q) and z in chess.SquareSet(b.pin(not w, q)): J.append('pin'); break
        d = chess.square_rank(z) if w else 7-chess.square_rank(z)
        if d >= 5 and p.piece_type in (4, 5) and not jl: J.append('susup')
        if p.piece_type == 6 and not rk: J.append('lari')
        if rk: J.append('rokade')
        J = J or ['tukar' if x else 'diam']; J.sort(key=lambda q: -BOBOT[q]); j = J[0]; near = sorted((q for q in b.piece_map() if q != z), key=lambda q: (chess.square_distance(q, z)-(.6 if NILAI[b.piece_at(q).piece_type] > 1 else 0), q))[:7]
        mk = None   # siapa yang memakan persembahannya: langkah berikutnya, atau penyerang termahal
        if i+1 < len(L) and 'korban' in J:
            y = b.parse_san(L[i+1]); T_ = gt+[z]
            if y.to_square in T_: mk = (y.from_square, y.to_square)
            else: mk = next(((q, g) for g in T_ for q in sorted(b.attackers(not w, g), key=lambda q: -NILAI[b.piece_at(q).piece_type]) if b.piece_at(q).piece_type != 6), None)
        t = '%s %s %s' % (NM[p.piece_type], W[w], 'memakan %s %s di %s' % (NM[x.piece_type], W[not w], chess.square_name(z)) if x else 'ke '+chess.square_name(z)) if not rk else 'raja %s rokade' % W[w]
        R.append(dict(ke=no, san=s, jenis=j, semua=J, bobot=sum(BOBOT[q]*(.35 if k else 1) for k, q in enumerate(J))+(.6 if menang is not None and w == menang else 0), kalimat='%s. Artinya: %s' % (t, JENIS[j]), pelaku=(HR[p.piece_type], w, chess.square_name(z)), dari=chess.square_name(a), korban=(HR[x.piece_type], not w) if x else None, raja=(chess.square_name(kg)), pemakan=(HR[b.piece_at(mk[0]).piece_type], chess.square_name(mk[0]), chess.square_name(mk[1])) if mk else None, beri=[(HR[b.piece_at(q).piece_type], chess.square_name(q)) for q in gt], pemeran=[(HR[b.piece_at(q).piece_type], b.piece_at(q).color, chess.square_name(q)) for q in near], sasaran=[(HR[b.piece_at(q).piece_type], chess.square_name(q)) for q in sr]))
    return R
def pilih(R, n=5):
    """n peristiwa terkuat, tidak berdempetan, selalu termasuk yang terakhir. Celah yang panjang diisi kejadian terbaik di tengahnya, supaya ceritanya tidak hilang."""
    K = [R[-1]]; N = len(R); jauh = max(8, 1.75*N/max(3, n))
    def celah(): S = sorted([0]+[q['ke'] for q in K]); return max(zip(S, S[1:]), key=lambda q: q[1]-q[0])
    for e in sorted(R[:-1], key=lambda q: -q['bobot']):
        if len(K) >= n-1-(n > 6): break
        if all(abs(e['ke']-q['ke']) > 1 for q in K) or (e['bobot'] > 7 and all(e['ke'] != q['ke'] for q in K)): K.append(e)
    while len(K) < n:
        a, b = celah(); C = [e for e in R[:-1] if a+2 <= e['ke'] <= b-2]
        if b-a > jauh and C: K.append(max(C, key=lambda e: e['bobot']+(1.6 if e['korban'] else 0)+NILAI[{v: k for k, v in HR.items()}[e['pelaku'][0]]]*.05-2.2*abs((e['ke']-a)/(b-a)-.5))); continue
        C = [e for e in R[:-1] if e['jenis'] != 'diam' and all(abs(e['ke']-q['ke']) > 1 for q in K)]
        if not C: break
        K.append(max(C, key=lambda e: e['bobot']))
    return sorted(K, key=lambda q: q['ke'])
