"""Bentuk dasar: hasil putaran, ekstrusi dari gambar, kotak, bola, lantai, tabung. Mesh = dict(v=(n,8) pos normal uv, f=(k,3))."""
import math
import numpy as np
from functools import lru_cache
from scipy import ndimage as nd

def mesh(p, n, uv, f): return dict(v=np.c_[p, n, uv].astype('f4'), f=np.asarray(f, 'i4'))
def gabung(*ms, M=None):
    v, f, o = [], [], 0
    for m in ms: v.append(m['v']); f.append(m['f']+o); o += len(m['v'])
    return dict(v=np.concatenate(v), f=np.concatenate(f))
def ubah(m, M):
    v = m['v'].copy().astype(float); v[:, :3] = v[:, :3]@M[:3, :3].T+M[:3, 3]; A = np.linalg.inv(M[:3, :3]).T; n = v[:, 3:6]@A.T; v[:, 3:6] = n/np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]
    return dict(v=v.astype('f4'), f=m['f'])
def haluskan(P, n=2, tetap=()):
    """Memotong sudut (Chaikin). P daftar titik; sudut bernomor pada tetap dibiarkan tajam."""
    P = [np.array(p, float) for p in P]; T = [i in tetap for i in range(len(P))]
    for _ in range(n):
        Q, U = [P[0]], [True]
        for i in range(len(P)-1):
            a, b = P[i], P[i+1]
            if T[i] and i: Q.append(a); U.append(True)
            Q += [a*.75+b*.25, a*.25+b*.75]; U += [False, False]
        Q.append(P[-1]); U.append(True); P, T = Q, U
    return np.array(P)
