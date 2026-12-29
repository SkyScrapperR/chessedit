"""Perintah bantu: penilaian Stockfish, kartu ide, kerangka naskah, dan pendeteksi salinan."""
import os, sys, json, glob
DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def nilai(a):
    import shutil, chess, chess.engine
    from .catur import Partai
    p = a.mesin or shutil.which('stockfish') or ('/usr/games/stockfish' if os.path.exists('/usr/games/stockfish') else None)
    if not p: sys.exit('Stockfish tidak ada. Pakai --mesin lokasi_berkas, atau jangan menulis tanda mutu (??, ?!, !) yang tidak punya sumber.')
    g = Partai(fen=a.naskah, langkah=a.lain[0]) if '/' in a.naskah else Partai(pgn=a.naskah, mulai=a.mulai)
    L = chess.engine.Limit(time=.4); C = lambda x: max(-1500, min(1500, x))
    with chess.engine.SimpleEngine.popen_uci(p) as e:
        for i, l in enumerate(g.langkah):
            b = g.papan[i]; q = b.turn; x = e.analyse(b, L); s0 = x['score'].pov(q).score(mate_score=10000)
            s1 = 10000 if l['mat'] else e.analyse(g.papan[i+1], L)['score'].pov(q).score(mate_score=10000)
            r = max(0, C(s0)-C(s1)); t = b.san(x['pv'][0]); m = 'terbaik' if t == l['san'] else 'setara' if r < 15 else 'baik' if r < 50 else '?!' if r < 100 else '?' if r < 250 else '??'
            print('%-4s%-8s rugi %5.2f pion  %-8s%s' % ('%d.' % b.fullmove_number if q else '...', l['san'], r/100, m, '' if t == l['san'] else ' lebih baik '+t))
    print('Tanda !! hanya untuk pengorbanan yang tetap terbaik. Hitungannya singkat, jadi angkanya perkiraan.')

def ide(a):
    import random
    r = random.Random(); K = json.load(open(os.path.join(DIR, 'kartu.json'), encoding='utf8'))
    if a.naskah != 'naskah.py': print('Tema:', a.naskah)
    for i in range(6):
        print('\nKartu %d' % (i+1))
        for k, v in K.items(): print('  %-15s %s' % (k, r.choice(v)))
    print('\nTulis satu kalimat cerita untuk tiap kartu, jawab empat pertanyaan di bagian Kata di SKILL.md, pilih satu, lalu ubah sampai terasa milikmu.')

KERANGKA = '''"""JUDUL. Cerita dalam satu kalimat: ...  Sumber partai: ..."""
import sys
sys.path.insert(0, r'%s')
from mesin import *

film = Film('JUDUL', 30, lagu='lagu.mp3', bahasa='en')      # tanpa lagu: musik=dict(bpm=120, ledakan=(6., 18.))
film.kamus = dict(en=dict(satu='FIRST'), id=dict(satu='PERTAMA'))
film.partai('1. e4 e5')                                       # semua langkah yang tampil, supaya cek membuktikannya

@film.bidikan(0, 2.0)
def pembuka(s):
    suasana(s, '#0a1428', .03)                                # kabut dasar
    # bangun dunia di sini: lantai, benda, lampu, huruf
    k = kamera(38); k.data.dof.use_dof = True; k.data.dof.aperture_fstop = 5.
    def gerak(t):                                             # t = detik film
        u = t/2.0; k.location = (.5-.5*u, -5+u, 1.2); hadap(k, (0, 0, .8), 4-4*u); k.data.dof.focus_distance = 5-u
        return []                                             # kembalikan benda yang bergerak, kamera sudah otomatis
    return gerak

# film.kilat(detik, .5) dan film.bunyi(detik, 'hantam', .7) tepat di ketukan
'''
def baru(a):
    if os.path.exists(a.naskah): sys.exit('Sudah ada: '+a.naskah)
    open(a.naskah, 'w', encoding='utf8').write(KERANGKA % DIR); print('Dibuat:', a.naskah)

def mirip(p):
    """Nama contoh yang disalin naskah p, atau None."""
    q = lambda f: {' '.join(x.split()) for x in open(f, encoding='utf8') if len(x.strip()) > 70}; a = q(p)
    for c in glob.glob(os.path.join(DIR, 'contoh', '*.py')):
        if os.path.abspath(c) != os.path.abspath(p) and a and len(a & q(c))/len(a) > .15: return os.path.basename(c)
