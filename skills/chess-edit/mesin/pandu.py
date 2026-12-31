"""pandu: membuat skill ini bisa dijalankan model apa pun. 'lanjut' selalu mencetak SATU perintah berikutnya,
'kata' mengganti kata tanpa menyunting kode, 'lihat' menilai gambar dengan angka, 'mata' menguji apakah model bisa membaca gambar."""
import os, sys, json, ast, re, hashlib, random, glob
DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _baca(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return d
def _tulis(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
KEMAMPUAN = os.path.join(DIR, 'kerja', 'kemampuan.json')
def riwayat():
    from . import ide; return _baca(ide.riwayat(), [])
def cap(naskah): return hashlib.sha1(open(naskah, 'rb').read()).hexdigest()[:12]
def catat(naskah, kerja, apa, nilai=True): p = os.path.join(kerja, 'jalan.json'); d = _baca(p, {}); d[apa] = cap(naskah) if nilai is True else nilai; _tulis(p, d)
def sudah(naskah, kerja, apa): return _baca(os.path.join(kerja, 'jalan.json'), {}).get(apa) == cap(naskah)

# ---------- riwayat: supaya video berikutnya tidak mengulang ----------
def hindari(naskah=None):
    n = os.path.basename(naskah) if naskah else None; return [tuple(q) if isinstance(q, list) else q for r in riwayat()[-4:] if os.path.basename(r['naskah']) != n for q in r.get('adegan', [])]
def ingat(naskah, ttd, partai=None):
    from . import ide; ide.ingat(naskah, partai, [q for q in ttd if q not in ('papan_atas', 'papan_dekat', 'papan_kunci', 'laga', 'kurungan', 'putar', 'rebah', 'hitung', 'buka_akhir', 'tutup_akhir')])

# ---------- kata ----------
def bentuk_di(naskah):
    for n in ast.parse(open(naskah, encoding='utf-8').read()).body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Attribute) and n.targets[0].attr == 'bentuk': return ast.literal_eval(n.value)
    return {}
def adegan_di(naskah):
    """[(nomor baris, nama adegan, dari, sampai, dict pilihan)] dari baris D.xxx(film, ...) di naskah."""
    s = open(naskah, encoding='utf-8').read(); R = []
    for n in ast.parse(s).body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) and getattr(n.value.func.value, 'id', '') == 'D':
            c = n.value
            try: R.append((n.lineno, n.end_lineno, c.func.attr, ast.literal_eval(c.args[1]), ast.literal_eval(c.args[2]), {k.arg: ast.literal_eval(k.value) for k in c.keywords}))
            except (ValueError, IndexError): continue
    return R
def bawaan():
    from . import rancang as R, motif as M, cerita as C; B = {q for L in list(R.KATA.values())+[m[2] for m in M.MOTIF.values()] for a, b, c, d in L for q in ((a, b), (c, d))} | {q for v in C.ALUR.values() for w in v.values() for n, t in w.items() if n != 'sambung' for q in C._(t)}; N = {n for q in R.NAMA.values() for n in q}; return B, N
def pengisi(naskah):
    """Nomor adegan yang katanya masih kata bawaan."""
    B, N = bawaan(); O = []
    for i, (_, _, n, _, _, o) in enumerate(adegan_di(naskah)):
        k, b = o.get('kecil'), o.get('besar')
        if n in ('papan_kunci', 'laga') or not b: continue
        if any((k or None) == x and (b == y or ('NAMA' in y and any(b == y.replace('NAMA', w) for w in N)) or ('BAYANG' in y and b.rstrip('?') in N)) for x, y in B): O.append(i+1)
    return O
def daftar_kata(naskah):
    B = pengisi(naskah)
    for i, (_, _, n, a, z, o) in enumerate(adegan_di(naskah)): print('%3d. %5.2f sampai %5.2f  %-12s kecil=%-18r besar=%-16r%s' % (i+1, a, z, n, o.get('kecil', ''), o.get('besar', ''), '  <- masih kata bawaan' if i+1 in B else ''))
