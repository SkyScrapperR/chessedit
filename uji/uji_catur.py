"""Uji cepat tanpa menggambar: rokade, en passant, promosi, langkah tidak sah, mat, jadwal, dan peta ketukan."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skills', 'chess-edit'))
import numpy as np
from mesin import Partai, Papan, petak, suara
def gagal(f):
    try: f()
    except ValueError: return True
    return False
g = Partai(pgn='1. e4 e6 2. e5 d5 3. exd6 Nf6 4. Nf3 Be7 5. Be2 O-O 6. O-O')
assert g.langkah[4]['petak_makan'] == 'd5' and g.langkah[4]['ke'] == 'd6'
assert g.langkah[9]['rokade'] == dict(id='rh8', dari='h8', ke='f8') and g.langkah[10]['rokade']['ke'] == 'f1'
p = Papan(g, [(i, i+.5, 'luncur') for i in range(len(g.langkah))]); k = p.keadaan(99)
assert len(k) == len(g.papan[-1].piece_map()) and all(np.allclose(k[i][0], petak(q)) for i, q in g.letak[-1].items())
g = Partai(fen='7k/P7/8/8/8/8/8/K7 w - - 0 1', langkah='a8=Q+'); p = Papan(g, [(0, 1, 'serbu')]); i = g.cari('a7')
assert p.jenis(i, .5) == 'p' and p.jenis(i, 1.) == 'q' and g.langkah[0]['skak']
assert gagal(lambda: Partai(langkah='e5')) and gagal(lambda: Partai(fen='8/8/8/8/8/8/8/8 w - - 0 1')) and gagal(lambda: Papan(g, [(0, 1, 'serbu'), (2, 3, 'serbu')]))
g = Partai(pgn='1. f3 e5 2. g4 Qh4#'); assert g.langkah[-1]['mat'] and g.langkah[-1]['jalur'] == ['d8', 'e7', 'f6', 'g5', 'h4'] and g.mat_dalam(1, 3) == ['Qh4#']
for bpm in (84, 100, 128, 140):
    m = suara.dengar(suara.musik(16, bpm=bpm, ledakan=(4*60/bpm*2,), sepi=()).mean(1).astype('f4')); r = m['bpm']/bpm; assert min(abs(r-x) for x in (.5, 1, 2)) < .02, (bpm, m['bpm']); q = np.array(m['ketukan'])*bpm/60; assert np.abs(q-np.round(q)).mean()*60/bpm < .02, ('ketukan melenceng', bpm)
import json; json.dumps(m)
print('SEMUA LULUS')
