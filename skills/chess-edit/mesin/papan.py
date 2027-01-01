"""Papan catur 3D: partai SUNGGUHAN dimainkan buah utuh yang berdiri di papan marmer, di tengah ruang yang sama dengan adegan perannya.

Buah yang jalan terangkat lalu menghentak, yang dimakan terpental, petaknya menyala menurut mutu langkah, ancamannya berupa busur,
dan sesudah mat semua petak lari raja disilang satu per satu. Semua langkah lewat python-chess, jadi yang tidak sah tidak bisa tampil."""
from .dasar import *
from .dasar import _RESEP
from .benda import *
from .pahat import buah_mewah
from . import dasar as A, benda as B
from .catur import papan_dari
from mathutils import Matrix, Vector
import chess
MUTU = {'!!': '#19d8c8', '!': '#5b9dff', '?!': '#a54cff', '?': '#ff9a2a', '??': '#ff2a2a', '#': '#ff2436', '+': '#ff6a3a', '': '#e9c46a'}
GAYA_PAPAN = dict(abu=('#8f9197', '#2b2e35', '#060709'), biru=('#8199ab', '#153a5c', '#040b14'), anggur=('#a88a82', '#520f1f', '#0c0206'), zamrud=('#8fa38c', '#0f4a3c', '#020c0a'), gading=('#b59f7c', '#43260f', '#0a0502'), ungu=('#968ab0', '#33205c', '#07030f'))   # petak terangnya sengaja lebih gelap dari buah putih, supaya buahnya menonjol
NADA = dict(makan='#ff7a3c', skak='#ff4a30', mat='#ff2436', promosi='#ffd25a', langkah='#ffe0b0')
def xy(sq): return (chess.square_file(sq)-3.5, chess.square_rank(sq)-3.5)
TINGGI = dict(p=.98, r=1.12, n=1.30, b=1.42, q=1.66, k=1.86)
BESAR = .90
_BP = {}; RUPA = dict(buah='marmer')
def _bahan_buah(putih):
    """Marmer gading dan eboni. Eboninya sedikit lebih terang dan mengilap dari yang di adegan peran, supaya terbaca di petak gelap."""
    k = ('bb', putih)
    if RUPA['buah'] != 'marmer': return bahan('putih' if putih else 'hitam')
    try: _BP[k].name; return _BP[k]
    except (KeyError, ReferenceError): pass
    if putih: m = bahan('putih').copy(); _BP[k] = m; return m
    b = Bahan('eboni', '#15151a', .22, kabut=0, Coat_Weight=.8, Coat_Roughness=.10); d = b.derau(7, 8, .65); b.ke(b.rentang(d, .3, .7, .16, .38), 'Roughness'); ge = b.n('ShaderNodeNewGeometry'); w = b.rentang(ge.outputs['Pointiness'], .512, .555); b.ke(b.campur(w, '#141419', '#8d7a5c'), 'Base Color'); _BP[k] = b.m; return b.m
def _marmer(nama, terang, urat, gelap, kasar, kuat=.60):
    b = Bahan(nama, terang, .2, kabut=0, Coat_Weight=.4, Coat_Roughness=.08); k = b.koor('Object'); d = b.derau(.9, 10, .64, .5, k); v = b.derau(1.5, 10, .70, 2.6, k); u = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', v, .5)), 0, .028)); b.ke(b.campur(b.mat('MULTIPLY', u, kuat), b.campur(b.rentang(d, .32, .70), terang, gelap), urat), 'Base Color'); b.ke(b.rentang(b.derau(2.6, 9, .7, .4, k), .3, .72, kasar, kasar+.20), 'Roughness'); return b.m
