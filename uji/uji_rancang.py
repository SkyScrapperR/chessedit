"""Uji perancang naskah tanpa render: beberapa partai, tempo, dan benih harus selalu menghasilkan film yang lolos pemeriksaan."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'))
import numpy as np
from mesin import rancang as R, suara, Film
def galat(f):
    try: f()
    except ValueError as e: return str(e)
    return ''
LASKER = '1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+!! 8. Rxg1 Bg4+'
OPERA = '1. e4 e5 2. Nf3 d6 3. d4 Bg4 4. dxe5 Bxf3 5. Qxf3 dxe5 6. Bc4 Nf6 7. Qb3 Qe7 8. Nc3 c6 9. Bg5 b5 10. Nxb5 cxb5 11. Bxb5+ Nbd7 12. O-O-O Rd8 13. Rxd7 Rxd7 14. Rd1 Qe6 15. Bxd7+ Nxd7 16. Qb8+ Nxb8 17. Rd8#'
KUDA = '1. e4 e5 2. Nf3 Nc6 3. Bc4 Nd4 4. Nxe5 Qg5 5. Nxf7 Qxg2 6. Rf1 Qxe4+ 7. Be2 Nf3# 0-1'
# pengikut tokoh
L, T = R.langkah_dari(LASKER); assert T == {13: '!!'} and len(L) == 16; k = R.kisah(L, 'd7'); assert (k['jadi'], k['gugur'], L[k['kunci']], k['skakkunci']) == ('n', 14, 'fxg1=N+', True)
L, _ = R.langkah_dari(OPERA); k = R.kisah(L, 'h1'); assert L[k['kunci']] == 'Rd8#' and k['mat'] and k['gerak'][0] == 26   # h1 baru bergerak di langkah 14, sesudah rokade ke sisi lain
k = R.kisah(L, 'a1'); assert L[k['gerak'][0]] == 'O-O-O' and k['gugur'] == 25; assert R.kisah(L, 'd1', 'Qb8')['ke'][0] == 'e8'
assert R.kisah(L, 'd1', 'Qb8')['penutup'] == dict(asal='h1', mat=True, raja='e8')   # ratu dikorbankan, benteng h1 yang memberi mat
L, _ = R.langkah_dari(KUDA); k = R.kisah(L, 'b8'); assert k['mat'] and L[k['kunci']] == 'Nf3#'
assert 'tidak sah' in galat(lambda: R.langkah_dari('1. e4 e5 2. Ke3')) and 'kosong' in galat(lambda: R.kisah(L, 'e4')) and 'tidak pernah bergerak' in galat(lambda: R.kisah(L, 'a7')) and 'bukan langkah tokohmu' in galat(lambda: R.kisah(L, 'b8', 'Qg5'))
def coba(p, L, asal, T, b, bh):
    try: r = R.rancang(p, L, asal, tanda=T, benih=b, bahasa=bh)
    except ValueError as e: assert 'susunan' in str(e), e; return None
    return None if R.lolos(r, p) else r
urut = set(); n = 0
for lama, bpm, q in ((24, 90, .6), (30, 150, .5), (40, 110, .6), (20, 174, .55)):
    p = suara.dengar(suara.musik(lama, bpm=bpm, ledakan=(lama*q,)).mean(1).astype('f4'))
    for pgn, asal in ((LASKER, 'd7'), (OPERA, 'd1'), (OPERA, 'h1'), (KUDA, 'b8')):
        for benih in range(3):
            L, T = R.langkah_dari(pgn); r = next(q for b in range(benih*50, benih*50+40) for q in [coba(p, L, asal, T, b, 'en' if benih else 'id')] if q); f = Film('x', r['lama'], lagu='x')
            for nama, a, z, o in r['adegan']:
                def fn(s): pass
                fn.__name__ = nama; f.bidikan(a, z)(fn)
                if 'pukul' in o: assert a-.01 <= o['pukul'] < z, (nama, a, z, o); f.kilat(o['pukul'], o.get('kuat', .5))
            M, _ = f.periksa(p); assert not M, (lama, bpm, asal, benih, M); d = r['detik']; assert len(d) == len(L) and all(x < y for x, y in zip(d, d[1:])); kk = next(q for q in r['adegan'] if q[0] == 'papan_kunci'); assert kk[1] <= d[r['kisah']['kunci']] < kk[2]
            compile(R.tulis(r, 'x', 'x.mp3', bpm), 'naskah', 'exec'); urut.add(tuple(q[0] for q in r['adegan'])); n += 1
assert len(urut) > n/3; print('LULUS: %d naskah, %d urutan berbeda' % (n, len(urut)))
# pilihan yang salah harus ditolak dengan jelas, bukan diam diam diabaikan
from mesin import adegan as D
f = Film('x', 4); f.tokoh = D.Tokoh('n'); assert 'tidak kenal' in galat(lambda: D.salju(f, 0, 2, warnanya='x')) and 'tidak punya cermin' in galat(lambda: D.pecah(f, 0, 2, balik=True)) and 'ciri' in galat(lambda: D.Tokoh('n', ciri='topi')); D.salju(f, 0, 2, balik=True)
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit', 'SKILL.md'), encoding='utf8').read(); assert all('`%s`' % n in s for n in D.DAFTAR), [n for n in D.DAFTAR if '`%s`' % n not in s]; print('SEMUA LULUS')
