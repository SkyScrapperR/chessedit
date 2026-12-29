"""motif: membaca APA YANG ISTIMEWA dari satu partai, lalu menerjemahkannya jadi adegan yang cuma cocok untuk partai itu.

Semua dihitung dari papan, tidak ada yang ditebak. Jalan tanpa Blender."""
import chess
HARGA = dict(p=1, n=3, b=3, r=5, q=9, k=99); HURUF = dict(p='pion', n='kuda', b='gajah', r='benteng', q='ratu', k='raja')
# kunci: (adegan yang menerjemahkannya, dunia (tempat, cahaya, benda, aksi, kamera), kata (kecil en, besar en, kecil id, besar id))
MOTIF = dict(
    korban=(['jatuh', 'domino'], ('es', 'pucat', 'nisan', 'diam', 'mundur'), [('take me', 'INSTEAD', 'ambil', 'AKU SAJA'), ('worth more', 'GONE', 'lebih berharga', 'HILANG')]),
    promosi_aneh=(['bayangan', 'tangga'], ('awan', 'emas', 'mahkota', 'terbang', 'naik'), [('they wanted', 'A QUEEN', 'mereka mau', 'RATU'), ('i chose', 'THIS', 'kupilih', 'INI')]),
    promosi=(['tangga', 'bayangan'], ('awan', 'fajar', 'gerbang', 'terbang', 'naik'), [('look what', 'I BECAME', 'lihat', 'AKU KINI'), ('one step', 'FROM GOLD', 'selangkah dari', 'EMAS')]),
    mat_sesak=(['bola_kaca', 'kurungan'], ('gua', 'merah', 'patung', 'diam', 'orbit'), [('his own', 'WALLS', 'temboknya', 'SENDIRI'), ('no room', 'TO BREATHE', 'tak ada', 'RUANG')]),
    mat=(['kurungan', 'gelombang'], ('gurun', 'merah', 'mahkota', 'hantam', 'turun'), [('nowhere', 'TO GO', 'tak ada', 'JALAN'), ('it was', 'OVER', 'semua', 'SELESAI')]),
    garpu=(['terbalik', 'gelombang'], ('hutan', 'merah', 'gerbang', 'lompat', 'orbit'), [('pick', 'ONE', 'pilih', 'SATU'), ('two crowns', 'ONE KNIFE', 'dua mahkota', 'SATU PISAU')]),
    terikat=(['rantai', 'bola_kaca'], ('gua', 'malam', 'pilar', 'diam', 'dorong'), [('do not', 'MOVE', 'jangan', 'BERGERAK'), ('held', 'IN PLACE', 'terkunci', 'DI SINI')]),
    beruntun=(['domino', 'gelombang'], ('gurun', 'senja', 'pasukan', 'maju', 'samping'), [('one', 'BY ONE', 'satu', 'PER SATU'), ('who is', 'NEXT?', 'siapa', 'BERIKUTNYA?')]),
    menunggu=(['bola_kaca', 'bayangan'], ('perpustakaan', 'emas', 'jam', 'diam', 'dorong'), [('they', 'FORGOT ME', 'mereka', 'LUPA AKU'), ('i just', 'WAITED', 'aku cuma', 'MENUNGGU')]),
    pengembara=(['tangga', 'kota'], ('gurun', 'fajar', 'gerbang', 'maju', 'mundur'), [('never', 'STOPPED', 'tak pernah', 'BERHENTI'), ('so far', 'FROM HOME', 'jauh dari', 'RUMAH')]),
    menyusup=(['terbalik', 'kota'], ('hutan', 'malam', 'lentera', 'lompat', 'dorong'), [('behind', 'YOUR LINES', 'di belakang', 'BARISANMU'), ('already', 'INSIDE', 'sudah', 'DI DALAM')]),
    skak_bertubi=(['gelombang', 'domino'], ('es', 'ungu', 'pilar', 'hantam', 'turun'), [('again', 'AND AGAIN', 'lagi', 'DAN LAGI'), ('run', 'LITTLE KING', 'lari', 'RAJA KECIL')]),
    langkah_diam=(['gelombang', 'bayangan'], ('awan', 'pucat', 'kosong', 'diam', 'mundur'), [('it made', 'NO SOUND', 'tanpa', 'SUARA'), ('so quiet', 'IT HURTS', 'terlalu', 'SUNYI')]),
    raja_berjalan=(['kota', 'tangga'], ('es', 'malam', 'pasukan', 'maju', 'mundur'), [('kings', "DON'T WALK", 'raja tak', 'BERJALAN'), ('this one', 'DID', 'yang ini', 'BERJALAN')]),
    bertahan=(['kota', 'bayangan'], ('bawah_laut', 'malam', 'patung', 'terbang', 'naik'), [('still', 'STANDING', 'masih', 'BERDIRI'), ('last one', 'LEFT', 'yang', 'TERSISA')]))
