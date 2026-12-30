"""ide: memaksa tiap video lahir dari ide baru. Jalan tanpa Blender.

Mesin mengocok bahan yang tidak pernah sama dua kali, model menulis dunianya dan ceritanya di berkas teks, lalu mesin menolak
yang menyalin, yang klise, dan yang mirip video sebelumnya."""
import os, re, json, random, difflib, colorsys
from . import kosakata as KO, rupa as RU, beda as BD, cerita as CE
DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# sudut pandang dan aturan main. Ini pemicu berpikir, bukan kalimat untuk disalin.
SUDUT = ['yang bercerita adalah buah yang sudah dimakan', 'yang bercerita adalah raja yang kalah', 'yang bercerita adalah petak kosong yang ditinggalkan', 'diceritakan seperti surat yang tidak pernah dikirim', 'diceritakan seperti laporan orang hilang', 'diceritakan seperti dongeng sebelum tidur yang berubah gelap', 'diceritakan seperti pengakuan di ruang sidang', 'diceritakan seperti pesan suara dari masa lalu', 'diceritakan seperti petunjuk memasak atau merakit barang', 'diceritakan seperti hitungan mundur', 'diceritakan seperti aturan rumah yang dilanggar satu per satu', 'diceritakan seperti ramalan cuaca', 'diceritakan seperti permintaan maaf yang tidak tulus', 'diceritakan seperti lelang', 'diceritakan seperti pidato di pesta perpisahan', 'diceritakan oleh saksi yang tidak bisa dipercaya', 'diceritakan dari akhir ke awal', 'diceritakan sebagai pertanyaan yang tidak dijawab', 'diceritakan seperti catatan di pintu kulkas', 'diceritakan oleh orang yang pura pura tidak peduli', 'diceritakan seperti janji yang diucapkan terlalu cepat', 'diceritakan seperti daftar barang yang harus dibawa', 'diceritakan sebagai obrolan dua orang yang saling memotong', 'diceritakan seperti mimpi yang berulang', 'diceritakan seperti pelajaran sekolah hari pertama', 'diceritakan oleh lawan yang masih yakin menang']
RASA = ['menyesal', 'cemburu', 'lega', 'malu', 'serakah', 'rindu', 'sabar yang mengerikan', 'puas diam diam', 'panik', 'sombong', 'setia', 'curiga', 'bosan', 'berani karena tidak punya pilihan', 'geli', 'dikhianati', 'dingin', 'bangga yang disembunyikan', 'takut ketahuan', 'pasrah']
ATURAN = ['tidak ada satu pun kata tentang perang', 'tidak ada kata raja, ratu, atau mahkota', 'semua kata besar paling banyak 7 huruf', 'satu benda muncul di semua dunia, dan nasibnya berubah', 'tiap dunia lebih kecil dari dunia sebelumnya', 'tiap dunia lebih tinggi dari dunia sebelumnya', 'warnanya bergerak dari dingin ke panas', 'warnanya bergerak dari panas ke dingin', 'dunia terakhir adalah dunia pertama yang sudah rusak', 'semua benda berasal dari satu rumah', 'semua benda berasal dari satu profesi', 'semua benda adalah barang yang bisa hilang', 'semua benda bisa bersuara', 'semua benda menunggu sesuatu', 'ada satu benda yang tidak cocok, dan itulah tokohnya', 'tokohnya tidak pernah disebut', 'ceritanya punya satu kebohongan yang baru ketahuan di akhir', 'kata pertama dan kata terakhir berlawanan arti']
KLISE = 'watch me|never give up|the end|game over|no mercy|born to win|the king|the queen|legend|unstoppable|i am king|who is next|bow down|no fear|dark horse|the chosen one|rise up|just wait|beast mode|too late|goodbye|the beginning|this is war|revenge|destiny|the hero|the villain|power|silence|lihat aku|tamat|balas dendam|takdir|pahlawan|penjahat|sang raja|tanpa ampun|jangan menyerah'.split('|')
BAGIAN = ('buka', 'naik', 'tegang', 'balik', 'tanya', 'sambung')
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
    n = os.path.basename(naskah) if naskah else None; return [(r['naskah'], r['sidik']) for r in _baca(riwayat(), []) if r.get('sidik') and r['naskah'] != n]+[(r['naskah'], r['sidik']) for r in _baca(os.path.join(DIR, 'mesin', 'sudah_ada.json'), [])]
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
def kocok(naskah, benih=None):
    """Bahan acak untuk satu video. Dikocok dari keadaan komputer, jadi model yang selalu menjawab sama pun mendapat bahan berbeda."""
    rd = random.Random(benih) if benih is not None else random.SystemRandom(); L = lalu(naskah)[-8:]; pb = {w for _, s in L for t, b in s['dunia'] for q in b for w in q.split()}; pr = [s['rupa'] for _, s in L if len(s['rupa']) > 2]; pw = [s['pembuka'][2] for _, s in L if len(s['pembuka']) > 2]
    def ambil(D, n, buang=()): D = list(D); rd.shuffle(D); D.sort(key=lambda q: sum(q == w for w in buang)); return D[:n]
    H = rd.random(); rona = [int(360*((H+d) % 1)) for d in rd.choice(((0, .5, .08), (0, .33, .66), (0, .08, .55), (0, .42, .5), (0, .92, .5)))]
    bukan = ('pion', 'kuda', 'gajah', 'benteng', 'ratu', 'raja', 'petak'); buang = [q for q in KO.APA if q in pb]
    return dict(sudut=ambil(SUDUT, 2), rasa=ambil(RASA, 2), aturan=ambil(ATURAN, 1), benda=ambil([q for q in KO.APA if q not in bukan], 9, buang), susun=ambil(KO.SUSUN, 5), gerak=ambil([q for q in KO.GERAK if q != 'diam'], 4), tempat=ambil(TEMPAT, 5, [t for _, s in L[-3:] for t, b in s['dunia']]), rona=rona,
        rupa=dict(buah=ambil(RU.BUAH, 1, [r[0] for r in pr])[0], huruf=ambil(RU.HURUF, 1, [r[1] for r in pr])[0], gaya=ambil(RU.GAYA, 1, [r[2] for r in pr])[0], awal=ambil(RU.AWAL, 1, pw)[0], irama=rd.choice(('cepat', 'sedang', 'lambat', 'menanjak'))), ciri=rd.choice(('syal', 'jubah', 'lentera', 'panji', 'mahkota')), warna=_hex(rona[1]/360, .82, .82), benih=rd.randrange(10**6))
