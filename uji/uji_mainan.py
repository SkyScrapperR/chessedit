"""Delapan cara main: papan buatan mesin dibuktikan dari nol, lalu tiap cara main disusun jadi video untuk beberapa tempo. Jalan tanpa Blender, sekitar satu menit."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit')]
from concurrent.futures import ProcessPoolExecutor
from uji_susun import peta
import chess
from mesin import mainan as M, rancang as R, susun as S, pandu, ide as I, wujud as W, cocok
from mesin.catur import papan_dari, Partai
def bahan(cara, benih, J):
    """(langkah, asal, fen, kunci, main) untuk satu cara main."""
    if cara in M.BUATAN: q = M.buat(cara, benih); return q['langkah'], q['asal'], q['fen'], q['langkah'][q['kunci']], {k: q[k] for k in ('petak', 'bahaya', 'nyala') if k in q}, q.get('lawan')
    g = J[benih % len(J)]; L, _ = R.langkah_dari(g['langkah']); H = R.kisah(L, g['asal']); kn = L[H['kunci']]; asal, fen = g['asal'], None
    if cara == 'tebak' and H['kunci'] > 10: L, asal, fen, _ = M.tebak(L, asal)
    return L, asal, fen, kn, {}, None
def satu(q):
    cara, benih, bpm, lama = q; J = pandu.koleksi(); p = peta(bpm, lama); L, asal, fen, kn, mn, lw = bahan(cara, benih, J); K = I.kocok('x', benih*31+bpm, None, cara); main = dict(K['main'], **mn); H = R.kisah(L, asal, kn, fen); ac = I.acara(L, H, fen, cara); d = dict(dunia=I.acak(K), rupa=K['rupa'], tokoh=I.acak_tokoh(K), acara={i-1: ('kejadian', 'NOMOR %d' % i) for i, _ in ac}); gl = ''
    for bn in range(60):
        try: r = S.susun(p, L, asal, None, kn, fen, benih=bn, lawan=lw, ide=d, main=main)
        except ValueError as e: gl = str(e); continue
        gl = R.lolos(r, p)+S.periksa_catur(r['adegan'], L, r['detik'], r['lama'])[0]
        if not gl:
            s = R.tulis(r, 'x', 'x.mp3', bpm); compile(s, 'x', 'exec'); n = cocok.nilai(p, r['adegan'], r['detik'], r['puncak'])[0]; ada = {o.get('babak') for *_, o in r['adegan']}; ns = [q[0] for q in r['adegan']]
            if r['cara'] == 'tebak' and ('hitung' not in ns or 1 not in ada) or r['cara'] == 'andai' and 1 not in ada or r['cara'] == 'mundur' and (ns[0], ns[-1]) != ('buka_akhir', 'tutup_akhir'): return q, 'adegan khas cara main ini tidak ada', 0
            tampil = [o.get('besar') for *_, o in r['adegan'] if str(o.get('besar', '')).startswith('NOMOR')]
            if len(tampil) < min(3 if r['lama'] >= 55 else 2, len(ac)) or tampil != sorted(tampil, key=lambda q: int(q[6:])): return q, 'kata kejadian hilang atau tertukar urutannya: %s dari %s' % (tampil, [i for i, _ in ac]), 0
            nk = sum(len(' '.join(filter(None, (o.get('kecil'), o.get('besar')))).split()) for *_, o in r['adegan']); pd = min(z-a for _, a, z, _ in r['adegan'][1:3])
            if nk > 1.25*r['lama']: return q, 'kata di layar %d, terlalu banyak' % nk, 0
            if r['babak1']: Partai(fen=fen, langkah=r['babak1']['langkah'])   # jalan yang salah pun harus sah
            return q, None if pd >= 1.3 else 'adegan perkenalan cuma %.1f detik' % pd, n
    return q, gl, 0
if __name__ == '__main__':
    X = []; J = pandu.koleksi(); beda = set()
    for c in M.BUATAN:
        for b in range(10):
            q = M.buat(c, b); M.periksa(q); beda.add(tuple(q['langkah'])); assert q == M.buat(c, b), 'benih sama harus memberi papan sama'
            if c == 'labirin':   # dihitung ulang tanpa memakai mesinnya
                B = chess.Board(q['fen'][5:]); p = chess.parse_square(q['asal']); B.remove_piece_at(p); jaga = {chess.square_name(z) for z in range(64) if B.attackers(chess.BLACK, z) and not B.piece_at(z)}
                if jaga != set(q['bahaya']): X.append('petak bahaya %d tidak cocok' % b)
    print('%d papan buatan mesin sah, %d berbeda' % (10*len(M.BUATAN), len(beda))); X += [] if len(beda) >= 28 else ['papan buatan mesin kurang beragam']
    n = 0
    for g in J:
        L, _ = R.langkah_dari(g['langkah']); k = R.kisah(L, g['asal'])['kunci']; s = M.salah(L, k, None, g['asal'])
        if s: Partai(langkah=L[:k]+list(s[:2])); n += 1; assert s[0] != L[k]
    print('%d dari %d partai punya langkah salah yang bisa ditunjukkan' % (n, len(J)))
    Q = [(c, b, bpm, lama) for c in M.MAIN for b, bpm, lama in ((1, 127, 60), (5, 92, 60), (8, 150, 50))]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2)-1)) as E: H = list(E.map(satu, Q))
    X += ['%s %s' % (q, g) for q, g, _ in H if g]; N = [n for _, g, n in H if not g]; print('%d dari %d video tersusun, kecocokan dengan lagu %d sampai %d' % (len(N), len(H), min(N), max(N)))
    # tokoh: yang benar diterima, yang ngawur ditolak dengan petunjuk
    for t in ('payung #e04020 mata=2 kaki=2', 'telor belludru kepala=bulet telinga=runcing', 'robotku mata=1'): W.baca(t, {'robotku': 'kotak 0,0,0,1,1,1'})
    for t in ('mata=2', 'pesawat mata=2', 'telur hidung=3'):
        try: W.baca(t); X.append('tokoh ngawur diterima: '+t)
        except ValueError: pass
    [print('GAGAL:', x) for x in X]; print('SEMUA LULUS' if not X else '%d GAGAL' % len(X)); sys.exit(bool(X))
