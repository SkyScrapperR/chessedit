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
    print('\nTulis satu kalimat cerita untuk tiap kartu, nilai dengan Langkah 1 di SKILL.md, pilih satu, lalu ubah sampai terasa milikmu.')

KERANGKA = '''"""JUDUL. Cerita dalam satu kalimat: ...  Sumber partai: ..."""
import sys
sys.path.insert(0, r'%s')
from mesin import *

g = Partai(fen='...', langkah='...')            # atau Partai(pgn='...', mulai=30)
film = Film('JUDUL', 24, lagu=None, musik=dict(bpm=100, ledakan=(6., 18.), sepi=((12., 15.),)))
p = Papan(g, [], 'arang')                       # jadwal: [(mulai, mendarat, 'serbu'), ...] satu untuk tiap langkah
film.partai = [p]

@film.adegan(0, 4)
def pembuka(s, t, u):
    pass    # isi langit, lampu, benda, tulis(...), s.kamera(...), s.efek(...)

# film.bunyi(detik, 'hantam', .9) tepat di detik setiap langkah mendarat
'''
def baru(a):
    if os.path.exists(a.naskah): sys.exit('Sudah ada: '+a.naskah)
    open(a.naskah, 'w', encoding='utf8').write(KERANGKA % DIR); print('Dibuat:', a.naskah)

def mirip(p):
    """Nama contoh yang disalin naskah p, atau None."""
    q = lambda f: {' '.join(x.split()) for x in open(f, encoding='utf8') if len(x.strip()) > 70}; a = q(p)
    for c in glob.glob(os.path.join(DIR, 'contoh', '*.py')):
        if os.path.abspath(c) != os.path.abspath(p) and a and len(a & q(c))/len(a) > .15: return os.path.basename(c)