TEMPAT = ('gurun', 'es', 'hutan', 'angkasa', 'bawah_laut', 'gua', 'awan', 'perpustakaan')+tuple(KO.TEMPAT_BARU)
def _hex(h, s, v): return '#%02x%02x%02x' % tuple(int(255*q+.5) for q in colorsys.hsv_to_rgb(h % 1, s, v))
def _rona(d): return next(n for b, n in ((18, 'merah'), (42, 'jingga'), (68, 'kuning'), (95, 'hijau muda'), (150, 'hijau'), (185, 'toska'), (220, 'biru muda'), (255, 'biru tua'), (285, 'ungu'), (330, 'merah muda'), (361, 'merah')) if d < b)
def kejadian(L, fen=None):
    """Fakta partai dalam kalimat biasa: siapa memakan apa yang mahal, berapa skak, dan bagaimana berakhir."""
    import chess; b = chess.Board(fen) if fen else chess.Board(); NM = {5: 'ratu', 4: 'benteng', 3: 'gajah', 2: 'kuda', 1: 'pion', 6: 'raja'}; W = {True: 'putih', False: 'hitam'}; F = []; sk = [0, 0]; raja = {True: 0, False: 0}
    for i, s in enumerate(L):
        m = b.parse_san(s); q = b.piece_at(m.from_square); x = b.piece_at(m.to_square); no = '%d%s ' % (b.fullmove_number, '.' if b.turn else '...')
        if q.piece_type == 6 and not b.is_castling(m): raja[b.turn] += 1
        if x and x.piece_type > q.piece_type and x.piece_type >= 4 or x and x.piece_type == 5: F.append('%s%s: %s %s memakan %s' % (no, s, NM[q.piece_type], W[b.turn], NM[x.piece_type]))
        if m.promotion: F.append('%s%s: pion jadi %s' % (no, s, NM[m.promotion]))
        b.push(m); sk[not b.turn] += b.is_check()
    F += ['Raja %s terpaksa berjalan %d kali' % (W[w], n) for w, n in raja.items() if n > 1]+['%s memberi skak %d kali' % (W[bool(w)].capitalize(), n) for w, n in enumerate(sk) if n > 1]
    if b.is_checkmate(): p = [q for q in b.piece_map().values() if q.color != b.turn]; F.append('Berakhir skakmat oleh %s. %s tinggal punya %d buah, %s %d buah' % (W[not b.turn], W[not b.turn].capitalize(), len(p), W[b.turn], len(b.piece_map())-len(p)))
    return F
