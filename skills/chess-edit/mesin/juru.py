"""juru: juru kamera papan. Memilih sudut supaya buah yang penting terlihat, tidak saling menutupi, dan tidak tertabrak kata. Jalan tanpa Blender.

Ruang papan: tiap petak 1 satuan, tengah papan (0, 0, 0), x ke kanan, y menjauh dari kamera, z ke atas. Dari sisi hitam papannya diputar 180 derajat."""
import math
import numpy as np
import chess
from .catur import papan_dari
TINGGI = {1: .88, 2: 1.17, 3: 1.28, 4: 1.0, 5: 1.5, 6: 1.67}
FOV = 34.; TG = math.tan(math.radians(FOV/2)); RX = 9/16
GAYA = dict(ayun='mengayun miring mengikuti langkahnya', dekat='dekat ke petak yang penting', rebah='rendah, buah menjulang', utuh='seluruh papan', atas='tinggi menunduk, letak semua buah terbaca', tarik='mulai dekat lalu mundur', putar='mengitari kejadiannya', selam='menukik sampai sejajar wajah satu buah')
_G = dict(ayun=(23, (-15, 9), (1.07, .97), (6, -3)), dekat=(18, (-9, 9), (1.02, .92), (-5, 4)), rebah=(9, (-13, 7), (1.05, .93), (7, -4)), utuh=(33, (-10, 12), (1.05, .98), (-4, 4)), atas=(50, (-14, 14), (1.03, .95), (6, -5)), tarik=(20, (-12, 8), (.62, 1.05), (-6, 3)), putar=(16, (-38, 34), (1., .98), (5, -5)), selam=(26, (-14, 2), (1.0, .30), (5, 0)))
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
JARI = {1: .30, 2: .36, 3: .31, 4: .34, 5: .36, 6: .37}
def _petak(K, T, C, H, R):
    """Kotak layar tiap buah: kiri, kanan, bawah, atas, jarak."""
    B = _layar(K, T, np.c_[C, np.zeros(len(C))]); A = _layar(K, T, np.c_[C, H]); w = R/(np.maximum(B[:, 2], .1)*TG*RX); return np.stack([B[:, 0]-w, B[:, 0]+w, B[:, 1], A[:, 1], B[:, 2]], -1)
def tertutup(K, b, m, penting, isi=None, T=None):
    """Bagian buah penting yang terhalang buah lain dilihat dari K, 0 sampai 1, ditambah denda buah depan yang memenuhi layar. b papan saat itu."""
    N, C, HT = isi or _isi(b, m); H = []; T = np.array([*C[N.index(penting[0])], .6]) if T is None and penting and penting[0] in N else (np.zeros(3) if T is None else T); R = np.array([JARI.get(min(JARI, key=lambda j: abs(TINGGI[j]-h)), .33) for h in HT]); Q = _petak(np.asarray(K, float), np.asarray(T, float), C, HT, R)
    for q in penting:
        if q not in N: continue
        i = N.index(q); x0, x1, y0, y1, d = Q[i]; L = max(1e-6, (x1-x0)*(y1-y0)); n = 0.
        for j in range(len(N)):
            if j == i or Q[j, 4] <= .3 or Q[j, 4] >= d-.2: continue
            ax = max(0., min(x1, Q[j, 1])-max(x0, Q[j, 0])); ay = max(0., min(y1, Q[j, 3])-max(y0, Q[j, 2])); n += ax*ay/L*(.62 if Q[j, 3] < y0+.55*(y1-y0) else 1.)   # badan pion tidak selebar kotaknya
        H.append(min(1., n))
    dp = sum(1 for j in range(len(N)) if 0 < Q[j, 4] and Q[j, 3]-Q[j, 2] > .95 and N[j] not in penting and Q[j, 0] < .8 and Q[j, 1] > -.8)
    return (float(np.mean(H)) if H else 0.)+.18*dp
