"""beda: mengukur seberapa mirip dua naskah video, supaya hasilnya tidak monoton. Jalan tanpa Blender.

Yang dibandingkan: kata di layar, urutan adegan, dunia dan bendanya, warna, sudut kamera, pembuka, rupa buah dan hurufnya, tokohnya, dan cara mainnya.
0 berarti tidak ada yang sama, 1 berarti salinan."""
import ast, re, difflib, colorsys
PAPAN = ('papan_atas', 'papan_dekat', 'papan_kunci', 'laga', 'kurungan', 'putar', 'hitung', 'buka_akhir', 'tutup_akhir')
BERAT = dict(kata=.16, urutan=.11, dunia=.20, warna=.09, kamera=.08, pembuka=.05, rupa=.08, main=.13, tokoh=.10)
BAKU_MAIN = ['penuh', 'rata', 'geser', 'pecah', 'mundur']
NAMA_ID = dict(kata='kata di layar', urutan='urutan adegan', dunia='dunia dan bendanya', warna='warna', kamera='sudut kamera', pembuka='pembukanya', rupa='rupa buah dan huruf', main='cara mainnya', tokoh='tokohnya')
_CAHAYA = dict(fajar='#ffb48a', senja='#ff7a3a', malam='#1c3470', merah='#a01c14', hijau='#1f7a58', ungu='#6a2aa8', emas='#e0a040', pucat='#d8e2ea')
def _rona(ca):
    """Kelompok warna satu cahaya: 12 rona, dipisah gelap dan terang, ditambah netral."""
    h = _CAHAYA.get(ca, ca); q = re.findall(r'#[0-9a-fA-F]{6}', str(h)); h = (q[1] if len(q) > 1 else q[0]) if q else '#808080'; r, g, b = (int(h[i:i+2], 16)/255 for i in (1, 3, 5)); H, S, V = colorsys.rgb_to_hsv(r, g, b)
    return ('netral' if S < .16 else 'r%d' % (int(H*12+.5) % 12), 'terang' if V > .6 else 'gelap')
def _benda(b):
    """Nama benda dan susunannya, tanpa angka dan warna."""
    from . import kosakata as KO; buang = set(KO.UKURAN) | set(KO.GERAK) | set(KO.BAHAN)
    return {' '.join(sorted(w for w in re.findall(r'[a-z_]+', re.sub(r'#[0-9a-fA-F]{6}', ' ', q)) if w not in buang)) for q in str(b).split('+')}
def sidik(naskah):
    """Baca naskah dan ringkas jadi hal hal yang bisa dibandingkan."""
    s = open(naskah, encoding='utf-8').read(); return sidik_teks(s)
def sidik_teks(s):
    A = []; rupa = {}; tk = (); mn = {}; wj = ['', '']; cr = re.search(r'^# Cara main: (\w+)', s, re.M)
    for n in ast.parse(s).body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) and getattr(n.value.func.value, 'id', '') == 'D':
            c = n.value
            try: A.append((c.func.attr, {k.arg: ast.literal_eval(k.value) for k in c.keywords}))
            except ValueError: pass
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, 'attr', '') == 'main' and not any(k.arg == 'babak' for k in n.value.keywords): mn = {k.arg: ast.literal_eval(k.value) for k in n.value.keywords if k.arg in ('papan', 'gerak', 'makan')}
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Attribute):
            if n.targets[0].attr == 'rupa':
                try: rupa = ast.literal_eval(n.value)
                except ValueError: pass
            elif n.targets[0].attr == 'tokoh' and isinstance(n.value, ast.Call): tk = tuple(ast.literal_eval(k.value) for k in n.value.keywords if k.arg in ('ciri', 'warna')); wj = [next((str(ast.literal_eval(k.value)) for k in n.value.keywords if k.arg == q), '') for q in ('wujud', 'wujud_lawan')] or wj
    kata = [' '.join(str(o.get(k) or '') for k in ('kecil', 'besar')).strip().lower() for _, o in A]; dn = {}
    for n, o in A:
        if n in PAPAN and n != 'kurungan' and not o.get('tempat'): continue
        if n in ('dunia', 'laga', 'papan_atas', 'papan_kunci', 'papan_dekat') and o.get('tempat'): dn.setdefault((o['tempat'], frozenset(_benda(o.get('benda', '')))), 1)
        elif n not in PAPAN: dn[('adegan', frozenset([n]))] = 1
    return dict(kata=sorted({re.sub(r'[^a-z ]', '', q) for q in kata if q and not re.fullmatch(r'(checkmate|skakmat|check|skak|the fork|garpu|the move|ini dia)', q)}), urutan=[n if n not in ('laga', 'dunia') else n+(':ulang' if o.get('ulang') else '') for n, o in A], dunia=[[t, sorted(b)] for t, b in dn], warna=sorted({'-'.join(_rona(o['cahaya'])) for _, o in A if o.get('cahaya')}), kamera=[str(o['kamera']) for n, o in A if o.get('kamera')], pembuka=[A[0][0], str(A[0][1].get('tempat')), str(A[0][1].get('awal', 'langit')), kata[0]] if A else [], rupa=[str(rupa.get(k, 'bawaan')) for k in ('buah', 'huruf', 'gaya')]+[str(q) for q in tk], main=[cr[1] if cr else 'penuh', mn.get('papan', 'rata'), mn.get('gerak', 'geser'), mn.get('makan', 'pecah'), 'sambung' if A and A[-1][0] == 'tutup_akhir' else (A[-1][1].get('tutup', 'mundur') if A else '')], tokoh=[sorted(re.sub(r'#[0-9a-f]{6}', '', q).split()) for q in wj])