def putaran(prof, seg=72, alur=None):
    """Benda hasil putaran profil (r, y). alur(theta, y) -> pengali jari."""
    P = np.array(prof, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; ny = len(P); th = np.linspace(0, 2*math.pi, seg+1)
    R = np.repeat(P[:, :1], seg+1, 1); Y = np.repeat(P[:, 1:], seg+1, 1); TH = np.repeat(th[None], ny, 0)
    if alur is not None: R = R*alur(TH, Y)
    X, Z = R*np.cos(TH), R*np.sin(TH); G = np.stack([X, Y, Z], -1)
    du = np.gradient(G, axis=0); dv = np.empty_like(G); dv[:, 1:-1] = G[:, 2:]-G[:, :-2]; dv[:, 0] = dv[:, -1] = G[:, 1]-G[:, -2]
    N = np.cross(du, dv); l = np.linalg.norm(N, axis=-1, keepdims=True); c = np.stack([np.cos(TH), 0*TH, np.sin(TH)], -1)
    tg = np.gradient(P, axis=0); nn = np.stack([tg[:, 1:2]*np.cos(th), np.repeat(-tg[:, :1], seg+1, 1), tg[:, 1:2]*np.sin(th)], -1); N = np.where(l > 1e-9, N/np.maximum(l, 1e-9), nn/np.maximum(1e-9, np.linalg.norm(nn, axis=-1, keepdims=True)))
    if np.sum(N*nn) < 0: N = -N
    i = np.arange(ny-1)[:, None]*(seg+1)+np.arange(seg)[None]; f = np.stack([i, i+1, i+seg+1, i+1, i+seg+2, i+seg+1], -1).reshape(-1, 3)
    y0, y1 = P[:, 1].min(), P[:, 1].max(); uv = np.stack([TH/(2*math.pi), (Y-y0)/max(1e-9, y1-y0)], -1)
    return mesh(G.reshape(-1, 3), N.reshape(-1, 3), uv.reshape(-1, 2), f)
@lru_cache(None)
def bola(seg=40):
    a = np.linspace(-math.pi/2, math.pi/2, seg//2+1); return putaran(np.c_[np.cos(a), np.sin(a)], seg)
@lru_cache(None)
def kotak():
    p, n, u, f = [], [], [], []
    for ax in range(3):
        for s in (-1, 1):
            a, b = (ax+1) % 3, (ax+2) % 3; k = len(p)
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                q = [0, 0, 0]; q[ax] = s*.5; q[a] = i*.5; q[b] = j*.5; p.append(q); m = [0, 0, 0]; m[ax] = s; n.append(m); u.append((i*.5+.5, j*.5+.5))
            f += [(k, k+1, k+2), (k, k+2, k+3)]
    return mesh(np.array(p, float), np.array(n, float), np.array(u, float), f)
@lru_cache(None)
def lantai(n=1):
    """Bidang 1x1 di xz menghadap atas."""
    g = np.linspace(-.5, .5, n+1); X, Z = np.meshgrid(g, g); p = np.c_[X.ravel(), 0*X.ravel(), Z.ravel()]; i = (np.arange(n)[:, None]*(n+1)+np.arange(n)[None]); f = np.stack([i, i+n+1, i+1, i+1, i+n+1, i+n+2], -1).reshape(-1, 3)
    return mesh(p, np.tile([0, 1., 0], (len(p), 1)), np.c_[X.ravel()+.5, .5-Z.ravel()], f)
@lru_cache(None)
def layar():
    """Bidang 1x1 berdiri di xy, alas di y=0, menghadap +z."""
    p = np.array([[-.5, 0, 0], [.5, 0, 0], [.5, 1, 0], [-.5, 1, 0]], float); return mesh(p, np.tile([0, 0, 1.], (4, 1)), np.array([[0, 0], [1, 0], [1, 1], [0, 1.]]), [(0, 1, 2), (0, 2, 3)])
def permukaan(fn, nu, nv, tutup=False):
    """Permukaan bebas: fn(U, V) -> (nu,nv,3), U,V 0..1. Normal dihitung sendiri."""
    U, W = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); G = fn(U, W); a = np.gradient(G, axis=0); b = np.gradient(G, axis=1)
    if tutup: b[:, 0] = b[:, -1] = G[:, 1]-G[:, -2]
    N = np.cross(a, b); N /= np.maximum(1e-9, np.linalg.norm(N, axis=-1, keepdims=True)); i = np.arange(nu-1)[:, None]*nv+np.arange(nv-1)[None]
    f = np.stack([i, i+nv, i+1, i+1, i+nv, i+nv+1], -1).reshape(-1, 3); return mesh(G.reshape(-1, 3), N.reshape(-1, 3), np.c_[W.ravel(), U.ravel()], f)

# ---------- ekstrusi dari gambar hitam putih ----------
def _luas(c): x, y = c[:, 0], c[:, 1]; return .5*np.sum(x*np.roll(y, -1)-np.roll(x, -1)*y)
def _dalam(p, c):
    x, y = p; a = c; b = np.roll(c, -1, 0); k = ((a[:, 1] > y) != (b[:, 1] > y)); 
    with np.errstate(all='ignore'): xi = (b[:, 0]-a[:, 0])*(y-a[:, 1])/(b[:, 1]-a[:, 1])+a[:, 0]
    return np.count_nonzero(k & (x < xi)) % 2 == 1
def ekstrusi(mask, px, tebal, rentang=None, detail=None, asal=(0, 0), tol=.35):
    """mask (h,w) 0..1 baris 0 di atas. px = ukuran satu piksel dalam satuan dunia. asal = piksel (x,y) yang menjadi titik 0.
    Mengembalikan (mesh, tekstur jarak float (h,w,4)). uv mencakup seluruh gambar."""
    from skimage.measure import find_contours, approximate_polygon
    import mapbox_earcut as ec
    h, w = mask.shape; m = np.pad(mask, 1); g = nd.gaussian_filter(m.astype(float), .7)
    R = rentang or max(4, h*.05)
    sd = nd.distance_transform_edt(mask > .5)-nd.distance_transform_edt(mask <= .5); sd = nd.gaussian_filter(sd, .8)
    tex = np.zeros((h, w, 4), 'f4'); tex[..., 0] = np.clip(.5+sd/(2*R), 0, 1); tex[..., 1] = 0 if detail is None else nd.gaussian_filter(detail.astype(float), .8); tex[..., 2] = np.linspace(0, 1, w)[None]; tex[..., 3] = 1
    cs = []
    for c in find_contours(g, .5):
        if len(c) < 8 or np.linalg.norm(c[0]-c[-1]) > 1.5: continue
        c = approximate_polygon(c, tol)[:-1]; c = np.c_[c[:, 1]-1, c[:, 0]-1]
        if len(c) >= 3 and abs(_luas(c)) > 3: cs.append(c)
    dl = [sum(_dalam(c[0]+1e-3, d) for d in cs if d is not c) for c in cs]
    def dunia(c): return np.c_[(c[:, 0]+.5-asal[0])*px, (asal[1]-c[:, 1]-.5)*px]
    P, N, U, F, o = [], [], [], [], 0; z = tebal/2
    for i, c in enumerate(cs):
        if dl[i] % 2: continue
        lub = [cs[j] for j in range(len(cs)) if dl[j] == dl[i]+1 and _dalam(cs[j][0]+1e-3, c)]
        cincin = [c]+lub; a = np.concatenate(cincin); ujung = np.cumsum([len(q) for q in cincin]).astype('u4'); t = np.asarray(ec.triangulate_float64(a.astype('f8'), ujung), 'i4').reshape(-1, 3)
        q = dunia(a); uv = np.c_[(a[:, 0]+.5)/w, 1-(a[:, 1]+.5)/h]; n = len(a)
        for s in (1, -1): P.append(np.c_[q, np.full(n, s*z)]); N.append(np.tile([0, 0, s], (n, 1))); U.append(uv); F.append(t+o); o += n
        for r in cincin:
            q = dunia(r); q2 = np.roll(q, -1, 0); d = q2-q; nn = np.c_[d[:, 1], -d[:, 0]]; nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=1))[:, None]
            # normal harus menjauhi isi
            uji = (r+np.roll(r, -1, 0))/2; k = 0; e = np.c_[nn[:, 0], -nn[:, 1]]; tt = uji+e*1.5; ix = np.clip(tt.round().astype(int), 0, [w-1, h-1]); lu = sd[ix[:, 1], ix[:, 0]]
            if np.sum(lu > 0) > len(lu)/2: nn = -nn
            nv = nn+np.roll(nn, 1, 0); l = np.linalg.norm(nv, axis=1); tj = np.sum(nn*np.roll(nn, 1, 0), 1) < .6; n = len(r); u = (r[:, 0]+.5)/w
            na = np.where(tj[:, None], nn, nv/np.maximum(l, 1e-9)[:, None]); nb = np.roll(np.where(tj[:, None], np.roll(nn, 1, 0), nv/np.maximum(l, 1e-9)[:, None]), -1, 0)
            for pp, no, s, uu in ((q, na, 1, u), (q2, nb, 1, np.roll(u, -1)), (q2, nb, -1, np.roll(u, -1)), (q, na, -1, u)): P.append(np.c_[pp, np.full(n, s*z)]); N.append(np.c_[no, np.zeros(n)]); U.append(np.c_[uu, np.full(n, -1.)])
            i0 = np.arange(n); F.append(np.concatenate([np.c_[i0, i0+n, i0+2*n], np.c_[i0, i0+2*n, i0+3*n]])+o); o += 4*n
    return mesh(np.concatenate(P), np.concatenate(N), np.concatenate(U), np.concatenate(F)), tex
