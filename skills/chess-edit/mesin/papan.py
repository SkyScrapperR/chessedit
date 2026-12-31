"""Papan catur 3D: langkah diperiksa python-chess, tiap langkah mendarat tepat di detik yang diminta."""
from .dasar import *
from .dasar import _RESEP
from .benda import *
from mathutils import Matrix, Vector
import chess
from .catur import papan_dari
def titik(sq): return (chess.square_file(sq)-3.5, chess.square_rank(sq)-3.5, 0.)
WARNA = {'!!': '#1fd6c8', '!': '#5b9dff', '?': '#ff8a2a', '??': '#ff3030', '': '#ffd34d', 'x': '#ff4a3a'}
from .mainan import PAPAN_, GERAK_, MAKAN_, TUTUP_
LAMA_ = dict(geser=1., lompat=1.15, sulap=1.3, terbang=1.45, guling=1.25, selam=1.4, layang=1.6)
def _hash(*a): x = math.sin(sum(v*w for v, w in zip(a, (12.9898, 78.233, 37.719))))*43758.5453; return x-math.floor(x)
class Papan:
    """p = Papan('d4 d5 c4 ...', {ply: detik}, tanda={ply: '!!'}); panggil p.gerak(t) tiap bingkai.
    cara: dict(papan=, gerak=, makan=, petak=[...], bahaya=[...], nyala=bool). Semua pilihannya di mainan.py."""
    def __init__(b, langkah, detik, fen=None, tanda=None, lama=.20, bh=('putih', 'hitam'), balik=False, buat_bidak=None, cara=None):
        b.cara = cara or {}; b.g = kosong(rot=(0, 0, 180 if balik else 0)); b.mb = -1 if balik else 1; b.lama = lama; b.loncat = {}; b.br = papan_dari(fen); b.ev = []; b.ob = {}; b.semua = []; tanda = tanda or {}; b.korban = {}; b.lain = []; b.baris = {}
        pt = b.cara.get('petak'); b.ada = {chess.parse_square(q) for q in pt} if pt else set(range(64)); gy = b.cara.get('papan', 'rata')
        b.H = {titik(q)[:2]: (.30*_hash(chess.square_file(q), chess.square_rank(q)) if gy == 'pulau' else .20+.20*math.sin(chess.square_file(q)*.9)*math.cos(chess.square_rank(q)*.8) if gy == 'pilar' else 0.) for q in range(64)}
        buat = buat_bidak or (lambda pc, sq=None, dari=None: taruh(bidak(pc.symbol().lower(), bh[0] if pc.color else bh[1]), rot=(0, 0, 90 if pc.color else -90), induk=b.g))
        b.papan()
        for sq, pc in b.br.piece_map().items(): o = buat(pc, sq); o.location = titik(sq); b.ob[sq] = o; b.semua.append((o, titik(sq), 0., None))
        b.jejak = {id(o): [(-9, p, 1.)] for o, p, _, _ in b.semua}; b.obj = {id(o): o for o, *_ in b.semua}; b.cahaya = []; b.lm = {}; lalu = -9.
        for i, s in enumerate(langkah.split()):
            m = b.br.parse_san(s); t = detik[i]; a, z = m.from_square, m.to_square; o = b.ob.pop(a); kor = z; b.lm[t] = max(.10, .80*(t-lalu)); lalu = t
            if b.br.is_en_passant(m): kor = chess.square(chess.square_file(z), chess.square_rank(a))
            BR = b.baris.setdefault(id(o), []) if b.cara.get('makan') == 'pengikut' else None; mundur = [titik(a)]+[r[1] for r in (BR or [])]
            if kor in b.ob and BR is not None: q = b.ob.pop(kor); BR.append([q, None]); mundur.append(None)
            for n_, r in enumerate(BR or []):   # barisan: tiap pengikut pindah ke tempat yang baru ditinggalkan depannya
                tp = mundur[n_]
                if r[1] is None:   # yang baru didatangi melompat ke samping dulu, supaya berdua terlihat dalam satu gambar
                    sb = [m_ for m_ in (1, -1) if 0 <= chess.square_file(z)+m_*b.mb < 8 and z+m_*b.mb not in b.ob and z+m_*b.mb in b.ada and z+m_*b.mb != a]; tp = (titik(z)[0]+.70*sb[0]*b.mb, titik(z)[1]+.12*b.mb, 0.) if sb and not (len(BR) > 1) else titik(a); b.H.setdefault(tp[:2], b.H[titik(z)[:2]])
                b.jejak[id(r[0])].append((t+.09*(n_+1), tp, 1.)); b.lm.setdefault(t+.09*(n_+1), b.lm[t]); r[1] = tp
            if kor in b.ob: q = b.ob.pop(kor); b.jejak[id(q)].append((t, None, 0.)); d = np.array(titik(kor)[:2])-np.array(titik(a)[:2]); b.korban[id(q)] = (t, d/max(.1, np.linalg.norm(d)), titik(kor))
            b.jejak[id(o)].append((t, titik(z), 1.)); b.ob[z] = o
            if b.br.is_castling(m): k = chess.square_file(z) > 4; r = chess.square_rank(z); ra, rz = chess.square(7 if k else 0, r), chess.square(5 if k else 3, r); w = b.ob.pop(ra); b.jejak[id(w)].append((t, titik(rz), 1.)); b.ob[rz] = w
            if m.promotion:
                b.jejak[id(o)].append((t+.001, None, 0.)); w = buat(chess.Piece(m.promotion, b.br.turn), None, o); b.obj[id(w)] = w; b.jejak[id(w)] = [(-9, titik(z), 0.), (t, titik(z), 1.)]; b.ob[z] = w
            for sq, k in ((a, .45), (z, 1.)):
                n = Bahan('sorot%d_%d' % (i, sq), '#000000', 1., kabut=0); e = n.n('ShaderNodeEmission'); e.inputs[0].default_value = hexa(b.cara.get('warna_nyala', '#ffd34d') if b.cara.get('nyala') else WARNA.get(tanda.get(i, ''), '#ffd34d')); c = n.n('ShaderNodeTexCoord'); s_ = n.n('ShaderNodeSeparateXYZ'); n.nt.links.new(c.outputs['Object'], s_.inputs[0]); r = n.mat('MAXIMUM', n.mat('ABSOLUTE', s_.outputs[0]), n.mat('ABSOLUTE', s_.outputs[1])); n.nt.links.new(n.mat('MULTIPLY', n.rentang(r, .30, .49, .22, 1.), 1.), e.inputs[1]); tr = n.n('ShaderNodeBsdfTransparent'); ad = n.n('ShaderNodeMixShader'); n.nt.links.new(tr.outputs[0], ad.inputs[1]); n.nt.links.new(e.outputs[0], ad.inputs[2]); ad.inputs[0].default_value = 0.; n.nt.links.new(ad.outputs[0], n.o.inputs[0])
                o2 = taruh(jala('sorot', [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], n.m, False), (titik(sq)[0], titik(sq)[1], .006+.0005*i+b.H[titik(sq)[:2]]), induk=b.g); b.cahaya.append((t, k, ad.inputs[0], 1e9 if b.cara.get('nyala') and k == 1. else detik[i+1] if i+1 < len(detik) else t+1.5))
            b.br.push(m); b.ev.append((t, a, z, s))
        if b.cara.get('bahaya'):   # petak yang dijaga lawan, supaya penonton bisa ikut berpikir
            mt = pijar('bahaya', '#ff2414', 1.5).m
            for q in b.cara['bahaya']:
                x, y, _ = titik(chess.parse_square(q)); h = b.H[(x, y)]+.012
                for u, v in (((-.34, -.34), (.34, .34)), ((-.34, .34), (.34, -.34))): taruh(pipa([(x+u[0], y+u[1], h), (x+v[0], y+v[1], h)], .030, mt, res=1), nama='cahaya', induk=b.g)
        b.rot0 = {i: o.rotation_euler.to_matrix() for i, o in b.obj.items()}
    @staticmethod
    def puncak_loncat(j): return 1.5 if j == 'n' else .14   # kuda melompati buah lain, sisanya meluncur
    def papan(b):
        gy = b.cara.get('papan', 'rata'); utuh = len(b.ada) == 64; G_ = lambda sq: (chess.square_file(sq)+chess.square_rank(sq)) % 2
        if gy in ('rata', 'bundar') and utuh:
            for w, n in ((0, 'petak_gelap'), (1, 'petak_terang')):
                v, f = [], []
                for sq in range(64):
                    x, y, _ = titik(sq)
                    if G_(sq) == w: k = len(v); q = .492; v += [(x-q, y-q, 0), (x+q, y-q, 0), (x+q, y+q, 0), (x-q, y+q, 0)]; f.append((k, k+1, k+2, k+3))
                taruh(jala(n, v, f, n, False), induk=b.g)
            o = balok((-4.02, -4.02, -.25), (4.02, 4.02, -.006), 'emas', .0); o.parent = b.g
            if gy == 'bundar':
                for P, bh in (([(0, -.34), (6.15, -.34), (6.3, -.26), (6.3, -.12), (6.15, -.03), (0, -.03)], 'kayu'), ([(6.02, -.05), (6.10, -.01), (6.16, -.05)], 'emas')): taruh(putaran(P, bh, 72, sudut=30), induk=b.g, nama='mejabundar')
                return
            for a, z in (((-4.5, -4.5, -.3), (4.5, -4.03, .04)), ((-4.5, 4.03, -.3), (4.5, 4.5, .04)), ((-4.5, -4.03, -.3), (-4.03, 4.03, .04)), ((4.03, -4.03, -.3), (4.5, 4.03, .04))): o = balok(a, z, 'kayu', .03); o.parent = b.g
            return
        if gy == 'garis':   # hanya garis cahaya di udara, petak terang seperti lempeng tipis
            mt = pijar('garispapan', b.cara.get('warna_nyala', '#7fd0ff'), 2.6).m; v, f = [], []
            for sq in b.ada:
                x, y, _ = titik(sq); q = .47; taruh(pipa([(x-q, y-q, 0), (x+q, y-q, 0), (x+q, y+q, 0), (x-q, y+q, 0)], .011, mt, putus=True, res=1), induk=b.g, nama='cahaya')
            for w, n in ((0, 'petak_gelap'), (1, 'petak_terang')): me = _lempeng(.44, .05, n); [taruh(me, (titik(sq)[0], titik(sq)[1], -.055), induk=b.g, nama=n) for sq in b.ada if G_(sq) == w]
            return
        tb = dict(pulau=.42, pilar=3.2, kaca=.13, ubin=.10).get(gy, .22); lb = dict(pulau=.455, pilar=.46, kaca=.465, ubin=.45).get(gy, .485); M_ = {0: _lempeng(lb, tb, 'petak_gelap', gy == 'pulau'), 1: _lempeng(lb, tb, 'petak_terang', gy == 'pulau')}
        ml = pijar('tepikaca', b.cara.get('warna_nyala', '#7fd0ff'), 1.7).m if gy == 'kaca' else None
        for sq in b.ada:
            x, y, _ = titik(sq); h = b.H[(x, y)]; r = (0, 0, (7*(_hash(sq, 3)-.5) if gy == 'ubin' else 0)); taruh(M_[G_(sq)], (x, y, h-tb), r, induk=b.g, nama='petak')
            if ml: q = lb+.004; taruh(pipa([(x-q, y-q, -.065), (x+q, y-q, -.065), (x+q, y+q, -.065), (x-q, y+q, -.065)], .010, ml, putus=True, res=1), induk=b.g, nama='cahaya')
    def gerak(b, t):
        R = []; gy = b.cara.get('gerak', 'geser'); mk = b.cara.get('makan', 'pecah'); L0 = b.lama*LAMA_[gy]
        for i, J in b.jejak.items():
            o = b.obj[i]; pos, sk = J[0][1], J[0][2]; h = 0.; S = [1., 1., 1.]; Q = None
            for (ta, p, s) in J[1:]:
                if p is None:
                    v = t-ta
                    if i in b.korban and mk != 'pecah' and v >= -.12: pos, sk, h, S, Q = b._makan(mk, v, b.korban[i], sk)
                    elif t >= ta-.02: sk = s
                    continue
                L = min(L0, b.lm.get(ta, L0)); u = (t-(ta-L))/L
                if u <= 0: break
                dx, dy = p[0]-pos[0], p[1]-pos[1]; jr = math.hypot(dx, dy)
                if u < 1 and jr < .01 and s > sk: sk = s*(u*u*(3-2*u)) if gy != 'geser' else s; break
                if u < 1:
                    q = u*u*(3-2*u); st = 'lompat' if gy == 'geser' and b.loncat.get(i, 0) > 1 else gy; h = b.loncat.get(i, .55)*math.sin(math.pi*u); x0, y0 = pos[0], pos[1]
                    if st == 'lompat': h = max(h, .55+.16*jr)*math.sin(math.pi*u)/max(.2, math.sin(math.pi*u))*math.sin(math.pi*u) if gy == 'lompat' else h; w = math.sin(math.pi*u); S = [1-.10*w, 1-.10*w, 1+.18*w] if gy == 'lompat' else S
                    elif st == 'sulap': q = 0. if u < .5 else 1.; w = abs(2*u-1)**.6; S = [w, w, 1+1.4*(1-w)]; h = .25*(1-w); Q = ((0, 0, 1), 5*(1-w))
                    elif st == 'terbang': q = u*u*(3-2*u); h = (2.1+.12*jr)*math.sin(math.pi*u)**.8*(1 if u < .5 else (2-2*u)**.35 if u < 1 else 0); Q = ((-dy/max(jr, .1), dx/max(jr, .1), 0), .5*math.sin(2*math.pi*u))
                    elif st == 'guling': h = .42*math.sin(math.pi*u); Q = ((-dy/max(jr, .1), dx/max(jr, .1), 0), 2*math.pi*q)
                    elif st == 'selam': q = 0. if u < .5 else 1.; h = -1.75*math.sin(math.pi*u)**.7
                    elif st == 'layang': h = .75*min(1, u*4, (1-u)*4); q = max(0., min(1., (u-.18)/.64)); q = q*q*(3-2*q); Q = ((-dy/max(jr, .1), dx/max(jr, .1), 0), .28*math.sin(math.pi*u))
                    z0, z1 = b.H.get((x0, y0), 0.), b.H.get((p[0], p[1]), 0.); pos = (x0+dx*q, y0+dy*q, z0+(z1-z0)*q); sk = max(s, sk); break
                pos, sk = p, s; d = t-ta
                if gy in ('lompat', 'terbang') and 0 <= d < .34 and jr > .01: w = math.exp(-d/.07)*math.cos(d*26); S = [1+.20*w, 1+.20*w, 1-.30*w]
            z = pos[2] or b.H.get((pos[0], pos[1]), 0.); o.location = (pos[0], pos[1], z+h if sk > .02 else -30); o.scale = tuple(max(.001, sk*q) for q in S)
            if Q is not None or o.get('putar_'): o['putar_'] = 1; o.rotation_euler = (Matrix.Rotation(Q[1], 3, Vector(Q[0])) @ b.rot0[i] if Q else b.rot0[i]).to_euler('XYZ', o.rotation_euler)
            R.append(o)
        for ta, k, inp, tz in b.cahaya: inp.default_value = 0. if t < ta-.10 else k*(.85 if t < tz else .85*math.exp(-(t-tz)/.25)); R.append((inp, 'default_value'))
        for f in b.lain: R += f(t)
        return R
    def _makan(b, mk, v, K, sk):
        """Nasib buah yang dimakan v detik sesudah tersentuh: (letak, skala, tinggi, gepeng, putaran)."""
        ta, d, p = K; S = [1., 1., 1.]; sm = -d[1]*.4, d[0]*.4
        if v < 0 and mk not in ('lubang', 'hisap'): return p, 1., 0., S, None
        if mk == 'pental': h = 5.6*v-6.2*v*v; return (p[0]+(d[0]*4.6+sm[0])*v, p[1]+(d[1]*4.6+sm[1])*v, 0.), (1. if v < .75 else max(0., 1-(v-.75)/.25)), h, S, ((-d[1], d[0], .3), 11*v)
        if mk == 'hisap': u = max(0., min(1., (v+.12)/.34)); w = 1-u; return (p[0]+.45*u*w*2*math.cos(9*u), p[1]+.45*u*w*2*math.sin(9*u), 0.), w**1.3, .7*u, [1, 1, 1+.8*u], ((0, 0, 1), 12*u)
        if mk == 'gepeng': u = min(1., v/.05); return p, (1. if v < .9 else max(0., 1-(v-.9)/.2)), .005, [1+.45*u, 1+.45*u, 1-.94*u], None
        if mk == 'lubang': u = max(0., min(1., (v+.12)/.42)); return p, (1. if u < 1 else 0.), -2.2*u*u, [1-.25*u, 1-.25*u, 1.], ((0, 0, 1), 2.5*u)
        if mk == 'balon': return (p[0]+.28*math.sin(v*2.1)+d[0]*.55*min(1, v*3), p[1]+d[1]*.55*min(1, v*3)+.18*v, 0.), max(0., 1. if v < 2.4 else 1-(v-2.4)/.5), 1.0*v+.9*v*v*.5+.35*min(1, v*5), S, ((d[1], -d[0], .5), .35*math.sin(v*2.6)+.6*v)
        return p, 0., 0., S, None
