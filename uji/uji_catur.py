"""Uji cepat tanpa render: rokade, en passant, promosi, langkah tidak sah, mat, papan 3D, pemeriksa film, dan peta ketukan."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'))
import numpy as np, chess
from mesin.catur import Partai
from mesin import suara, Film
def gagal(f):
    try: f()
    except ValueError: return True
    return False
g = Partai(pgn='1. e4 e6 2. e5 d5 3. exd6 Nf6 4. Nf3 Be7 5. Be2 O-O 6. O-O')
assert g.langkah[4]['petak_makan'] == 'd5' and g.langkah[4]['ke'] == 'd6' and g.langkah[9]['rokade'] == dict(id='rh8', dari='h8', ke='f8')
assert gagal(lambda: Partai(langkah='e5')) and gagal(lambda: Partai(fen='8/8/8/8/8/8/8/8 w - - 0 1'))
g = Partai(pgn='1. f3 e5 2. g4 Qh4#'); assert g.langkah[-1]['mat'] and g.mat_dalam(1, 3) == ['Qh4#']
g = Partai(pgn='1. d4 d5 2. c4 e5 3. dxe5 d4 4. e3 Bb4+ 5. Bd2 dxe3 6. Bxb4 exf2+ 7. Ke2 fxg1=N+ 8. Rxg1 Bg4+'); assert g.langkah[13]['promosi'] == 'n' and g.langkah[13]['skak'] and g.langkah[15]['skak']
# papan 3D: sesudah semua langkah, bidak yang tampak harus sama dengan papan sungguhan
from mesin import Papan, bersih, titik
for san, fen in (('e4 e6 e5 d5 exd6 Nf6 Nf3 Be7 Be2 O-O O-O', None), ('a8=Q+ Kg7', '7k/P7/8/8/8/8/8/K7 w - - 0 1')):
    bersih(); L = san.split(); p = Papan(san, [i+1. for i in range(len(L))], fen=fen); p.gerak(99.); ada = sorted(tuple(np.round(o.location[:2], 3)) for i, o in p.obj.items() if o.scale[0] > .5); harap = sorted(tuple(np.round(titik(q)[:2], 3)) for q in p.br.piece_map()); assert ada == harap, (san, len(ada), len(harap))
    p.gerak(.2); assert sum(o.scale[0] > .5 for o in p.obj.values()) == len((chess.Board(fen) if fen else chess.Board()).piece_map())
f = Film('x', 4); f.bidikan(0, 2)(lambda s: None); f.bidikan(2.3, 4)(lambda s: None); assert any('Celah' in m for m in f.periksa()[0])
for bpm in (84, 100, 128, 140):
    m = suara.dengar(suara.musik(16, bpm=bpm, ledakan=(4*60/bpm*2,), sepi=()).mean(1).astype('f4')); r = m['bpm']/bpm; assert min(abs(r-x) for x in (.5, 1, 2)) < .02, (bpm, m['bpm']); q = np.array(m['ketukan'])*bpm/60; assert np.abs(q-np.round(q)).mean()*60/bpm < .02, ('ketukan melenceng', bpm)
json.dumps(m); print('SEMUA LULUS')
