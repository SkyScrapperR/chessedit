"""ide: lembar ide untuk satu video. Jalan tanpa Blender.

Mesin membaca partainya, menemukan peristiwa terkuat, lalu mengocok usulan ruang, cahaya, kamera, kostum, dan warna yang paling lama tidak dipakai.
Model menulis cerita dan katanya. Yang klise, seragam, tidak cocok dengan partainya, atau mirip video sebelumnya ditolak.
Sengaja tidak ada lembar contoh yang sudah terisi: contoh selalu disalin."""
import os, re, json, random, difflib
from . import beda as BD, panggung as PG, rupa as RU, peristiwa as PE, juru as JR
DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATAS = .42; BESAR = 14; KECIL = 26
KLISE = set('watch me|never give up|the end|game over|no mercy|born to win|the king|the queen|legend|unstoppable|i am king|who is next|bow down|no fear|dark horse|the chosen one|rise up|just wait|beast mode|too late|goodbye|the beginning|this is war|revenge|destiny|the hero|the villain|power|silence|checkmate|sacrifice|the gambit|the trap|betrayal|long live the king|lihat aku|tamat|balas dendam|takdir|pahlawan|penjahat|sang raja|tanpa ampun|jangan menyerah|skakmat|pengorbanan'.split('|'))
HAMPA = set('perjuangan kesuksesan kekuatan semangat harapan impian keberanian kemenangan takdir kehidupan struggle destiny strength success journey'.split())
ISIAN = ('ruang', 'cahaya', 'kamera', 'kata kecil', 'kata besar', 'isi di sini')
SEBUT = dict(k='king|raja', q='queen|ratu', r='rook|tower|benteng', b='bishop|gajah', n='knight|horse|kuda', p='pawn|pion')
NM = PE.NM; HR = {v: k for k, v in PG.NAMA_BUAH.items()}

# ---------- berkas ----------
def riwayat():
    p = os.environ.get('CHESSEDIT_RIWAYAT') or os.path.join(os.path.expanduser('~'), '.chess-edit', 'riwayat.json')
    try: os.makedirs(os.path.dirname(p), exist_ok=True); return p if os.access(os.path.dirname(p), os.W_OK) else os.path.join(DIR, 'kerja', 'riwayat.json')
    except OSError: return os.path.join(DIR, 'kerja', 'riwayat.json')
