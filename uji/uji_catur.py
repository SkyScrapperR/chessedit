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
from mesin import bersih; from mesin.papan import Papan, xy
for san, fen in (('e4 e6 e5 d5 exd6 Nf6 Nf3 Be7 Be2 O-O O-O', None), ('a8=Q+ Kg7', '7k/P7/8/8/8/8/8/K7 w - - 0 1')):
    bersih(); L = san.split(); p = Papan(san, [i+1. for i in range(len(L))], fen=fen); p.gerak(99.); ada = sorted(tuple(np.round(o.location[:2], 2)) for o in p.obj.values() if o.scale[0] > .5); harap = sorted(tuple(np.round(xy(q), 2)) for q in p.br.piece_map()); assert ada == harap, (san, len(ada), len(harap))
    p.gerak(.2); assert sum(o.scale[0] > .5 for o in p.obj.values()) == len((chess.Board(fen) if fen else chess.Board()).piece_map())
f = Film('x', 4); f.bidikan(0, 2)(lambda s: None); f.bidikan(2.3, 4)(lambda s: None); assert any('Celah' in m for m in f.periksa()[0])
for bpm in (84, 100, 128, 140):
    m = suara.dengar(suara.musik(16, bpm=bpm, ledakan=(4*60/bpm*2,), sepi=()).mean(1).astype('f4')); r = m['bpm']/bpm; assert min(abs(r-x) for x in (.5, 1, 2)) < .02, (bpm, m['bpm']); q = np.array(m['ketukan'])*bpm/60; assert np.abs(q-np.round(q)).mean()*60/bpm < .02, ('ketukan melenceng', bpm)
# lagu utuh buatan dengan drop yang diketahui: potongannya harus memuat drop itu, mulai di birama, dan panjangnya birama utuh
import tempfile
from mesin import lagu
x = suara.musik(130, bpm=120, ledakan=(48., 48.), sepi=((40., 48.), (84., 92.), (112., 131.)))
H, p, _ = lagu.pilih(x.mean(1).astype('f4'), 30.); print('kandidat:', [(h['mulai'], round(h['mulai']+h['drop'], 2)) for h in H])
assert any(min(abs(h['mulai']+h['drop']-q) for q in (48., 92.)) < .1 for h in H[:2]) and all(15 <= h['lama'] <= 35 and abs(h['lama'] % 2) in (0,) or abs(h['lama']/2-round(h['lama']/2)) < .03 for h in H)
with tempfile.TemporaryDirectory() as d:
    a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.mp3'); suara.tulis_wav(a, x); h = H[0]; lagu.potong(a, h['mulai'], h['selesai'], b); y = suara.baca(b); i = int((h['mulai']-.012)*48000); r = suara.baca(a)[max(0, i-4800):i+4800+48000*10]; q = np.array(y[4800:48000*10]); from scipy import signal as sg; c = sg.fftconvolve(r, q[::-1], 'valid'); g = (int(np.argmax(c))-4800-(min(0, i-4800) if i < 4800 else 4800))/48000; print('geser potongan %.4f detik, panjang %.3f dari %.3f' % (g, len(y)/48000, h['lama'])); assert abs(g) < .003 and abs(len(y)/48000-h['lama']) < .06
a, b, c = (lagu.rasa(q.mean(1).astype('f4')) for q in (suara.musik(24, bpm=120, ledakan=(8.,), sepi=((4., 8.),)), suara.musik(24, bpm=124, ledakan=(8.,), sepi=((4., 8.),)), suara.musik(24, bpm=88, ledakan=(12.,), sepi=((0., 12.),))))
j = [lagu.jarak(a, q)[0] for q in (a, b, c)]; print('jarak rasa:', [round(q, 2) for q in j]); assert j[0] == 0 and j[1] < j[2]
assert lagu.buatan_ai(dict(title='x', tags=[dict(name='Ai Generated')])) and lagu.buatan_ai(dict(title='x', creator='made with Suno')) and not lagu.buatan_ai(dict(title='Main Aisle', creator='Aida', tags=[dict(name='female vocal')]))
assert lagu.lisensi_boleh('by') and not lagu.lisensi_boleh('by-nd', True, True) and not lagu.lisensi_boleh('by-sa') and lagu.detik('1:12.5') == 72.5
json.dumps(m); print('SEMUA LULUS')
