"""juru: juru kamera papan. Memilih sudut supaya buah yang penting terlihat, tidak saling menutupi, dan tidak tertabrak kata. Jalan tanpa Blender.

Ruang papan: tiap petak 1 satuan, tengah papan (0, 0, 0), x ke kanan, y menjauh dari kamera, z ke atas. Dari sisi hitam papannya diputar 180 derajat."""
import math
import numpy as np
import chess
from .catur import papan_dari
TINGGI = {1: .88, 2: 1.17, 3: 1.28, 4: 1.0, 5: 1.5, 6: 1.67}
FOV = 42.; TG = math.tan(math.radians(FOV/2)); RX = 9/16
GAYA = dict(ayun='mengayun miring mengikuti langkahnya', dekat='dekat ke petak yang penting', rebah='rendah, buah menjulang', utuh='seluruh papan', atas='tinggi menunduk, letak semua buah terbaca', tarik='mulai dekat lalu mundur', putar='mengitari kejadiannya', selam='menukik sampai sejajar wajah satu buah')
_G = dict(ayun=(36, (-15, 9), (1.07, .97), (6, -3)), dekat=(33, (-9, 9), (1.02, .92), (-5, 4)), rebah=(22, (-13, 7), (1.05, .93), (7, -4)), utuh=(40, (-10, 12), (1.05, .98), (-4, 4)), atas=(60, (-14, 14), (1.03, .95), (6, -5)), tarik=(35, (-12, 8), (.62, 1.05), (-6, 3)), putar=(31, (-38, 34), (1., .98), (5, -5)), selam=(34, (-14, 2), (1.0, .30), (5, 0)))
def xy(sq, m=1): return np.array([(chess.square_file(sq)-3.5)*m, (chess.square_rank(sq)-3.5)*m])
def _mata(T, az, el, d): a, e = math.radians(az), math.radians(el); return np.array([T[0]+d*math.sin(a)*math.cos(e), T[1]-d*math.cos(a)*math.cos(e), T[2]+d*math.sin(e)])
def _arah(K, T):
    """Tiga sumbu kamera: depan, kanan, atas."""
    x, y, z = float(T[0]-K[0]), float(T[1]-K[1]), float(T[2]-K[2]); n = math.sqrt(x*x+y*y+z*z); x, y, z = x/n, y/n, z/n; h = math.hypot(x, y) or 1e-9; rx, ry = y/h, -x/h
    return np.array([x, y, z]), np.array([rx, ry, 0.]), np.array([ry*z, -rx*z, rx*y-ry*x])
def _layar(K, T, P):
    """Letak titik P di layar, -1 sampai 1, dan jaraknya."""
    f, r, u = _arah(K, T); v = np.asarray(P, float)-K; z = v @ f; return np.stack([v @ r/(z*TG*RX), v @ u/(z*TG), z], -1)
def _isi(b, m):
    I = list(b.piece_map().items()); return [q for q, _ in I], np.array([xy(q, m) for q, _ in I]), np.array([TINGGI[p.piece_type] for _, p in I])
def tertutup(K, b, m, penting, isi=None):
    """Bagian buah penting yang terhalang buah lain dilihat dari K, 0 sampai 1. b papan saat itu."""
    N, C, HT = isi or _isi(b, m); H = []
    for q in penting:
        if q not in N: continue
        i = N.index(q); D = C[i]-K[:2]; L = max(float(D @ D), 1e-6); s = (C-K[:2]) @ D/L; j = np.hypot(*(K[:2]+np.outer(s, D)-C).T); ok = (s > .02) & (s < .985); ok[i] = False; n = 0
        for fz in (.18, .5, .9):
            z = K[2]+(HT[i]*fz-K[2])*s; n += bool((ok & (z < HT) & (j < np.where(z < .3*HT, .34, .22))).any())
        H.append(n/3)
    return float(np.mean(H)) if H else 0.
def _pasang(T0, P, az, el, kata, sempit=0.):
    """Jarak dan titik lihat supaya semua titik P muat, dan turun ke bawah kata kalau ada kata."""
    lo, hi = -.80, (.22 if kata else .58); T = np.array(T0, float); d = 7.
    for _ in range(14):
        K = _mata(T, az, el, d); S = _layar(K, T, P); lx = np.abs(S[:, 0]).max(); y0, y1 = S[:, 1].min(), S[:, 1].max(); f = max(lx/(.70-sempit), (y1-y0)/(hi-lo), .5); d = float(np.clip(d*(1+.6*(f-1)), 5.2, 24.)); K = _mata(T, az, el, d); S = _layar(K, T, P); cy = (S[:, 1].min()+S[:, 1].max())/2; cx = (S[:, 0].min()+S[:, 0].max())/2
        a = math.radians(az); e = math.radians(el); T = T+np.array([math.cos(a), math.sin(a), 0])*cx*d*TG*RX+(np.array([-math.sin(a)*math.sin(e), math.cos(a)*math.sin(e), math.cos(e)]))*(cy-(lo+hi)/2)*d*TG
    return T, d
