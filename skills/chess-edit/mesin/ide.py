"""ide: memaksa tiap video lahir dari ide baru. Jalan tanpa Blender.

Mesin mengocok bahan yang tidak pernah sama dua kali, model menulis dunianya dan ceritanya di berkas teks, lalu mesin menolak
yang menyalin, yang klise, dan yang mirip video sebelumnya."""
import os, re, json, random, difflib, colorsys
from . import kosakata as KO, rupa as RU, beda as BD, cerita as CE, wujud as WU
DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sudut pandang dan aturan main. Ini pemicu berpikir, bukan kalimat untuk disalin.
SUDUT = ['yang bercerita adalah buah yang sudah dimakan', 'yang bercerita adalah raja yang kalah', 'yang bercerita adalah petak kosong yang ditinggalkan', 'diceritakan seperti surat yang tidak pernah dikirim', 'diceritakan seperti laporan orang hilang', 'diceritakan seperti dongeng sebelum tidur yang berubah gelap', 'diceritakan seperti pengakuan di ruang sidang', 'diceritakan seperti pesan suara dari masa lalu', 'diceritakan seperti petunjuk memasak atau merakit barang', 'diceritakan seperti hitungan mundur', 'diceritakan seperti aturan rumah yang dilanggar satu per satu', 'diceritakan seperti ramalan cuaca', 'diceritakan seperti permintaan maaf yang tidak tulus', 'diceritakan seperti lelang', 'diceritakan seperti pidato di pesta perpisahan', 'diceritakan oleh saksi yang tidak bisa dipercaya', 'diceritakan dari akhir ke awal', 'diceritakan sebagai pertanyaan yang tidak dijawab', 'diceritakan seperti catatan di pintu kulkas', 'diceritakan oleh orang yang pura pura tidak peduli', 'diceritakan seperti janji yang diucapkan terlalu cepat', 'diceritakan seperti daftar barang yang harus dibawa', 'diceritakan sebagai obrolan dua orang yang saling memotong', 'diceritakan seperti mimpi yang berulang', 'diceritakan seperti pelajaran sekolah hari pertama', 'diceritakan oleh lawan yang masih yakin menang']
RASA = ['menyesal', 'cemburu', 'lega', 'malu', 'serakah', 'rindu', 'sabar yang mengerikan', 'puas diam diam', 'panik', 'sombong', 'setia', 'curiga', 'bosan', 'berani karena tidak punya pilihan', 'geli', 'dikhianati', 'dingin', 'bangga yang disembunyikan', 'takut ketahuan', 'pasrah']
ATURAN = ['tidak ada satu pun kata tentang perang', 'tidak ada kata raja, ratu, atau mahkota', 'semua kata besar paling banyak 7 huruf', 'satu benda muncul di semua dunia, dan nasibnya berubah', 'tiap dunia lebih kecil dari dunia sebelumnya', 'tiap dunia lebih tinggi dari dunia sebelumnya', 'warnanya bergerak dari dingin ke panas', 'warnanya bergerak dari panas ke dingin', 'dunia terakhir adalah dunia pertama yang sudah rusak', 'semua benda berasal dari satu rumah', 'semua benda berasal dari satu profesi', 'semua benda adalah barang yang bisa hilang', 'semua benda bisa bersuara', 'semua benda menunggu sesuatu', 'ada satu benda yang tidak cocok, dan itulah tokohnya', 'tokohnya tidak pernah disebut', 'ceritanya punya satu kebohongan yang baru ketahuan di akhir', 'kata pertama dan kata terakhir berlawanan arti']
KLISE = 'watch me|never give up|the end|game over|no mercy|born to win|the king|the queen|legend|unstoppable|i am king|who is next|bow down|no fear|dark horse|the chosen one|rise up|just wait|beast mode|too late|goodbye|the beginning|this is war|revenge|destiny|the hero|the villain|power|silence|lihat aku|tamat|balas dendam|takdir|pahlawan|penjahat|sang raja|tanpa ampun|jangan menyerah'.split('|')
BAGIAN = ('buka', 'naik', 'tegang', 'balik', 'tanya', 'sambung', 'tebak', 'salah', 'puncak')
HAMPA = 'perjuangan|kesuksesan|kekuatan|semangat|harapan|impian|mimpi besar|keberanian|kemenangan|takdir|kehidupan|perjalanan hidup|jati diri|struggle|destiny|strength|success|journey'.split('|')
def riwayat():
    p = os.environ.get('CHESSEDIT_RIWAYAT') or os.path.join(os.path.expanduser('~'), '.chess-edit', 'riwayat.json')
    try: os.makedirs(os.path.dirname(p), exist_ok=True); return p if os.access(os.path.dirname(p), os.W_OK) else os.path.join(DIR, 'kerja', 'riwayat.json')
    except OSError: return os.path.join(DIR, 'kerja', 'riwayat.json')