def _tetangga(q, m): return [q]+[x for x in (q+8*m, q-8*m) if 0 <= x < 64][:1]
def _pasang(T0, P, az, el, kata, sempit=0.):
    """Jarak dan titik lihat supaya semua titik P muat, dan turun ke bawah kata kalau ada kata."""
    lo, hi = -.80, (.22 if kata else .58); T = np.array(T0, float); d = 7.
    for _ in range(14):
        K = _mata(T, az, el, d); S = _layar(K, T, P); lx = np.abs(S[:, 0]).max(); y0, y1 = S[:, 1].min(), S[:, 1].max(); f = max(lx/(.70-sempit), (y1-y0)/(hi-lo), .5); d = float(np.clip(d*(1+.6*(f-1)), 5.6, 28.)); K = _mata(T, az, el, d); S = _layar(K, T, P); cy = (S[:, 1].min()+S[:, 1].max())/2; cx = (S[:, 0].min()+S[:, 0].max())/2
        a = math.radians(az); e = math.radians(el); T = T+np.array([math.cos(a), math.sin(a), 0])*cx*d*TG*RX+(np.array([-math.sin(a)*math.sin(e), math.cos(a)*math.sin(e), math.cos(e)]))*(cy-(lo+hi)/2)*d*TG
    return T, d
