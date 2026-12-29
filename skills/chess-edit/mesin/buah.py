"""Buah catur rancangan sendiri: bentuk 3D gaya Staunton dan ikon datar bertebal dari siluet yang sama."""
import math
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from .bentuk import *
from .alat import geser, besar, putar, susun

NAMA = dict(p='pion', r='benteng', n='kuda', b='gajah', q='ratu', k='raja')
TINGGI = dict(p=.98, r=1.12, n=1.30, b=1.42, q=1.66, k=1.86)

def _kaki(r=.38, y=.0):
    return [(0, 0), (r*.97, 0), (r, .015), (r, .075), (r*.97, .095), (r*.90, .105), (r*.92, .125), (r*.90, .165), (r*.80, .20)]
def _bulat(cy, r, a0=-70, a1=90, n=14, ry=None):
    a = np.radians(np.linspace(a0, a1, n)); return [(max(0, r*math.cos(q)), cy+(ry or r)*math.sin(q)) for q in a]
def _kerah(y, r, t=.045): return [(r*.72, y), (r*.97, y+t*.15), (r, y+t*.5), (r*.97, y+t*.85), (r*.72, y+t)]
PROFIL = dict(
    p=_kaki(.33)+[(.19, .26), (.145, .36), (.12, .50), (.125, .555)]+_kerah(.56, .205)+[(.105, .625)]+_bulat(.785, .185, -62),
    r=_kaki(.37)+[(.26, .25), (.215, .38), (.195, .58), (.20, .72)]+_kerah(.735, .275, .05)+[(.225, .80), (.265, .87), (.285, .90), (.285, 1.12), (.275, 1.125), (.20, 1.125), (.195, 1.12), (.19, 1.00), (0, 1.0)],
    n=_kaki(.38)+[(.29, .235), (.275, .27), (.27, .30), (.22, .335), (0, .34)],
    b=_kaki(.36)+[(.215, .27), (.155, .42), (.125, .62), (.13, .72)]+_kerah(.735, .235, .05)+[(.13, .80)]+_kerah(.80, .175, .035)+[(.10, .845), (.165, .90), (.205, .99), (.198, 1.08), (.155, 1.18), (.09, 1.265), (.045, 1.30)]+_bulat(1.352, .062, -50),
    q=_kaki(.40)+[(.245, .28), (.175, .46), (.138, .72), (.14, .88)]+_kerah(.90, .265, .05)+[(.15, .965)]+_kerah(.965, .20, .035)+[(.13, 1.01), (.145, 1.12), (.19, 1.28), (.262, 1.42), (.268, 1.435), (.235, 1.44), (.20, 1.425), (.15, 1.47), (.07, 1.51), (.04, 1.525)]+_bulat(1.585, .068, -55),
    k=_kaki(.41)+[(.25, .29), (.185, .48), (.148, .78), (.15, .95)]+_kerah(.97, .275, .05)+[(.16, 1.035)]+_kerah(1.035, .21, .035)+[(.14, 1.08), (.155, 1.20), (.20, 1.38), (.255, 1.50), (.258, 1.52), (.235, 1.535), (.15, 1.575), (.06, 1.60), (0, 1.605)],
)
# siluet kepala kuda: moncong ke +x
KUDA = [(-.215, .30), (-.27, .42), (-.292, .58), (-.27, .76), (-.20, .93), (-.10, 1.05), (-.045, 1.115), (-.012, 1.215), (.03, 1.225), (.075, 1.12), (.15, 1.06), (.215, .96), (.285, .845), (.37, .735), (.405, .665), (.40, .60), (.355, .555), (.30, .555), (.262, .585), (.21, .60), (.13, .60), (.075, .575), (.085, .53), (.15, .45), (.205, .37), (.215, .30)]
def _garis_kuda(n=3): return haluskan(KUDA, n, tetap=())

