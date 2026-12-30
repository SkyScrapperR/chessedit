"""Papan catur 3D: langkah diperiksa python-chess, tiap langkah mendarat tepat di detik yang diminta."""
from .dasar import *
from .dasar import _RESEP
import chess
def titik(sq): return (chess.square_file(sq)-3.5, chess.square_rank(sq)-3.5, 0.)
WARNA = {'!!': '#1fd6c8', '!': '#5b9dff', '?': '#ff8a2a', '??': '#ff3030', '': '#ffd34d', 'x': '#ff4a3a'}
class Papan:
    """p = Papan('d4 d5 c4 ...', {ply: detik}, tanda={ply: '!!'}); panggil p.gerak(t) tiap bingkai."""
    def __init__(b, langkah, detik, fen=None, tanda=None, lama=.20, bh=('putih', 'hitam'), balik=False, buat_bidak=None):
        b.g = kosong(rot=(0, 0, 180 if balik else 0)); b.lama = lama; b.loncat = {}; b.br = chess.Board(fen) if fen else chess.Board(); b.ev = []; b.ob = {}; b.semua = []; tanda = tanda or {}
        buat = buat_bidak or (lambda pc: taruh(bidak(pc.symbol().lower(), bh[0] if pc.color else bh[1]), rot=(0, 0, 90 if pc.color else -90), induk=b.g))
        b.papan()
        for sq, pc in b.br.piece_map().items(): o = buat(pc); o.location = titik(sq); b.ob[sq] = o; b.semua.append((o, titik(sq), 0., None))
        b.jejak = {id(o): [(-9, p, 1.)] for o, p, _, _ in b.semua}; b.obj = {id(o): o for o, *_ in b.semua}; b.cahaya = []
        for i, s in enumerate(langkah.split()):
            m = b.br.parse_san(s); t = detik[i]; a, z = m.from_square, m.to_square; o = b.ob.pop(a); kor = z
            if b.br.is_en_passant(m): kor = chess.square(chess.square_file(z), chess.square_rank(a))
            if kor in b.ob: q = b.ob.pop(kor); b.jejak[id(q)].append((t, None, 0.))
            b.jejak[id(o)].append((t, titik(z), 1.)); b.ob[z] = o
            if b.br.is_castling(m): k = chess.square_file(z) > 4; r = chess.square_rank(z); ra, rz = chess.square(7 if k else 0, r), chess.square(5 if k else 3, r); w = b.ob.pop(ra); b.jejak[id(w)].append((t, titik(rz), 1.)); b.ob[rz] = w
            if m.promotion:
                b.jejak[id(o)].append((t+.001, None, 0.)); w = buat(chess.Piece(m.promotion, b.br.turn)); b.obj[id(w)] = w; b.jejak[id(w)] = [(-9, titik(z), 0.), (t, titik(z), 1.)]; b.ob[z] = w
            for sq, k in ((a, .45), (z, 1.)):
                n = Bahan('sorot%d_%d' % (i, sq), '#000000', 1., kabut=0); e = n.n('ShaderNodeEmission'); e.inputs[0].default_value = hexa(WARNA.get(tanda.get(i, ''), '#ffd34d')); c = n.n('ShaderNodeTexCoord'); s_ = n.n('ShaderNodeSeparateXYZ'); n.nt.links.new(c.outputs['Object'], s_.inputs[0]); r = n.mat('MAXIMUM', n.mat('ABSOLUTE', s_.outputs[0]), n.mat('ABSOLUTE', s_.outputs[1])); n.nt.links.new(n.mat('MULTIPLY', n.rentang(r, .30, .49, .22, 1.), 1.), e.inputs[1]); tr = n.n('ShaderNodeBsdfTransparent'); ad = n.n('ShaderNodeMixShader'); n.nt.links.new(tr.outputs[0], ad.inputs[1]); n.nt.links.new(e.outputs[0], ad.inputs[2]); ad.inputs[0].default_value = 0.; n.nt.links.new(ad.outputs[0], n.o.inputs[0])
                o2 = taruh(jala('sorot', [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], n.m, False), (titik(sq)[0], titik(sq)[1], .006+.0005*i), induk=b.g); b.cahaya.append((t, k, ad.inputs[0], detik[i+1] if i+1 < len(detik) else t+1.5))
            b.br.push(m); b.ev.append((t, a, z, s))
    @staticmethod
    def puncak_loncat(j): return 1.5 if j == 'n' else .14   # kuda melompati buah lain, sisanya meluncur
    def papan(b):
        for w, n in ((0, 'petak_gelap'), (1, 'petak_terang')):
            v, f = [], []
            for sq in range(64):
                x, y, _ = titik(sq)
                if (chess.square_file(sq)+chess.square_rank(sq)) % 2 == w: k = len(v); q = .492; v += [(x-q, y-q, 0), (x+q, y-q, 0), (x+q, y+q, 0), (x-q, y+q, 0)]; f.append((k, k+1, k+2, k+3))
            taruh(jala(n, v, f, n, False), induk=b.g)
        o = balok((-4.02, -4.02, -.25), (4.02, 4.02, -.006), 'emas', .0); o.parent = b.g
        for a, z in (((-4.5, -4.5, -.3), (4.5, -4.03, .04)), ((-4.5, 4.03, -.3), (4.5, 4.5, .04)), ((-4.5, -4.03, -.3), (-4.03, 4.03, .04)), ((4.03, -4.03, -.3), (4.5, 4.03, .04))): o = balok(a, z, 'kayu', .03); o.parent = b.g
    def gerak(b, t):
        R = []
        for i, J in b.jejak.items():
            o = b.obj[i]; pos, sk = J[0][1], J[0][2]; h = 0.
            for (ta, p, s) in J[1:]:
                if p is None:
                    if t >= ta-.02: sk = s
                    continue
                u = (t-(ta-b.lama))/b.lama
                if u <= 0: break
                if u < 1: q = u*u*(3-2*u); h = b.loncat.get(i, .55)*math.sin(math.pi*u); pos = tuple(x+(y-x)*q for x, y in zip(pos, p)); sk = max(s, sk); break
                pos, sk = p, s
                d = t-ta
                if 0 <= d < .18: h = -.0
            o.location = (pos[0], pos[1], h if sk > .5 else -3); o.scale = (max(.001, sk),)*3; R.append(o)
        for ta, k, inp, tz in b.cahaya: inp.default_value = 0. if t < ta-.10 else k*(.85 if t < tz else .85*math.exp(-(t-tz)/.25)); R.append((inp, 'default_value'))
        return R
def _petak(a, c, vn):
    def f():
        b = Bahan('petak', a, .16, Coat_Weight=.5); c0 = b.koor('Object'); v = b.derau(1.3, 9, .68, 2.4, c0); ur = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', v, .5)), 0, .028)); b.ke(b.campur(b.mat('MULTIPLY', ur, .55), b.campur(b.derau(.8, 8, .6, .3, c0), a, c), vn), 'Base Color'); b.ke(b.rentang(b.derau(3, 9, .7, .5, c0), .35, .7, .08, .30), 'Roughness'); return b
    return f
def _kayu():
    b = Bahan('kayu', '#2a130a', .3, Coat_Weight=.5); d = b.derau(3, 9, .6, 2., b.koor('Object', (1, 1, 6))); b.ke(b.campur(d, '#3a1a0c', '#120704'), 'Base Color'); return b
_RESEP.update(petak_gelap=_petak('#10151c', '#050608', '#5a6a78'), petak_terang=_petak('#c9bda6', '#94876f', '#4a3d2c'), kayu=_kayu)
