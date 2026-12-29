"""Alat bantu: matriks, kunci gerak, laju, goyangan. Sumbu: x kanan (lajur a ke h), y atas, z ke arah pemain putih."""
import math
import numpy as np

V = lambda *a: np.array(a, dtype=float)

# ---------- laju (easing) ----------
def _klem(u): return 0.0 if u < 0 else 1.0 if u > 1 else u
LAJU = {
    'lurus': lambda u: u,
    'halus': lambda u: u*u*u*(u*(u*6-15)+10),
    'masuk': lambda u: u*u*u,
    'keluar': lambda u: 1-(1-u)**3,
    'masuk5': lambda u: u**5,
    'keluar5': lambda u: 1-(1-u)**5,
    'pegas': lambda u: 0.0 if u <= 0 else 1.0 if u >= 1 else 1 - math.exp(-6.5*u)*math.cos(11*u),
    'lewat': lambda u: 1 + 2.4*(u-1)**3 + 1.4*(u-1)**2,
    'pantul': lambda u: 1-abs(math.cos(u*math.pi*2.5))*(1-u)**2,
    'tahan': lambda u: 0.0 if u < 1 else 1.0,
}

def kunci(t, *k):
    """Nilai di detik t dari deretan (detik, nilai, laju). Nilai boleh angka atau daftar/vektor.
    laju dipakai untuk perjalanan MENUJU kunci itu. Contoh: kunci(t,(0,1),(2,5,'keluar'))"""
    if t <= k[0][0]:
        v = k[0][1]; return np.array(v, float) if np.ndim(v) else v
    for a, b in zip(k, k[1:]):
        if t < b[0]:
            u = LAJU[b[2] if len(b) > 2 else 'halus']((t-a[0])/max(1e-9, b[0]-a[0]))
            va, vb = np.array(a[1], float), np.array(b[1], float)
            r = va+(vb-va)*u
            return r if r.ndim else float(r)
    v = k[-1][1]; return np.array(v, float) if np.ndim(v) else v

def lengkung(t, *k):
    """Seperti kunci tetapi lintasannya mengalir tanpa berhenti di tiap kunci (untuk kamera)."""
    T = [q[0] for q in k]; P = [np.array(q[1], float) for q in k]
    if t <= T[0]: return P[0].copy()
    if t >= T[-1]: return P[-1].copy()
    i = max(j for j in range(len(T)-1) if T[j] <= t)
    def m(j):
        if j == 0: return (P[1]-P[0])/(T[1]-T[0])
        if j == len(T)-1: return (P[-1]-P[-2])/(T[-1]-T[-2])
        return (P[j+1]-P[j-1])/(T[j+1]-T[j-1])
    h = T[i+1]-T[i]; u = (t-T[i])/h; a, b = m(i)*h, m(i+1)*h
    return (2*u**3-3*u**2+1)*P[i]+(u**3-2*u**2+u)*a+(-2*u**3+3*u**2)*P[i+1]+(u**3-u**2)*b

def antara(t, a, b, laju='halus'): return LAJU[laju](_klem((t-a)/max(1e-9, b-a)))
def denyut(t, daftar, lama=.25):
    """1 tepat di tiap detik pada daftar lalu meluruh. Untuk cahaya atau zoom yang ikut ketukan."""
    r = 0.
    for q in daftar:
        if q <= t < q+lama*6: r = max(r, math.exp(-(t-q)/lama))
    return r
def pukul(t, t0, kuat=1., lama=.35, freq=11.):
    """Getaran hantaman: vektor 3 yang meluruh sejak detik t0."""
    u = t-t0
    if u < 0 or u > lama*7: return np.zeros(3)
    a = kuat*math.exp(-u/lama)
    return a*np.array([math.sin(u*freq*6.3), math.cos(u*freq*7.7+.3), .5*math.sin(u*freq*5.1+1)])
def goyang(t, kuat=1., laju=.5, benih=0):
    """Goyangan tangan memegang kamera, halus dan tidak berulang."""
    r = np.zeros(3)
    for i in range(3):
        for f, a in ((1, .6), (2.13, .28), (4.7, .12)):
            r[i] += a*math.sin(t*laju*f*6.283+benih*7.1+i*2.3+f)
    return r*kuat

# ---------- matriks (kolom, untuk OpenGL dikirim .T) ----------
def I(): return np.eye(4)
def geser(x, y=0., z=0.):
    if np.ndim(x): x, y, z = x
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def besar(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1.])
def putar(sumbu, derajat):
    a = math.radians(derajat); c, s = math.cos(a), math.sin(a); m = np.eye(4)
    if sumbu == 'x': m[1:3, 1:3] = [[c, -s], [s, c]]
    elif sumbu == 'y': m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c
    elif sumbu == 'z': m[0:2, 0:2] = [[c, -s], [s, c]]
    else:
        k = np.array(sumbu, float); k /= np.linalg.norm(k); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        m[:3, :3] = np.eye(3)+s*K+(1-c)*K@K
    return m
def susun(*ms):
    r = np.eye(4)
    for m in ms: r = r@m
    return r
def lihat(mata, target, miring=0.):
    f = target-mata; f = f/np.linalg.norm(f)
    up = np.array([0, 1., 0]) if abs(f[1]) < .9995 else np.array([0, 0, -1.])
    s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f)
    a = math.radians(miring); s, u = s*math.cos(a)+u*math.sin(a), u*math.cos(a)-s*math.sin(a)
    m = np.eye(4); m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f
    m[:3, 3] = -m[:3, :3]@mata; return m
def perspektif(fovy, rasio, n, f):
    q = 1/math.tan(math.radians(fovy)/2); m = np.zeros((4, 4))
    m[0, 0] = q/rasio; m[1, 1] = q; m[2, 2] = (f+n)/(n-f); m[2, 3] = 2*f*n/(n-f); m[3, 2] = -1; return m
def warna(h, k=1.):
    """'#rrggbb' menjadi warna linear. k memperkuat (di atas 1 = menyala)."""
    if not isinstance(h, str): return np.array(h, float)*k
    h = h.lstrip('#'); c = np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)*k

def petak(nama, y=0.):
    """'e4' menjadi titik tengah petak di dunia."""
    return np.array([ord(nama[0])-97-3.5, y, 3.5-(int(nama[1])-1)])
