"""Mengukur apakah hasil skill beragam. Mesin mengarang dunia sendiri dari bahan acak, kata diisi pengganti yang sama rata, jadi yang diukur murni keragaman dari mesin.
python uji/uji_beda.py   Jalan tanpa Blender, sekitar satu menit."""
import sys, os, json, tempfile, random; d = tempfile.mkdtemp(); os.environ['CHESSEDIT_RIWAYAT'] = os.path.join(d, 'riwayat.json')
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit')]
from uji_susun import peta; from mesin import rancang as R, susun as S, pandu, ide as I, beda as B
SUKU = 'ka lo mi ru te sa no pe ga di wu fe bo ri tu la'.split()
def kata(rd): w = lambda n: ''.join(rd.choice(SUKU) for _ in range(n)); return {k: [(w(3), w(4).upper()+('?' if k == 'tanya' else '')) for _ in range(n)] for k, n in dict(buka=1, naik=6, tegang=1, balik=3, tanya=1).items()} | dict(sambung=[w(4)])
def satu(g, p, nama, simpan):
    """Satu video tanpa model: bahan acak, dunia acak, kata acak."""
    L, T = R.langkah_dari(g['langkah']); f = os.path.join(d, nama+'.py'); K = I.kocok(f); rd = random.Random(K['benih']); D = dict(dunia=I.acak(K), rupa=K['rupa'], tokoh=dict(ciri=K['ciri'], warna=K['warna']), kata=kata(rd))
    for bn in range(60):
        try: r = S.susun(p, L, g['asal'], T, benih=K['benih']+bn, hindari=pandu.hindari(f), ide=D)
        except ValueError as e:
            if 'susunan' in str(e): continue
            raise
        m = R.lolos(r, p)+S.periksa_catur(r['adegan'], L, r['detik'], r['lama'])[0]
        if not m: break
    else: raise SystemExit('GAGAL menyusun %s: %s' % (nama, m))
    s = R.tulis(r, nama, 'l.mp3', p['bpm']); compile(s, nama, 'exec'); open(f, 'w', encoding='utf-8').write(s)
    if simpan: I.ingat(f, g['nama'], [R.tanda_tangan(n, o) for n, _, _, o in r['adegan'] if n not in S.PAPAN])
    return nama, B.sidik(f)
if __name__ == '__main__':
    J = pandu.koleksi(); X = []; p = peta(127, 60)
    A = [satu(g, p, g['nama'], True) for g in J]; print('== %d partai berbeda, lagu yang sama' % len(A)); r1, t1 = B.tabel(A)
    C = [satu(J[0], p, 'ulang%d' % i, True) for i in range(6)]; print('\n== partai yang sama, dibuat 6 kali, lagu yang sama'); r2, t2 = B.tabel(C)
    print('\nBeda partai: rata rata %d%%, tertinggi %d%%. Partai sama: rata rata %d%%, tertinggi %d%%' % (100*r1, 100*t1, 100*r2, 100*t2))
    if r1 > .32: X.append('rata rata beda partai terlalu mirip')
    if r2 > .40 or t2 > .55: X.append('partai yang sama menghasilkan video yang terlalu mirip')
    # penjaga: salinan, klise, dan ide yang seragam harus ditolak
    f = os.path.join(d, 'salin.py'); open(f, 'w', encoding='utf-8').write(open(os.path.join(d, J[0]['nama']+'.py'), encoding='utf-8').read())
    if I.baru(f)[0] < .9: X.append('salinan tidak ketahuan')
    K = I.kocok('x.py'); b = K['benda']; dasar = lambda i, q: 'dunia %d: %s | #204060 #%s | %s %s' % (i, ('gurun', 'es', 'laut', 'awan')[i % 4], ('f0d0a0', '30a0c0', 'c05030', '80c060')[i % 4], q, ('spiral', 'hujan', 'ombak', 'kubah')[i % 4])
    isi = '\n'.join(['cerita: seorang penjaga lupa mengunci gudang dan semua isinya pulang sendiri']+[dasar(i, b[i]) for i in range(4)]+['buka: the shelf / KEPT COUNT']+['naik %d: jar %d / %s' % (i, i, q) for i, q in enumerate(('LEFT EARLY', 'TOOK STAIRS', 'WAVED', 'KEPT THE LID'), 1)]+['tegang: the bulb / BLINKED', 'balik 1: i locked / THE OUTSIDE', 'balik 2: they had / SPARE KEYS', 'tanya: who has / THE LABEL?', 'sambung: next morning'])
    M, _ = I.periksa(I.baca(isi), K, 'x.py')
    if M: X.append('ide yang baik ditolak: %s' % M)
    for apa, ganti in (('klise', isi.replace('KEPT COUNT', 'GAME OVER')), ('seragam', isi.replace('dunia 1: es', 'dunia 1: gurun').replace('dunia 2: laut', 'dunia 2: gurun').replace('dunia 3: awan', 'dunia 3: gurun')), ('bukan bahan acak', isi.replace(b[0], 'pion').replace(b[1], 'pion').replace(b[2], 'raja')), ('tanpa pembalik', isi.replace('balik 1', '# x').replace('balik 2', '# y'))):
        if not I.periksa(I.baca(ganti), K, 'x.py')[0]: X.append('%s lolos' % apa)
    [print('GAGAL:', x) for x in X]; print('SEMUA LULUS' if not X else '%d GAGAL' % len(X)); sys.exit(bool(X))