def _slit(p, n):  # celah gajah: dorong titik di dekat bidang miring ke dalam
    d = (p[:, 0]*.62-(p[:, 1]-1.06)*.62+.02); g = np.exp(-(d/.017)**2)*np.clip((p[:, 0]+.02)/.05, 0, 1)*(p[:, 1] > .86)*(p[:, 1] < 1.29); r = p.copy(); r[:, 0] -= p[:, 0]*g*.62; r[:, 2] *= 1-g*.62; return r, g

def _rapat(P, d=.012):
    P = np.array(P); Q = [P[0]]
    for a, b in zip(P, P[1:]):
        n = max(1, int(np.linalg.norm(b-a)/d)); Q += [a+(b-a)*i/n for i in range(1, n+1)]
    return np.array(Q)

@lru_cache(None)
def bidak3d(j):
    """Buah catur 3D, j salah satu p r n b q k. Alas di y=0, lebar petak 1. Kuda menghadap +x."""
    m = _buat(j.lower()); m = dict(m); m['ringan'] = _ringan(j.lower()); return m
@lru_cache(None)
def ratu_polos():
    """Ratu tanpa duri mahkota, untuk dipakaikan mahkota(...) dan gaun(...)."""
    P = [q for q in PROFIL['q'] if q[1] < 1.40]+[(.235, 1.42), (.20, 1.435), (0, 1.44)]; m = putaran(_tipis(haluskan(P, 2, tetap=(1,))), 72); m['ringan'] = putaran(np.array(P), 20); return m
@lru_cache(None)
def mata_pejam(r=.186, y=1.215, buka=0.):
    """Sepasang mata terpejam (garis lengkung) di muka bidak yang menghadap -z."""
    q = []
    for sg in (-1, 1):
        def fn(U, W, sg=sg):
            a = math.radians(-90)+sg*(math.radians(17)+U*math.radians(38)); yy = y-.032*np.sin(U*math.pi)**.8+.012*U; k = .0075*np.sin(np.clip(U*1.0+.03, 0, 1)*math.pi)**.45; b = W*6.283; R = r+.0+.045*(yy-y)/.1*.0; c = np.stack([np.cos(a), 0*a, np.sin(a)], -1); return c*(R+k*np.cos(b))[..., None]+np.stack([0*a, yy+k*np.sin(b), 0*a], -1)
        q.append(permukaan(fn, 26, 9, True))
        for u in (.35, .6, .85):
            a = math.radians(-90)+sg*(math.radians(17)+u*math.radians(38)); yy = y-.032*math.sin(u*math.pi)**.8+.012*u
            def bl(U, W, a=a, yy=yy, sg=sg, u=u): b = W*6.283; k = .004*(1-U*.9); A = a+sg*U*.07*u; return np.stack([np.cos(A)*(r+k*np.cos(b)), yy-.026*U+k*np.sin(b), np.sin(A)*(r+k*np.cos(b))], -1)
            q.append(permukaan(bl, 5, 7, True))
    return gabung(*q)
@lru_cache(None)
def _ringan(j):
    P = np.array(PROFIL[j]); m = putaran(P, 22)
    if j == 'n': m = gabung(m, _kepala_kuda(.026))
    if j in 'qk': m = gabung(m, ubah(bola(8), susun(geser(0, 1.72 if j == 'k' else 1.5, 0), besar(.10 if j == 'k' else .22, .14 if j == 'k' else .05, .05 if j == 'k' else .22))))
    return m
def _tipis(P, d=.016):
    Q = [P[0]]
    for p in P[1:-1]:
        if np.linalg.norm(p-Q[-1]) > d: Q.append(p)
    return np.array(Q+[P[-1]])
