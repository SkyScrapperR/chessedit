"""Kebenaran catur. Semua posisi dan langkah lewat sini, jadi video tidak bisa menampilkan langkah yang tidak sah."""
import io
import chess, chess.pgn

class PapanSatu(chess.Board):
    """Permainan satu buah: hanya satu sisi yang berjalan, sisi lain diam. Aturan gerak tiap buah tetap aturan catur."""
    def push(b, m): super().push(m); b.turn = not b.turn
def papan_dari(fen=None):
    """FEN biasa, kosong untuk susunan awal, atau 'satu:FEN' untuk permainan satu buah."""
    return PapanSatu(fen[5:]) if fen and fen.startswith('satu:') else chess.Board(fen) if fen else chess.Board()

class Partai:
    """Partai(pgn='1. e4 e5 ...') atau Partai(fen='...', langkah='Qb8+ Nxb8 Rd8#'). mulai/akhir memotong nomor setengah langkah."""
    def __init__(s, pgn=None, fen=None, langkah=None, mulai=0, akhir=None):
        if pgn is not None:
            g = chess.pgn.read_game(io.StringIO(pgn))
            if g is None or g.errors: raise ValueError('PGN tidak sah: %s' % (g.errors if g else 'kosong'))
            b = g.board(); mv = list(g.mainline_moves())
            for q in mv[:mulai]: b.push(q)
            mv = mv[mulai:akhir]
        else:
            b = papan_dari(fen); x = b.copy(); mv = []
            if not isinstance(b, PapanSatu) and not b.is_valid(): raise ValueError('Posisi tidak sah: %s' % b.status())
            for q in (langkah.replace('.', '. ').split() if isinstance(langkah, str) else langkah or []):
                if q.rstrip('.').isdigit(): continue
                try: v = x.parse_san(q.rstrip('!?'))
                except ValueError as e: raise ValueError('Langkah "%s" tidak sah di posisi %s (%s)' % (q, x.fen(), e))
                mv.append(v); x.push(v)
        s.awal = b.copy(stack=False); s.papan = [b.copy(stack=False)]; s.langkah = []
        s.buah = {}; letak = {}; hit = {}
        for sq, p in b.piece_map().items():
            k = p.symbol(); hit[k] = hit.get(k, 0)+1; i = '%s%s' % (k, chess.square_name(sq)); s.buah[i] = dict(jenis=k.lower(), putih=p.color, asal=chess.square_name(sq)); letak[chess.square_name(sq)] = i
        s.letak = [dict((v, k) for k, v in letak.items())]
        for m in mv:
            san = b.san(m); d, k = chess.square_name(m.from_square), chess.square_name(m.to_square); mk = None; ps = None
            if b.is_en_passant(m): ps = k[0]+d[1]
            elif b.is_capture(m): ps = k
            if ps: mk = letak.pop(ps)
            i = letak.pop(d); letak[k] = i; rk = None
            if b.is_castling(m):
                r = d[1]; a, z = (('h', 'f') if k[0] == 'g' else ('a', 'd')); ri = letak.pop(a+r); letak[z+r] = ri; rk = dict(id=ri, dari=a+r, ke=z+r)
            putih = b.turn; b.push(m)
            s.langkah.append(dict(san=san, dari=d, ke=k, id=i, makan=mk, petak_makan=ps, promosi=chess.piece_symbol(m.promotion) if m.promotion else None, rokade=rk, putih=putih, skak=b.is_check(), mat=b.is_checkmate(), remis=b.is_stalemate(), jalur=jalur(d, k)))
            s.papan.append(b.copy(stack=False)); s.letak.append(dict((v, q) for q, v in letak.items()))
    def cari(s, petak, n=0):
        """id buah yang berdiri di petak sebelum langkah ke n."""
        for i, q in s.letak[n].items():
            if q == petak: return i
        raise KeyError('Petak %s kosong sebelum langkah %d' % (petak, n))
    def raja(s, putih, n=0): return s.letak[n][next(i for i, b in s.buah.items() if b['jenis'] == 'k' and b['putih'] == putih)]
    def penyerang(s, petak, putih, n=0): return [chess.square_name(q) for q in s.papan[n].attackers(putih, chess.parse_square(petak))]
    def mat_dalam(s, n, ke=0):
        """Benar kalau pihak yang jalan bisa memaksa mat dalam n langkah. Mengembalikan daftar langkah pertama yang memaksa."""
        b = s.papan[ke].copy()
        def paksa(b, n):
            r = []
            for m in list(b.legal_moves):
                b.push(m); ok = b.is_checkmate() or (n > 1 and not b.is_game_over() and all(balas(b, q, n-1) for q in list(b.legal_moves))); b.pop()
                if ok: r.append(m)
                if ok and n < N: return r
            return r
        def balas(b, q, n): b.push(q); ok = bool(paksa(b, n)); b.pop(); return ok
        N = n; return [b.san(m) for m in paksa(b, n)]
    def laporan(s):
        if isinstance(s.awal, PapanSatu): return 'Permainan satu buah: %d langkah, semuanya sah menurut cara jalan buahnya.' % len(s.langkah)
        o = ['Posisi awal: '+s.awal.fen(), 'Giliran: '+('putih' if s.awal.turn else 'hitam')]
        for l in s.langkah: o.append('  %s %s: %s ke %s%s%s%s' % ('putih' if l['putih'] else 'hitam', l['san'], l['dari'], l['ke'], ', makan di '+l['petak_makan'] if l['makan'] else '', ', skak' if l['skak'] and not l['mat'] else '', ', MAT' if l['mat'] else ''))
        for n in (1, 2, 3):
            if n == 3 and s.awal.legal_moves.count() > 24: o.append('Mat dalam 3 tidak dihitung (terlalu banyak cabang).'); break
            r = s.mat_dalam(n)
            if r: o.append('TERBUKTI: %s mat dalam %d, langkah pertama: %s%s' % ('putih' if s.awal.turn else 'hitam', n, ', '.join(r), '' if len(r) == 1 else '  (LEBIH DARI SATU jawaban, jangan jadikan teka-teki)')); break
        else: o.append('Tidak ada mat paksa sampai 2 langkah. Jangan menulis "mat dalam 1/2".')
        return '\n'.join(o)

def jalur(d, k):
    """Petak yang dilewati, termasuk awal dan akhir. Kuda: hanya awal dan akhir."""
    a, b, c, e = ord(d[0]), int(d[1]), ord(k[0]), int(k[1]); dx, dy = c-a, e-b; n = max(abs(dx), abs(dy))
    if dx and dy and abs(dx) != abs(dy): return [d, k]
    return [chr(a+dx//n*i)+str(b+dy//n*i) for i in range(n+1)]