def ubah(naskah, nomor, _adegan=None, **baru):
    """Mengubah pilihan satu adegan. Nilai '' menghapus pilihannya."""
    A = adegan_di(naskah)
    if not 1 <= nomor <= len(A): raise ValueError('Nomor adegan 1 sampai %d' % len(A))
    l0, l1, n, a, z, o = A[nomor-1]; o = dict(o); n = _adegan or n
    for k, v in baru.items():
        if v == '': o.pop(k, None)
        elif v is not None: o[k] = v
    if n == 'dunia':
        from . import adegan, gagasan as G, kosakata as KO
        for k, D_ in dict(tempat=G.TEMPAT, aksi=G.AKSI, kamera=G.KAMERA).items():
            if k in o: G._cek(k, o[k], D_)
        if 'cahaya' in o: G._cahaya(o['cahaya'])
        if 'benda' in o and o['benda'] not in G.BENDA: o['benda'] = KO.tulis(KO.baca(o['benda'], bentuk_di(naskah)))
    s = open(naskah, encoding='utf-8').read().split('\n'); s[l0-1:l1] = ['D.%s(film, %.2f, %.2f%s)' % (n, a, z, ''.join(', %s=%r' % q for q in o.items()))]; open(naskah, 'w', encoding='utf-8').write('\n'.join(s)); return s[l0-1]

# ---------- mata: menguji apakah model yang menjalankan ini benar benar bisa melihat gambar ----------
NM = dict(p='pion', n='kuda', b='gajah', r='benteng', q='ratu', k='raja')
def soal(benih=None):
    from PIL import Image, ImageDraw, ImageFont; import numpy as np; from . import buah as B
    rs = random.Random(benih); J = rs.sample('pnbrqk', 4); P = rs.sample([a+b for a in 'abcdefgh' for b in '234567'], 4); W = [rs.choice(('putih', 'hitam')) for _ in J]; S = 96; im = Image.new('RGB', (S*8+60, S*8+60), '#20242c'); d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype(os.path.join(DIR, 'mesin', 'font', 'BebasNeue-Regular.ttf'), 34)
    except OSError: f = None
    for x in range(8):
        for y in range(8): d.rectangle([40+x*S, 10+y*S, 40+x*S+S-1, 10+y*S+S-1], fill='#d9c7a3' if (x+y) % 2 == 0 else '#5d7a6c')
        d.text((40+x*S+S/2-7, 16+8*S), 'abcdefgh'[x], fill='#ffffff', font=f); d.text((12, 10+x*S+S/2-16), str(8-x), fill='#ffffff', font=f)
    for j, p, w in zip(J, P, W):
        m = B.bidak3d(j); v = m['v'][:, :3]; ax = 0 if j != 'n' or abs(v[v[:, 1] > .6*v[:, 1].max(), 0].mean()) > abs(v[v[:, 1] > .6*v[:, 1].max(), 2].mean()) else 2; q = np.c_[v[:, ax], v[:, 1]]; sk = .84*S/max(1.3, np.ptp(q[:, 1])); cx, cy = 40+'abcdefgh'.index(p[0])*S+S/2, 10+(8-int(p[1]))*S+S*.93; q = np.c_[cx+(q[:, 0]-(q[:, 0].min()+q[:, 0].max())/2)*sk, cy-(q[:, 1]-q[:, 1].min())*sk]
        ly = Image.new('L', im.size, 0); e = ImageDraw.Draw(ly); [e.polygon([tuple(q[i]) for i in t], fill=255) for t in m['f']]; from PIL import ImageFilter; tepi = ly.filter(ImageFilter.MaxFilter(7)); im.paste('#101216' if w == 'putih' else '#f4f4f4', mask=tepi); im.paste('#fbf7ec' if w == 'putih' else '#0c0d10', mask=ly)
    return im, sorted('%s %s %s' % (NM[j], w, p) for j, w, p in zip(J, W, P))