class Papan:
    """Papan(langkah, detik, fen=, tanda={ke: '!!'}, warna='abu', panah=[(detik, 'g5d8', '#ff2a2a', lama)], balik=False). Panggil gerak(t) tiap bingkai.
    hias=False menghilangkan nyala, jejak, dan lencana, dipakai saat partainya diputar mundur."""
    def __init__(b, langkah, detik, fen=None, tanda=None, warna='anggur', panah=(), balik=False, lama=.29, hias=True, tokoh=None):
        b.g = kosong(rot=(0, 0, 180 if balik else 0)); b.balik = balik; b.lama = lama; b.br = papan_dari(fen); b.ob = {}; b.jejak = {}; b.obj = {}; b.ev = []; b.anim = []; b.korban = {}; b.kam = None; b.kuda = []; b.kain = None; b.gelap = []; T, G, D = GAYA_PAPAN[warna]; tanda = tanda or {}
        for w, m in ((1, _marmer('mterang', T, '#6b5a4c', '#9a8578', .12, .42)), (0, _marmer('mgelap', G, '#b5735a', D, .10, .22))):
            v, f = [], []
            for sq in range(64):
                if (chess.square_file(sq)+chess.square_rank(sq)) % 2 == w: x, y = xy(sq); i = len(v); q = .487; v += [(x-q, y-q, 0), (x+q, y-q, 0), (x+q, y+q, 0), (x-q, y+q, 0)]; f.append((i, i+1, i+2, i+3))
            taruh(jala('petak', v, f, m, False), induk=b.g)
        balok((-4.03, -4.03, -.30), (4.03, 4.03, -.006), 'emas', .0).parent = b.g; bk = _marmer('mbingkai', '#1b1216', '#8a6a48', '#09070a', .10, .35)
        for p, q in (((-4.62, -4.62), (4.62, -4.03)), ((-4.62, 4.03), (4.62, 4.62)), ((-4.62, -4.03), (-4.03, 4.03)), ((4.03, -4.03), (4.62, 4.03))): balok((*p, -.55), (*q, .035), bk, .05).parent = b.g
        taruh(pipa([(-4.64, -4.64, -.20), (4.64, -4.64, -.20), (4.64, 4.64, -.20), (-4.64, 4.64, -.20)], .045, 'emas', putus=True), induk=b.g)
        for sq, pc in b.br.piece_map().items(): b._baru(sq, pc)
        b.nada = []; b.tokoh = None
        if tokoh and chess.parse_square(tokoh[0]) in b.ob: b.tokoh = b.ob[chess.parse_square(tokoh[0])]; b._ciri(b.tokoh, *tokoh[1:])
        for i, s in enumerate(langkah.split() if isinstance(langkah, str) else langkah):
            m = b.br.parse_san(s); t = detik[i]; a, z = m.from_square, m.to_square; o = b.ob.pop(a); kor = chess.square(chess.square_file(z), chess.square_rank(a)) if b.br.is_en_passant(m) else z; pc = b.br.piece_at(a)
            if kor in b.ob: q = b.ob.pop(kor); d = np.array(xy(kor))-np.array(xy(a)); b.korban[q.name] = (t, d/np.linalg.norm(d))
            b.jejak[o.name].append((t, xy(z))); b.ob[z] = o
            if b.br.is_castling(m): r = chess.square_rank(z); kn = chess.square_file(z) > 4; w = b.ob.pop(chess.square(7 if kn else 0, r)); rz = chess.square(5 if kn else 3, r); b.jejak[w.name].append((t+.05, xy(rz))); b.ob[rz] = w
            if m.promotion: o['gugur'] = t; b.ob.pop(z); w = b._baru(z, chess.Piece(m.promotion, pc.color)); w['lahir'] = t
            if hias:
                mu = tanda.get(i, ''); c = MUTU.get(mu, MUTU['']); ak = detik[i+1] if i+1 < len(detik) else 1e9; b._nyala(a, c, t-.16, ak, .30); b._nyala(z, c, t-.04, ak, 1.)
                if mu: b._lencana(z, mu, c, t+.03, ak)
                b._ekor(a, z, c, pc.piece_type == chess.KNIGHT); b._cincin(z, c, t)
            mk = kor != z or b.br.piece_at(z) is not None; b.br.push(m); b.ev.append((t, a, z, s, pc.piece_type)); b.nada.append((t, MUTU[tanda[i]] if tanda.get(i) else NADA['mat' if '#' in s else 'skak' if '+' in s else 'promosi' if m.promotion else 'makan' if mk else 'langkah'], '#' in s or '+' in s or bool(tanda.get(i)) or mk))
        for t, q, c, l in panah: b.panah(t, q, c, l)
        b.sorot = lampu('SPOT', (0, 0, 9.), 0, '#ffffff', .35, (0, 0, 0), 24); b.sorot.data.spot_blend = .85; b.sorot.visible_glossy = False; b.L = []
        for lok, e, c, u, ar in (((-5.5, -4.5, 11.), 380, '#ffe6c6', 4., (0, 0, 0)), ((1.5, 11.5, 4.2), 2600, '#86a8ff', 5., (0, 0, .5)), ((-9.5, 6.5, 3.2), 760, '#9fbcff', (1.2, 5.), (0, 1., .9)), ((9.5, 6., 3.2), 760, '#ffb070', (1.2, 5.), (0, 1., .9)), ((7.5, -6., 3.4), 170, '#ffcaa0', 3., (0, 0, .6))): l = lampu('AREA', lok, e, c, u, ar); b.L.append((l, e))
        # lampu samping hanya menggambar tepi buahnya, tidak memantul silau di petak
        kl = bpy.data.collections.new('petak_saja'); [kl.objects.link(o) for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE') and o.data.name.split('.')[0] in ('petak', 'balok', 'pipa', 'nyala')]
        for q in kl.collection_objects: q.light_linking.link_state = 'EXCLUDE'
        for i in (2, 3): b.L[i][0].light_linking.receiver_collection = kl
        b.L[1][0].visible_glossy = False; b.warna0 = hexa('#86a8ff')[:3]
    def suasana(b, ut, bl):
        """Warna cahaya papan mengikuti ruangnya: ut hangat dari samping, bl dari belakang."""
        b.warna0 = hexa(bl)[:3]; b.L[1][0].data.color = b.L[2][0].data.color = b.warna0; b.L[3][0].data.color = b.L[4][0].data.color = hexa(ut)[:3]
    def samping(b, az):
        """Kuda baru terbaca sebagai kuda dari samping. az = arah datang kamera dalam derajat: semua kuda diputar supaya wajahnya tampak dari sisi itu."""
        p = 180 if b.balik else 0
        for o, w in b.kuda: o.rotation_euler = (0, 0, math.radians(p+az+(16 if bool(w) != b.balik else 164)))
        if b.kain is not None and b.tokoh['j'] == 'n': b.kain.rotation_euler = (0, 0, math.radians(p+az+(0 if (b.tokoh.name in b.putih) != b.balik else 180)))
    def _ciri(b, o, pakai='syal', warna='merah', angin=(.75, .45, .12)):
        """Tanda tokoh utama yang ikut ke mana pun buahnya pergi di papan, sama dengan kostumnya di adegan peran."""
        from . import lakon as LK
        j = o['j']; z, r = LK.LEHER[j]; g = kosong(induk=o); g.scale = (BESAR,)*3; m = -1 if b.balik else 1
        if 'mahkota' in pakai and j in 'qk': q = mahkota(g, .175 if j == 'q' else .15); q.location = (0, 0, 1.40 if j == 'q' else 1.53); q.scale = (1.0 if j == 'q' else 1.16,)*3
        if j == 'n': b.kain = g; b.putih = {o_.name for q, o_ in b.ob.items() if b.br.piece_at(q).color}; syal(g, .45, bh=LK.kain_tokoh(warna), tebal=.05, panjang=1.35, lebar=.24, arah=(-.86, .30, .16), r=(.225, .19), simpul=(-.6, -.8), ayun=1.)   # ekornya di belakang tengkuk, bukan di depan wajah
        else: syal(g, z, bh=LK.kain_tokoh(warna), tebal=.066, panjang=1.35, lebar=.27, arah=(angin[0]*m, angin[1]*m, angin[2]), r=(r, r), simpul=(.6*m, -.8*m), ayun=1.)
    def _baru(b, sq, pc):
        j = pc.symbol().lower(); o = kosong((*xy(sq), 0.), induk=b.g); b.ob[sq] = o; b.obj[o.name] = o; b.jejak[o.name] = [(-99., xy(sq))]; o['j'] = j; h = 90 if pc.color else -90
        w = kosong(rot=(0, 0, h), induk=o); w.scale = (BESAR,)*3; buah_mewah(w, j, _bahan_buah(pc.color)); (b.kuda.append((w, pc.color)) if j == 'n' else None); return o
    def _nyala(b, sq, c, t0, t1, k):
        c = '#f2a20c' if c == MUTU[''] else c; k *= 1.12
        n = Bahan('nyala', '#000000', 1., kabut=0); e = n.n('ShaderNodeEmission'); e.inputs[0].default_value = hexa(c); tc = n.n('ShaderNodeTexCoord'); s = n.n('ShaderNodeSeparateXYZ'); n.nt.links.new(tc.outputs['Object'], s.inputs[0]); r = n.mat('MAXIMUM', n.mat('ABSOLUTE', s.outputs[0]), n.mat('ABSOLUTE', s.outputs[1])); n.nt.links.new(n.mat('ADD', .55, n.mat('MULTIPLY', n.rentang(r, .30, .5), 1.5)), e.inputs[1]); tr = n.n('ShaderNodeBsdfTransparent'); mx = n.n('ShaderNodeMixShader'); n.nt.links.new(tr.outputs[0], mx.inputs[1]); n.nt.links.new(e.outputs[0], mx.inputs[2]); mx.inputs[0].default_value = 0.; n.nt.links.new(mx.outputs[0], n.o.inputs[0])
        o_ = taruh(jala('nyala', [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)], n.m, False), (*xy(sq), .003+.0002*len(b.anim)), induk=b.g, nama='cahaya'); inp = mx.inputs[0]
        def f(t): inp.default_value = 0. if t < t0 else k*.80*min(1, (t-t0)/.06)*(1. if t < t1 else math.exp(-(t-t1)/.10)); o_.hide_render = inp.default_value < .004; return [(inp, 'default_value'), (o_, 'hide_render')]   # disembunyikan saat padam: lapisan bening yang menumpuk membuat petaknya hitam
        b.anim.append(f)
    def _lencana(b, sq, mu, c, t0, t1):
        """Lencana mutu langkah melayang di samping kepala buahnya dan selalu menghadap kamera."""
        x, y = xy(sq); m = -1 if b.balik else 1; h = TINGGI[b.ob[sq]['j']]*BESAR; g = kosong(); d = .30
        taruh(putaran([(0, -.05), (d, -.05), (d+.02, -.03), (d+.02, .03), (d, .05), (0, .05)], pijar('lc'+c, c, .95).m, 48), induk=g); taruh(putaran([(d+.02, -.04), (d+.055, -.03), (d+.055, .03), (d+.02, .04)], Bahan('lctepi', '#ffffff', .4, kabut=0, Emission_Color='#ffffff', Emission_Strength=.6).m, 48), induk=g)
        o = taruh(tulis(mu, pijar('lct', '#ffffff', 2.4).m, .44, .02, 'PlayfairDisplaySC-Bold'), (0, 0, .06), induk=g); bpy.context.view_layer.update(); o.location.y = -sum(v[1] for v in o.bound_box)/8
        def f(t):
            u = (t-t0)/.22; s = 0. if u <= 0 else (1+1.9*(u-1)**3+.9*(u-1)**2 if u < 1 else 1.); s *= 1. if t < t1-.02 else max(0, 1-(t-t1+.02)/.08); g.scale = (max(.001, 1.15*s*(1+.05*math.exp(-((t-t0) % .4724)/.10))),)*3
            if b.kam: R = b.kam.rotation_euler.to_matrix(); p = Vector((x*m, y*m, h*.86))+R @ Vector((.56, .10, .45)); g.location = p; g.rotation_euler = b.kam.rotation_euler
            return [g]
        b.anim.append(f)
    def _ekor(b, a, z, c, kuda):
        p, q = np.array(xy(a)), np.array(xy(z)); u = np.linspace(0, 1, 26); n = np.linalg.norm(q-p); o = taruh(pipa(np.c_[p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u, .10+(.5 if kuda else .10)*np.sin(math.pi*u)], .019, pijar('ekd'+c, c, 3.6).m, res=2), induk=b.g, nama='cahaya');
        d = o.data; d.bevel_factor_mapping_end = d.bevel_factor_mapping_start = 'SPLINE'; i = len(b.ev)
        def f(t):
            ta = b.ev[i][0]; v = (t-ta+b.lama)/b.lama; d.bevel_factor_end = max(0., min(1., v*v*(3-2*v) if 0 < v < 1 else float(v >= 1))); d.bevel_factor_start = max(0., min(1., (t-ta)/.34)); o.scale = (1,)*3 if -.26 < t-ta < .34 else (.001,)*3; return [(d, 'bevel_factor_end'), (d, 'bevel_factor_start'), o]
        b.anim.append(f)
    def _cincin(b, z, c, t0):
        o = taruh(pipa([(math.cos(v), math.sin(v), 0) for v in np.linspace(0, TAU, 48, endpoint=False)], .013, pijar('ekd'+c, c, 3.6).m, putus=True, res=1), (*xy(z), .06), induk=b.g, nama='cahaya')
        def f(t): v = t-t0; o.scale = ((.40+.42*keluar(v/.45, 3),)*2+(max(.01, 1-v/.45),)) if 0 <= v < .45 else (.001,)*3; return [o]
        b.anim.append(f)
    def tinggi(b, sq, t, kalau=0.):
        """Tinggi buah yang berdiri di petak sq pada detik t."""
        for n, J in b.jejak.items():
            o = b.obj[n]
            if [q for d, q in J if d <= t+.03][-1] == xy(sq) and not (n in b.korban and b.korban[n][0] <= t) and o.get('lahir', -99) <= t+.03 and t <= o.get('gugur', 1e9): return TINGGI[o['j']]*BESAR
        return kalau
    def panah(b, t0, dari_ke, c='#ff2a2a', lama=9., kedip=True):
        """Ancaman: busur menyala dari kepala penyerang ke kepala sasaran, melompati buah di antaranya."""
        a, z = chess.parse_square(dari_ke[:2]), chess.parse_square(dari_ke[2:4]); p = np.array(xy(a)); d = np.array(xy(z))-p; n = np.linalg.norm(d); m = pijar('panah'+c, c, 2.2).m; g = kosong((*p, 0), (0, 0, math.degrees(math.atan2(d[1], d[0]))), b.g); h0 = b.tinggi(a, t0, 1.2)+.10; h1 = b.tinggi(z, t0, .10)+.22
        pk = .16+.24*min(n, 2.5)+.04*n; U = np.linspace(0, 1, 40); Z = lambda u: h0+(h1-h0)*u+4*pk*u*(1-u); e = 1-.42/n; o = taruh(pipa([(n*u, 0, Z(u)) for u in U*e], .050, m, res=2), induk=g, nama='cahaya'); D = o.data; D.bevel_factor_mapping_end = D.bevel_factor_mapping_start = 'SPLINE'; q = kosong(induk=g); taruh(putaran([(0, 0), (.17, 0), (0, .46)], m, 24), induk=q, nama='cahaya')
        for w in (o, *q.children): w.visible_shadow = False
        def f(t):
            u = keluar((t-t0)/.30, 3) if t > t0 else 0.; k = 1. if t < t0+lama else max(0, 1-(t-t0-lama)/.1); D.bevel_factor_end = max(u, .02); tt = not (u > 0 and k >= 1); o.hide_render = tt; q.children[0].hide_render = tt; v = max(.01, u*e); s = np.array([n, (Z(v+.01)-Z(v-.01))/.02]); q.location = (n*v, 0, Z(v)); q.rotation_euler = (0, math.pi/2-math.atan2(s[1], s[0]), 0); kd = 1+(.30*math.exp(-((t-t0) % .4724)/.12) if kedip else 0); q.scale = (kd,)*3; return [g, q, (D, 'bevel_factor_end'), (o, 'hide_render'), (q.children[0], 'hide_render')]
        b.anim.append(f)
    def jaring(b, t0, jeda=.118):
        kg = b.br.king(b.br.turn); L = [q for q in chess.SquareSet(chess.BB_KING_ATTACKS[kg]) if not (b.br.piece_at(q) and b.br.piece_at(q).color == b.br.turn)]; x0, y0 = xy(kg); L.sort(key=lambda q: math.atan2(xy(q)[1]-y0, xy(q)[0]-x0)); mt = pijar('silangjaring', '#ff2a2a', 5.).m
        for i, q in enumerate(L):
            t = t0+jeda*i; b._nyala(q, '#ff2020', t, 1e9, .80); x, y = xy(q); g = kosong((x, y, .07), induk=b.g)
            if not b.br.piece_at(q):
                for s in (1, -1): taruh(pipa([(-.26, -.26*s, 0), (.26, .26*s, 0)], .034, mt, res=2), induk=g, nama='cahaya')
            def f(t_, t=t, g=g): u = (t_-t)/.16; g.scale = (max(.001, 0 if u <= 0 else 1+.9*(1-min(1, u))**2),)*3; return [g]
            b.anim.append(f)
        b._nyala(kg, '#ffffff', t0-.02, 1e9, .65); return [chess.square_name(q) for q in L]+[chess.square_name(kg)]
    def padam(b, t0, t1, petak=None, sisa=.06, kuat=900):
        """Seluruh papan meredup dari t0 sampai t1, hanya petak itu yang disorot."""
        b.gelap.append((t0, t1, sisa, petak and [xy(chess.parse_square(q)) for q in petak.split()], kuat))
    def tempat(b, t):
        """Petak yang sedang jadi pusat kejadian, di ruang dunia, bergerak halus."""
        m = -1 if b.balik else 1; K = [(e[0], np.array(xy(e[1]))*m, np.array(xy(e[2]))*m) for e in b.ev]
        if not K: return np.zeros(2)
        p = K[0][1]
        for t0, a, z in K:
            u = halus((t-t0+b.lama+.22)/.30); p = p+(a-p)*u; u = halus((t-t0+b.lama)/(b.lama+.10)); p = p+(z-p)*u
        return p
    def gerak(b, t):
        R = []
        for n, J in b.jejak.items():
            o = b.obj[n]; p = np.array(J[0][1], float); h = 0.; sk = 1.; gp = 1.; mi = np.zeros(2); j = o['j']
            if t < o.get('lahir', -99) or t > o.get('gugur', 1e9): o.scale = (.001,)*3; R.append(o); continue
            for t0, q in J[1:]:
                L = b.lama; u = (t-t0+L)/L
                if u <= 0: break
                q = np.array(q, float)
                if u < 1: d = q-p; l = max(.1, np.linalg.norm(d)); v = u*u*(3-2*u); h = (1.55 if j == 'n' else .42)*math.sin(math.pi*u**.9); mi = d/l*.34*math.sin(TAU*u)*-1; p = p+d*v; break
                p = q; w = t-t0; gp = 1-.16*math.exp(-w/.05)*math.cos(w*34); h = 0.
            rot = (mi[1]*-1, mi[0], 0.)
            if n in b.korban and t >= b.korban[n][0]-.02:   # yang dimakan terpental berputar keluar papan
                t0, d = b.korban[n]; w = t-t0+.02; p = p+d*6.5*w+np.array([-d[1], d[0]])*1.6*w; h = 5.2*w-6.5*w*w; rot = (d[1]*-11*w, d[0]*11*w, 2*w); sk = max(0., 1-max(0., w-.55)/.30)
            o.location = (p[0], p[1], h); o.rotation_euler = rot; o.scale = (max(.001, sk*(2-gp)**.5), max(.001, sk*(2-gp)**.5), max(.001, sk*gp)); R.append(o)
        for f in b.anim: R += f(t)
        k = 1.; e = 0.; P = None
        for a, z, s_, pt, kw in b.gelap:
            u = halus((t-a)/.16)*(1-halus((t-z)/.10)); k = min(k, 1+(s_-1)*u); e = max(e, kw*u)
            if pt and a <= t <= z+.1: P = np.mean(pt, 0)*(-1 if b.balik else 1)
        x = b.tempat(t) if P is None else P
        for i, (l, en) in enumerate(b.L): l.data.energy = en*(k if i not in (1, 2, 3) else k**.7); R.append((l.data, 'energy'))
        c = np.array(hexa(NADA['langkah'])[:3]); w = 0.   # warna sorot dan cahaya belakang ikut mutu langkahnya
        for t0, h, kuat in b.nada:
            if t >= t0-.05: u = min(1., (t-t0+.05)/.08); c = c+(np.array(hexa(h)[:3])-c)*u; w = (math.exp(-max(0., t-t0)/.55) if kuat else 0.)*u
        c1 = np.array(b.warna0)+(c-np.array(b.warna0))*.75*w; b.L[1][0].data.color = c1; R.append((b.L[1][0].data, 'color')); b.sorot.data.color = c*.65+np.array([1., .93, .84])*.35
        b.sorot.data.energy = 3500*(1+.9*w)+e*3.0; b.sorot.location = (x[0]-2.2, x[1]+2.4, 8.5); hadap(b.sorot, (x[0], x[1], .5)); return R+[(b.sorot.data, 'energy'), (b.sorot.data, 'color'), b.sorot]