def baca(L, H, fen=None):
    """[(kunci motif, kalimat fakta)] dari yang paling jarang terjadi. L daftar SAN, H hasil rancang.kisah."""
    b = chess.Board(fen) if fen else chess.Board(); R = []; w = H['warna']; k = H['kunci']; P = chess.parse_square(H['asal']); no = lambda i: '%d%s %s' % (i//2+1, '.' if i % 2 == 0 else '...', L[i]); ikat = skak = makan = 0; Lm = []; nama = HURUF[H['buah']]
    for i, s in enumerate(L):
        m = b.parse_san(s); hero = i in H['gerak']
        if H['gugur'] is None or i <= H['gugur']:
            if b.turn == w and b.piece_at(P) and b.piece_at(P).color == w and b.is_pinned(w, P): ikat += 1; Lm.append(i)
        if hero:
            if b.is_capture(m): makan += 1
            P = m.to_square if not b.is_castling(m) or H['buah'] == 'k' else chess.square(5 if b.is_kingside_castling(m) else 3, chess.square_rank(P))
        b.push(m); skak += hero and b.is_check()
    akhir = b; milik = akhir.is_checkmate() and akhir.turn != w
    if milik:
        kr = akhir.king(not w); tet = list(chess.SquareSet(chess.BB_KING_ATTACKS[kr])); sendiri = sum(1 for q in tet if akhir.piece_at(q) and akhir.piece_at(q).color != w)
        if sendiri >= len(tet)-1 and sendiri >= 3: R.append(('mat_sesak', '%s mat, dan %d dari %d petak lari raja ditutup buahnya sendiri' % (no(len(L)-1), sendiri, len(tet))))
    if H['jadi'] != H['buah']: R.append(('promosi_aneh', 'Pion naik jadi %s, bukan ratu' % HURUF[H['jadi']]) if H['jadi'] != 'q' else ('promosi', 'Pion sampai di ujung dan jadi ratu'))
    if H['gugur'] is not None and H['gugur'] == k+1 and HARGA[H['jadi']] >= 3: R.append(('korban', '%s dikorbankan di %s, langsung dimakan %s' % (HURUF[H['jadi']].capitalize(), no(k), no(k+1))))
    if H['buah'] == 'k' and len(H['gerak']) >= 3: R.append(('raja_berjalan', 'Raja berjalan %d langkah sendiri' % len(H['gerak'])))
    if ikat: R.append(('terikat', '%s terikat (pin) selama %d giliran, mulai langkah %d' % (nama.capitalize(), ikat, Lm[0]//2+1)))
    if len(H['ke']) >= 2: R.append(('garpu', '%s menyerang %s sekaligus' % (no(k), ' dan '.join(H['ke']))))
    if skak >= 3: R.append(('skak_bertubi', '%s memberi skak %d kali' % (nama.capitalize(), skak)))
    if makan >= 3: R.append(('beruntun', '%s memakan %d buah' % (nama.capitalize(), makan)))
    if H['gerak'][0] >= 18: R.append(('menunggu', '%s baru bergerak di langkah %d' % (nama.capitalize(), H['gerak'][0]//2+1)))
    if len(H['gerak']) >= 5: R.append(('pengembara', '%s bergerak %d kali' % (nama.capitalize(), len(H['gerak']))))
    if milik: R.append(('mat', '%s skakmat' % no(len(L)-1)))
    if '+' not in L[k] and '#' not in L[k] and 'x' not in L[k]: R.append(('langkah_diam', '%s tidak memakan dan tidak memberi skak' % no(k)))
    c = chess.Board(fen) if fen else chess.Board()
    for s in L[:k+1]: m = c.parse_san(s); c.push(m)
    if H['buah'] != 'p' and (chess.square_rank(m.to_square) if w else 7-chess.square_rank(m.to_square)) >= 5: R.append(('menyusup', '%s mendarat di %s, jauh di wilayah lawan' % (nama.capitalize(), chess.square_name(m.to_square))))
    if not R: R.append(('bertahan', '%s tetap di papan sampai akhir' % nama.capitalize()))
    return R
def cetak(M):
    print('Yang istimewa dari partai ini:')
    for k, f in M: a, d, _ = MOTIF[k]; print('  %-14s %s.\n%17sterjemahan: %s, atau dunia(tempat=%r, cahaya=%r, benda=%r, aksi=%r, kamera=%r)' % ((k, f, '', ', '.join(a))+d))