def _baca(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return d
def _tulis(p, d): os.makedirs(os.path.dirname(p) or '.', exist_ok=True); json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
def lalu(naskah=None):
    """[(nama, sidik)] video sebelumnya, ditambah contoh bawaan yang tidak boleh ditiru."""
    n = os.path.basename(naskah) if naskah else None; return [(r['naskah'], r['sidik']) for r in _baca(os.path.join(DIR, 'mesin', 'sudah_ada.json'), [])]+[(r['naskah'], r['sidik']) for r in _baca(riwayat(), []) if r.get('sidik') and r['naskah'] != n]   # yang terbaru di belakang
def ingat(naskah, partai=None, adegan=None):
    p = riwayat(); n = os.path.basename(naskah); L = _baca(p, []); a = next((r for r in L if r['naskah'] == n), {}); L = [r for r in L if r['naskah'] != n]; L.append(dict(naskah=n, partai=partai or a.get('partai'), adegan=adegan if adegan is not None else a.get('adegan', []), sidik=BD.sidik(naskah))); _tulis(p, L[-60:])
BATAS = .42
def baru(naskah):
    """(nilai kemiripan, nama yang paling mirip, tiga hal yang paling mirip) dibanding semua video sebelumnya."""
    q = BD.terdekat(BD.sidik(naskah), lalu(naskah))
    if not q: return 0., None, []
    return q[0], q[1], [BD.NAMA_ID[k] for k, _ in sorted(q[2].items(), key=lambda x: -x[1]*BD.BERAT[x[0]])[:3]]
def simpan(naskah, K): _tulis(os.path.splitext(naskah)[0]+'.ide.json', K)
def bahan(naskah): return _baca(os.path.splitext(naskah)[0]+'.ide.json', {})
def berkas(naskah): return os.path.splitext(naskah)[0]+'.ide.txt'
def _bersih(q): return re.sub(r'\s+', ' ', re.sub(r"[^a-z0-9' ]", ' ', q.lower())).strip()
def kocok(naskah, benih=None, saran=None, cara=None, hindar=()):
    """Bahan acak untuk satu video. Dikocok dari keadaan komputer, jadi model yang selalu menjawab sama pun mendapat bahan berbeda.
    saran = cocok.sifat(...)['saran']: pilihan dibatasi ke yang serasi dengan lagunya. cara main yang paling lama tidak dipakai didahulukan."""
    from . import mainan as MA
    rd = random.Random(benih) if benih is not None else random.SystemRandom(); L = lalu(naskah)[-10:]; sr = saran or {}; pb = {w for _, s in L for t, b in s['dunia'] for q in b for w in q.split()}; pr = [s['rupa'] for _, s in L if len(s['rupa']) > 2]; pw = [s['pembuka'][2] for _, s in L if len(s['pembuka']) > 2]; pm = [s.get('main') or BD.BAKU_MAIN for _, s in L]; pt = {w for _, s in L for w in (s.get('tokoh') or [[]])[0]}
    def ambil(D, n, buang=()): D = list(D); rd.shuffle(D); D.sort(key=lambda q: sum(q == w for w in buang)); return D[:n]
    H = rd.random(); rona = [int(360*((H+d) % 1)) for d in rd.choice(((0, .5, .08), (0, .33, .66), (0, .08, .55), (0, .42, .5), (0, .92, .5)))]
    bukan = ('pion', 'kuda', 'gajah', 'benteng', 'ratu', 'raja', 'petak'); buang = [q for q in KO.APA if q in pb]; jarang = ambil([k for k in WU.TAMBAH if k not in ('mata', 'sikap')], 4); bd = ambil([q for q in KO.APA if q not in bukan], 12, buang+[q for q in KO.APA if q in pt]*20)
    mn = dict(cara=cara or ambil(MA.MAIN, 1, [m[0] for m in pm]+list(hindar))[0], papan=ambil(MA.PAPAN_, 1, [m[1] for m in pm])[0], gerak=ambil(sr.get('gerak') or MA.GERAK_, 1, [m[2] for m in pm])[0], makan=ambil(sr.get('makan') or MA.MAKAN_, 1, [m[3] for m in pm])[0], tutup=ambil(MA.TUTUP_, 1, [m[4] for m in pm])[0])
    if mn['cara'] in ('labirin', 'borong') and rd.random() < .35: mn['makan'] = 'pengikut'
    elif mn['makan'] == 'pengikut': mn['makan'] = rd.choice(('hisap', 'pental', 'balon'))
    if mn['cara'] == 'tur': mn['tutup'] = 'mundur'; mn['papan'] = mn['papan'] if mn['papan'] not in ('rata', 'bundar') else rd.choice(('pulau', 'pilar', 'kaca'))
    return dict(sudut=ambil(SUDUT, 2), rasa=ambil(RASA, 2), aturan=ambil(ATURAN, 1), benda=bd[:9], badan=bd[9:]+bd[:2], tambah=['%s=%s' % (k, rd.choice(list(WU.TAMBAH[k]))) for k in jarang]+['pandang='+rd.choice(list(WU.TAMBAH['pandang']))], susun=ambil(KO.SUSUN, 5), gerak=ambil([q for q in KO.GERAK if q != 'diam'], 4), tempat=ambil(TEMPAT, 5, [t for _, s in L[-3:] for t, b in s['dunia']]), rona=rona, main=mn,
        rupa=dict(buah=ambil(RU.BUAH, 1, [r[0] for r in pr])[0], huruf=ambil(sr.get('huruf') or RU.HURUF, 1, [r[1] for r in pr])[0], gaya=ambil(sr.get('gaya') or RU.GAYA, 1, [r[2] for r in pr])[0], awal=ambil(('langit', 'rendah', 'tokoh', 'sudut'), 1, pw)[0], irama=rd.choice(sr.get('irama') or ('cepat', 'sedang', 'lambat', 'menanjak'))), ciri=rd.choice(('syal', 'jubah', 'lentera', 'panji', 'mahkota')), warna=_hex(rona[1]/360, .82, .82), benih=rd.randrange(10**6))
TEMPAT = ('gurun', 'es', 'hutan', 'angkasa', 'bawah_laut', 'gua', 'awan', 'perpustakaan')+tuple(KO.TEMPAT_BARU)
def _hex(h, s, v): return '#%02x%02x%02x' % tuple(int(255*q+.5) for q in colorsys.hsv_to_rgb(h % 1, s, v))
def _rona(d): return next(n for b, n in ((18, 'merah'), (42, 'jingga'), (68, 'kuning'), (95, 'hijau muda'), (150, 'hijau'), (185, 'toska'), (220, 'biru muda'), (255, 'biru tua'), (285, 'ungu'), (330, 'merah muda'), (361, 'merah')) if d < b)
def kejadian(L, fen=None):
    """Fakta partai dalam kalimat biasa: siapa memakan apa yang mahal, berapa skak, dan bagaimana berakhir."""
    from .catur import papan_dari; import chess; b = papan_dari(fen); NM = {5: 'ratu', 4: 'benteng', 3: 'gajah', 2: 'kuda', 1: 'pion', 6: 'raja'}; W = {True: 'putih', False: 'hitam'}; F = []; sk = [0, 0]; raja = {True: 0, False: 0}
    for i, s in enumerate(L):
        m = b.parse_san(s); q = b.piece_at(m.from_square); x = b.piece_at(m.to_square); no = '%d%s ' % (b.fullmove_number, '.' if b.turn else '...')
        if q.piece_type == 6 and not b.is_castling(m): raja[b.turn] += 1
        if x and x.piece_type > q.piece_type and x.piece_type >= 4 or x and x.piece_type == 5: F.append('%s%s: %s %s memakan %s' % (no, s, NM[q.piece_type], W[b.turn], NM[x.piece_type]))
        if m.promotion: F.append('%s%s: pion jadi %s' % (no, s, NM[m.promotion]))
        b.push(m); sk[not b.turn] += b.is_check()
    F += ['Raja %s terpaksa berjalan %d kali' % (W[w], n) for w, n in raja.items() if n > 1]+['%s memberi skak %d kali' % (W[bool(w)].capitalize(), n) for w, n in enumerate(sk) if n > 1]
    if b.is_checkmate(): p = [q for q in b.piece_map().values() if q.color != b.turn]; F.append('Berakhir skakmat oleh %s. %s tinggal punya %d buah, %s %d buah' % (W[not b.turn], W[not b.turn].capitalize(), len(p), W[b.turn], len(b.piece_map())-len(p)))
    return F
def acara(L, H, fen=None, cara='penuh', n=6):
    """Kejadian di papan yang pantas diberi kata sendiri: [(nomor langkah dari 1, kalimat)]."""
    from .catur import papan_dari; b = papan_dari(fen); NM = {5: 'ratu', 4: 'benteng', 3: 'gajah', 2: 'kuda', 1: 'pion', 6: 'raja'}; R = []; k = H['kunci']
    for i, s in enumerate(L):
        m = b.parse_san(s); q = b.piece_at(m.from_square); x = b.piece_at(m.to_square); hr = i in H['gerak']; b.push(m); v = 1.2*hr+(.35*x.piece_type if x else 0)+.9*b.is_check()+.02*i; t = '%s%s' % ('TOKOHMU ' if hr else '', '(%s) ' % NM[q.piece_type] if hr else NM[q.piece_type]+' '+('lawan ' if q.color != H['warna'] else 'temannya '))
        t += ('memakan TOKOHMU' if x and i == H.get('gugur') else 'memakan %s' % NM[x.piece_type]+(' temannya' if x.color == H['warna'] else '') if x else 'melangkah ke '+s.rstrip('+#')[-2:])+(', skak' if b.is_check() and not b.is_checkmate() else ''); R.append((v, i, t))
    if cara in ('labirin', 'borong', 'tur'):   # tersebar rata, dua pertiga sebelum puncak
        n_ = len(L); I_ = sorted({max(0, round(k*f)) for f in ((.52, .66, .80, .93) if cara == 'tur' else (.12, .38, .62, .88))}-{k})+sorted({min(n_-1, k+max(1, round((n_-1-k)*f))) for f in (.45, .95)}-{k}); isi = dict(R_[1:] for R_ in R)
        return [(i+1, (dict(labirin='menuju sasaran, %d langkah lagi' % (k-i) if i < k else 'perjalanan pulang, %d langkah lagi' % (n_-1-i) if i < n_-1 else 'sampai di rumah', borong='yang ke %d dimakan, %s' % (i+1, isi[i].split('memakan ')[-1]), tur='%d dari %d petak sudah diinjak' % (i+1, n_))[cara])) for i in I_]
    P = []
    for v, i, t in sorted(R, reverse=True):
        if i != k and all(abs(i-j) > max(1, len(L)//12) for j, _ in P): P.append((i, t))
        if len(P) == n: break
    return [(i+1, t) for i, t in sorted(P)]
def formulir(naskah, K, fakta, langkah, bahasa='en'):
    from . import mainan as MA
    r = K['rupa']; m = K['main']; sf = K.get('sifat') or []; tg = m['cara'] in ('tebak', 'andai'); bh = dict(en='Inggris', id='Indonesia')[bahasa]
    b = ['# IDE UNTUK %s. Isi yang kosong, simpan, lalu jalankan: python buat.py ide %s periksa' % (os.path.basename(naskah), naskah), '# Baris berawalan # diabaikan. Jangan mengubah nama di kiri tanda titik dua.', '',
        '# ===== 1. LAGU. Idenya harus lahir dari sini =====']+['#   '+q for q in sf]+(['#   Kata pengguna, lagunya tentang: '+K['tema']] if K.get('tema') else ['#   Mesin mengukur bunyi, TIDAK mengerti lirik. Ada vokalnya? Tanya pengguna lagunya tentang apa.'])+[
        '# Tulis satu kalimat: lagu ini rasanya seperti apa, dan apa yang harus terjadi di layar saat hentakan terbesarnya.', 'lagu: ', '',
        '# ===== 2. YANG TERJADI DI PAPAN =====', '#   Cara main video ini: %s, %s' % (m['cara'], MA.MAIN[m['cara']])]+['#   '+q for q in fakta]+['#   Langkahnya: '+' '.join(langkah), '',
        '# ===== 3. BAHAN ACAK, dikocok baru tiap kali =====', '#   Cara bercerita, pilih satu   : '+' ATAU '.join(K['sudut']), '#   Rasa, pilih satu             : '+' ATAU '.join(K['rasa']), '#   Aturan main                  : '+K['aturan'][0], '#   Benda, pakai paling sedikit 2 : '+', '.join(K['benda']), '#   Badan tokoh yang disarankan  : '+', '.join(K['badan']), '#   Tambahan tokoh               : '+', '.join(K['tambah']), '#   Susunan dan gerak benda      : %s | %s' % (', '.join(K['susun']), ', '.join(K['gerak'])), '#   Tempat                       : '+', '.join(K['tempat']), '#   Warna                        : '+', '.join('%s (%s)' % (_rona(q), _hex(q/360, .7, .8)) for q in K['rona']), '',
        '# ===== 4. TIGA CALON IDE, lalu bunuh dua =====', '# Tiap calon satu kalimat: SIAPA mau APA, TAPI apa yang menghalangi, SAMPAI akhir yang tidak disangka. Sebut bendanya, jangan kata hampa.', '# Ketiganya harus berbeda jauh. Ide pertama yang muncul di kepalamu biasanya yang paling umum.', 'calon 1: ', 'calon 2: ', 'calon 3: ',
        '# Tulis nomor yang dipakai, lalu kenapa dua yang lain kalah. Misalnya: 3 karena ...', 'pilih: ', '',
        '# ===== 5. TOKOH. Boleh APA SAJA: benda, hewan, robot, makhluk karanganmu =====', '# Tulis: BADAN bahan #warna lalu tambahan. Badan = benda apa pun dari daftar, atau benda buatanmu sendiri lewat baris bentuk.', '# Daftar tambahan: python buat.py benda tokoh     Lihat hasilnya: python buat.py lihat "tokoh: ..."', 'tokoh: ', '# Nama pendek, paling banyak 9 huruf. Nama ini muncul di layar.', 'nama: ', '# Lawannya, ditulis dengan cara yang sama. Ia menggantikan %s lawan di papan.' % K.get('nama_lawan', 'satu jenis buah'), 'musuh: ', '# Boleh kosong. Mengganti rupa buah lain, misalnya: pion=lilin', 'pasukan: ', '',
        '# ===== 6. CARA MAIN. Sudah diacak dan serasi dengan lagunya, boleh diganti =====', '# Daftarnya: python buat.py mainan', 'main: '+' '.join('%s=%s' % (k, m[k]) for k in ('papan', 'gerak', 'makan', 'tutup')), '',
        '# ===== 7. DUNIA, 3 sampai 5. Tulis: tempat | 2 sampai 3 warna (#langit #cakrawala #lampu) | benda =====', '# Benda di tiap dunia harus ada hubungannya dengan ceritamu. Satu gugus = NAMA SUSUNAN JUMLAH UKURAN BAHAN GERAK. Gabung dengan +', '# Daftar kata: python buat.py benda']+['dunia %d: ' % (i+1) for i in range(4)]+[
        '# Benda buatan sendiri, dipakai namanya di dunia, tokoh, atau musuh. Cara menulisnya: python buat.py benda bentuk', '# bentuk namabendamu: ', '',
        '# ===== 8. KATA DI LAYAR, bahasa %s. Tulis: kata kecil / KATA BESAR =====' % bh, '# Orang yang belum tahu apa apa harus paham hanya dari kata ini. Pakai kalimat biasa. Kata besar paling banyak 12 huruf.', '# Perkenalkan tokohnya, sebut namanya', 'kenal: ', '# Apa yang dia mau', 'mau: ', '# Apa yang menghalanginya', 'halang: ',
        '# Boleh kosong. Kelanjutannya, kalau ceritamu perlu', 'tambahan 1: ', 'tambahan 2: ', '# Kata yang muncul TEPAT saat langkah itu mendarat. Isi paling sedikit 3, ceritakan kejadiannya dari kacamata tokohmu']+['langkah %d:   # %s' % (i, t) for i, t in K.get('acara', [])]+['# Saat paling buruk', 'tegang: ']+(['# Saat penonton disuruh menebak', 'tebak: '] if m['cara'] == 'tebak' else [])+(['# Saat ditunjukkan langkah yang salah', 'salah: '] if tg else [])+['# Tepat di hentakan terbesar: %s' % K.get('kalimat_kunci', 'langkah kuncinya'), 'puncak: ', '# Akibatnya, bagaimana nasib mereka sesudah itu. nasib lawan: hadap = berdiri di samping tokohmu, kalah = terguling', 'nasib: hadap', 'balik 1: ', 'balik 2: ', '# Boleh kosong', 'balik 3: ', '# Satu pertanyaan ke penonton yang bisa dijawab di komentar', 'tanya: ', '# Kata kecil saja, menyambung lagi ke baris kenal karena videonya berputar', 'sambung: ', '',
        '# ===== 9. RUPA. Sudah diacak dan serasi dengan lagunya =====', 'rupa: '+' '.join('%s=%s' % q for q in r.items()), '']
    return '\n'.join(b)
def baca(teks):
    """Isi berkas ide jadi dict. Kesalahan dikumpulkan, bukan dilempar satu satu."""
    from . import mainan as MA
    d = dict(cerita='', lagu='', calon={}, pilih='', nama='', dunia=[], bentuk={}, kata={k: [] for k in BAGIAN}, acara={}, tokoh={}, main={}, rupa={}); G = []; W = []; TB = []; LL = [None, None]; KE = dict(kenal='buka', mau='naik', halang='naik', tambahan='naik')
    for no, l in enumerate(teks.splitlines(), 1):
        l = l.strip().strip('`')
        if not l or l.startswith('#') or ':' not in l: continue
        k, v = l.split(':', 1); k = _bersih(k); v = re.sub(r'\s+# .*$', '', v) if k.startswith('langkah') else v; v = v.strip(); v = '' if v.startswith('# ') else v; kk = k.split(' ')[0]
        if not v: continue
        if kk in ('cerita', 'lagu', 'pilih', 'nama'): d[kk] = v
        elif kk == 'nasib': d['sesudah'] = v.lower() if v.lower() in ('hadap', 'kalah') else 'hadap'
        elif kk == 'calon': d['calon'][(re.findall(r'\d+', k) or [str(len(d['calon'])+1)])[0]] = v
        elif kk == 'dunia': W.append(('%d (%s)' % (no, k), v))
        elif kk == 'bentuk':
            n = re.sub(r'[^a-z_]', '', k[6:].strip().replace(' ', '_'))
            if not n: G.append('Baris %d: beri nama bendanya, misalnya "bentuk namabenda: ..."' % no); continue
            if n in KO._KE: G.append('Baris %d: nama %s sudah dipakai di daftar kata. Pakai nama lain' % (no, n)); continue
            try: KO.bentuk(v); d['bentuk'][n] = v
            except ValueError as e: G.append('Baris %d, bentuk %s: %s' % (no, n, e))
        elif kk == 'langkah':
            q = [x.strip().strip('"') for x in v.split('/', 1)]; nm = re.findall(r'\d+', k)
            if nm: d['acara'][int(nm[0])-1] = (None, q[0].upper()) if len(q) == 1 else (q[0].lower() or None, q[1].upper())
        elif kk in BAGIAN or kk in KE:
            b_ = KE.get(kk, kk)
            if b_ == 'sambung': d['kata'][b_] = [v.strip(' /')]; continue
            q = [x.strip().strip('"') for x in v.split('/', 1)]; d['kata'][b_].append((None, q[0].upper()) if len(q) == 1 else (q[0].lower() or None, q[1].upper()))
        elif kk in ('tokoh', 'musuh'):
            if kk == 'tokoh' and re.match(r'\s*ciri=', v): d['tokoh'].update(q.split('=', 1) for q in v.split() if '=' in q)
            else: TB.append((no, kk, v))
        elif kk == 'pasukan':
            for q in v.split():
                a, _, n = q.partition('='); a = {'pion': 'p', 'kuda': 'n', 'gajah': 'b', 'benteng': 'r', 'ratu': 'q', 'raja': 'k'}.get(a.lower())
                if not a or not n: G.append('Baris %d: tulis pasukan seperti pion=lilin' % no); continue
                TB.append((no, 'pasukan'+a, n))
        elif kk in ('rupa', 'main'): d[kk].update(q.split('=', 1) for q in v.lower().split() if '=' in q)
    for no, kk, v in TB:
        try:
            w = WU.baca(v, d['bentuk'])
            if kk.startswith('pasukan'): d['tokoh'].setdefault('pasukan', {})[kk[-1]] = w['apa']
            else: d['tokoh']['wujud' if kk == 'tokoh' else 'wujud_lawan'] = WU.tulis(w); (d['tokoh'].setdefault('warna', w['warna']) if kk == 'tokoh' and w.get('warna') else None)
        except ValueError as e: G.append('Baris %d, %s: %s' % (no, kk[:7], e))
    p = re.findall(r'\d+', d['pilih'][:4]); d['cerita'] = d['cerita'] or d['calon'].get(p[0] if p else '', '')
    if d['nama']: d['tokoh']['nama'] = d['nama']
    try: MA.cek(d['main'])
    except ValueError as e: G.append(str(e))
    for no, v in W:
        P = [q.strip() for q in v.split('|')]; w = re.findall(r'#[0-9a-fA-F]{6}\b', P[1]) if len(P) > 1 else []
        if len(P) != 3: G.append('Baris %s: dunia harus tiga bagian dipisah |  yaitu tempat | warna | benda' % no); continue
        t = P[0].lower().replace(' ', '_'); q = difflib.get_close_matches(t, TEMPAT, 1, .75)
        if not q: G.append('Baris %s: tempat "%s" tidak ada. Pilih: %s' % (no, P[0], ', '.join(TEMPAT))); continue
        if not 2 <= len(w) <= 4: G.append('Baris %s: tulis 2 sampai 3 warna seperti #1b2a3c di bagian tengah' % no); continue
        try: b = KO.tulis(KO.baca(P[2], d['bentuk']))
        except ValueError as e: G.append('Baris %s: %s' % (no, e)); continue
        d['dunia'].append(dict(tempat=q[0], cahaya=','.join(w), benda=b))
    d['galat'] = G; return d
def _sebut(teks):
    """Benda benda yang disebut di sebuah kalimat, Indonesia atau Inggris."""
    W = re.findall(r'[a-z_]+', teks.lower()); return {q for w in W for q in (w, KO._LAIN.get(w, ''), w[:-3] if w.endswith('nya') else '') if q}
def mutu(d):
    """(nilai 0 sampai 100, {bagian: nilai}, [saran]). Menilai apakah idenya kuat, bukan cuma baru."""
    c = d['cerita'].lower(); W = c.split(); R = {}; S = {}; nm = d['nama'].lower(); sb = _sebut(c); bd = [set(q.split()) & (set(KO.APA) | set(d['bentuk'])) for q in [w['benda'] for w in d['dunia']]]; tk = {str(d['tokoh'].get(k, '')).split(' ')[0] for k in ('wujud', 'wujud_lawan')}-{''}; nyata = (sb & (set(KO.APA) | set(d['bentuk']))) | {q for q in tk if q in c}
    R['nyata'] = min(1., len(nyata)/2)*(0. if any(q in c for q in HAMPA) else 1.); S['nyata'] = 'Ceritanya masih kabur. Sebut paling sedikit dua benda sungguhan dari duniamu, dan buang kata hampa seperti perjuangan atau kekuatan'
    R['masalah'] = 1. if re.search(r'\b(tapi|tetapi|padahal|namun|sedangkan|but|yet|except)\b', c) else 0.; S['masalah'] = 'Belum ada yang menghalangi tokohnya. Tulis: dia mau ..., TAPI ...'
    R['kejutan'] = 1. if re.search(r'\b(sampai|ternyata|akhirnya|malah|justru|until|turns out|instead|so it)\b', c) else 0.; S['kejutan'] = 'Akhirnya belum ada atau bisa ditebak. Tambahkan apa yang TERNYATA terjadi'
    R['menyatu'] = sum(bool(q & (sb | tk | nyata)) for q in bd)/max(1, len(bd)); S['menyatu'] = 'Benda di duniamu tidak ada hubungannya dengan ceritanya. Paling sedikit separuh dunia harus berisi benda yang disebut di ceritamu, atau tokohmu sendiri'
    l = d['lagu'].lower(); R['lagu'] = (.4 if len(l.split()) >= 8 else 0.)+(.6 if re.search(r'hentak|puncak|drop|ledak|hening|detik|beat|bass|pukul', l) else 0.); S['lagu'] = 'Baris lagu harus menyebut apa yang terjadi di layar saat hentakan terbesarnya'
    T = _kata_semua(d); kl = [((a or '')+' '+(b or '')).split() for a, b in T]; pjg = sum(len(q) >= 3 for q in kl)/max(1, len(kl)); R['terbaca'] = min(1., pjg/.55)*(1. if nm and any(nm in ' '.join(q).lower() for q in kl[:2]) else .5); S['terbaca'] = 'Kata di layarnya terlalu putus putus. Perkenalkan nama tokohnya di baris kenal, dan jadikan lebih dari separuh barisnya potongan kalimat berisi 3 kata atau lebih'
    w = dict(nyata=.18, masalah=.16, kejutan=.16, menyatu=.18, lagu=.14, terbaca=.18); n = 100*sum(w[k]*R[k] for k in R); return n, {k: round(100*v) for k, v in R.items()}, [S[k] for k in sorted(R, key=lambda k: R[k]) if R[k] < .6]
def _kata_semua(d):
    k = d['kata']; return k['buka']+k['naik']+[d['acara'][i] for i in sorted(d.get('acara', {}))]+k['tegang']+k.get('tebak', [])+k.get('salah', [])+k.get('puncak', [])+k['balik']+k['tanya']
def periksa(d, K, naskah=None, bahasa='en', bebas=False):
    """(masalah, catatan). K bahan kocokan. bebas=True melewati kewajiban memakai bahan kocokan."""
    M = list(d['galat']); I = []; W = d['kata']; L = lalu(naskah); NB = len(_baca(os.path.join(DIR, 'mesin', 'sudah_ada.json'), []))   # contoh bawaan selalu ikut dibandingkan
    if len(d['lagu'].split()) < 6: M.append('lagu masih kosong. Tulis satu kalimat: rasanya seperti apa, dan apa yang terjadi di hentakan terbesarnya')
    C = [v for _, v in sorted(d['calon'].items())]
    if len(C) < 3: M.append('Baru %d calon ide. Tulis tiga, ide pertama biasanya yang paling umum' % len(C))
    for i, x in enumerate(C):
        if len(x.split()) < 10: M.append('calon %d terlalu pendek. Tulis siapa mau apa, tapi apa, sampai apa' % (i+1))
        for j in range(i):
            if difflib.SequenceMatcher(None, _bersih(C[j]), _bersih(x)).ratio() > .62: M.append('calon %d dan %d hampir sama. Karang yang benar benar lain' % (j+1, i+1))
    if len(C) >= 3 and (not d['cerita'] or len(d['pilih'].split()) < 6): M.append('pilih belum lengkap. Tulis nomornya dan kenapa dua calon lain kalah')
    if not d['tokoh'].get('wujud'): M.append('tokoh masih kosong. Tulis badannya, misalnya nama satu benda, lalu mata=2 kaki=2 dan seterusnya')
    else:
        w = WU.baca(d['tokoh']['wujud'], d['bentuk'])
        if w['apa'] in ('pion', 'kuda', 'gajah', 'benteng', 'ratu', 'raja') and len([k for k in w if k in WU.TAMBAH]) < 2: M.append('Tokohnya masih buah catur biasa. Pakai benda atau makhluk lain, atau beri paling sedikit dua tambahan')
        q = next((n for n, s_ in L[:NB]+L[NB:][-8:] if w['apa'] in (s_.get('tokoh') or [[]])[0]), None)
        if q: M.append('Badan tokoh "%s" sudah dipakai di %s. Pakai benda lain' % (w['apa'], q))
        if not w.get('mata') and not w.get('kaki'): I.append('Tokohmu tanpa mata dan kaki. Boleh, tapi penonton lebih cepat sayang pada yang punya wajah')
    if not re.fullmatch(r"[A-Za-z0-9'\- ]{2,9}", d['nama'] or ''): M.append('nama harus 2 sampai 9 huruf')
    elif W['buka'] and d['nama'].lower() not in ((W['buka'][0][0] or '')+' '+(W['buka'][0][1] or '')).lower(): M.append('Baris kenal harus menyebut nama tokohnya, %s' % d['nama'])
    if K.get('acara') and len(d['acara']) < (3 if len(K['acara']) >= 4 else min(2, len(K['acara']))): M.append('Baru %d baris langkah yang terisi. Isi paling sedikit %d, supaya katanya menceritakan yang terjadi di papan dan penonton tidak menunggu lama tanpa cerita' % (len(d['acara']), 3 if len(K['acara']) >= 4 else min(2, len(K['acara']))))
    if any(i not in [q[0]-1 for q in K.get('acara', [])] for i in d['acara']) and K.get('acara'): M.append('Nomor langkah yang boleh diberi kata: '+', '.join(str(q[0]) for q in K['acara']))
    if d['main'].get('cara') and d['main']['cara'] != K.get('main', {}).get('cara'): M.append('cara main tidak bisa diganti di sini karena papannya ikut berubah. Jalankan: python buat.py ide %s baru --main %s' % (naskah or 'judul.py', d['main']['cara']))
    if len(d['dunia']) < 3: M.append('Baru %d dunia yang terbaca. Butuh 3 sampai 5' % len(d['dunia']))
    if len(d['dunia']) > 6: M.append('Terlalu banyak dunia, penonton bingung. Paling banyak 5')
    B = [{q['apa'] for q in KO.baca(w['benda'], d['bentuk'])} for w in d['dunia']]; semua = set().union(*B) if B else set(); semua |= {str(d['tokoh'].get(k, '')).split(' ')[0] for k in ('wujud', 'wujud_lawan')}-{''}
    kc = [q for q in K.get('benda', [])+K.get('badan', []) if q in semua]
    if not bebas and len(set(kc)) < 2 and d['dunia']: M.append('Baru memakai %d benda dari bahan acak. Pakai paling sedikit 2 dari: %s' % (len(set(kc)), ', '.join(K['benda']+K.get('badan', []))))
    if len(d['dunia']) >= 3:
        if len({w['tempat'] for w in d['dunia']}) < min(3, len(d['dunia'])): M.append('Tempatnya terlalu seragam. Pakai paling sedikit 3 tempat berbeda')
        sn = [q['susun'] for w in d['dunia'] for q in KO.baca(w['benda'], d['bentuk'])]
        if len(set(sn)) < min(3, len(sn)): M.append('Susunan bendanya terlalu seragam. Pakai paling sedikit 3 susunan berbeda')
        tr = [max(colorsys.rgb_to_hsv(*(int(q[i:i+2], 16)/255 for i in (1, 3, 5)))[2] for q in w['cahaya'].split(',')[:2]) for w in d['dunia']]
        if max(tr) < .55: M.append('Semua dunia gelap. Beri paling sedikit satu dunia cakrawala yang terang, dunia itu jadi pembuka')
        for i, a in enumerate(d['dunia']):
            for j in range(i): c = d['dunia'][j]; (M.append('Dunia %d dan %d sama persis' % (j+1, i+1)) if (a['tempat'], a['benda']) == (c['tempat'], c['benda']) else None)
    for k, n, t in (('buka', 1, 'kenal'), ('naik', 2, 'mau dan halang'), ('tegang', 1, 'tegang'), ('puncak', 1, 'puncak'), ('balik', 2, 'balik 1 dan balik 2'), ('tanya', 1, 'tanya'), ('sambung', 1, 'sambung'))+((('salah', 1, 'salah'),) if K.get('main', {}).get('cara') in ('tebak', 'andai') else ())+((('tebak', 1, 'tebak'),) if K.get('main', {}).get('cara') == 'tebak' else ()):
        if len(W[k]) < n: M.append('Kata %s masih kosong' % t)
    if W['tanya'] and not W['tanya'][0][1].endswith('?'): M.append('tanya harus berupa pertanyaan ke penonton dan diakhiri tanda tanya')
    if W['sambung'] and len(W['sambung'][0]) > 26: M.append('sambung terlalu panjang. Paling banyak 26 huruf')
    bank = {q for a in CE.ALUR.values() for t in ([a] if 'buka' in a else a.values()) for n, x in t.items() if n != 'sambung' for c, b in CE._(x) if b and 'NAMA' not in b for q in (_bersih((c or '')+' '+b), _bersih(b)) if ' ' in q}; dulu = {q: n for n, s in L for q in s['kata']}; T = _kata_semua(d); lihat = {}
    for kc_, bs in T:
        u = _bersih(((kc_ or '')+' '+(bs or '')))
        if not bs: M.append('Ada baris tanpa KATA BESAR sesudah garis miring'); continue
        if len(bs) > 14: M.append('"%s" %d huruf. Paling banyak 14, lebih enak di bawah 12' % (bs, len(bs)))
        if kc_ and len(kc_) > 22: M.append('"%s" terlalu panjang untuk kata kecil. Paling banyak 22 huruf' % kc_)
        if _bersih(bs) in KLISE or u in KLISE: M.append('"%s" klise. Orang sudah melihatnya di ribuan video. Tulis yang hanya mungkin muncul di cerita ini' % bs)
        elif _bersih(bs) in bank or u in bank: M.append('"%s" adalah kata cadangan mesin. Tulis katamu sendiri' % bs)
        elif re.sub(r'[^a-z ]', '', u) in dulu: M.append('"%s" sudah dipakai di %s' % (u, dulu[re.sub(r'[^a-z ]', '', u)]))
        if bs in lihat: M.append('"%s" dipakai dua kali' % bs)
        lihat[bs] = 1
    try: RU.cek(d['rupa'])
    except ValueError as e: M.append(str(e))
    if d['rupa'].get('awal', 'langit') not in RU.AWAL: M.append('rupa awal=%s tidak ada. Pilih: %s' % (d['rupa']['awal'], ', '.join(RU.AWAL)))
    if d['tokoh'].get('ciri', 'syal') not in ('syal', 'jubah', 'lentera', 'mahkota', 'panji'): M.append('tokoh ciri salah satu dari syal, jubah, lentera, mahkota, panji')
    if not re.fullmatch(r'#[0-9a-fA-F]{6}', d['tokoh'].get('warna', '#d3141a')): M.append('tokoh warna harus seperti #1f6fe0')
    if d['dunia']:
        s = [[w['tempat'], sorted(BD._benda(w['benda']))] for w in d['dunia']]; H = sorted(((BD._dunia(s, q['dunia']), n) for n, q in L[:NB]+L[NB:][-14:] if q['dunia']), reverse=True)
        if H: I.append('Dunia paling mirip dengan %s, %d persen' % (H[0][1], 100*H[0][0]))
        if H and H[0][0] > .62: M.append('Dunianya %d persen mirip %s. Ganti bendanya, bukan hanya warnanya' % (100*H[0][0], H[0][1]))
    if not M:
        n, r, S = mutu(d); I.append('Mutu ide %d dari 100: %s' % (n, ', '.join('%s %d' % q for q in r.items())))
        if n < 72 or S and min(r.values()) < 50: M += ['Idenya sudah baru tapi masih lemah, nilainya %d. %s' % (n, q) for q in S[:2]] or ['Idenya masih lemah, nilainya %d' % n]
    if d['bentuk']: I.append('Benda buatan sendiri: '+', '.join(d['bentuk']))
    I.append('%d dunia, %d jenis benda, %d baris kata' % (len(d['dunia']), len(semua), len(T))); return M, I
def acak_tokoh(K):
    rd = random.Random(K['benih']+7); w = WU.acak(rd, K['badan'][0], K['warna']); m = WU.acak(rd, K['badan'][1], _hex(K['rona'][0]/360, .5, .35)); return dict(wujud=WU.tulis(w), wujud_lawan=WU.tulis(m), warna=K['warna'], nama='TIK')
def acak(K, benih=None):
    """Mengisi dunia tanpa model, untuk uji dan untuk pengguna yang cuma mau cepat. Ceritanya tetap memakai kata cadangan."""
    rd = random.Random(K['benih'] if benih is None else benih); D = []; kb = list(K['benda']); rd.shuffle(kb); st = list(K['susun'])+[q for q in rd.sample(list(KO.SUSUN), len(KO.SUSUN)) if q not in K['susun']]; gr = list(K['gerak'])+['diam']; tp = list(K['tempat'])
    for i in range(5):
        h = K['rona'][i % 3]/360+rd.uniform(-.03, .03); terang = i == 0 or rd.random() < .5; g = []
        for j in range(1 if rd.random() < .4 else 2): s = st[(2*i+j) % len(st)]; g.append(' '.join(filter(None, (kb[(2*i+j) % len(kb)], s, rd.choice(gr), rd.choice([None, None]+list(KO.BAHAN))))))
        D.append(dict(tempat=tp[i % len(tp)], cahaya=','.join((_hex(h+rd.choice((.0, .08, -.08)), rd.uniform(.4, .75), .42 if terang else .10), _hex(h, rd.uniform(.35, .7), .92 if terang else .5))), benda=KO.tulis(KO.baca(' + '.join(g)))))
    return D