def _baca(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return d
def _tulis(p, d): os.makedirs(os.path.dirname(p) or '.', exist_ok=True); json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
def catatan(naskah=None): n = os.path.basename(naskah) if naskah else None; return [r for r in _baca(riwayat(), []) if r['naskah'] != n]
def lalu(naskah=None):
    """[(nama, sidik)] video sebelumnya, yang terbaru di belakang."""
    return [(r['naskah'], r['sidik']) for r in catatan(naskah) if r.get('sidik', {}).get('versi') == 8]
def ingat(naskah, partai=None):
    n = os.path.basename(naskah); a = next((r for r in _baca(riwayat(), []) if r['naskah'] == n), {}); _tulis(riwayat(), (catatan(naskah)+[dict(naskah=n, partai=partai or a.get('partai') or (bahan(naskah).get('partai') or {}).get('nama'), sidik=BD.sidik(naskah))])[-60:])
def baru(naskah):
    """(nilai kemiripan, nama yang paling mirip, tiga hal yang paling mirip) dibanding semua video sebelumnya."""
    q = BD.terdekat(BD.sidik(naskah), lalu(naskah))
    return (q[0], q[1], [BD.NAMA_ID[k] for k, _ in sorted(q[2].items(), key=lambda x: -x[1]*BD.BERAT[x[0]])[:3]]) if q else (0., None, [])
def simpan(naskah, K): _tulis(os.path.splitext(naskah)[0]+'.ide.json', K)
def bahan(naskah): return _baca(os.path.splitext(naskah)[0]+'.ide.json', {})
def berkas(naskah): return os.path.splitext(naskah)[0]+'.ide.txt'
def _bersih(q): return re.sub(r'\s+', ' ', re.sub(r"[^a-z0-9' ]", ' ', q.lower())).strip()

# ---------- kocokan ----------
def pilih_partai(J, lama=60., nama=None, benih=None, naskah=None):
    """Partai yang belum pernah dipakai, jenisnya beda dari yang terakhir, dan panjangnya cukup untuk mengisi lamanya."""
    if nama:
        q = next((q for q in J if q['nama'] == nama), None)
        if q is None: d = difflib.get_close_matches(nama, [q['nama'] for q in J], 3, .4); raise ValueError('Partai %r tidak ada.%s Semua pilihan: python buat.py partai' % (nama, ' Maksudmu %s?' % ' atau '.join(d) if d else ''))
        return q
    rd = random.Random(benih) if benih is not None else random.SystemRandom(); R = catatan(naskah); pk = [r.get('partai') for r in R]; jn = {q['nama']: q['jenis'] for q in J}; akhir = [jn.get(p) for p in pk[-2:]]
    return min(J, key=lambda q: (pk.count(q['nama'])+(len(q['langkah'].split()) < lama/4.4)+(len(q['langkah'].split()) > lama/1.7), q['jenis'] in akhir, rd.random()))
def kocok(naskah, U, L, fen=None, benih=None, saran=None):
    """Usulan acak untuk satu video. Yang paling lama tidak dipakai didahulukan, jadi model yang selalu menjawab sama pun mendapat bahan berbeda."""
    rd = random.Random(benih) if benih is not None else random.SystemRandom(); S = [s for _, s in lalu(naskah)[-8:]]; saran = saran or {}
    def ambil(D, n, buang=()): D = list(D); rd.shuffle(D); D.sort(key=lambda q: sum((i+1) for i, b in enumerate(buang) if q == b)); return D[:n]
    rg = [x for s in S for x in s['ruang']]; ch = [x for s in S for x in s['cahaya']]; km = [x for s in S for x in s['kamera']]; pp = [s['papan'] for s in S]; rp = [s['rupa'] for s in S if len(s['rupa']) == 3]
    ruang = ambil(PG.RUANG, len(PG.RUANG), rg); lp = [q for q in ruang if q in JR.LAPANG]; tt = [q for q in ruang if q not in JR.LAPANG]; ruang = [q for x in zip(lp, tt+tt) for q in x]   # alam terbuka dan ruang tertutup berselang seling
    papan = dict(warna=ambil(PG.PAPAN, 3, [p[0] for p in pp]), ruang=ambil([r for r in PG.RUANG if r != 'kosong'], 3, [p[1] for p in pp]), kain=ambil(PG.KAIN, 3, [p[2] for p in pp])); A = {}
    for i, e in enumerate(U['peristiwa']): A[str(e['ke'])] = dict(ruang=[ruang[(3*i+j) % len(ruang)] for j in range(3)], cahaya=ambil(PG.CAHAYA, 3, ch), kamera=ambil(PG.KAMERA, 3, km))
    BN = [q for q in ('q', 'k', 'n', 'b', 'r', 'p') if any(q in (e['pelaku'][0], (e['korban'] or ' ')[0]) or q == 'k' for e in U['peristiwa'])]; ks = {}
    for q in BN: a = ['gaun' if q == 'q' else 'mantel', 'mahkota'] if q in 'qk' else ['mantel']; a = ambil([' '.join(a), a[0], 'tudung', 'syal', 'lentera'], 2); ks[NM_(q)] = ['%s %s' % (x, w) for x, w in zip(a, ambil(PG.KAIN, 2))]
    return dict(syal=ambil(('merah', 'emas', 'biru', 'hijau', 'ungu', 'merah'), 3, [q for s in S for q in s.get('tokoh', '').split()[1:]]), papan=papan, adegan=A, kostum=ks, buah=ambil(RU.BUAH, 3, [r[0] for r in rp]), huruf=ambil(saran.get('huruf') or RU.HURUF, 3, [r[1] for r in rp]), gaya=ambil([g for g in saran.get('gaya') or RU.GAYA if g not in ('satu_warna', 'mimpi', 'pudar', 'dingin', 'kontras')] or ['sinema'], 1, [r[2] for r in rp])[0], buka_gaya=ambil(('tarik', 'rebah', 'utuh', 'putar', 'dekat'), 1, [s['pembuka'] for s in S])[0], benih=rd.randrange(10**6))
def NM_(h): return next(k for k, v in PG.NAMA_BUAH.items() if v == h)
def _sekitar(e): return ', '.join(dict.fromkeys('%s %s' % (NM_(b), 'putih' if c else 'hitam') for b, c, _ in e['pemeran'][:5]))
def formulir(naskah, K, U, sifat=(), bahasa='en'):
    """Lembar kosong. Baris berawalan # hanya keterangan."""
    P = K['partai']; k = K['kocok']; W = lambda w: 'putih' if w else 'hitam'; bh = 'Inggris' if bahasa == 'en' else 'Indonesia'
    B = ['# LEMBAR IDE %s. Isi sesudah tanda titik dua, satu baris satu isian. Baris # jangan diisi.' % os.path.basename(naskah), '#', '# PARTAI: %s' % P['judul'], '#   %s' % P['langkah'], '# INTI: %s' % P.get('inti', 'belum ada, simpulkan sendiri dari kejadian di bawah')]+['# LAGU: '+q for q in sifat]+['# PUNCAK video di detik %.1f. Di situ langkah terakhir, %s, mendarat.' % (U['puncak'], P['langkah'].split()[-1]), '#',
        '# 1. CERITA. Satu kalimat: SIAPA mau APA, TAPI apa yang menghalangi, SAMPAI akhir yang tidak disangka.', '#    Tokohnya buah catur di partai ini. Orang yang tidak main catur harus langsung paham.', 'cerita:', '', '# 2. RUPA. Pilih dari usulan, atau nilai lain dari: python buat.py pilihan',
        '# papan: warna ruang kain. usulan warna %s | ruang %s | kain %s' % tuple(', '.join(k['papan'][q]) for q in ('warna', 'ruang', 'kain')), 'papan:', '# buah: usulan %s' % ', '.join(k['buah']), 'buah:', '# huruf: usulan %s' % ', '.join(k['huruf']), 'huruf:',
        '# kostum: siapa = pakaian warna; siapa = pakaian warna. Dipakai sama di semua adegan supaya orangnya dikenali. Isi 2 sampai 4 buah.', '# usulan: '+' | '.join('%s: %s' % (a, ' atau '.join(b)) for a, b in k['kostum'].items()), 'kostum:', '# tokoh: satu buah yang jadi pusat cerita. Ia memakai syal menyala yang sama di papan dan di semua adegan, jadi penonton selalu tahu harus melihat ke mana.', '#   Calon: '+' | '.join('%s = %s %s, %s' % (a, NM_(b), W(c), t) for a, b, c, t in PE.tokoh_utama(P['langkah'], P.get('fen'))), '#   Tulis petak awalnya lalu warna syalnya. Usulan warna: %s' % ', '.join(k['syal']), 'tokoh:', '',
        '# 3. KATA di layar, bahasa %s: kata kecil / KATA BESAR. Besar paling banyak %d huruf, kecil paling banyak %d.' % (bh, BESAR, KECIL), '#    Dibaca berurutan dari buka sampai sambung harus jadi SATU cerita yang utuh.', '# buka: kalimat pertama di detik nol. Membuat orang berhenti menggulir.', 'buka:', '',
        '# 4. ADEGAN. Tiap peristiwa punya dua baris: adegan N: ruang cahaya kamera   lalu   kata N: kecil / BESAR', '#    Pilih ruang yang artinya cocok dengan nasib tokohnya saat itu. Jangan ruang yang sama dua kali berturut turut.']
    for i, e in enumerate(U['peristiwa']):
        n = str(e['ke']); u = k['adegan'][n]; t = next((a for j, a, z, x in U['adegan'] if j == 'peran' and x['e']['ke'] == e['ke']), 0); B += ['', '# %s. %s' % (n, e['kalimat']), '#    di sekitarnya: %s%s' % (_sekitar(e), '. INI AKHIRNYA, di hentakan terbesar' if i == len(U['peristiwa'])-1 else ''), '#    usulan ruang %s | cahaya %s | kamera %s' % tuple(', '.join(u[q]) for q in ('ruang', 'cahaya', 'kamera')), 'adegan %s:' % n, 'kata %s:' % n]
    return '\n'.join(B+['', '# 5. PENUTUP', '# tanya: pertanyaan ke penonton, diakhiri tanda tanya, supaya mereka berkomentar', 'tanya:', '# sambung: kata di gambar terakhir. Videonya berputar, jadi sesudah ini langsung dibaca buka lagi', 'sambung:', '# caption: satu kalimat rasa untuk keterangan video', 'caption:', ''])

def susunan(K):
    """Urutan adegan untuk bahan ini. Selalu sama selama lagu, partai, dan benihnya sama."""
    from . import sutradara as SU; P = K['partai']; return SU.urutkan(json.load(open(os.path.splitext(K['lagu'])[0]+'.peta.json')), P['langkah'], P.get('fen'), K['benih'])

# ---------- membaca dan memeriksa ----------
def _kata(v):
    a, g, b = v.partition('/'); a, b = (a.strip(), b.strip()) if g else ('', a.strip()); return [a, b.upper()]
def baca(teks):
    d = dict(cerita='', papan={}, buah='', huruf='', tokoh='', kostum={}, kata={}, adegan={}, caption='', galat=[])
    for no, l in enumerate(teks.split('\n')):
        l = l.strip().lstrip('-*').strip().replace('**', '')
        if not l or l.startswith('#') or ':' not in l: continue
        k, v = (q.strip() for q in l.split(':', 1)); k = _bersih(k); v = v.strip().strip('"').strip()
        if not v: continue
        n = re.sub(r'\D', '', k)
        try:
            if k in ('cerita', 'caption', 'buah', 'huruf'): d[k] = v if k in ('cerita', 'caption') else v.lower().split()[0].strip(',.')
            elif k == 'tokoh':
                w = [q for q in re.split(r'[\s,|=]+', v.lower()) if q]; pt = next((q for q in w if re.fullmatch('[a-h][1-8]', q)), None); wr = next((q for q in w if q in PG.KAIN), None)
                if not pt or not wr: raise ValueError('tulis petak awal lalu warna syal. Warna: '+', '.join(PG.KAIN))
                d['tokoh'] = pt+' '+wr
            elif k == 'papan':
                w = [q for q in re.split(r'[\s,|]+', v.lower()) if q and q not in ('warna', 'ruang', 'kain')]
                if len(w) != 3: raise ValueError('papan harus tiga kata: warna ruang kain')
                d['papan'] = dict(zip(('warna', 'ruang', 'kain'), w)); [_ada(q, d['papan'][q], D) for q, D in (('warna', PG.PAPAN), ('ruang', PG.RUANG), ('kain', PG.KAIN))]
            elif k == 'kostum': d['kostum'] = {a.strip().lower(): b.strip().lower() for a, b in (re.split(r'[=:]', q, maxsplit=1) for q in re.split(r'[;,]', v) if q.strip())}; PG.kostum(d['kostum'])
            elif k in ('buka', 'tanya', 'sambung'): d['kata'][k] = _kata(v)
            elif k.startswith('kata') and n: d['kata'][n] = _kata(v)
            elif k.startswith('adegan') and n:
                w = [q for q in re.split(r'[\s,|]+', v.lower()) if q and q not in ('ruang', 'cahaya', 'kamera')]
                if len(w) != 3: raise ValueError('adegan %s harus tiga kata: ruang cahaya kamera' % n)
                d['adegan'][n] = dict(zip(('ruang', 'cahaya', 'kamera'), w)); [_ada(q, d['adegan'][n][q], D) for q, D in (('ruang', PG.RUANG), ('cahaya', PG.CAHAYA), ('kamera', PG.KAMERA))]
            else: d['galat'].append('Baris %r tidak dikenal' % k)
        except ValueError as e: d['galat'].append('%s: %s' % (k, str(e) if 'unpack' not in str(e) else 'tulis siapa = pakaian warna, pisahkan dengan titik koma'))
    return d
def _ada(k, v, D):
    if v not in D: q = difflib.get_close_matches(v, list(D), 1, .5); raise ValueError('%s %r tidak ada.%s Pilih: %s' % (k, v, ' Maksudmu %r?' % q[0] if q else '', ', '.join(D)))
def urutan_kata(d, U): return ['buka']+[str(e['ke']) for e in U['peristiwa']]+['tanya', 'sambung']
def periksa(d, K, U, naskah=None, bahasa='en'):
    """(masalah, catatan)."""
    M = list(d['galat']); I = []; EV = {str(e['ke']): e for e in U['peristiwa']}; c = d['cerita']; cl = ' '+_bersih(c)+' '; L = lalu(naskah)
    if not c: M.append('cerita masih kosong. Tulis: SIAPA mau APA, TAPI ..., SAMPAI ...')
    else:
        if len(c.split()) < 12: M.append('cerita terlalu pendek. Tulis siapa mau apa, tapi apa, sampai apa')
        if not re.search(r' (tapi|tetapi|namun|padahal|but|yet) ', cl): M.append('cerita belum punya halangan. Pakai kata TAPI')
        if not re.search(r' (sampai|hingga|akhirnya|until|so|then) ', cl): M.append('cerita belum punya akhir. Pakai kata SAMPAI')
        if not any(re.search(r'\b(%s)' % v, cl) for v in SEBUT.values()): M.append('Tokoh cerita harus buah catur di partai ini. Sebut buahnya: raja, ratu, benteng, gajah, kuda, atau pion')
        h = HAMPA & set(cl.split())
        if h: M.append('Kata %s terlalu umum. Tulis kejadiannya, bukan temanya' % ', '.join(sorted(h)))
        dl = max(((difflib.SequenceMatcher(None, _bersih(r), _bersih(c)).ratio(), n) for n, r in ((x['naskah'], x['sidik'].get('cerita', '')) for x in catatan(naskah) if x.get('sidik')) if r), default=(0, ''))
        if dl[0] > .72: M.append('Ceritanya hampir sama dengan %s. Karang yang lain' % dl[1])
    if not d['papan'] and not any('papan' in q for q in d['galat']): M.append('papan masih kosong. Tulis tiga kata: warna ruang kain')
    if not d['tokoh']: (None if any(q.startswith('tokoh') for q in d['galat']) else M.append('tokoh masih kosong. Tulis petak awal dan warna syalnya'))
    else:
        T = PE.tokoh_utama(K['partai']['langkah'], K['partai'].get('fen')); pt = d['tokoh'].split()[0]
        if pt not in [q[0] for q in T]: M.append('tokoh %s jarang terlihat di partai ini. Pilih salah satu: %s' % (pt, ', '.join('%s %s' % (q[0], NM_(q[1])) for q in T)))
        elif c and not re.search(r'\b(%s)' % SEBUT[next(q[1] for q in T if q[0] == pt)], cl): M.append('cerita harus tentang tokohnya, %s di %s' % (NM_(next(q[1] for q in T if q[0] == pt)), pt))
    lp = [a['ruang'] for _, a in ((n, d['adegan'].get(n)) for n in EV) if a and a['ruang'] in JR.LAPANG]
    if d['adegan'] and len(lp) < 2: M.append('Terlalu banyak ruang tertutup, videonya jadi gelap semua. Paling sedikit 2 adegan di alam terbuka: '+', '.join(JR.LAPANG))
    for k, D in (('buah', RU.BUAH), ('huruf', RU.HURUF)):
        if not d[k]: M.append('%s masih kosong' % k)
        else:
            try: _ada(k, d[k], D)
            except ValueError as e: M.append(str(e))
    if len(d['kostum']) < 2 and not any('kostum' in q for q in d['galat']): M.append('kostum: isi paling sedikit 2 buah')
    A = [(n, d['adegan'].get(n)) for n in EV]; kosong = [n for n, a in A if not a and not any(q.startswith('adegan %s:' % n) for q in d['galat'])]
    if kosong: M.append('adegan %s masih kosong. Tulis tiga kata: ruang cahaya kamera' % ', '.join(kosong))
    for n in d['adegan']:
        if n not in EV: M.append('adegan %s tidak ada. Nomor yang ada: %s' % (n, ', '.join(EV)))
    F = [(n, a) for n, a in A if a]
    for (m, a), (n, b) in zip(F, F[1:]):
        if a['ruang'] == b['ruang']: M.append('adegan %s dan %s memakai ruang yang sama berturut turut' % (m, n))
        if a['kamera'] == b['kamera']: M.append('adegan %s dan %s memakai kamera yang sama berturut turut' % (m, n))
    if not kosong and len(F) >= 4:
        for q, mn in (('ruang', min(4, len(F))), ('cahaya', 3), ('kamera', min(4, len(F)))):
            if len({a[q] for _, a in F}) < mn: M.append('%s terlalu seragam. Pakai paling sedikit %d yang berbeda' % (q, mn))
    W = d['kata']; dulu = {q: n for n, s in L for q in s['kata']}; lihat = {}; jm = 0
    for k in urutan_kata(d, U):
        nm = k if not k.isdigit() else 'kata '+k
        if k not in W or not W[k][1]: M.append('%s masih kosong. Tulis: kecil / BESAR' % nm); continue
        a, b = W[k]; u = _bersih(a+' '+b); jm += len(u.split())
        if any(q in ISIAN for q in (_bersih(a), _bersih(b))) or '...' in a+b: M.append('%s belum diisi sungguhan' % nm); continue
        if len(b) > BESAR: M.append('%s: "%s" %d huruf. Besar paling banyak %d' % (nm, b, len(b), BESAR))
        if len(a) > KECIL: M.append('%s: "%s" %d huruf. Kecil paling banyak %d' % (nm, a, len(a), KECIL))
        if u in KLISE or _bersih(b) in KLISE and len(_bersih(a).split()) < 2: M.append('%s: "%s" klise, ada di ribuan video. Tulis yang hanya mungkin muncul di cerita ini' % (nm, (a+' '+b).strip()))
        if u in dulu: M.append('%s: "%s" sudah dipakai di %s' % (nm, u, dulu[u]))
        if _bersih(b) in lihat: M.append('%s: "%s" sudah dipakai di %s' % (nm, b, lihat[_bersih(b)]))
        lihat[_bersih(b)] = nm
        if k.isdigit():
            e = EV[k]; ada = {e['pelaku'][0], (e['korban'] or ' ')[0], 'k'} | {q[0] for q in e['pemeran']} | {q[0] for q in e['sasaran']+e['beri']}
            for h, p in SEBUT.items():
                if re.search(r'\b(%s)s?\b' % p, u) and h not in ada: M.append('%s menyebut %s, padahal di langkah itu tidak ada %s di dekatnya' % (nm, re.search(r'\b(%s)' % p, u).group(1), NM_(h)))
    if W.get('tanya') and W['tanya'][1] and not W['tanya'][1].endswith('?'): M.append('tanya harus diakhiri tanda tanya')
    if sum(bool(W.get(k, ['', ''])[0]) for k in urutan_kata(d, U)) < 3: M.append('Terlalu sedikit kata kecil, jadi kalimatnya putus putus. Beri kata sambung paling sedikit di 3 tempat')
    mx = int(1.0*max(z for _, _, z, _ in U['adegan']))
    if jm > mx: M.append('%d kata di layar, terlalu banyak untuk lama ini. Paling banyak %d' % (jm, mx))
    I.append('Dibaca berurutan: '+' | '.join(' '.join(q for q in W[k] if q) for k in urutan_kata(d, U) if k in W)); return M, I
def acak(K, U, bahasa='en'):
    """Isian dari kocokan mesin saja, untuk menguji pemasangan. Bukan untuk video yang dikirim ke orang."""
    k = K['kocok']; rd = random.Random(k['benih']); EN = dict(k='KING', q='QUEEN', r='ROOK', b='BISHOP', n='KNIGHT', p='PAWN'); ID = dict(k='RAJA', q='RATU', r='BENTENG', b='GAJAH', n='KUDA', p='PION'); N = EN if bahasa == 'en' else ID; A = {}; W = {}; pr = pk = None
    for e in U['peristiwa']:
        n = str(e['ke']); u = k['adegan'][n]; r = next(q for q in u['ruang'] if q != pr); km = next(q for q in u['kamera'] if q != pk); pr, pk = r, km; A[n] = dict(ruang=r, cahaya=u['cahaya'][rd.randrange(3)], kamera=km); W[n] = [('move %s, the' if bahasa == 'en' else 'langkah %s, si') % n, N[e['pelaku'][0]]+(' '+e['pelaku'][2].upper())]
    W.update(buka=['test' if bahasa == 'en' else 'uji', K['partai']['nama'].upper()[:BESAR]], tanya=['', 'YOUR MOVE?' if bahasa == 'en' else 'LANGKAHMU?'], sambung=['test' if bahasa == 'en' else 'uji', 'AGAIN' if bahasa == 'en' else 'LAGI'])
    return dict(cerita='', papan={q: v[0] for q, v in k['papan'].items()}, buah=k['buah'][0], huruf=k['huruf'][0], tokoh=PE.tokoh_utama(K['partai']['langkah'], K['partai'].get('fen'))[0][0]+' '+k['syal'][0], kostum=dict(list((a, b[0]) for a, b in k['kostum'].items())[:3]), kata=W, adegan=A, caption='', galat=[], uji=True)
