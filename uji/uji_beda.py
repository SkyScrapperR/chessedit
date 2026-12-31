"""Mengukur apakah hasil skill beragam. Mesin mengarang dunia dan tokoh dari bahan acak, kata diisi pengganti yang sama rata, jadi yang diukur murni keragaman dari mesin.
python uji/uji_beda.py   Jalan tanpa Blender, sekitar setengah menit."""
import sys, os, tempfile, random; d = tempfile.mkdtemp(); os.environ['CHESSEDIT_RIWAYAT'] = os.path.join(d, 'riwayat.json')
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit')]
from uji_susun import peta; from uji_mainan import bahan; from mesin import rancang as R, susun as S, pandu, ide as I, beda as B, mainan as M, kosakata as KO
badan = lambda s: next((w for w in s['tokoh'][0] if w in KO.APA), '')
SUKU = 'ka lo mi ru te sa no pe ga di wu fe bo ri tu la'.split()
def kata(rd): w = lambda n: ''.join(rd.choice(SUKU) for _ in range(n)); return {k: [(w(3), w(4).upper()+('?' if k == 'tanya' else '')) for _ in range(n)] for k, n in dict(buka=1, naik=6, tegang=1, balik=3, tanya=1, puncak=1, salah=1, tebak=1).items()} | dict(sambung=[w(4)])
def satu(i, p, nama, g=None):
    """Satu video tanpa model: bahan acak, dunia acak, tokoh acak, kata acak. g = partai yang dipaksa sama."""
    f = os.path.join(d, nama+'.py'); J = pandu.koleksi(); K = I.kocok(f, hindar=M.BUATAN*9 if g is not None else ()); rd = random.Random(K['benih']); L, asal, fen, kn, mn, lw = bahan(K['main']['cara'], g if g is not None else i if K['main']['cara'] not in M.BUATAN else K['benih'], J); D = dict(dunia=I.acak(K), rupa=K['rupa'], tokoh=I.acak_tokoh(K), kata=kata(rd)); m = ''
    for bn in range(60):
        try: r = S.susun(p, L, asal, None, kn, fen, benih=K['benih']+bn, lawan=lw, hindari=pandu.hindari(f), ide=D, main=dict(K['main'], **mn))
        except ValueError as e: m = str(e); continue
        m = R.lolos(r, p)+S.periksa_catur(r['adegan'], L, r['detik'], r['lama'])[0]
        if not m: break
    else: raise SystemExit('GAGAL menyusun %s: %s' % (nama, m))
    open(f, 'w', encoding='utf-8').write(R.tulis(r, nama, 'l.mp3', p['bpm'])); I.ingat(f, nama, [R.tanda_tangan(n, o) for n, _, _, o in r['adegan'] if n not in S.PAPAN]); return '%s %s' % (nama, K['main']['cara']), B.sidik(f)