def _buat(j):
    prof = _tipis(haluskan(PROFIL[j], 2, tetap=(1,)))
    if j == 'b':
        m = putaran(_rapat(prof, .0115), 150); p, g = _slit(m['v'][:, :3].astype(float), None); m = dict(v=m['v'].copy(), f=m['f']); m['v'][:, :3] = p; _normal(m); return m
    if j == 'r':
        def alur(th, y): return np.ones_like(th)
        m = putaran(_rapat(prof, .022), 108, alur); v = m['v']; th = np.arctan2(v[:, 2], v[:, 0]); f = np.abs(((th/(2*math.pi)*6) % 1)-.5); low = np.clip((.17-f)/.02, 0, 1); a = (v[:, 1] > 1.0) & (np.hypot(v[:, 0], v[:, 2]) > .17); v[a, 1] -= (v[a, 1]-1.0)*low[a]*.98; _normal(m); return m
    m = putaran(prof, 64)
    if j == 'q':
        du = []
        for i in range(9):
            a = i/9*2*math.pi; s = putaran(haluskan([(0, -.05), (.052, -.04), (.040, .02), (.012, .10), (0, .115)], 2), 20); du.append(ubah(s, susun(geser(.243*math.cos(a), 1.44, .243*math.sin(a)), putar('y', -math.degrees(a)), putar('z', -14)))); du.append(ubah(bola(16), susun(geser(.272*math.cos(a), 1.562, .272*math.sin(a)), besar(.024))))
        m = gabung(m, *du)
    if j == 'k':
        im = Image.new('L', (400, 520)); d = ImageDraw.Draw(im); c = 200
        for s in (0, 1):
            pts = [(-26, 0), (-62, -190), (62, -190), (26, 0)] if s == 0 else None
        d.polygon([(c-34, 520), (c-24, 330), (c-24, 300), (c-140, 330), (c-140, 190), (c-24, 220), (c-52, 60), (c+52, 60), (c+24, 220), (c+140, 190), (c+140, 330), (c+24, 300), (c+24, 330), (c+34, 520)], fill=255)
        x, _ = ekstrusi(np.asarray(im)/255., .28/520, .075, asal=(200, 520)); x['v'][:, 6:] = 0; m = gabung(m, ubah(x, geser(0, 1.585, 0)))
    if j == 'n': m = gabung(m, _kepala_kuda())
    return m

def _normal(m):
    v, f = m['v'], m['f']; p = v[:, :3].astype(float); n = np.zeros_like(p); c = np.cross(p[f[:, 1]]-p[f[:, 0]], p[f[:, 2]]-p[f[:, 0]])
    for i in range(3): np.add.at(n, f[:, i], c)
    k = np.round(p, 4); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); s = np.zeros((inv.max()+1, 3)); np.add.at(s, inv, n); n = s[inv]
    n /= np.maximum(1e-12, np.linalg.norm(n, axis=1))[:, None]
    if np.sum(n*v[:, 3:6]) < 0: n = -n
    v[:, 3:6] = n

