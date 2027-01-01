"""beda: mengukur seberapa mirip dua naskah video, supaya hasilnya tidak monoton. Jalan tanpa Blender.

Yang dibandingkan: partainya, jenis peristiwanya, kata di layar, ruang, cahaya, kamera, kostum, papan, rupa, dan urutan adegannya. 0 berarti tidak ada yang sama, 1 berarti salinan."""
import ast, re, difflib
BERAT = dict(partai=.17, peristiwa=.08, kata=.16, ruang=.13, cahaya=.06, kamera=.08, kostum=.09, papan=.10, rupa=.07, urutan=.06)
NAMA_ID = dict(partai='langkah partainya', peristiwa='jenis kejadiannya', kata='kata di layar', ruang='ruang adegannya', cahaya='cahayanya', kamera='kameranya', kostum='kostumnya', papan='papannya', rupa='bahan buah dan hurufnya', urutan='urutan adegannya')
def sidik(naskah):
    """Baca naskah dan ringkas jadi hal hal yang bisa dibandingkan."""
    return sidik_teks(open(naskah, encoding='utf-8').read())
def sidik_teks(s):
    from . import peristiwa as PE; A = []; rp = {}; L = ''; fen = None; crt = re.search(r'^# Cerita: (.+)$', s, re.M)
    for n in ast.parse(s).body:
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute):
            c = n.value; w = getattr(c.func.value, 'id', '')
            try:
                if w == 'D': A.append((c.func.attr, {k.arg: ast.literal_eval(k.value) for k in c.keywords}))
                elif c.func.attr == 'main': L = ast.literal_eval(c.args[0]); fen = next((ast.literal_eval(k.value) for k in c.keywords if k.arg == 'fen'), None)
            except ValueError: pass
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Attribute) and n.targets[0].attr == 'rupa':
            try: rp = ast.literal_eval(n.value)
            except ValueError: pass
    E = PE.baca(L, fen) if L else []; R = [o for n, o in A if n == 'peran']; P = next((o for n, o in A if n == 'papan'), {}); satu = lambda k: [q for i, q in enumerate(o.get(k) for o in R) if q and (i == 0 or q != R[i-1].get(k))]; kt = [re.sub(r"[^a-z0-9' ]", ' ', ('%s %s' % (o.get('kecil') or '', o.get('besar') or '')).lower()) for _, o in A]
    return dict(versi=8, tokoh=rp.get('tokoh', ''), cerita=crt.group(1) if crt else '', langkah=L.split(), peristiwa=[E[k-1]['jenis'] for k in dict.fromkeys(o['langkah'] for o in R)] if E else [], kata=sorted({' '.join(q.split()) for q in kt if q.strip()}), ruang=satu('ruang'), cahaya=satu('cahaya'), kamera=satu('kamera'), kostum=sorted({'%s %s' % (k, x) for o in R for k, v in (o.get('kostum') or {}).items() for x in v.split()}), papan=[P.get('warna', ''), P.get('ruang', ''), P.get('kain', '')], rupa=[rp.get(k, '') for k in ('buah', 'huruf', 'gaya')] if rp else [], urutan=[n if n == 'peran' else str(o.get('gaya')) for n, o in A], pembuka=P.get('gaya', ''))
def _himpun(a, b): a, b = set(a), set(b); return len(a & b)/max(1, min(len(a), len(b)))
def _pas(a, b): n = max(1, min(len(a), len(b))); return sum(x == y for x, y in zip(a, b))/n if a and b else 0.
def _urut(a, b): return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.
def _awal(a, b):
    """Partai yang sama 1. Pembukaan yang sama hanya dihitung sedikit."""
    if a == b: return 1.
    n = 0
    for x, y in zip(a, b):
        if x != y: break
        n += 1
    return min(1., .7*n/max(8, min(len(a), len(b))))
def banding(a, b):
    """(nilai kemiripan 0 sampai 1, rinciannya)."""
    R = dict(partai=_awal(a['langkah'], b['langkah']), peristiwa=_urut(a['peristiwa'], b['peristiwa']), kata=_himpun(a['kata'], b['kata']), ruang=_urut(a['ruang'], b['ruang']), cahaya=_urut(a['cahaya'], b['cahaya']), kamera=_urut(a['kamera'], b['kamera']), kostum=_himpun(a['kostum'], b['kostum']), papan=_pas(a['papan'], b['papan']), rupa=_pas(a['rupa'], b['rupa']), urutan=_urut(a['urutan'], b['urutan']))
    return sum(BERAT[k]*v for k, v in R.items()), R
def terdekat(a, L):
    """Video lama yang paling mirip. L = [(nama, sidik)]."""
    H = [(banding(a, s), n) for n, s in L]; return max(((v, n, r) for (v, r), n in H), key=lambda q: q[0], default=None)
def tabel(L):
    """Cetak perbandingan semua pasangan. L = [(nama, sidik)]. Mengembalikan (rata rata, tertinggi)."""
    P = [(banding(a, b), m, n) for i, (m, a) in enumerate(L) for n, b in L[i+1:]]
    for (v, r), m, n in sorted(P, key=lambda q: -q[0][0]): print('%3d%%  %-14s %-14s %s' % (100*v, m, n, '  '.join('%s %d' % (k, 100*q) for k, q in r.items())))
    v = [q[0][0] for q in P]; print('Rata rata %d%%, paling mirip %d%%' % (100*sum(v)/len(v), 100*max(v))); return sum(v)/len(v), max(v)
