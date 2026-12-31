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

# ---------- kata ----------
def adegan_di(naskah):
    """[(nomor baris, nama adegan, dari, sampai, dict pilihan)] dari baris D.xxx(film, ...) di naskah."""
    s = open(naskah, encoding='utf-8').read(); R = []
    for n in ast.parse(s).body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) and getattr(n.value.func.value, 'id', '') == 'D':
            c = n.value
            try: R.append((n.lineno, n.end_lineno, c.func.attr, ast.literal_eval(c.args[1]), ast.literal_eval(c.args[2]), {k.arg: ast.literal_eval(k.value) for k in c.keywords}))
            except (ValueError, IndexError): continue
    return R
def daftar_kata(naskah):
    for i, (_, _, n, a, z, o) in enumerate(adegan_di(naskah)): print('%3d. %5.2f sampai %5.2f  %-6s %-34s kecil=%-22r besar=%r' % (i+1, a, z, n, ' '.join(str(o.get(k)) for k in (('langkah', 'saat', 'ruang', 'cahaya', 'kamera') if n == 'peran' else ('gaya', 'pandang', 'ruang')) if o.get(k)), o.get('kecil', ''), o.get('besar', '')))
def ubah(naskah, nomor, _adegan=None, **baru):
    """Mengubah pilihan satu adegan. Nilai '' menghapus pilihannya."""
    A = adegan_di(naskah)
    if not 1 <= nomor <= len(A): raise ValueError('Nomor adegan 1 sampai %d' % len(A))
    l0, l1, n, a, z, o = A[nomor-1]; o = dict(o); n = _adegan or n
    for k, v in baru.items():
        if v == '': o.pop(k, None)
        elif v is not None: o[k] = v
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
    """L = [(nama, [gambar PIL sesudah pasca], [letak tokoh dan kata])]. Mengembalikan [(nama, dict angka, [masalah])]."""
    import numpy as np; from PIL import Image; from .pasca import _potong; R = []; lalu = None
    for nama, G, *KT in L:
        A = [np.asarray(g.convert('RGB').resize((90, 160), Image.BILINEAR), 'f4')/255 for g in G]; Y = [a @ np.array([.2126, .7152, .0722], 'f4') for a in A]; y = np.mean(Y, 0); a = np.mean(A, 0); M = []
        gelap = float(np.mean([np.mean(q < .06) for q in Y])); hitam = max(float(np.mean(q < .06)) for q in Y); silau = float(np.mean([np.mean(q > .93) for q in Y])); rinci = float(np.mean([np.abs(np.diff(q, axis=0)).mean()+np.abs(np.diff(q, axis=1)).mean() for q in Y])); gerak = float(np.mean([np.abs(p-q).mean() for p, q in zip(Y, Y[1:])])) if len(Y) > 1 else 1.; w = np.array([a[i:i+80].reshape(-1, 3).mean(0) for i in (0, 80)]).ravel()
        if gelap > .72: M.append('%d persen layar hitam. Ganti cahaya= atau pilih adegan lain' % (100*gelap))
        elif hitam > .93: M.append('ada gambar yang hitam seluruhnya. Ganti tempat= atau kamera=')
        if silau > .16: M.append('%d persen layar putih menyala. Ganti cahaya= atau benda=' % (100*silau))
        if rinci < .012: M.append('hampir tidak ada yang bisa dilihat')
        if gerak < .008: M.append('tiga gambarnya nyaris sama, kamera kurang bergerak')
        if lalu is not None and not ('papan' in nama and 'papan' in lalu[0]) and np.abs(w-lalu[1]).mean() < .022: M.append('warnanya nyaris sama dengan %s sebelumnya. Tukar urutannya atau ganti cahaya=' % lalu[0])
        TK = []; samar = []   # tokohnya harus terang, terpisah dari latarnya, dan cukup besar; katanya harus terbaca
        for q, g, kt in zip(Y, G, KT[0] if KT else []):
            t_ = kt.get('tokoh'); y2 = np.asarray(g.convert('L'), 'f4')/255
            if t_ and t_[1] > .05 and t_[0] < .95 and t_[3] > .02 and t_[2] < .95: i_ = _potong(q, t_); l_ = _potong(q, t_, .13); p9 = float(np.percentile(i_, 90)); lt = (l_.sum()-i_.sum())/max(1, l_.size-i_.size) if l_.size > i_.size else 0.; TK.append((p9, max(p9-float(lt), float(lt)-float(np.median(i_))), kt.get('besar', 1.)))
            for b_ in kt.get('kata', []):
                k_ = _potong(y2, b_); samar.append(min(min(float(np.percentile(v, 93)-np.percentile(v, 30)), 1.2-1.4*float(np.percentile(v, 30))) for v in np.array_split(k_, 3, 1)))
        if KT and TK:
            tr, ps, bs = (float(np.median([q[j] for q in TK])) for j in range(3))
            if tr < .30: M.append('tokohnya terlalu gelap, cuma %.2f dari 1. Ganti cahaya= atau ruang=' % tr)
            elif ps < .13: M.append('tokohnya menyatu dengan latarnya, bedanya cuma %.2f. Ganti cahaya= atau ruang=' % ps)
            if bs < .11: M.append('tokohnya cuma %d persen tinggi layar. Ganti kamera= atau gaya=' % (100*bs))
        elif KT and any('tokoh' in q for q in KT[0]): M.append('tokohnya tidak ada di layar. Ganti kamera= atau gaya=')
        if samar and np.median(samar) < .22: M.append('katanya sulit dibaca, kontrasnya cuma %.2f. Ganti ruang= atau cahaya=' % np.median(samar))
        lalu = (nama, w); ch = a.reshape(-1, 3).mean(0); warna = ('merah jingga' if ch[0] > ch[2]*1.25 else 'biru' if ch[2] > ch[0]*1.25 else 'netral')+(' gelap' if y.mean() < .14 else ' terang' if y.mean() > .42 else ''); R.append((nama, dict(gelap=round(gelap, 2), silau=round(silau, 2), rinci=round(rinci, 3), gerak=round(gerak, 3), warna=warna, tokoh='%.2f beda %.2f besar %.2f' % tuple(np.median([q[j] for q in TK]) for j in range(3)) if KT and TK else '-'), M))
    return R