def _sandi(x): return hashlib.sha256(('chessedit'+x).encode()).hexdigest()[:16]
def mata(jawab):
    p = os.path.join(DIR, 'kerja', 'mata', 'soal.png'); k = _baca(KEMAMPUAN, {})
    if not jawab:
        im, J = soal(); os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); k['soal'] = [_sandi(q) for q in J]; k.pop('mata', None); _tulis(KEMAMPUAN, k)
        print('Soal: '+p+'\nBuka gambar itu dengan alat penglihatanmu, JANGAN membaca kode pembuatnya. Ada 4 buah catur di papan. Tulis semuanya:\n  python buat.py mata "kuda hitam f6, ratu putih d1, ..."\nNama buah: pion kuda gajah benteng ratu raja.\nKalau kamu tidak bisa membuka gambar, jujur saja:\n  python buat.py mata tidak'); return
    if 'soal' not in k: sys.exit('Belum ada soal. Jalankan: python buat.py mata')
    s = ' '.join(jawab).lower().strip()
    if s in ('tidak', 'tidak bisa', 'no', 'cannot'): n = 0
    else: n = sum(_sandi(' '.join(q.split())) in k['soal'] for q in re.split(r'[,;\n]+', s))
    k['mata'] = n >= 3; k['nilai'] = n; _tulis(KEMAMPUAN, k); print('%d dari 4 benar. %s' % (n, 'LULUS: kamu bisa membaca gambar, jadi periksa sendiri lembar.png nanti.' if n >= 3 else 'TANPA MATA: tidak apa apa. Percayai "tata" dan "lembar", dan jangan pernah mengaku sudah melihat gambarnya.')); print('Berikutnya: python buat.py lanjut')

# ---------- lihat: menilai lembar dengan angka ----------
def nilai_gambar(L):
    """L = [(nama, [gambar PIL sesudah pasca])]. Mengembalikan [(nama, dict angka, [masalah])]."""
    import numpy as np; from PIL import Image; R = []; lalu = None
    for nama, G in L:
        A = [np.asarray(g.convert('RGB').resize((90, 160), Image.BILINEAR), 'f4')/255 for g in G]; Y = [a @ np.array([.2126, .7152, .0722], 'f4') for a in A]; y = np.mean(Y, 0); a = np.mean(A, 0); M = []
        gelap = float(np.mean([np.mean(q < .06) for q in Y])); hitam = max(float(np.mean(q < .06)) for q in Y); silau = float(np.mean([np.mean(q > .93) for q in Y])); rinci = float(np.mean([np.abs(np.diff(q, axis=0)).mean()+np.abs(np.diff(q, axis=1)).mean() for q in Y])); gerak = float(np.mean([np.abs(p-q).mean() for p, q in zip(Y, Y[1:])])) if len(Y) > 1 else 1.; w = np.array([a[i:i+80].reshape(-1, 3).mean(0) for i in (0, 80)]).ravel()
        if gelap > .72: M.append('%d persen layar hitam. Ganti cahaya= atau pilih adegan lain' % (100*gelap))
        elif hitam > .93: M.append('ada gambar yang hitam seluruhnya. Ganti tempat= atau kamera=')
        if silau > .16: M.append('%d persen layar putih menyala. Ganti cahaya= atau benda=' % (100*silau))
        if rinci < .012: M.append('hampir tidak ada yang bisa dilihat')
        if gerak < .008: M.append('tiga gambarnya nyaris sama, kamera kurang bergerak')
        if lalu is not None and np.abs(w-lalu[1]).mean() < .022: M.append('warnanya nyaris sama dengan %s sebelumnya. Tukar urutannya atau ganti cahaya=' % lalu[0])
        lalu = (nama, w); ch = a.reshape(-1, 3).mean(0); warna = ('merah jingga' if ch[0] > ch[2]*1.25 else 'biru' if ch[2] > ch[0]*1.25 else 'netral')+(' gelap' if y.mean() < .14 else ' terang' if y.mean() > .42 else ''); R.append((nama, dict(gelap=round(gelap, 2), silau=round(silau, 2), rinci=round(rinci, 3), gerak=round(gerak, 3), warna=warna), M))
    return R