CERITA = 'sebuah sendok kecil mau pulang ke laci dapur, tapi panci dan cangkir menjaga lantainya, sampai ternyata lacinya sudah dipindah ke rumah tetangga'
def lembar(b): return """lagu: pelan dan berbayang, lalu di hentakan terbesar laci itu terbuka dan ternyata kosong
calon 1: %s
calon 2: seutas benang mau menjahit awan yang sobek, tapi jarumnya takut ketinggian, sampai hujan turun lewat lubangnya sendiri
calon 3: jam dinding mau tidur semalam saja, tapi semua orang di rumah menatapnya, sampai baterainya dicuri tikus
pilih: 1 karena semua orang pernah salah alamat, dua yang lain cuma lucu tanpa ada yang hilang
tokoh: %s #e0a040 mata=2 kaki=2 ekor=kipas
nama: SENDO
musuh: %s #402030 mata=1 kaki=4
main: papan=ubin
dunia 1: gurun | #204060 #f0d0a0 | %s spiral + %s dinding
dunia 2: es | #204060 #30a0c0 | %s hujan
dunia 3: laut | #204060 #c05030 | %s ombak
dunia 4: awan | #204060 #80c060 | %s kubah
kenal: this is / SENDO
mau: he only wants / HIS DRAWER
halang: every red tile / RINGS A BELL
langkah 2: past the / SLEEPING POT
langkah 4: do not touch / THE LID
tegang: the cup / OPENED ONE EYE
puncak: the drawer is / EMPTY
nasib: hadap
balik 1: they moved / NEXT DOOR
balik 2: the cup came / ALONG TOO
tanya: who else got / LEFT BEHIND?
sambung: and by sunrise""" % (CERITA.replace('panci', b[0]).replace('cangkir', b[1]), b[2], b[3], b[0], b[1], b[1], b[0], b[1])
if __name__ == '__main__':
    X = []; p = peta(127, 60)
    A = [satu(i, p, 'video%02d' % i) for i in range(12)]; print('== 12 video berturut turut, lagu yang sama'); r1, t1 = B.tabel(A); n = len({q[0].split()[1] for q in A})
    C = [satu(i, p, 'ulang%d' % i, 0) for i in range(6)]; print('\n== partai yang dipaksa sama, dibuat 6 kali, lagu yang sama'); r2, t2 = B.tabel(C)
    print('\nVideo berturut turut: rata rata %d%%, tertinggi %d%%, %d cara main. Partai dipaksa sama: rata rata %d%%, tertinggi %d%%' % (100*r1, 100*t1, n, 100*r2, 100*t2))
    if r1 > .32 or t1 > .45: X.append('video berturut turut terlalu mirip')
    if n < 8: X.append('12 video cuma memakai %d cara main' % n)
    if len({badan(s) for _, s in A}) < 10: X.append('tokohnya sering berulang')
    if r2 > .40 or t2 > .55: X.append('partai yang sama menghasilkan video yang terlalu mirip')
    # penjaga: salinan, klise, ide seragam, dan ide lemah harus ditolak
    f = os.path.join(d, 'salin.py'); open(f, 'w', encoding='utf-8').write(open(os.path.join(d, 'video00.py'), encoding='utf-8').read())
    if I.baru(f)[0] < .9: X.append('salinan tidak ketahuan')
    K = I.kocok('x.py', cara='labirin'); K['acara'] = [(2, 'a'), (4, 'b'), (6, 'c')]; b = [q for q in K['badan'][:-2]+K['benda'] if q not in {badan(s) for _, s in A+C}][:2]; b = K['benda'][:2]+(b+K['badan'])[:2]; isi = lembar(b); T = lambda q: I.periksa(I.baca(q), K, 'x.py')[0]
    if T(isi): X.append('ide yang baik ditolak: %s' % T(isi))
    dn = [q for q in isi.splitlines() if q.startswith('dunia')]
    for apa, ganti in (('klise', isi.replace('RINGS A BELL', 'GAME OVER')), ('seragam', isi.replace('| #204060 #30a0c0', '|').replace('es |', 'gurun |').replace('laut |', 'gurun |').replace('awan |', 'gurun |')), ('tanpa pembalik', isi.replace('balik 1', '# x').replace('balik 2', '# y')), ('cuma satu calon', isi.replace('calon 2', '# x').replace('calon 3', '# y')), ('tokoh masih buah catur', isi.replace('tokoh: %s #e0a040 mata=2 kaki=2 ekor=kipas' % b[2], 'tokoh: kuda #e0a040')), ('ide lemah tanpa halangan', isi.replace(CERITA.replace('panci', b[0]).replace('cangkir', b[1]), 'sebuah tokoh berjuang dengan penuh semangat dan kekuatan untuk meraih mimpi besarnya di dunia ini')), ('tidak nyambung dengan lagu', isi.replace('pelan dan berbayang, lalu di hentakan terbesar laci itu terbuka dan ternyata kosong', 'lagunya enak sekali dan cocok untuk video'))):
        if ganti == isi: X.append('uji %s tidak mengubah apa pun' % apa)
        elif not T(ganti): X.append('%s lolos' % apa)
    [print('GAGAL:', x) for x in X]; print('SEMUA LULUS' if not X else '%d GAGAL' % len(X)); sys.exit(bool(X))