def _kepala_kuda(st=.0098):
    from skimage.measure import marching_cubes
    x0, x1, y0, y1 = -.36, .47, .26, 1.34; S = 2; W, H = int((x1-x0)/st), int((y1-y0)/st)
    im = Image.new('L', (W*4, H*4)); px = lambda P: [((x-x0)/st*4, (y1-y)/st*4) for x, y in P]
    ImageDraw.Draw(im).polygon(px(_garis_kuda()), fill=255); mk = np.asarray(im.resize((W, H), Image.LANCZOS))/255.; mk = mk[::-1]  # baris 0 bawah
    d = (nd.distance_transform_edt(mk > .5)-nd.distance_transform_edt(mk <= .5))*st; d = nd.gaussian_filter(d, .8)
    Y, X = np.mgrid[0:H, 0:W]; X = x0+(X+.5)*st; Y = y0+(Y+.5)*st
    leher = np.clip((Y-.3)/.75, 0, 1); T = .185-.075*leher; muka = np.clip((X-.08)/.30, 0, 1)*np.clip((Y-.5)/.1, 0, 1); T = T-(T-.075)*muka*.75
    R = .105; e = np.clip(d/R, 0, 1); w = T*np.sqrt(np.maximum(0, 1-(1-e)**2)); w = np.where(d > 0, w, d*2.)
    G = lambda cx, cy, r, ry=None: np.exp(-(((X-cx)/r)**2+((Y-cy)/(ry or r))**2))
    w += .030*G(.10, .74, .085, .10)                          # pipi
    w -= .016*np.exp(-((np.hypot(X-.10, Y-.735)-.115)/.013)**2)*np.clip((.21-X)/.05, 0, 1)*np.clip((.86-Y)/.05, 0, 1)
    w -= .030*G(.135, .945, .040, .026); w += .030*G(.137, .943, .020, .018)   # mata
    w -= .024*np.exp(-((Y-(.988-.55*(X-.135)))/.010)**2)*np.exp(-((X-.135)/.05)**2)*.8
    w -= .034*G(.362, .652, .020, .015)                        # lubang hidung
    w -= .030*np.exp(-((Y-(.600+.10*(X-.3)))/.0085)**2)*np.clip((X-.255)/.03, 0, 1)   # mulut
    w -= .020*np.exp(-((X-.045)/.022)**2)*np.exp(-((Y-1.15)/.06)**2)  # telinga
    # surai: alur di sepanjang punggung
    bl = np.clip((-.02-X)/.10, 0, 1)*np.clip((.135-d)/.05, 0, 1); w += (.016*bl*np.sin((Y*1.0+X*.55)*62)-.004*bl)*(d > .008)
    w -= .020*np.exp(-((d-.135)/.010)**2)*np.clip((-.04-X)/.06, 0, 1)*np.clip((Y-.40)/.1, 0, 1)
    w = nd.gaussian_filter(w, .7); nz = int(.24/st); zz = np.arange(-nz, nz+1)*st; vol = w[None]-np.abs(zz)[:, None, None]; vol = np.where(np.abs(zz)[:, None, None] < 2*st, np.minimum(vol, w[None]), vol); vol = nd.gaussian_filter(vol, .9)
    vv, ff, nn, _ = marching_cubes(vol, 0.); p = np.c_[x0+(vv[:, 2]+.5)*st, y0+(vv[:, 1]+.5)*st, vv[:, 0]*st-nz*st]
    g = [nd.map_coordinates(q, vv.T, order=1) for q in np.gradient(vol)]; n = -np.c_[g[2], g[1], g[0]]; n /= np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]
    return mesh(p, n, np.zeros((len(p), 2)), ff)