def _main(a, b): p, q = a.get('main') or BAKU_MAIN, b.get('main') or BAKU_MAIN; return sum(w*(x == y) for w, x, y in zip((.4, .2, .15, .15, .10), p, q))
def _tokoh(a, b):
    """Badan sama .6, tambahan sama .4. Dua tokoh yang sama sama buah catur dianggap sama."""
    p, q = ((x.get('tokoh') or [[], []])[0] for x in (a, b))
    if not p and not q: return 1.
    if not p or not q: return 0.
    A, B = ({w for w in x if '=' not in w} for x in (p, q)); C, D = ({w for w in x if '=' in w} for x in (p, q)); return .6*bool(A & B)+.4*len(C & D)/max(1, min(len(C), len(D)))
def _himpun(a, b): a, b = set(map(str, a)), set(map(str, b)); return len(a & b)/max(1, min(len(a), len(b)))
def _dunia(a, b):
    """Tiap dunia di a dicari pasangan paling mirip di b: tempat sama .3, benda sama .7."""
    if not a or not b: return 0.
    def m(x, y):
        X, Y = set(x[1])-{''}, set(y[1])-{''}
        if 'adegan' in (x[0], y[0]): return float(x[0] == y[0] and X == Y)
        kt = lambda S: {w for q in S for w in q.split()}; bs = len(kt(X) & kt(Y))/max(1, min(len(kt(X)), len(kt(Y)))) if X and Y else float(X == Y); return .3*(x[0] == y[0])+.7*bs
    p, q = (a, b) if len(a) <= len(b) else (b, a); return sum(max(m(x, y) for y in q) for x in p)/len(p)
def banding(a, b):
    """(nilai kemiripan 0 sampai 1, rinciannya)."""
    r = lambda x, y: difflib.SequenceMatcher(None, x, y, autojunk=False).ratio() if x and y else 0.
    R = dict(kata=_himpun(a['kata'], b['kata']) if a['kata'] and b['kata'] else 0., urutan=r(a['urutan'], b['urutan']), dunia=_dunia(a['dunia'], b['dunia']), warna=_himpun(a['warna'], b['warna']) if a['warna'] and b['warna'] else 0., kamera=r(a['kamera'], b['kamera']), pembuka=sum(x == y for x, y in zip(a['pembuka'], b['pembuka']))/4, rupa=sum(x == y for x, y in zip(a['rupa'], b['rupa']))/max(1, min(len(a['rupa']), len(b['rupa']))), main=_main(a, b), tokoh=_tokoh(a, b))
    return sum(BERAT[k]*v for k, v in R.items()), R
def terdekat(a, L):
    """Video lama yang paling mirip. L = [(nama, sidik)]."""
    H = [(banding(a, s), n) for n, s in L]; return max(((v, n, r) for (v, r), n in H), key=lambda q: q[0], default=None)
def tabel(L):
    """Cetak perbandingan semua pasangan. L = [(nama, sidik)]. Mengembalikan (rata rata, tertinggi)."""
    P = [(banding(a, b), m, n) for i, (m, a) in enumerate(L) for n, b in L[i+1:]]
    for (v, r), m, n in sorted(P, key=lambda q: -q[0][0]): print('%3d%%  %-14s %-14s %s' % (100*v, m, n, '  '.join('%s %d' % (k, 100*q) for k, q in r.items())))
    v = [q[0][0] for q in P]; print('Rata rata %d%%, paling mirip %d%%' % (100*sum(v)/len(v), 100*max(v))); return sum(v)/len(v), max(v)