def rancang(langkah, detik, fen, a, z, gaya='ayun', pandang='putih', petak=(), kata=False, benih=0, akhir=None):
    """Jalur kamera [(detik, letak, titik lihat, miring)] untuk bidikan a sampai z, dan nilai keterbacaannya.
    petak: petak tambahan yang wajib terlihat. akhir: petak wajah tujuan untuk gaya selam."""
    m = -1 if pandang == 'hitam' else 1; b = papan_dari(fen); L = []; B = [(-9., b.copy())]
    for s, t in zip(langkah, detik):
        v = b.parse_san(s); b.push(v); B.append((t, b.copy()))
        if a-.12 <= t < z+.05: L.append((t, v.from_square, v.to_square))
    pada = lambda t: next(q for d, q in reversed(B) if d <= t+1e-6); X = [chess.parse_square(q) for q in petak]; el, AZ, JR, MR = _G[gaya]; bz = pada(z-.05)
    def titik(Q, bd): return np.array([[*xy(q, m), h] for q in Q for h in (0., TINGGI[bd.piece_at(q).piece_type]+.15 if bd.piece_at(q) else .4)])
    if gaya == 'utuh' or not L and not X: Q = [0, 7, 56, 63]
    else:
        Q = sorted({q for _, f, g in L for q in (f, g)} | set(X))
        if len(L) == 1 and not X and chess.square_distance(L[0][1], L[0][2]) > 4: Q = [L[0][2]]+[L[0][1]]*0+[q for q in chess.SquareSet(chess.between(L[0][1], L[0][2]))][-2:]   # luncuran jauh: ikuti yang datang
        if gaya in ('dekat', 'rebah', 'putar') and L and len(Q) > 3: Q = sorted({g for _, _, g in L} | set(X))
        if len(Q) < 2: Q = sorted(set(Q) | {q for q in chess.SquareSet(chess.BB_KING_ATTACKS[Q[0]])})
    P = titik(Q, bz); T0 = np.append(P[:, :2].mean(0), .5); pen = [q for q in {g for _, _, g in L} | set(X) if bz.piece_at(q)] or [q for q in Q if bz.piece_at(q)]; saat = [(_isi(q, m), pq) for q, pq in [(pada(t), [g]) for t, _, g in L]+[(bz, pen)]]; C = []; mr = 1 if benih % 2 else -1
    for az in (0, 14, -14, 26, -26, 38, -38):
        for e in (el, el+9, el+18):
            if e > 72: continue
            T, d = _pasang(T0, P, az, e, kata, -.28 if gaya == 'utuh' else -.17 if len(L) > 2 else 0.); n = np.mean([tertutup(_mata(T, az+q, e, d), None, m, pq, I) for I, pq in saat for q in (AZ[0]*mr*.6, AZ[1]*mr*.6)]); C.append((n*3+abs(abs(az)-15)*.004+(e-el)*.012+.02*((benih*7+az+int(e)) % 5)/5, az, e, T, d, n))
    _, az, e, T, d, n = min(C, key=lambda q: q[0]); lama = z-a; W = [a]+[t for t, _, _ in L if a+.35 < t < z-.35]+[z] if len(L) > 1 else [a, (a+z)/2, z]; J = []
    if gaya == 'selam':
        q = chess.parse_square(akhir or (petak and petak[0]) or chess.square_name(pen[0])); h = TINGGI[bz.piece_at(q).piece_type] if bz.piece_at(q) else 1.; F = np.array([*xy(q, m), h*.82]); K0 = _mata(T, az+AZ[0]*mr, e, d); sd = max((-.25, .25, -.6, .6, -1.1, 1.1), key=lambda x: -tertutup(np.array([F[0]+x, F[1]-2.7, h*.92]), bz, m, [q])-.05*abs(x)); K1 = np.array([F[0]+sd, F[1]-2.7, h*.92])
        return dict(jalur=[(a, tuple(K0.round(3)), tuple(T.round(3)), MR[0]*mr), (z, tuple(K1.round(3)), tuple(F.round(3)), 0.)], tutup=round(tertutup(K1, bz, m, [q]), 2), jarak=round(d, 1))
    for t in W:
        u = (t-a)/lama; jr = JR[0]+(JR[1]-JR[0])*u; q = np.zeros(3)
        if len(L) > 1 and gaya in ('ayun', 'dekat', 'rebah'):
            g = min(L, key=lambda x: abs(x[0]-t)); p = xy(g[2], m); q[:2] = (p-T0[:2])*(.30 if gaya == 'ayun' else .45); q[:2] = np.clip(q[:2], -1.4, 1.4)
        Tt = T+q; J.append((round(t, 2), tuple(_mata(Tt, az+(AZ[0]+(AZ[1]-AZ[0])*u)*mr, e, d*jr).round(3)), tuple(Tt.round(3)), round((MR[0]+(MR[1]-MR[0])*u)*mr, 1)))
    return dict(jalur=J, tutup=round(float(n), 2), jarak=round(d, 1))