# ---------- ikon datar bertebal ----------
IK = 560
@lru_cache(None)
def ikon(j, tebal=.15):
    """(mesh, tekstur). Ikon berada di bidang xy, alas di y=-.42, lebar kira-kira .8 petak, depan menghadap +z."""
    j = j.lower(); S = 2; n = IK*S; im = Image.new('L', (n, n)); dt = Image.new('L', (n, n)); D, E = ImageDraw.Draw(im), ImageDraw.Draw(dt); H = TINGGI[j]; tg = dict(p=.66, r=.70, n=.80, b=.82, q=.80, k=.84)[j]
    sx = dict(p=.98, r=1.0, n=1.02, b=1.02, q=1.04, k=1.02)[j]; sy = tg/(1.29 if j == 'n' else H); X = lambda x, y: (n/2+x*sx*n*.92, n*.93-y*sy*n*1.02)
    if j == 'k': X = lambda x, y: (n/2+x*sx*n*.92, n*.93-(y*.80 if y < 1.0 else .8+(y-1.)*1.19)*sy*n*1.0)
    gm = lambda s: (lambda r, y: r*s)
    prof = haluskan(PROFIL[j], 2, tetap=(1,)); tebalkan = dict(p=1.22, r=1.12, n=1.05, b=1.16, q=1.06, k=1.08)[j]
    kr = [(r*tebalkan, y) for r, y in prof]; 
    if j == 'q': kr = [q for q in kr if q[1] < 1.15]+[(0, 1.15)]
    if j != 'n': kr = [(r+(.045 if .22*H < y < .6*H else 0), y) for r, y in kr]
    D.polygon([X(r, y) for r, y in kr]+[X(-r, y) for r, y in kr[::-1]], fill=255); w = int(n*.017)
    def gr(P, k=1.): E.line([X(*q) for q in P], fill=255, width=int(w*k), joint='curve')
    kaki = lambda y, r: gr([(-r, y), (r, y)])
    if j == 'n':
        D.polygon([X(x*1.12-.02, y) for x, y in _garis_kuda()], fill=255); kaki(.315, .24); x, y = X(.135, .93); E.ellipse([x-w*1.15, y-w*1.15, x+w*1.15, y+w*1.15], fill=255); x, y = X(.40, .66); E.ellipse([x-w*.7, y-w*.7, x+w*.7, y+w*.7], fill=255)
        gr([(.27, .60), (.36, .615)], .8); gr([(.10, .60), (.19, .68), (.21, .78)], .8)
        for q in (.55, .72, .88): gr([(-.29+max(0, q-.7)*.5, q), (-.17+max(0, q-.7)*.4, q-.035)], .7)
    elif j == 'r':
        for i in (-1, 1): D.rectangle([*X(i*.115-.052, 1.14), *X(i*.115+.052, 1.02)], fill=0)
        kaki(.80, .24); kaki(.19, .33)
    elif j == 'p': kaki(.19, .30); kaki(.595, .15)
    elif j == 'b':
        kaki(.19, .33); kaki(.80, .16); gr([(.02, 1.02), (.15, 1.17)], 1.7)
    elif j in 'qk':
        kaki(.19, .36); kaki(.955, .19)
        if j == 'q':
            D.polygon([X(-.215, 1.06), X(.215, 1.06), X(.40, 1.56), X(.19, 1.33), X(.0, 1.66), X(-.19, 1.33), X(-.40, 1.56)], fill=255); D.polygon([X(-.215, 1.06), X(.215, 1.06), X(.225, 1.60), X(.09, 1.3), X(-.09, 1.3), X(-.225, 1.60)], fill=255)
            for x, t in ((-.40, 1.56), (-.225, 1.62), (0, 1.67), (.225, 1.62), (.40, 1.56)): a, b = X(x, t); D.ellipse([a-w*1.9, b-w*1.9, a+w*1.9, b+w*1.9], fill=255)
            gr([(-.24, 1.18), (.24, 1.18)])
        else:
            a, b = X(0, 1.86); c, d = X(0, 1.55); D.rectangle([a-w*1.7, b, a+w*1.7, d], fill=255); m = (b+d)/2-w*.2; D.rectangle([a-w*4.6, m-w*1.7, a+w*4.6, m+w*1.7], fill=255); gr([(-.2, 1.43), (.2, 1.43)])
    f = lambda q: np.asarray(q.resize((IK, IK), Image.LANCZOS))/255.
    mk = nd.gaussian_filter(f(im), 2.2) > .5; me, tx = ekstrusi(mk.astype(float), 1/IK, tebal, rentang=IK*.055, detail=f(dt), asal=(IK/2, IK*.5)); return me, tx