def formulir(naskah, K, fakta, langkah, bahasa='en'):
    r = K['rupa']; b = ['# IDE UNTUK %s. Isi bagian yang kosong, simpan, lalu jalankan: python buat.py ide %s periksa' % (os.path.basename(naskah), naskah), '# Baris yang diawali # diabaikan. Jangan mengubah nama di sebelah kiri tanda titik dua.', '#',
        '# YANG TERJADI DI PARTAI INI']+['#   '+q for q in fakta]+['#   Langkahnya: '+' '.join(langkah), '#', '# BAHAN ACAK UNTUK VIDEO INI (dikocok baru tiap kali)', '#   Cara bercerita, pilih satu : '+' ATAU '.join(K['sudut']), '#   Rasa, pilih satu           : '+' ATAU '.join(K['rasa']), '#   Aturan main                : '+K['aturan'][0], '#   Benda, pakai paling sedikit 3 : '+', '.join(K['benda']), '#   Susunan yang disarankan    : '+', '.join(K['susun']), '#   Gerak yang disarankan      : '+', '.join(K['gerak']), '#   Tempat yang disarankan     : '+', '.join(K['tempat']), '#   Warna yang disarankan      : '+', '.join('%s (%s)' % (_rona(q), _hex(q/360, .7, .8)) for q in K['rona']), '#',
        '# CARA BERPIKIR: ambil SATU kejadian di partai. Apa rasanya? Benda sehari hari apa yang mengalami hal yang sama?', '# Bangun semua dunia dari benda itu dan akibatnya. Dunia berikutnya harus terjadi KARENA dunia sebelumnya.', '',
        '# Satu kalimat: siapa, mau apa, apa yang berubah. Tanpa kata catur.', 'cerita: ', '',
        '# 4 sampai 6 dunia. Tulis: tempat | 2 sampai 3 warna (#langit #cakrawala #lampu) | benda', '# Satu gugus benda = NAMA SUSUNAN JUMLAH UKURAN BAHAN GERAK, urutan bebas, yang tidak perlu boleh dihapus. Gabung gugus dengan +', '# Daftar kata: python buat.py benda']+['dunia %d: ' % (i+1) for i in range(5)]+['',
        '# Benda yang tidak ada di daftar boleh dibuat sendiri, lalu dipakai namanya di dunia. Cara menulisnya: python buat.py benda bentuk', '# bentuk namabendamu: ', '',
        '# Kata di layar, bahasa %s. Tulis: kata kecil / KATA BESAR. Kata besar paling banyak 12 huruf.' % dict(en='Inggris', id='Indonesia')[bahasa], '# Dibaca dari buka sampai tanya harus jadi satu cerita, dan sambung harus nyambung lagi ke buka.', 'buka: ']+['naik %d: ' % (i+1) for i in range(6)]+['tegang: ']+['balik %d: ' % (i+1) for i in range(3)]+['tanya: ', '# sambung hanya kata kecil, tanpa garis miring', 'sambung: ', '',
        '# Sudah diacakkan supaya beda dari video sebelumnya. Boleh diganti kalau tidak cocok dengan ceritamu.', 'tokoh: ciri=%s warna=%s' % (K['ciri'], K['warna']), 'rupa: '+' '.join('%s=%s' % q for q in r.items()), '']
    return '\n'.join(b)