LAPANG = ('hujan', 'salju', 'air', 'senja', 'badai', 'bara', 'awan')   # ruang terbuka: kamera boleh datang dari samping
def rancang(langkah, detik, fen, a, z, gaya='ayun', pandang='putih', petak=(), kata=False, benih=0, akhir=None, lapang=False):
    """Jalur kamera [(detik, letak, titik lihat, miring)] untuk bidikan a sampai z, dan nilai keterbacaannya.
    petak: petak tambahan yang wajib terlihat. akhir: petak wajah tujuan untuk gaya selam."""
    m = -1 if pandang == 'hitam' else 1; b = papan_dari(fen); L = []; B = [(-9., b.copy())]
    for s, t in zip(langkah, detik):
        v = b.parse_san(s); b.push(v); B.append((t, b.copy()))
        if a-.12 <= t < z+.05: L.append((t, v.from_square, v.to_square))
    pada = lambda t: next(q for d, q in reversed(B) if d <= t+1e-6); X = [chess.parse_square(q) for q in petak]; el, AZ, JR, MR = _G[gaya]; el = min(el, 40) if X else el; bz = pada(z-.05)
    def titik(Q, bd): return np.array([[*xy(q, m), h] for q in Q for h in (0., TINGGI[bd.piece_at(q).piece_type]+.15 if bd.piece_at(q) else .4)])
    if gaya == 'utuh' or not L and not X: Q = [0, 7, 56, 63]
    else:
        Q = sorted({q for _, f, g in L for q in (f, g)} | set(X))
        if len(L) == 1 and not X and chess.square_distance(L[0][1], L[0][2]) > 4: Q = [L[0][2]]+[L[0][1]]*0+[q for q in chess.SquareSet(chess.between(L[0][1], L[0][2]))][-2:]   # luncuran jauh: ikuti yang datang
        if X and len(L) == 1: Q = sorted({L[0][2]} | set(X))
        if gaya in ('dekat', 'rebah', 'putar') and L and len(Q) > 3: Q = sorted({g for _, _, g in L} | set(X))
        if len(Q) < 2: Q = sorted(set(Q) | {q for q in chess.SquareSet(chess.BB_KING_ATTACKS[Q[0]])})
    if L: JR = (max(JR[0], .86), JR[1])
    P = titik(Q, bz); T0 = np.append(P[:, :2].mean(0), .5); pen = [q for q in {g for _, _, g in L} | set(X) if bz.piece_at(q)] or [q for q in Q if bz.piece_at(q)]; saat = [(_isi(q, m), pq) for q, pq in [(pada(t), [g]) for t, _, g in L]+[(bz, pen)]]; C = []; mr = 1 if benih % 2 else -1
    for az in ((0, 14, -14, 28, -28, 42, -42, 58, -58) if lapang else (0, 10, -10, 20, -20, 30, -30)):
        for e in (el, el+7, el+15, el+24):
            if e > 72: continue
            T, d = _pasang(T0, P, az, e, kata, -.24 if gaya == 'utuh' else -.17 if len(L) > 2 else 0.); n = np.mean([tertutup(_mata(T, az+q, e, d), None, m, pq, I, T) for I, pq in saat for q in (AZ[0]*mr*.6, AZ[1]*mr*.6)]); C.append((n*3+abs(abs(az)-24)*.004+(e-el)*.014+.02*((benih*7+az+int(e)) % 5)/5, az, e, T, d, n))
    _, az, e, T, d, n = min(C, key=lambda q: q[0]); lama = z-a; 
    if gaya != 'utuh' and L:
        if len(L) == 1 and not X and d > 8.8: q = L[0][2]; T, d = _pasang(np.array([*xy(q, m), .5]), titik(_tetangga(q, m), bz), az, e, kata, 0.); d = min(max(d, 6.8), 8.8)   # luncuran jauh: kameranya menunggu di petak tujuan
        else: d = min(d, 13. if X else 10.5)
    W = [a]+[t for t, _, _ in L if a+.35 < t < z-.35]+[z] if len(L) > 1 else [a, (a+z)/2, z]; J = []
    if gaya == 'selam':
        q = chess.parse_square(akhir or (petak and petak[0]) or chess.square_name(pen[0])); h = TINGGI[bz.piece_at(q).piece_type] if bz.piece_at(q) else 1.; F = np.array([*xy(q, m), h*.82]); K0 = _mata(T, az+AZ[0]*mr, e, d); sd = max((-.25, .25, -.6, .6, -1.1, 1.1), key=lambda x: -tertutup(np.array([F[0]+x, F[1]-2.7, h*.92]), bz, m, [q])-.05*abs(x)); K1 = np.array([F[0]+sd, F[1]-2.7, h*.92])
        return dict(jalur=[(a, tuple(K0.round(3)), tuple(T.round(3)), MR[0]*mr), (z, tuple(K1.round(3)), tuple(F.round(3)), 0.)], tutup=round(tertutup(K1, bz, m, [q]), 2), jarak=round(d, 1))
    # tiap langkah mendapat bidikannya sendiri: kamera meluncur dari satu pendaratan ke pendaratan berikutnya
    jauh = bool(X) and len(L) == 1 and max(chess.square_distance(x, L[0][2]) for x in X) > 3   # penyerangnya jauh dari rajanya: lihat buahnya mendarat dulu, baru menoleh ke raja
    if (len(L) > 1 or jauh) and gaya != 'utuh':
        F = []; GR = [[L[0]]]
        for q_ in L[1:]: GR[-1].append(q_) if q_[0]-GR[-1][0][0] < .80 and len(GR[-1]) < 3 else GR.append([q_])   # langkah yang rapat dibingkai bersama, supaya kameranya tidak menyentak
        for G_ in GR:
            t = G_[0][0]; q_ = pada(G_[-1][0]+.01); s_ = []
            for _, f, g in G_: s_ += [g]+([f] if chess.square_distance(f, g) < 3 and len(G_) < 3 else list(chess.SquareSet(chess.between(f, g)))[-1:] if chess.square_distance(f, g) < 5 and len(G_) < 2 else [])
            if len(G_) == 1: s_ += _tetangga(s_[0], m)[-1:] if len(s_) < 2 else []
            Ti, di = _pasang(np.array([*np.mean([xy(g, m) for _, _, g in G_], 0), .5]), titik(sorted(set(s_)), q_), az, e, kata, 0.); F.append((t, Ti, min(max(di, 6.4), 9.2 if len(G_) == 1 else 15.), G_[-1][0]))
        if X:
            Ti, di = _pasang(T0, titik(sorted(set(X) | {L[-1][2]}), bz), az, e, kata, 0.)
            if di > 11.5: k_ = [x for x in X if x != L[-1][2]] or X; Ti, di = _pasang(np.array([*xy(k_[0], m), .6]), titik(sorted(set(q for x in k_ for q in _tetangga(x, m))), bz), az, e, kata, 0.); di = min(max(di, 7.), 9.5)
            F.append((min(z, L[-1][0]+.70), Ti, max(di, 7.), z))
        for i, (t, Ti, di, ak_) in enumerate(F):
            for tt in ([a] if i == 0 else [])+[min(z, t+.04)]+([min(z, ak_+.16)] if t+.2 < ak_ < z else [])+([z] if i == len(F)-1 else []):
                u = (tt-a)/lama; jr = 1+(JR[1]-JR[0])*(u-.5)*.6; J.append((round(tt, 2), tuple(_mata(Ti, az+(AZ[0]+(AZ[1]-AZ[0])*u)*mr, e, di*jr).round(3)), tuple(Ti.round(3)), round((MR[0]+(MR[1]-MR[0])*u)*mr, 1)))
        O = [J[0]]
        for q in J[1:]: O.append(q) if q[0] > O[-1][0]+.03 else None
        return dict(jalur=O, tutup=round(float(n), 2), jarak=round(float(np.mean([q[2] for q in F])), 1))
    for t in W:
        u = (t-a)/lama; jr = JR[0]+(JR[1]-JR[0])*u; q = np.zeros(3)
        if len(L) > 1 and gaya in ('ayun', 'dekat', 'rebah'):
            g = min(L, key=lambda x: abs(x[0]-t)); p = xy(g[2], m); q[:2] = (p-T0[:2])*(.30 if gaya == 'ayun' else .45); q[:2] = np.clip(q[:2], -1.4, 1.4)
        Tt = T+q; J.append((round(t, 2), tuple(_mata(Tt, az+(AZ[0]+(AZ[1]-AZ[0])*u)*mr, e, d*jr).round(3)), tuple(Tt.round(3)), round((MR[0]+(MR[1]-MR[0])*u)*mr, 1)))
    return dict(jalur=J, tutup=round(float(n), 2), jarak=round(d, 1))