def _lempeng(q, tb, bh, batu=False):
    """Satu petak tebal, sudutnya tumpul. batu=True meruncing ke bawah seperti pulau kecil."""
    c = min(.03, tb*.3); L = [(q-c, tb), (q, tb-c), (q*(.80 if batu else 1), .5*tb if batu else c), (q*(.30 if batu else 1)-c*(not batu), 0)]; V = [(sx*r, sy*r, z) for r, z in L for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(0, 1, 2, 3)]+[(4*i+4+k, 4*i+4+(k+1) % 4, 4*i+(k+1) % 4, 4*i+k) for i in range(3) for k in range(4)]+[(15, 14, 13, 12)]; return jala(bh, V, F, bh, False)
def _petak(a, c, vn):
    def f():
        b = Bahan('petak', a, .16, Coat_Weight=.5); c0 = b.koor('Object'); v = b.derau(1.3, 9, .68, 2.4, c0); ur = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', v, .5)), 0, .028)); b.ke(b.campur(b.mat('MULTIPLY', ur, .55), b.campur(b.derau(.8, 8, .6, .3, c0), a, c), vn), 'Base Color'); b.ke(b.rentang(b.derau(3, 9, .7, .5, c0), .35, .7, .08, .30), 'Roughness'); return b
    return f
def _kayu():
    b = Bahan('kayu', '#2a130a', .3, Coat_Weight=.5); d = b.derau(3, 9, .6, 2., b.koor('Object', (1, 1, 6))); b.ke(b.campur(d, '#3a1a0c', '#120704'), 'Base Color'); return b
_RESEP.update(petak_gelap=_petak('#10151c', '#050608', '#5a6a78'), petak_terang=_petak('#c9bda6', '#94876f', '#4a3d2c'), kayu=_kayu)
