"""Semua partai bawaan disusun untuk beberapa lagu, lalu diperiksa: langkah terlihat, potongan di ketukan, ujung menyambung. Juga mengukur keragaman dan menguji penjaganya.
python uji/uji_ide.py [bagian dari]   Jalan tanpa Blender, sekitar lima menit. uji_ide.py 1 4 hanya menguji seperempat pertama susunannya, supaya bisa dipecah."""
import sys, os, json, tempfile, random; D_ = tempfile.mkdtemp(); os.environ['CHESSEDIT_RIWAYAT'] = os.path.join(D_, 'riwayat.json')
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'); sys.path.insert(0, A)
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from mesin import sutradara as S, ide as I, beda as B, pandu, cocok, peristiwa as PE
def peta(bpm, lama, benih=1):
    rs = np.random.RandomState(benih); b = 60/bpm; n = int(lama/(4*b)); L = n*4*b; K = [round(i*b, 3) for i in range(4*n)]; e = np.clip(.45+.25*np.sin(np.arange(int(L*10))/60)+rs.randn(int(L*10))*.08, .05, 1); q = int(L*.7*10); e[q-14:q] = .08; e[q:q+80] = .95
    return dict(lama=round(L, 3), bpm=bpm, ketukan=K, birama=K[::4], hentakan=K[::2], energi=[round(float(v), 3) for v in e], putar=True)
def bahan(g, p, bn, nama='x', bahasa='en'):
    l = os.path.join(D_, 'l%d_%d.mp3' % (p['bpm'], round(p['lama']))); json.dump(p, open(l[:-4]+'.peta.json', 'w')); K = dict(lagu=l, partai=g, benih=bn, bahasa=bahasa); U = I.susunan(K); K['kocok'] = I.kocok(nama, U, g['langkah'].split(), g.get('fen'), bn); return K, U
def naskah(K, U, d):
    k = K['kocok']; P = K['partai']; Q = dict(papan=d['papan'], adegan=d['adegan'], kostum=d['kostum'], kata=d['kata'], cerita=d['cerita'], buka_gaya=k['buka_gaya'], tokoh=d['tokoh'], rupa=dict(buah=d['buah'], huruf=d['huruf'], gaya=k['gaya'], tokoh=d['tokoh'])); R = S.rinci(U, P['langkah'], P.get('fen'), Q, K['benih']); return R, S.tulis('uji', K['lagu'], 60., P, U, R, Q)
def satu(q):
    g, bpm, lama, bn = q; p = peta(bpm, lama); K, U = bahan(g, p, bn); d = I.acak(K, U); R, s = naskah(K, U, d); M = []; D = U['detik']; kt = np.array(p['ketukan']+[p['lama']])
    if abs(R[0][1]) > .01 or abs(R[-1][2]-p['lama']) > .05 or any(abs(x[2]-y[1]) > .02 for x, y in zip(R, R[1:])): M.append('ada celah')
    if any(min(abs(kt-r[1])) > .06 for r in R): M.append('potongan di luar ketukan')
    if max(r[2]-r[1] for r in R[:-1]) > 3.2: M.append('bidikan terlalu panjang')
    if min(np.diff(D)) < .15: M.append('langkah terlalu rapat %.2f' % min(np.diff(D)))
    if any(not any(r[0] == 'papan' and not r[3].get('mundur') and r[1]-.02 <= t < r[2]-.08 for r in R) for t in D): M.append('langkah tidak terlihat')
    if not R[-1][3].get('mundur'): M.append('ujungnya tidak memutar balik')
    if sum(bool(r[3].get('besar')) for r in R) < len(d['kata']): M.append('ada kata yang hilang')
    compile(s, 'x', 'exec'); n = cocok.nilai(p, R, D, U['puncak'])[0]; bg = sum(r[2]-r[1] for r in R if r[0] == 'papan')/p['lama']
    if n < 60: M.append('cocok lagu cuma %d' % n)
    if bg < .38: M.append('papan cuma %d persen' % (100*bg))
    return '%s bpm %d lama %d: %s' % (g['nama'], bpm, lama, M) if M else None, len(R), n, bg