def garis_lensa(k, c='#7ff0e6', kuat=6.):
    """Garis cahaya mendatar seperti pantulan lensa. Kembalikan fungsi(t, titik, kekuatan)."""
    b = Bahan('lensa', '#000000', 1., kabut=0); e = b.n('ShaderNodeEmission'); e.inputs[0].default_value = hexa(c); uv = b.n('ShaderNodeTexCoord'); s = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(uv.outputs['UV'], s.inputs[0]); x = b.mat('SUBTRACT', 1., b.mat('ABSOLUTE', b.mat('SUBTRACT', b.mat('MULTIPLY', s.outputs[0], 2.), 1.))); y = b.mat('SUBTRACT', 1., b.mat('ABSOLUTE', b.mat('SUBTRACT', b.mat('MULTIPLY', s.outputs[1], 2.), 1.))); q = b.mat('MULTIPLY', b.mat('POWER', x, 2.), b.mat('POWER', y, 7.)); v = b.n('ShaderNodeValue'); v.outputs[0].default_value = 0.; q2 = b.mat('MULTIPLY', q, v.outputs[0]); e.inputs[1].default_value = kuat; tr = b.n('ShaderNodeBsdfTransparent'); mx = b.n('ShaderNodeMixShader'); b.nt.links.new(q2, mx.inputs[0]); b.nt.links.new(tr.outputs[0], mx.inputs[1]); b.nt.links.new(e.outputs[0], mx.inputs[2]); b.nt.links.new(mx.outputs[0], b.o.inputs[0])
    o = taruh(jala('lensa', [(-1, -.05, 0), (1, -.05, 0), (1, .05, 0), (-1, .05, 0)], [(0, 1, 2, 3)], b.m, False, [(0, 0), (1, 0), (1, 1), (0, 1)]), nama='cahaya'); o.visible_shadow = o.visible_glossy = o.visible_diffuse = False
    def f(titik, w, panjang=6.): o.rotation_euler = k.rotation_euler; o.location = k.location+(Vector(titik)-k.location)*.9; o.scale = (panjang*max(.01, w), 1+2*w, 1); v.outputs[0].default_value = w; return [o, (v.outputs[0], 'default_value')]
    return f