# ---------- lanjut ----------
def _kotak(judul, *b): print('\n>>> '+judul); [print('    '+q) for q in b]
def lanjut(naskah, kerja_dari, cek):
    k = _baca(KEMAMPUAN, {})
    if not k.get('siap'): return _kotak('LANGKAH 1 dari 9. Periksa pemasangan. Jalankan:', 'python buat.py siap')
    if 'mata' not in k: return _kotak('LANGKAH 2 dari 9. Uji apakah kamu bisa melihat gambar. Jalankan:', 'python buat.py mata')
    if not naskah or not os.path.exists(naskah):
        from . import ide as I; n = naskah or 'judul.py'; B = I.bahan(n); p = I.berkas(n)
        if not B or not os.path.exists(p): return _kotak('LANGKAH 3 dari 9. Minta lembar ide. Ganti yang di dalam kurung siku lalu jalankan:', 'python buat.py ide %s --lagu [berkas lagu]' % n, '', 'Partainya dipilihkan. Pengguna punya partai sendiri? Tambahkan: --pgn "[partai]"', 'Mau partai terkenal? Lihat: python buat.py partai   lalu tambahkan: --partai [nama]', 'Lagunya lebih dari 95 detik? Jalankan dulu: python buat.py bagian [berkas lagu]')
        d = I.baca(open(p, encoding='utf-8').read()); M, _ = I.periksa(d, B, n, B.get('bahasa') or 'en')
        if not d['dunia'] and not d['calon']: print(open(p, encoding='utf-8').read())
        if M: [print('  BAIKI: '+q) for q in M]; return _kotak('LANGKAH 4 dari 9. Karang ide BARU di lembar itu. Ini satu satunya bagian yang harus dari kepalamu sendiri.', 'Buka %s, isi yang kosong, simpan. Tidak punya editor? Tulis per baris lewat perintah, boleh beberapa sekaligus:' % p, 'python buat.py ide %s "calon 1: ..." "tokoh: ..." "kenal: ..."' % n, 'Daftar kata: python buat.py benda   tokoh: python buat.py benda tokoh   cara main: python buat.py mainan', 'Lihat tokohmu sebelum dipakai: python buat.py lihat "tokoh: ..." %s' % n, 'Buntu? Minta bahan lain: python buat.py ide %s baru' % n, 'Sesudah itu periksa:', 'python buat.py ide %s periksa' % n)
        return _kotak('LANGKAH 5 dari 9. Idenya lulus. Buat naskah dan gambarnya sekaligus, 5 sampai 15 menit. Jalankan:', 'python buat.py otomatis '+n, 'Perintahnya terputus? Jalankan lagi perintah yang sama, ia melanjutkan.')
    K = kerja_dari(naskah); d = _baca(os.path.join(K, 'jalan.json'), {})
    if not cek(): return _kotak('LANGKAH 5 dari 9. Baiki yang bertanda BAIKI di atas, lalu jalankan lagi:', *(['python buat.py lanjut '+naskah, 'Tidak bisa memperbaikinya? Kembali ke versi terakhir yang lulus:', 'python buat.py pulih '+naskah] if os.path.exists(naskah+'.lulus') else ['python buat.py lanjut '+naskah]))
    B = pengisi(naskah)
    if len(B) > 2 and not d.get('cerita'):
        print(); daftar_kata(naskah); return _kotak('LANGKAH 6 dari 9. %d adegan masih memakai kata cadangan, jadi videonya terasa sama dengan video lain. Untuk tiap nomor jalankan:' % len(B), 'python buat.py kata %s %d --kecil "kata sambung" --besar "KATA UTAMA"' % (naskah, B[0]), 'besar paling banyak 12 huruf. Dibaca berurutan harus jadi satu cerita, dan kata terakhir menyambung ke kata pertama.', 'Hanya kalau pengguna sendiri bilang kata cadangannya boleh: python buat.py kata %s setuju' % naskah)
    if not sudah(naskah, K, 'tata'): return _kotak('LANGKAH 6 dari 9. Periksa dan baiki tata letak otomatis, 1 sampai 4 menit. Jalankan:', 'python buat.py baiki '+naskah)
    if not sudah(naskah, K, 'lihat'): return _kotak('LANGKAH 7 dari 9. Gambar tiap adegan, 3 sampai 5 menit. Jalankan:', 'python buat.py lembar '+naskah, 'Kalau hasilnya BAIKI, dibaiki otomatis dengan: python buat.py otomatis '+naskah)
    if not sudah(naskah, K, 'coba'):
        L = ['Kirim ke pengguna: berkas %s, semua kata di layar berurutan, cerita dalam dua kalimat, dan apa yang belum pernah ada di video sebelumnya.' % os.path.join(K, 'lembar.png')]
        if k['mata']: L.insert(0, 'Buka lembar.png dan periksa sendiri dengan daftar "Mata" di SKILL.md.')
        else: L.append('Katakan terus terang bahwa kamu tidak bisa melihat gambarnya dan hanya memeriksa dengan angka.')
        if d.get('sisa'): L.append('Sebutkan juga yang belum mulus: '+d['sisa'])
        return _kotak('LANGKAH 8 dari 9. BERHENTI, tunggu pendapat pengguna.', *L, '', 'Sesudah pengguna setuju, buat pratinjau bergerak:', 'python buat.py coba '+naskah)
    v = os.path.join(K, 'video.mp4')
    if not sudah(naskah, K, 'video') or not os.path.exists(v): return _kotak('LANGKAH 9 dari 9. Kirim %s dan TUNGGU pengguna setuju.' % os.path.join(K, 'coba.mp4'), 'Sesudah setuju, render penuh di latar belakang. Berjam jam, bisa dilanjutkan kalau terputus:', 'python buat.py video '+naskah, 'Pantau dengan: python buat.py status '+naskah)
    _kotak('SELESAI. Kirim ke pengguna:', v, 'Sampul: python buat.py gambar %s 1.6 --lebar 1080' % naskah, 'Caption satu kalimat rasa dan satu pertanyaan, 3 sampai 5 tagar, dan komentar sematan berisi langkahnya.')