# ---------- pecahan ----------
def pecah(m, n=60, benih=1):
    """Membagi kulit bidak menjadi n pecahan porselen. Kembalikan dict siap pakai untuk pecahan(...)."""
    r = np.random.RandomState(benih); v, f = m['v'].copy(), m['f']; p = v[:, :3]; t = p[f].mean(1); c = t[r.choice(len(t), n, replace=False)]; k = np.argmin(((t[:, None]-c[None])**2).sum(-1), 1)
    # luruskan garis pecahan: titik di perbatasan digeser ke bidang tengah dua sel
    _, iv = np.unique(np.round(p, 4), axis=0, return_inverse=True); iv = iv.ravel(); mn = np.full(iv.max()+1, 9999); mx = np.full(iv.max()+1, -1)
    for q in range(3): np.minimum.at(mn, iv[f[:, q]], k); np.maximum.at(mx, iv[f[:, q]], k)
    bt = (mn != mx)[iv]; A, B = c[mn[iv[bt]]], c[mx[iv[bt]]]; nn = B-A; nn /= np.maximum(1e-9, np.linalg.norm(nn, axis=1))[:, None]; sj = ((p[bt]-(A+B)/2)*nn).sum(1); v[bt, :3] -= (nn*np.clip(sj, -.03, .03)[:, None]).astype('f4'); p = v[:, :3]; t = p[f].mean(1)
    vv = v[f.ravel()].reshape(-1, 3, 8); dl = vv.copy(); dl[..., :3] -= vv[..., 3:6]*.028; dl[..., 3:6] *= -1; dl = dl[:, ::-1]
    a = np.concatenate([vv, dl]); kk = np.r_[k, k]; pc = np.array([t[k == i].mean(0) if (k == i).any() else c[i] for i in range(n)])
    # dinding tepi pecahan
    e = {}; 
    for ti, (x, y, z) in enumerate(f):
        for q in ((x, y), (y, z), (z, x)): e.setdefault((min(q), max(q)), []).append((ti, q))
    w = []; wk = []
    for key, l in e.items():
        ks = {k[ti] for ti, _ in l}
        if len(ks) > 1:
            for ti, (x, y) in l:
                A, B = v[x].copy(), v[y].copy(); A2, B2 = A.copy(), B.copy(); A2[:3] -= A[3:6]*.028; B2[:3] -= B[3:6]*.028; nr = np.cross(B[:3]-A[:3], A[3:6]); nr /= max(1e-9, np.linalg.norm(nr))
                for q in (A, B, A2, B2): q[3:6] = nr
                w += [[A, B, B2], [A, B2, A2]]; wk += [k[ti]]*2
    if w: a = np.concatenate([a, np.array(w)]); kk = np.r_[kk, wk]
    return dict(asal=a.astype(float), k=np.repeat(kk, 3), c=pc, arah=r.randn(n, 3), putar=r.randn(n, 3), n=n, mesh=dict(v=a.reshape(-1, 8).astype('f4').copy(), f=np.arange(len(a)*3).reshape(-1, 3).astype('i4')), acak=r.rand(n))
def pecahan(P, u, dorong=(0, 0, 0), kuat=1.6, gaya=3.2, lantai_y=0., pusat=None):
    """Mesh pecahan pada umur u detik. dorong = arah hantaman (dunia lokal bidak)."""
    n = P['n']; c = P['c']; pu = np.array([0, c[:, 1].mean(), 0]) if pusat is None else np.array(pusat); d = c-pu; d = d/np.maximum(.08, np.linalg.norm(d, axis=1))[:, None]
    v0 = d*kuat*(.5+P['acak'][:, None])+P['arah']*kuat*.22+np.array(dorong)*(.6+.8*P['acak'][:, None]); v0[:, 1] += kuat*.55
    pos = c+v0*u; pos[:, 1] -= .5*gaya*u*u; henti = pos[:, 1] < lantai_y+.02
    pos[:, 1] = np.maximum(pos[:, 1], lantai_y+.02); w = P['putar']*3.2*min(u, 3.); w[henti] *= .85
    a = np.linalg.norm(w, axis=1); ax = w/np.maximum(a, 1e-9)[:, None]; K = np.zeros((n, 3, 3)); K[:, 0, 1] = -ax[:, 2]; K[:, 0, 2] = ax[:, 1]; K[:, 1, 0] = ax[:, 2]; K[:, 1, 2] = -ax[:, 0]; K[:, 2, 0] = -ax[:, 1]; K[:, 2, 1] = ax[:, 0]
    R = np.eye(3)+np.sin(a)[:, None, None]*K+(1-np.cos(a))[:, None, None]*(K@K); k = P['k']; o = P['asal'].reshape(-1, 8); v = P['mesh']['v']
    v[:, :3] = np.einsum('nij,nj->ni', R[k], o[:, :3]-c[k])+pos[k]; v[:, 3:6] = np.einsum('nij,nj->ni', R[k], o[:, 3:6]); P['mesh']['baru'] = True; return P['mesh']