def baca(teks):
    """Isi berkas ide jadi dict. Kesalahan dikumpulkan, bukan dilempar satu satu."""
    d = dict(cerita='', dunia=[], bentuk={}, kata={k: [] for k in BAGIAN}, tokoh={}, rupa={}); G = []; W = []
    for no, l in enumerate(teks.splitlines(), 1):
        l = l.strip().strip('`')
        if not l or l.startswith('#') or ':' not in l: continue
        k, v = l.split(':', 1); k = _bersih(k); v = v.strip(); kk = k.split(' ')[0]
        if not v: continue
        if kk == 'cerita': d['cerita'] = v
        elif kk == 'dunia': W.append(('%d (%s)' % (no, k), v))
        elif kk == 'bentuk':
            n = re.sub(r'[^a-z_]', '', k[6:].strip().replace(' ', '_'))
            if not n: G.append('Baris %d: beri nama bendanya, misalnya "bentuk namabenda: ..."' % no); continue
            if n in KO._KE: G.append('Baris %d: nama %s sudah dipakai di daftar kata. Pakai nama lain' % (no, n)); continue
            try: KO.bentuk(v); d['bentuk'][n] = v
            except ValueError as e: G.append('Baris %d, bentuk %s: %s' % (no, n, e))
        elif kk in BAGIAN:
            if kk == 'sambung': d['kata'][kk] = [v.strip(' /')]; continue
            q = [x.strip().strip('"') for x in v.split('/', 1)]; d['kata'][kk].append((None, q[0].upper()) if len(q) == 1 else (q[0].lower() or None, q[1].upper()))
        elif kk in ('tokoh', 'rupa'): d[kk].update(q.split('=', 1) for q in v.split() if '=' in q)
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
def _kata_semua(d): return [q for k in BAGIAN[:-1] for q in d['kata'][k]]
def periksa(d, K, naskah=None, bahasa='en', bebas=False):
    """(masalah, catatan). K bahan kocokan. bebas=True melewati kewajiban memakai bahan kocokan."""
    M = list(d['galat']); I = []; W = d['kata']; L = lalu(naskah)
    if len(d['cerita'].split()) < 5: M.append('cerita masih kosong atau terlalu pendek. Tulis satu kalimat utuh')
    if len(d['dunia']) < 4: M.append('Baru %d dunia yang terbaca. Butuh 4 sampai 6' % len(d['dunia']))
    B = [{q['apa'] for q in KO.baca(w['benda'], d['bentuk'])} for w in d['dunia']]; semua = set().union(*B) if B else set()
    kc = [q for q in K.get('benda', []) if q in semua]
    if not bebas and len(kc) < 3 and d['dunia']: M.append('Baru memakai %d benda dari bahan acak. Pakai paling sedikit 3 dari: %s' % (len(kc), ', '.join(K['benda'])))
    if len(d['dunia']) >= 4:
        if len({w['tempat'] for w in d['dunia']}) < 3: M.append('Tempatnya terlalu seragam. Pakai paling sedikit 3 tempat berbeda')
        sn = [q['susun'] for w in d['dunia'] for q in KO.baca(w['benda'], d['bentuk'])]
        if len(set(sn)) < 3: M.append('Susunan bendanya terlalu seragam. Pakai paling sedikit 3 susunan berbeda')
        tr = [max(colorsys.rgb_to_hsv(*(int(q[i:i+2], 16)/255 for i in (1, 3, 5)))[2] for q in w['cahaya'].split(',')[:2]) for w in d['dunia']]
        if max(tr) < .55: M.append('Semua dunia gelap. Beri paling sedikit satu dunia cakrawala yang terang, dunia itu jadi pembuka')
        for i, a in enumerate(d['dunia']):
            for j in range(i): c = d['dunia'][j]; (M.append('Dunia %d dan %d sama persis' % (j+1, i+1)) if (a['tempat'], a['benda']) == (c['tempat'], c['benda']) else None)
    for k, n in (('buka', 1), ('naik', 4), ('tegang', 1), ('balik', 2), ('tanya', 1), ('sambung', 1)):
        if len(W[k]) < n: M.append('%s butuh %d baris, baru %d' % (k, n, len(W[k])))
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
        s = [[w['tempat'], sorted(BD._benda(w['benda']))] for w in d['dunia']]; H = sorted(((BD._dunia(s, q['dunia']), n) for n, q in L[-14:] if q['dunia']), reverse=True)
        if H: I.append('Dunia paling mirip dengan %s, %d persen' % (H[0][1], 100*H[0][0]))
        if H and H[0][0] > .62: M.append('Dunianya %d persen mirip %s. Ganti bendanya, bukan hanya warnanya' % (100*H[0][0], H[0][1]))
    if d['bentuk']: I.append('Benda buatan sendiri: '+', '.join(d['bentuk']))
    I.append('%d dunia, %d jenis benda, %d baris kata' % (len(d['dunia']), len(semua), len(T))); return M, I
def acak(K, benih=None):
    """Mengisi dunia tanpa model, untuk uji dan untuk pengguna yang cuma mau cepat. Ceritanya tetap memakai kata cadangan."""
    rd = random.Random(K['benih'] if benih is None else benih); D = []; kb = list(K['benda']); rd.shuffle(kb); st = list(K['susun'])+[q for q in rd.sample(list(KO.SUSUN), len(KO.SUSUN)) if q not in K['susun']]; gr = list(K['gerak'])+['diam']; tp = list(K['tempat'])
    for i in range(5):
        h = K['rona'][i % 3]/360+rd.uniform(-.03, .03); terang = i == 0 or rd.random() < .5; g = []
        for j in range(1 if rd.random() < .4 else 2): s = st[(2*i+j) % len(st)]; g.append(' '.join(filter(None, (kb[(2*i+j) % len(kb)], s, rd.choice(gr), rd.choice([None, None]+list(KO.BAHAN))))))
        D.append(dict(tempat=tp[i % len(tp)], cahaya=','.join((_hex(h+rd.choice((.0, .08, -.08)), rd.uniform(.4, .75), .42 if terang else .10), _hex(h, rd.uniform(.35, .7), .92 if terang else .5))), benda=KO.tulis(KO.baca(' + '.join(g)))))
    return D