# ---------- lanjut ----------
def _kotak(judul, *b): print('\n>>> '+judul); [print('    '+q) for q in b]
def lanjut(naskah, kerja_dari, cek):
    from . import ide as I, sutradara as SU
    k = _baca(KEMAMPUAN, {}); n = naskah or 'video.py'
    if not k.get('siap'): return _kotak('LANGKAH 1 dari 9. Periksa pemasangan. Jalankan:', 'python buat.py siap')
    if 'mata' not in k: return _kotak('LANGKAH 2 dari 9. Uji apakah kamu bisa melihat gambar. Jalankan:', 'python buat.py mata')
    if not naskah or not os.path.exists(naskah):
        B = I.bahan(n); p = I.berkas(n)
        if not B or not os.path.exists(p): return _kotak('LANGKAH 3 dari 9. Minta lembar ide. Ganti yang di dalam kurung siku lalu jalankan:', 'python buat.py ide %s --lagu [berkas lagu]' % n, '', 'Partainya dipilihkan, dan tidak pernah sama dengan video sebelumnya. Mau pilih sendiri: python buat.py partai   lalu tambahkan --partai [nama]', 'Pengguna punya partai sendiri? Tambahkan: --pgn "[partai]"', 'Lagunya lebih dari 95 detik? Jalankan dulu: python buat.py bagian [berkas lagu]')
        d = I.baca(open(p, encoding='utf-8').read()); M, _ = I.periksa(d, B, I.susunan(B), n, B.get('bahasa') or 'en')
        if not d['cerita'] and not d['kata']: print(open(p, encoding='utf-8').read())
        if M: [print('  BAIKI: '+q) for q in M]; return _kotak('LANGKAH 4 dari 9. Isi lembar ide. Ini satu satunya bagian yang harus dari kepalamu sendiri.', 'Buka %s, isi yang kosong, simpan. Tidak punya editor? Tulis per baris lewat perintah, boleh beberapa sekaligus:' % p, 'python buat.py ide %s "cerita: ..." "papan: warna ruang kain" "kata 12: kecil / BESAR"' % n, 'Arti semua pilihan: python buat.py pilihan', 'Buntu? Minta bahan dan partai lain: python buat.py ide %s baru' % n, 'Sesudah itu periksa:', 'python buat.py ide %s periksa' % n)
        return _kotak('LANGKAH 5 dari 9. Idenya lulus. Buat naskah dan gambarnya sekaligus. Jalankan:', 'python buat.py otomatis '+n, 'Perintahnya terputus? Jalankan lagi perintah yang sama, ia melanjutkan.')
    K = kerja_dari(naskah); d = _baca(os.path.join(K, 'jalan.json'), {})
    if not cek(): return _kotak('LANGKAH 5 dari 9. Baiki yang bertanda BAIKI di atas, lalu jalankan lagi:', *(['python buat.py lanjut '+naskah, 'Tidak bisa memperbaikinya? Kembali ke versi terakhir yang lulus:', 'python buat.py pulih '+naskah] if os.path.exists(naskah+'.lulus') else ['python buat.py lanjut '+naskah]))
    if not sudah(naskah, K, 'tata'): return _kotak('LANGKAH 6 dari 9. Periksa dan baiki tata letak otomatis. Jalankan:', 'python buat.py baiki '+naskah)
    if not sudah(naskah, K, 'lihat'): return _kotak('LANGKAH 7 dari 9. Gambar tiap adegan, nilai mutunya, dan ganti yang lemah. Jalankan:', 'python buat.py otomatis '+naskah, 'Tertulis DITAHAN? Jalankan lagi, tiap kali ia mencoba pilihan lain.')
    if not sudah(naskah, K, 'coba'):
        L = ['Kirim ke pengguna: berkas %s, semua kata di layar berurutan, cerita dalam dua kalimat, nama partainya, dan sumbernya.' % os.path.join(K, 'lembar.png')]
        if k['mata']: L.insert(0, 'Buka lembar.png dan periksa sendiri dengan daftar "Mata" di SKILL.md.')
        else: L.append('Katakan terus terang bahwa kamu tidak bisa melihat gambarnya dan hanya memeriksa dengan angka.')
        if d.get('sisa'): L.append('Sebutkan juga yang belum mulus: '+d['sisa'])
        return _kotak('LANGKAH 8 dari 9. BERHENTI, tunggu pendapat pengguna.', *L, '', 'Sesudah pengguna setuju, buat pratinjau bergerak:', 'python buat.py coba '+naskah)
    v = os.path.join(K, 'video.mp4')
    if not sudah(naskah, K, 'video') or not os.path.exists(v): return _kotak('LANGKAH 9 dari 9. Kirim %s dan TUNGGU pengguna setuju.' % os.path.join(K, 'coba.mp4'), 'Sesudah setuju, render penuh di latar belakang. Berjam jam, bisa dilanjutkan kalau terputus:', 'python buat.py video '+naskah, 'Pantau dengan: python buat.py status '+naskah)
    _kotak('SELESAI. Kirim ke pengguna:', v, 'Sampul: python buat.py gambar %s 1.6 --lebar 1080' % naskah, 'Caption dari lembar ide, 3 sampai 5 tagar, dan komentar sematan berisi nama partai dan langkahnya.')
def koleksi(): return _baca(os.path.join(DIR, 'partai.json'), [])
def partai_():
    """Partai siap pakai, langkahnya sudah diperiksa sah."""
    from . import ide; dp = [r.get('partai') for r in ide.catatan()]
    for q in koleksi(): print('%-14s %s, %s%s\n               %s. %d langkah' % (q['nama'], q['judul'], q['jenis'], '  (sudah dipakai %d kali)' % dp.count(q['nama']) if q['nama'] in dp else '', q['inti'], len(q['langkah'].split())))
    print('\nPakai: python buat.py ide judul.py --lagu lagu.mp3 --partai NAMA')