def tokoh(pgn, fen=None):
    """Semua buah yang layak jadi tokoh, diurutkan dari yang ceritanya paling kaya."""
    b, O, L = peringkat(pgn, fen)
    for n, a, H, m in O[:5]: print('\n--asal %s   %s %s, langkah kunci %s, nilai %.1f' % (a, NM[H['buah']], H['sisi'], L[H['kunci']], n)); [print('     '+f) for _, f in m]
    print('\nPakai yang paling atas kecuali ceritamu butuh yang lain.')
def peringkat(pgn, fen=None):
    from . import rancang as R, motif as M; from .catur import papan_dari; import chess
    L, _ = R.langkah_dari(pgn, fen); b = papan_dari(fen); O = []; berat = dict(mat_sesak=5, promosi_aneh=6, korban=5, garpu=3, terikat=2, raja_berjalan=4, promosi=4, skak_bertubi=2, beruntun=2, menunggu=2, mat=4, pengembara=1.5, langkah_diam=.5, menyusup=1)
    for q in b.piece_map():
        try: H = R.kisah(L, chess.square_name(q), None, fen); m = M.baca(L, H, fen)
        except ValueError: continue
        O.append((sum(berat.get(k, 0) for k, _ in m)+.2*len(H['gerak']), chess.square_name(q), H, m))
    return b, sorted(O, key=lambda q: -q[0]), L
def koleksi(): return _baca(os.path.join(DIR, 'partai.json'), [])
def partai_():
    """Partai siap pakai, langkahnya sudah diperiksa sah."""
    dp = {r.get('partai') for r in riwayat()}
    for q in koleksi(): print('%-14s %s%s\n               %s. %d langkah, tokoh di %s' % (q['nama'], q['judul'], '  (sudah pernah dipakai)' if q['nama'] in dp else '', q['inti'], len(q['langkah'].split()), q['asal']))
    print('\nPakai: python buat.py ide judul.py --lagu lagu.mp3 --partai '+(koleksi() or [dict(nama='nama')])[0]['nama'])