if __name__ == '__main__':
    J = pandu.koleksi(); X = []
    from mesin.catur import Partai
    for g in J: Partai(fen=g.get('fen'), langkah=g['langkah'])
    print('%d partai bawaan, semua langkahnya sah' % len(J)); assert len({tuple(g['langkah'].split()) for g in J}) == len(J)
    Q = [(g, bpm, lama, i % 5) for i, g in enumerate(J) for bpm, lama in ((127, 60), (92, 60), (150, 52), (110, 76)) if len(g['langkah'].split()) < lama*.95]
    if len(sys.argv) > 2: Q = Q[int(sys.argv[1])-1::int(sys.argv[2])]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2)-1)) as E: H = list(E.map(satu, Q))
    X += [h[0] for h in H if h[0]]; ok = [h for h in H if not h[0]]; print('%d dari %d susunan lulus, %d sampai %d adegan, cocok lagu %d sampai %d, papan %d sampai %d persen' % (len(ok), len(H), min(h[1] for h in ok), max(h[1] for h in ok), min(h[2] for h in ok), max(h[2] for h in ok), 100*min(h[3] for h in ok), 100*max(h[3] for h in ok)))
    if len(sys.argv) > 2 and sys.argv[1] != '1': [print('GAGAL', x) for x in X]; print('SEMUA LULUS' if not X else '%d GAGAL' % len(X)); sys.exit(bool(X))
    # keragaman: 12 video berturut turut, lagu sama, tiap video diingat. Katanya diisi suku kata acak supaya yang diukur murni pilihan mesin
    p = peta(127, 60); rd = random.Random(5); SK = 'ka lo mi ru te sa no pe ga di wu fe bo ri tu la'.split(); w = lambda n: ''.join(rd.choice(SK) for _ in range(n)); L = []; dipakai = []
    def video(i, g=None):
        f = os.path.join(D_, 'v%d.py' % i); g = g or I.pilih_partai(J, 60., None, i, f); K, U = bahan(g, p, 100+i, f); I.simpan(f, K); d = I.acak(K, U); d['kata'] = {k: [w(2), w(3).upper()] for k in I.urutan_kata(d, U)}; open(f, 'w').write(naskah(K, U, d)[1]); return f, g['nama']
    for i in range(12): f, n = video(i); I.ingat(f); L.append((os.path.basename(f)[:-3], B.sidik(f))); dipakai.append(n)
    rt, mx = B.tabel(L); print('Partai yang dipakai: '+', '.join(dipakai)); X += [] if len(set(dipakai)) == 12 else ['partai terulang']; X += [] if rt < .30 and mx < .42 else ['video terlalu seragam: rata %.2f, tertinggi %.2f' % (rt, mx)]
    g = next(q for q in J if q['nama'] == 'opera'); a = video(50, g)[0]; I.ingat(a); b = video(51, g)[0]; v = B.banding(B.sidik(a), B.sidik(b))[0]; print('Partai sama, cerita beda: %d persen mirip' % (100*v)); X += [] if v < .5 else ['partai sama terlalu mirip']
    v = B.banding(B.sidik(a), B.sidik(a))[0]; X += [] if v > .97 else ['salinan tidak dikenali']
    # penjaga lembar ide
    K, U = bahan(g, p, 3); k = K['kocok']; EV = [str(e['ke']) for e in U['peristiwa']]; rg = ['lorong', 'salju', 'katedral', 'hujan', 'galeri', 'air', 'balairung']; kmr = ['dorong', 'geser', 'atas', 'putar', 'mundur', 'bahu', 'kaki']; ch = ['lilin', 'bulan', 'bara', 'emas']
    B0 = ['cerita: ratu putih mau pulang ke rumahnya, tapi pintunya dijaga orang asing, sampai ia menyerahkan dirinya di depan jendela', 'papan: biru lorong hitam', 'buah: marmer', 'huruf: ukir', 'tokoh: d1 merah', 'kostum: raja = mantel biru; ratu = gaun merah', 'buka: he locked / EVERY WINDOW', 'tanya: would you / OPEN IT?', 'sambung: so tonight / AGAIN']+['adegan %s: %s %s %s' % (n, rg[i], ch[i % 4], kmr[i]) for i, n in enumerate(EV)]+['kata %s: and %s / KNOCK %s' % (n, w(2), w(2).upper()) for n in EV]
    def uji(G=()): t = [next((y for x, y in G if q.startswith(x)), q) for q in B0]; return I.periksa(I.baca('\n'.join(t)), K, U)[0]
    M = uji(); X += ['lembar yang benar ditolak: %s' % M] if M else []
    for apa, G in (('cerita kosong', [('cerita', '# x')]), ('tanpa halangan', [('cerita', 'cerita: raja hitam mau tidur di rumahnya yang besar dan hangat sampai pagi datang menjemputnya lagi di sana')]), ('tokoh kosong', [('tokoh', 'tokoh: ')]), ('tokoh salah petak', [('tokoh', 'tokoh: h2 merah')]), ('cerita bukan tentang tokohnya', [('cerita', 'cerita: raja hitam mau tidur di rumahnya, tapi pintunya dijaga temannya sendiri, sampai tamu terakhir masuk lewat jendela')]), ('semua ruang tertutup', [('adegan '+n, 'adegan %s: %s %s %s' % (n, ('lorong', 'katedral', 'galeri', 'balairung')[i % 4], ch[i % 4], kmr[i])) for i, n in enumerate(EV)]), ('klise', [('buka', 'buka: / GAME OVER')]), ('kata kepanjangan', [('buka', 'buka: he / LOCKED EVERY SINGLE WINDOW')]), ('ruang tidak ada', [('papan', 'papan: biru pantai hitam')]), ('ruang sama berturut turut', [('adegan '+EV[1], 'adegan %s: lorong bulan geser' % EV[1])]), ('tanya tanpa tanda tanya', [('tanya', 'tanya: / OPEN IT')]), ('bukan buah catur', [('cerita', 'cerita: sebuah telur mau pulang ke sarangnya di pohon, tapi hujan turun terus, sampai ia menetas di jalan')]), ('kostum salah', [('kostum', 'kostum: raja = gaun merah; ratu = mantel biru')])):
        if not uji(G): X.append('penjaga lolos: '+apa)
    print('Penjaga lembar ide: 13 kesalahan dicoba'); [print('GAGAL', x) for x in X]; print('SEMUA LULUS' if not X else '%d GAGAL' % len(X)); sys.exit(bool(X))