def ruang_papan(c, s, ruang='balairung', kain_='merah'):
    """Ruang di sekeliling papan: ruang yang sama dengan adegan peran, diperbesar 2,7 kali, papannya di atas meja di tengahnya."""
    from . import lakon as LK
    dulu = set(s.objects); A.KABUT['skala'] = 2.7
    try: R = LK.RUANG[ruang if ruang != 'meja' else 'kosong'](c, s, kain_)
    finally: A.KABUT['skala'] = 1.
    G = kosong((0, 1.5, -2.6)); G.scale = (2.7,)*3
    for o in set(s.objects)-dulu-{G}:
        if o.parent is None: o.parent = G
        if o.type == 'LIGHT' and o.data.type not in ('POINT', 'SUN'): o.data.energy *= 5.
    if ruang == 'meja': taruh(putaran([(.05, .30), (.07, .28), (.34, .02), (.36, 0), (.33, .01), (.06, .26)], 'besi', 40), (0, 1.2, 9.2), sk=4.); taruh(pipa([(0, 1.2, 10.2), (0, 1.2, 20)], .04, 'besi')); berkas_cahaya((0, 1.2, 9.2), (0, .6, 0), .9, 5.2, '#ffcf8a', .10)
    balok((-5.1, -5.1, -2.7), (5.1, 5.1, -.62), 'kayu', .08); taruh(pipa([(-5.12, -5.12, -.75), (5.12, -5.12, -.75), (5.12, 5.12, -.75), (-5.12, 5.12, -.75)], .05, 'emas', putus=True)); return R
def _kayu():
    b = Bahan('kayu', '#2a130a', .3, Coat_Weight=.5); d = b.derau(3, 9, .6, 2., b.koor('Object', (1, 1, 6))); b.ke(b.campur(d, '#3a1a0c', '#120704'), 'Base Color'); return b
_RESEP['kayu'] = _kayu
