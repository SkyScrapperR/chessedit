"""Semua partai koleksi disusun untuk beberapa tempo dan panjang lagu: semua langkah terlihat, potongan di ketukan, ujung menyambung. Jalan tanpa Blender."""
import sys, os, json; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'))
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from mesin import rancang as R, susun as S, pandu, cerita as C, ide as I
def peta(bpm, lama, benih=1):
    rs = np.random.RandomState(benih); b = 60/bpm; n = int(lama/(4*b)); L = n*4*b; K = [round(i*b, 3) for i in range(4*n)]; e = np.clip(.45+.25*np.sin(np.arange(int(L*10))/60)+rs.randn(int(L*10))*.08, .05, 1); q = int(L*6.6); e[q-14:q] = .08; e[q:q+80] = .95
    return dict(lama=round(L, 3), bpm=bpm, ketukan=K, birama=K[::4], hentakan=K[::2], energi=[round(float(v), 3) for v in e], ledakan=L*.66, putar=True)
def satu(q):
    g, bpm, lama, bh, ac = q; p = peta(bpm, lama); L, T = R.langkah_dari(g['langkah']); gl = ''; K = I.kocok('x', len(g['nama'])*7+bpm+lama); d = dict(dunia=I.acak(K), rupa=K['rupa'], tokoh=dict(ciri=K['ciri'], warna=K['warna'])) if ac else None
    for bn in range(30):
        try: r = S.susun(p, L, g['asal'], T, benih=bn, bahasa=bh, ide=d)
        except ValueError as e: gl = str(e); continue
        m = R.lolos(r, p); c, bg = S.periksa_catur(r['adegan'], L, r['detik'], r['lama']); pj = [o['besar'] for *_, o in r['adegan'] if len(o.get('besar', '')) > 14]; gl = m+c+pj
        if not gl: return None, len(r['adegan']), bg, bn
    return '%s bpm %s lama %s %s %s: %s' % (g['nama'], bpm, lama, bh, 'dunia sendiri' if ac else 'cadangan', gl), 0, 0, bn
if __name__ == '__main__':
    J = pandu.koleksi(); Q = [(g, bpm, lama, bh, ac) for g in J for bpm, lama, bh in ((127, 60, 'en'), (92, 60, 'id'), (150, 48, 'en'), (110, 78, 'id')) for ac in (False, True)]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2)-1)) as E: H = list(E.map(satu, Q))
    X = [h[0] for h in H if h[0]]; [print('GAGAL', x) for x in X]; ok = [h for h in H if not h[0]]; print('%d dari %d susunan lulus, %d sampai %d adegan, papan %d sampai %d persen, benih terjauh %d' % (len(ok), len(H), min(h[1] for h in ok), max(h[1] for h in ok), 100*min(h[2] for h in ok), 100*max(h[2] for h in ok), max(h[3] for h in ok)))
    for k, v in C.ALUR.items():
        for b, d in v.items():
            for n, t in d.items():
                for kc, bs in (C._(t.replace('NAMA', 'KNIGHT' if b == 'en' else 'BENTENG')) if n != 'sambung' else []):
                    if bs and len(bs) > 15: X.append(bs); print('GAGAL kata terlalu panjang:', k, b, bs)
    print('SEMUA LULUS' if not X else '%d GAGAL' % len(X)); sys.exit(bool(X))