def _posisi(J, t):
    from bisect import bisect_right
    if t <= J[0][0]: return np.array(J[0][1]), np.array(J[0][2])
    for p, q in zip(J, J[1:]):
        if t <= q[0]: u = (t-p[0])/(q[0]-p[0]); u = u*u*(3-2*u); return np.array(p[1])+(np.array(q[1])-np.array(p[1]))*u, np.array(p[2])+(np.array(q[2])-np.array(p[2]))*u
    return np.array(J[-1][1]), np.array(J[-1][2])
def ukur(langkah, detik, fen, a, z, jalur, pandang='putih', kata=False):
    """Tiap langkah yang mendarat di bidikan ini: (nomor, tinggi buahnya dalam persen layar, letak x, letak y, bagian yang tertutup). Dihitung sesaat sesudah mendarat."""
    m = -1 if pandang == 'hitam' else 1; b = papan_dari(fen); R = []
    for i, (s, t) in enumerate(zip(langkah, detik)):
        v = b.parse_san(s); b.push(v)
        if not a-.02 <= t < z-.05: continue
        K, T = _posisi(jalur, min(z, t+.10)); C = np.array([xy(v.to_square, m)]); h = TINGGI[b.piece_at(v.to_square).piece_type]; k = _petak(K, T, C, np.array([h]), np.array([.33]))[0]; R.append((i+1, round(50*(k[3]-k[2])), round(float((k[0]+k[1])/2), 2), round(float((k[2]+k[3])/2), 2), round(float(tertutup(K, b, m, [v.to_square], None, T)), 2)))
    return R
def cacat(R):
    """Kalimat untuk langkah yang tidak enak dilihat. R dari ukur."""
    O = []
    for n, h, x, y, tt in R:
        if abs(x) > .93 or y < -1.05 or y > .92: O.append((n, 'mendarat di luar layar', 3.))
        elif h < 9: O.append((n, 'buahnya cuma %d persen tinggi layar' % h, 1.5+(9-h)*.1))
        elif tt > .62: O.append((n, 'buahnya tertutup buah lain', 1.+tt))
    return O
