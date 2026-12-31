"""cipta: membangun gugus benda dari kosakata, supaya tiap video punya dunia yang belum pernah ada."""
from .dunia import *
from . import benda as B, dasar as A
from .dasar import halus, keluar
from . import kosakata as KO
# ---------- potongan bentuk: (titik, sisi) ----------
def _lt(P, n=20, x=0., y=0., z=0., sumbu='z', sk=(1, 1, 1)):
    """Garis (r, h) diputar. sumbu: arah tingginya."""
    P = np.array(P, float); th = np.arange(n)/n*TAU; R, T = np.meshgrid(P[:, 0], th, indexing='ij'); H = np.repeat(P[:, 1:2], n, 1); a, b, c = R*np.cos(T), R*np.sin(T), H
    v = dict(z=(a, b, c), y=(a, c, b), x=(c, a, b))[sumbu]; v = np.stack(v, -1).reshape(-1, 3)*np.array(sk)+[x, y, z]; m = len(P); return v, [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]
def _kt(x, y, z, w, d, h, rx=0., ry=0., rz=0.):
    """Balok beralas di (x, y, z), bisa diputar di titik tengahnya (derajat)."""
    v = np.array([(a*w/2, b*d/2, c*h/2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]); M = np.array(Euler((math.radians(rx), math.radians(ry), math.radians(rz))).to_matrix()); return v @ M.T+[x, y, z+h/2], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def _pp(P, r, n=8, tutup=False):
    """Pipa lewat titik titik P."""
    P = np.array(P, float); m = len(P); V, F = [], []; up = np.array([0, 0, 1.])
    for i in range(m):
        t = P[(i+1) % m if tutup else min(m-1, i+1)]-P[(i-1) % m if tutup else max(0, i-1)]; t = t/max(1e-9, np.linalg.norm(t)); a = np.cross(t, up); a = a/np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array([1., 0, 0]); b = np.cross(t, a); rr = r[i] if hasattr(r, '__len__') else r
        V += [P[i]+rr*(math.cos(q)*a+math.sin(q)*b) for q in np.arange(n)/n*TAU]
    for i in range(m if tutup else m-1): j = (i+1) % m; F += [(i*n+k, i*n+(k+1) % n, j*n+(k+1) % n, j*n+k) for k in range(n)]
    if not tutup: F += [tuple(range(n))[::-1], tuple((m-1)*n+k for k in range(n))]
    return np.array(V), F
def _bd(P, d, y=0.):
    """Bidang datar tegak dari garis tepi (x, z), setebal d."""
    n = len(P); V = np.array([(x, y-d/2, z) for x, z in P]+[(x, y+d/2, z) for x, z in P]); return V, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, i+n, (i+1) % n+n, (i+1) % n) for i in range(n)]
_lk = lambda r, x=0., z=0., a=0., b=TAU, n=24: [(x+r*math.cos(q), z+r*math.sin(q)) for q in np.linspace(a, b, n, endpoint=abs(b-a) < TAU-.01)]
_bl = lambda r, x=0., y=0., z=0., n=14, sk=(1, 1, 1): _lt([(r*math.sin(a), -r*math.cos(a)) for a in np.linspace(0, math.pi, n//2+2)], n, x, y, z, sk=sk)
def _cc(r, t, z=0., n=28, sumbu='y'): return _pp([(r*math.cos(a), 0, z+r*math.sin(a)) if sumbu == 'y' else (r*math.cos(a), r*math.sin(a), z) for a in np.arange(n)/n*TAU], t, 8, True)
def _tepi(P, r=.03): return _pp([(x, 0, z) for x, z in P], r, 6, True)
def _lengkung(w, h, n=14): return [(w/2, 0)]+[(w/2*math.cos(a), h-w/2+w/2*math.sin(a)) for a in np.linspace(0, math.pi, n)]+[(-w/2, 0)]
def _gg(r, n, d, y=0., z=0.):
    P = [];
    for i in range(n):
        for q, k in ((-.30, .84), (-.18, 1), (.18, 1), (.30, .84)): a = (i+q)/n*TAU; P.append((r*k*math.cos(a), z+r*k*math.sin(a)))
    return _bd(P, d, y)
_wy = lambda f, a, b, n: [f(q) for q in np.linspace(a, b, n)]
def _d2(L): return [(v, f, 1) for v, f in L]   # bagian yang memakai bahan kedua, kontras dengan badannya
BUAT = dict(
    petak=lambda: [_kt(0, 0, 0, .98, .98, .14)],
    jam=lambda: [_lt([(0, -.06), (.5, -.06), (.5, .02), (0, .02)], 40, z=.5, sumbu='y'), _cc(.5, .045, .5, 40)]+_d2([_kt(.38*math.cos(a), -.07, .5+.38*math.sin(a)-.045, .03 if i % 3 else .05, .03, .09, ry=-math.degrees(a)+90) for i, a in enumerate(np.arange(12)/12*TAU)]+[_kt(0, -.10, .5, .045, .02, .33), _kt(.11, -.10, .48, .24, .02, .045), _lt([(0, -.12), (.05, -.12), (.05, -.05)], 12, z=.5, sumbu='y')]),
    gigi=lambda: [_gg(.5, 14, .14, 0, .5), _cc(.30, .05, .5), _lt([(0, -.12), (.10, -.12), (.10, .12), (0, .12)], 16, z=.5, sumbu='y')],
    jam_pasir=lambda: [_lt([(0, .0), (.30, 0), (.30, .06), (0, .06)]), _lt([(0, .94), (.30, .94), (.30, 1), (0, 1)]), _lt([(.24, .06), (.25, .22), (.05, .48), (.05, .52), (.25, .78), (.24, .94)])]+[_pp([(.27*math.cos(a), .27*math.sin(a), .05), (.27*math.cos(a), .27*math.sin(a), .95)], .02) for a in (0, 2.09, 4.19)],
    bandul=lambda: [_pp([(0, 0, 1), (0, 0, .2)], .012), _lt([(0, -.03), (.17, -.03), (.17, .03), (0, .03)], 28, z=.17, sumbu='y')],
    pintu=lambda: [_kt(-.30, 0, 0, .07, .14, 1), _kt(.30, 0, 0, .07, .14, 1), _kt(0, 0, .95, .74, .16, .08), _kt(-.06, .22, .01, .50, .035, .93, rz=52), _bl(.03, .10, .38, .45)],
    jendela=lambda: [_tepi(_lengkung(.62, 1), .035), _pp([(0, 0, 0), (0, 0, 1)], .016), _pp([(-.31, 0, .33), (.31, 0, .33)], .016), _pp([(-.31, 0, .64), (.31, 0, .64)], .016)],
    gerbang=lambda: [_pp([(x, 0, z) for x, z in _lengkung(.86, 1)], .075, 10)],
    tangga=lambda: [_kt(0, -.36+.18*i, 0, .8, .18, .2*(i+1)) for i in range(5)],
    kursi=lambda: [_kt(0, 0, .40, .46, .46, .06), _kt(0, .21, .46, .46, .05, .54)]+[_kt(x, y, 0, .05, .05, .40) for x in (-.2, .2) for y in (-.2, .2)],
    meja=lambda: [_kt(0, 0, .62, 1.1, .62, .06)]+[_kt(x, y, 0, .07, .07, .62) for x in (-.48, .48) for y in (-.24, .24)],
    buku=lambda: [_kt(0, -.075, .0, .70, .02, 1.), _kt(0, .075, .0, .70, .02, 1.), _kt(-.34, 0, 0, .03, .17, 1.), *_d2([_kt(.0, 0, .03, .64, .13, .94), _kt(0, -.087, .62, .42, .01, .05), _kt(0, -.087, .72, .30, .01, .03)])],
    surat=lambda: [_kt(0, 0, 0, 1., .03, .64), _pp([(-.49, -.02, .63), (0, -.03, .28), (.49, -.02, .63)], .012), *_d2([_lt([(0, -.06), (.09, -.06), (.09, -.02)], 16, z=.30, sumbu='y')])],
    lilin=lambda: [_lt([(0, 0), (.24, 0), (.26, .05), (.12, .07), (.12, .80), (.10, .82), (0, .80)]), _pp([(0, 0, .8), (.01, 0, .88)], .012)],
    lentera=lambda: [_lt([(0, 0), (.24, 0), (.26, .05), (.18, .08)], 6), _lt([(.27, .72), (.20, .82), (.06, .92), (0, .92)], 6), _cc(.07, .015, .98), _lt([(0, .2), (.10, .22), (.12, .42), (.05, .62), (0, .66)])]+[_pp([(.21*math.cos(a), .21*math.sin(a), .06), (.23*math.cos(a), .23*math.sin(a), .74)], .014) for a in np.arange(6)/6*TAU],
    payung=lambda: [_lt([(0, 1), (.20, .97), (.42, .86), (.56, .68), (.54, .68), (.40, .84), (0, .96)], 16), _pp([(0, 0, 1.03), (0, 0, .12), (.03, 0, .04), (.09, 0, .03), (.12, 0, .09)], .018)],
    kunci=lambda: [_cc(.17, .04, .82), _pp([(0, 0, .66), (0, 0, 0)], .035), _kt(.09, 0, .02, .16, .05, .08), _kt(.07, 0, .16, .12, .05, .07)],
    gembok=lambda: [_kt(0, 0, 0, .62, .22, .52), _pp([(-.19, 0, .5)]+[(.19*math.cos(a), 0, .74+.19*math.sin(a)) for a in np.linspace(math.pi, 0, 12)]+[(.19, 0, .5)], .05), *_d2([_lt([(0, -.13), (.08, -.13), (.08, -.10)], 14, z=.3, sumbu='y'), _kt(0, -.12, .12, .05, .02, .16)])],
    rantai=lambda: [_pp([(.24*math.cos(a), 0, .5+(.26 if math.sin(a) > 0 else -.26)+.22*math.sin(a)) for a in np.arange(28)/28*TAU], .085, 10, True)],
    lonceng=lambda: [_lt([(.44, .02), (.46, 0), (.38, .12), (.29, .34), (.24, .62), (.15, .78), (.05, .84), (0, .84)], 28), _cc(.08, .03, .91), _bl(.07, 0, 0, .02), _pp([(0, 0, .7), (0, 0, .05)], .015)],
    sangkar=lambda: [_lt([(0, 0), (.36, 0), (.36, .05), (0, .05)]), _cc(.07, .015, 1.02), _cc(.35, .012, .40, sumbu='z')]+[_pp([(.35*math.cos(a)*r, .35*math.sin(a)*r, z) for r, z in ((1, .03), (1, .55), (.9, .75), (.55, .9), (0, .96))], .012, 5) for a in np.arange(14)/14*TAU],
    cermin=lambda: [_bd(_lk(.33, 0, .5, n=32), .03), _pp([(.36*math.cos(a), 0, .5+.5*math.sin(a)) for a in np.arange(32)/32*TAU], .045, 8, True), _bd([(.34*math.cos(a), .5+.47*math.sin(a)) for a in np.arange(32)/32*TAU], .02)],
    topeng=lambda: [_lt([(0, -.16), (.18, -.13), (.32, -.04), (.36, .05)], 28, z=.5, sumbu='y', sk=(1, 1, 1.35)), *_d2([_bl(.075, x, -.135, .60, sk=(1.3, .5, .7)) for x in (-.14, .14)]+[_pp([(-.14, -.15, .30), (0, -.18, .25), (.14, -.15, .30)], .022)])],
    kartu=lambda: [_kt(0, 0, 0, .66, .02, 1.), *_d2([_bd([(0, .30), (.16, .5), (0, .70), (-.16, .5)], .04)]+[_bd([(x, z-.07), (x+.05, z), (x, z+.07), (x-.05, z)], .04) for x, z in ((-.24, .88), (.24, .12))])],
    koin=lambda: [_lt([(0, -.05), (.44, -.05), (.5, -.07), (.5, .07), (.44, .05), (0, .05)], 36, z=.5, sumbu='y'), *_d2([_bd([(0, .26), (.19, .5), (0, .74), (-.19, .5)], .17)])],
    dadu=lambda: [_kt(0, 0, 0, .8, .8, .8)]+_d2([_bl(.085, x, -.40, z, sk=(1, .3, 1)) for x, z in ((-.2, .6), (.2, .2), (0, .4))]+[_bl(.085, .40, y, z, sk=(.3, 1, 1)) for y, z in ((-.2, .2), (.2, .6))]+[_bl(.10, 0, 0, .80, sk=(1, 1, .3))]),
    timbangan=lambda: [_lt([(0, 0), (.24, 0), (.22, .05), (.04, .08), (.03, .94), (0, .98)]), _pp([(-.5, 0, .80), (0, 0, .90), (.5, 0, .94)], .025), _lt([(0, .28), (.16, .32), (.20, .38), (.19, .38), (0, .31)], x=-.5), _lt([(0, .42), (.16, .46), (.20, .52), (.19, .52), (0, .45)], x=.5)]+[_pp([(s*.5+q*.18, 0, z0), (s*.5, 0, z1)], .008, 5) for s, z0, z1 in ((-1, .37, .80), (1, .51, .94)) for q in (-1, 1)],
    pedang=lambda: [_bd([(-.05, 0), (.05, 0), (.05, .66), (-.05, .66)], .025), _kt(0, 0, .66, .36, .06, .05), _pp([(0, 0, .70), (0, 0, .92)], .03), _bl(.05, 0, 0, .95)],
    perisai=lambda: [_bd([(-.36, .95), (0, 1.), (.36, .95), (.36, .5), (.22, .2), (0, 0), (-.22, .2), (-.36, .5)], .08), _lt([(0, -.13), (.1, -.11), (.14, -.04)], 18, z=.6, sumbu='y')],
    panah=lambda: [_pp([(0, 0, 0), (0, 0, .8)], .025), _lt([(0, .78), (.10, .78), (0, 1.)], 8), _kt(0, 0, .02, .16, .01, .16), _kt(0, 0, .02, .01, .16, .16)],
    tiang=lambda: [_lt([(0, 0), (.20, 0), (.20, .05), (.14, .09), (.12, .9), (.18, .95), (.18, 1), (0, 1)], 20)],
    bendera=lambda: [_pp([(-.3, 0, 0), (-.3, 0, 1)], .02), _pmk(lambda u, w: (-.3+.62*u, .05*np.sin(7*u+w), .52+.44*w), 14, 6)],
    perahu=lambda: [_pmk(lambda u, w: (1.1*(u-.5), .28*np.sin(u*math.pi)**.7*np.cos(w*math.pi), .30+.22*np.abs(2*u-1)**2-.28*np.sin(w*math.pi)*np.sin(u*math.pi)**.5), 18, 10), _pp([(0, 0, .05), (0, 0, 1)], .02), _bd([(.03, .34), (.42, .38), (.03, .96)], .015)],
    jangkar=lambda: [_cc(.09, .03, .91), _pp([(0, 0, .82), (0, 0, .06)], .045), _kt(0, 0, .68, .42, .06, .06), _pp([(.36*math.cos(a), 0, .40+.36*math.sin(a)) for a in np.linspace(-2.9, -.24, 14)], .045)],
    layang=lambda: [_bd([(0, .1), (.33, .62), (0, 1), (-.33, .62)], .015), _pp([(0, 0, .1), (.10, 0, -.05), (-.06, 0, -.2), (.08, 0, -.36)], .012)],
    pohon=lambda: [_pp([(0, 0, 0), (.03, 0, .3), (-.02, .02, .6), (.04, 0, 1.)], [.09, .06, .04, .012])]+[_pp([(0, 0, z), (l*.5*math.cos(a), l*.5*math.sin(a), z+.12), (l*math.cos(a+.3), l*math.sin(a+.3), z+.30)], [.035, .02, .006], 6) for z, l, a in ((.36, .42, .4), (.42, .45, 2.6), (.52, .38, 4.4), (.6, .34, 1.3), (.66, .3, 3.4), (.74, .22, 5.4))],
    bunga=lambda: [_pp([(0, 0, 0), (.04, 0, .35), (0, 0, .72)], .016), _bl(.07, 0, 0, .76)]+[_bl(.13, .17*math.cos(a), .17*math.sin(a), .78, 10, (1, 1, .45)) for a in np.arange(7)/7*TAU],
    daun=lambda: [_pmk(lambda u, w: ((w-.5)*.62*np.sin(u*math.pi)**.8, .10*np.sin(u*3)+.10*np.abs(w-.5), u), 14, 7), _pp([(0, 0, -.12), (0, .03, .2)], .014)],
    jamur=lambda: [_lt([(0, 0), (.10, 0), (.08, .3), (.10, .6), (0, .6)], 16), _lt([(.06, .56), (.40, .54), (.42, .60), (.30, .82), (.12, .96), (0, .98)], 24)],
    batu=lambda: [_kn(.5, 5)], kristal=lambda: [_lt([(.16, 0), (.20, .7), (0, 1)], 6), _lt([(.10, 0), (.12, .42), (0, .6)], 6, x=.22), _lt([(.08, 0), (.10, .3), (0, .46)], 6, x=-.2, y=-.08)],
    telur=lambda: [_lt([(.37*math.sin(a)*(1+.18*math.cos(a)), .5-.5*math.cos(a)) for a in np.linspace(0, math.pi, 16)], 24)],
    bulu=lambda: [_pp([(0, 0, 0), (.05, 0, .5), (0, 0, 1)], .012), _pmk(lambda u, w: (.05*np.sin(u*math.pi)+(w-.5)*.30*np.sin(np.clip(u*1.15, 0, 1)*math.pi)**.6, .05*np.sin(u*4), .14+.86*u), 16, 6)],
    bola=lambda: [_bl(.5, 0, 0, .5, 24)], kubus=lambda: [_kt(0, 0, 0, .8, .8, .8)], cincin=lambda: [_cc(.42, .08, .5, 40)], piramida=lambda: [_lt([(.62, 0), (0, .9)], 4)],
    bintang=lambda: [_bd([((.5 if i % 2 == 0 else .2)*math.sin(i*math.pi/5), .5+(.5 if i % 2 == 0 else .2)*math.cos(i*math.pi/5)) for i in range(10)], .12)],
    bulan=lambda: [_sbt()],
    awan=lambda: [_bl(r, x, y, z, 14) for x, y, z, r in ((0, 0, .3, .30), (.32, .05, .24, .22), (-.32, .02, .22, .22), (.14, -.12, .42, .2), (-.14, .1, .42, .2))],
    tetes=lambda: [_lt([(0, 0), (.20, .06), (.27, .22), (.20, .44), (.08, .72), (0, 1)], 20)],
    api=lambda: [_lt([(0, 0), (.20, .08), (.24, .24), (.13, .5), (.10, .7), (0, 1)], 12), _lt([(0, 0), (.12, .06), (.13, .18), (.05, .4), (0, .56)], 10, x=.18), _lt([(0, 0), (.11, .06), (.12, .2), (.04, .36), (0, .5)], 10, x=-.17)],
    roda=lambda: [_cc(.45, .05, .5, 36), _lt([(0, -.08), (.08, -.08), (.08, .08), (0, .08)], 14, z=.5, sumbu='y')]+[_pp([(0, 0, .5), (.45*math.cos(a), 0, .5+.45*math.sin(a))], .022) for a in np.arange(8)/8*TAU],
    tuts=lambda: [_kt(0, 0, 0, .30, 1.2, .20), *_d2([_kt(.16, .22, .2, .16, .7, .16)])],
    senar=lambda: [_pp([(0, 0, 0), (0, 0, 1)], .012, 6), _bl(.035, 0, 0, .02), _bl(.035, 0, 0, .98)],
    rel=lambda: [_kt(0, 0, 0, 1.3, .22, .1), _kt(-.45, 0, .1, .06, .7, .1), _kt(.45, 0, .1, .06, .7, .1)],
    lampu_jalan=lambda: [_lt([(0, 0), (.09, 0), (.08, .06), (.03, .1), (.025, .86), (0, .86)], 12), _pp([(0, 0, .85), (.04, 0, .95), (.16, 0, .97), (.24, 0, .92)], .018), _lt([(.10, .80), (.07, .87), (0, .90)], 14, x=.24), _bl(.055, .24, 0, .81)],
    corong=lambda: [_lt([(.42, 1), (.30, .7), (.16, .45), (.07, .2), (.05, 0), (.04, 0), (.06, .2), (.40, 1)], 28)],
    tenda=lambda: [_pmk(lambda u, w: ((u-.5)*1.1*(1-w*.96), (np.abs(u-.5)*0-.35)*(1-w*.9), w), 8, 8), _pmk(lambda u, w: ((u-.5)*1.1*(1-w*.96), .35*(1-w*.9), w), 8, 8), _pp([(0, 0, .9), (0, 0, 1.1)], .02)],
    menara=lambda: [_lt([(0, 0), (.24, 0), (.20, .1), (.17, .72), (.24, .76), (.24, .84)], 12), _lt([(.28, .82), (0, 1.12)], 12)]+[_kt(.0, -.18, z, .06, .06, .1) for z in (.25, .5)],
    jembatan=lambda: [_kt(0, 0, .52, .7, 1.3, .08), _pp([(-.32, y, .6+.30*(2*q-1)**2) for q in np.linspace(0, 1, 10) for y in [-.65+1.3*q]], .02), _pp([(.32, y, .6+.30*(2*q-1)**2) for q in np.linspace(0, 1, 10) for y in [-.65+1.3*q]], .02)]+[_kt(x, y, .0, .08, .08, .95) for x in (-.32, .32) for y in (-.62, .62)],
    kompas=lambda: [_lt([(0, -.05), (.48, -.05), (.48, .03), (0, .03)], 36, z=.5, sumbu='y'), _cc(.48, .04, .5, 36), _cc(.07, .02, 1.05), *_d2([_bd([(0, .90), (.09, .5), (0, .1), (-.09, .5)], .05, -.08)])],
    gulungan=lambda: [_lt([(0, -.4), (.09, -.4), (.09, .4), (0, .4)], 16, z=.92, sumbu='x'), _lt([(0, -.4), (.07, -.4), (.07, .4), (0, .4)], 16, z=.08, sumbu='x'), _pmk(lambda u, w: ((w-.5)*.68, -.05+.04*np.sin(u*5), .08+.84*u), 12, 4)],
    spidol=lambda: [_lt([(0, 0), (.02, .06), (.06, .2), (.06, .92), (.04, 1), (0, 1)], 10), _kt(.07, 0, .7, .015, .03, .24)],
    gelas=lambda: [_lt([(0, 0), (.24, 0), (.22, .04), (.04, .08), (.035, .44), (.14, .52), (.27, .72), (.26, 1), (.24, 1), (.25, .73), (.10, .54), (0, .52)], 28)],
    botol=lambda: [_lt([(0, 0), (.22, 0), (.22, .52), (.18, .64), (.07, .74), (.07, .94), (.09, .95), (.09, 1), (0, 1)], 24)],
    benang=lambda: [_lt([(0, 0), (.32, 0), (.32, .1), (.12, .1)], 24), _lt([(.12, .9), (.32, .9), (.32, 1), (0, 1)], 24)]+[_cc(.25, .035, z, 20, 'z') for z in np.linspace(.14, .86, 11)],
    boneka=lambda: [_bl(.15, 0, 0, .84), _lt([(0, .34), (.15, .36), (.12, .52), (.16, .66), (.05, .70), (0, .70)], 14)]+[_pp([(s*.15, 0, .63), (s*.24, -.03, .48), (s*.22, -.08, .34)], .035) for s in (-1, 1)]+[_pp([(s*.07, 0, .36), (s*.09, -.03, .18), (s*.09, 0, 0)], .042) for s in (-1, 1)],
    kancing=lambda: [_cc(.40, .07, .5, 32), _bd(_lk(.36, 0, .5, n=28), .06)]+_d2([_bl(.06, x, -.03, .5+z) for x in (-.1, .1) for z in (-.1, .1)]),
    gunting=lambda: [_cc(.12, .03, .12), _pp([(.14, 0, .22), (-.02, 0, .55), (-.14, 0, 1)], [.035, .04, .008]), _pp([(-.14, 0, .22), (.02, .03, .55), (.14, .03, 1)], [.035, .04, .008]), _pp([(.17+.12*math.cos(a), 0, .12+.12*math.sin(a)) for a in np.arange(16)/16*TAU], .03, 6, True), _pp([(-.17+.12*math.cos(a), 0, .12+.12*math.sin(a)) for a in np.arange(16)/16*TAU], .03, 6, True)],
    panggung=lambda: [_pmk(lambda u, w: (s*(.5-.42*u*(1-.35*np.sin(w*math.pi*.5)**8)), .04*np.sin(u*46), w), 60, 10) for s in (-1, 1)]+[_kt(0, 0, .96, 1.16, .12, .08)])
def _sbt():
    A_ = _lk(.5, 0, .5, 1.05, TAU-1.05, 24); q = _lk(.44, .20, .5, 1.30, TAU-1.30, 24); V = np.array([(x, y, z) for (a, b) in zip(A_, q) for x, z in (a, b) for y in (-.07, .07)]); F = []
    for i in range(23): a, b = 4*i, 4*i+4; F += [(a, b, b+2, a+2), (a+1, a+3, b+3, b+1), (a, a+1, b+1, b), (a+2, b+2, b+3, a+3)]
    return V, F
def _pmk(fn, nu, nv):
    u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); q = [np.broadcast_to(np.asarray(a, float), u.shape) for a in fn(u, w)]; return np.stack(q, -1).reshape(-1, 3), [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]
def _kn(r, bn):
    rs = np.random.RandomState(bn); v, f = _bl(r, 0, 0, 0, 10); q = 1+.22*np.sin(v @ rs.randn(3)*5)+.14*np.sin(v @ rs.randn(3)*9); v = v*q[:, None]; v[:, 2] = (v[:, 2]-v[:, 2].min())*.8; return v, f
del BUAT['cincin']; BUAT['cincin'] = lambda: [_cc(.42, .08, .5, 40)]
def _gabung(L):
    V, F, M, n = [], [], [], 0
    for v, f, *b in L: V.append(np.asarray(v, float)); F += [tuple(q+n for q in s) for s in f]; M += [b[0] if b else 0]*len(f); n += len(v)
    return np.concatenate(V), F, M
def _sendiri(teks):
    """Benda dari baris bentuk, diskala supaya sisi terpanjangnya 1. Bagian berwarna sendiri memakai nomor bahan 1 dan seterusnya."""
    L = []; Wr = []
    for j, P, w, kb in KO.bentuk(teks):
        Q = [_lt(P, 24)] if j == 'putar' else [_kt(*p) for p in P] if j == 'kotak' else [_pp(P[1:], P[0][0], 12)] if j == 'pipa' else [_lt([(p[3], 0), (p[3]*.5, p[4]*.5), (0, p[4])], 24, *p[:3]) for p in P] if j == 'kerucut' else [_bl(1., n=22, sk=(p[3],)*3 if len(p) == 4 else tuple(q/2 for q in p[3:])) for p in P]
        if j == 'bola': Q = [(np.asarray(v)+np.array(p[:3]), f) for (v, f), p in zip(Q, P)]
        if kb: Q += [(np.asarray(v)*np.array([-1, 1, 1]), [tuple(q[::-1]) for q in f]) for v, f in Q]
        if w and w not in Wr: Wr.append(w)
        L += [(v, f, 1+Wr.index(w) if w else 0) for v, f in Q]
    v, f, M = _gabung(L); v = v-[(v[:, 0].min()+v[:, 0].max())/2, (v[:, 1].min()+v[:, 1].max())/2, v[:, 2].min()]; return v/max(1e-6, np.ptp(v, axis=0).max()), f, M, Wr
# ---------- bahan ----------
def bahan_cipta(nama, warna, ut):
    """Bahan dari kosakata, dengan warna sendiri kalau diminta."""
    k = 'c_%s%s' % (nama, warna or ''); w = warna
    def f():
        q = lambda d: w or d
        if nama == 'neon': return Bahan(k, '#000000', .6, Emission_Color=q(ut), Emission_Strength=4.2)
        if nama == 'kaca': b = Bahan(k, q('#dff1ff'), .05, 0., Transmission_Weight=.86, IOR=1.3, Emission_Color=q(ut), Emission_Strength=.16); return b
        if nama == 'es': b = Bahan(k, q('#bfe6ff'), .14, 0., Transmission_Weight=.45, Subsurface_Weight=.3, IOR=1.31, Emission_Color=q('#8fd0ff'), Emission_Strength=.12); b.tonjol(b.derau(5, 8, .6), .25, .03); return b
        if nama == 'lilinan': return Bahan(k, q('#f0d9b0'), .5, 0., Subsurface_Weight=.6, Emission_Color=q(ut), Emission_Strength=.45)
        if nama == 'karet': return Bahan(k, q('#e0483a'), .28, 0., Coat_Weight=.7, Coat_Roughness=.08, Subsurface_Weight=.12)
        if nama == 'beludru': b = Bahan(k, q('#b08a5a'), .9, 0., Sheen_Weight=.9, Sheen_Roughness=.35, Subsurface_Weight=.15); b.tonjol(b.derau(42, 7, .75), .5, .02); return b
        M = dict(marmer=('#e6dccb', '#9d8f78', .22, 0.), gelap=('#0e0e12', '#2c313c', .16, 0.), emas=('#d79a3c', '#7a4a14', .24, 1.), perak=('#c8cdd6', '#6d7480', .2, 1.), besi=('#2a2a2e', '#121214', .45, .9), karat=('#7a3a1a', '#2c1a12', .85, .2), kayu=('#5a3118', '#24110a', .5, 0.), kertas=('#ece2cc', '#cdbf9f', .9, 0.), kain=('#8a2030', '#4a1018', .92, 0.), cadas=('#6b645b', '#2b2725', .85, 0.), porselen=('#f4f2ee', '#dfe6ee', .08, 0.), perunggu=('#8a5a34', '#2f7f72', .38, .85))
        a, g, r, l = M[nama]
        if w: a = w; v = np.array(hexa(w))[:3]; g = '#%02x%02x%02x' % tuple(int(int(w[i:i+2], 16)*.45) for i in (1, 3, 5))
        b = Bahan(k, a, r, l, **(dict(Coat_Weight=.5) if nama in ('gelap', 'porselen', 'marmer') else {})); d = b.derau(*(dict(kayu=(2.5, 9, .6, 1.6, b.koor('Object', (1, 1, .15)))).get(nama, (3.2, 9, .62, 1.2)))); b.ke(b.campur(b.rentang(d, .44, .66, 0., dict(kain=.35, kertas=.4, porselen=.4, emas=.5, perak=.4, perunggu=.55).get(nama, 1.)), a, g), 'Base Color')
        if nama in ('cadas', 'karat', 'kayu', 'kertas'): b.tonjol(b.derau(14, 7, .65), .3, .02)
        return b
    if k not in A._RESEP: A._RESEP[k] = f
    return k
BAHAN_BAKU = dict(pion='marmer', kuda='marmer', gajah='marmer', benteng='marmer', ratu='marmer', raja='marmer', petak='marmer', mahkota='emas', jam='perunggu', gigi='perunggu', jam_pasir='kayu', bandul='emas', pintu='kayu', jendela='besi', gerbang='cadas', tangga='cadas', kursi='kayu', meja='kayu', buku='kain', surat='kertas', lilin='lilinan', lentera='neon', payung='kain', kunci='emas', gembok='besi', rantai='besi', lonceng='perunggu', sangkar='emas', cermin='perak', topeng='porselen', kartu='kertas', koin='emas', dadu='porselen', timbangan='emas', pedang='perak', perisai='perunggu', panah='kayu', bendera='kain', perahu='kertas', jangkar='karat', layang='kertas', pohon='gelap', bunga='kain', daun='kain', jamur='lilinan', batu='cadas', kristal='es', telur='porselen', bulu='kertas', bola='perak', kubus='gelap', cincin='emas', piramida='cadas', bintang='neon', bulan='lilinan', awan='kertas', tetes='kaca', api='neon', roda='kayu', tuts='porselen', senar='neon', rel='karat', lampu_jalan='besi', corong='perunggu', tenda='kain', menara='cadas', jembatan='kayu', kompas='emas', gulungan='kertas', spidol='gelap', gelas='kaca', botol='kaca', benang='kain', boneka='kayu', kancing='porselen', gunting='perak', panggung='kain', tiang='cadas')
DUA = dict(buku=('kertas', None), surat=('lilinan', '#b01818'), gembok=('emas', None), kartu=('kain', '#b01818'), kompas=('kain', '#c02020'), koin=('perunggu', None), tuts=('gelap', None))
_BUAH = dict(pion='p', kuda='n', gajah='b', benteng='r', ratu='q', raja='k')
def benda_cipta(d, bentuk, ut):
    """Jala bersama untuk satu gugus, tinggi 1, alas di z=0."""
    n = d['apa']; bh = bahan_cipta(d.get('bahan') or BAHAN_BAKU.get(n, 'marmer'), d.get('warna'), ut)
    if n in _BUAH: j = bidak(_BUAH[n], 'putih').copy(); t = max(v.co.z for v in j.vertices); j.transform(Matrix.Scale(1/t, 4)); j.materials.clear(); j.materials.append(bahan(bh)); j.name = 'cipta'; return j
    if n == 'mahkota' and n not in BUAT:
        v, f, M = _gabung([_lt([(.40, 0), (.44, .02), (.44, .14), (.40, .16)], 36)]+[_bd([(x, z) for x, z in ((-.09, 0), (.09, 0), (.0, .42))], .03) for _ in ()]+[_pp([(.42*math.cos(a), .42*math.sin(a), .14), (.50*math.cos(a), .50*math.sin(a), .62)], [.085, .012], 6) for a in np.arange(9)/9*TAU]+[_bl(.045, .50*math.cos(a), .50*math.sin(a), .64, 8) for a in np.arange(9)/9*TAU])
    elif n in bentuk:
        v, f, M, Wr = _sendiri(bentuk[n]); me = jala('cipta', v, f, bh, True, None, 38); [me.materials.append(bahan(bahan_cipta(d.get('bahan') or 'karet', w, ut))) for w in Wr]
        if Wr and len(me.polygons) == len(M): me.polygons.foreach_set('material_index', M); me.update()
        return me
    else: v, f, M = _gabung(BUAT[n]())
    me = jala('cipta', v, f, bh, True, None, 38)
    if any(M) and len(me.polygons) == len(M): me.materials.append(bahan(bahan_cipta(*DUA.get(n, ('gelap', None)), ut))); me.polygons.foreach_set('material_index', M); me.update()
    return me
# ---------- susunan ----------
def _papan(R, u):
    """Geser letak supaya papan (jari jari 3 satuan) dan kameranya bebas."""
    O = []
    for x, y, z, a, k in R:
        g = 3.0+.55*k; r = math.hypot(x, y)
        if y < .6: continue   # sisi kamera dibiarkan kosong
        if z < 3.2 and abs(x) < g and y < g: y = y+g-1.0 if abs(x) < 2.6 else y; x = x if abs(x) < 2.6 else math.copysign(max(abs(x), g), x)
        O.append((x*1.12, y, z, a, k))
    return O
def _letak(d, rs, m, lebar=5., dekat=1.5, papan=False):
    """[(x, y, z, putar z, skala)] di sekitar tokoh yang berdiri di titik nol, kamera datang dari y minus."""
    s, n, u = d['susun'], d['jumlah'], KO.UKURAN[d['ukuran']]; R = []; r0 = max(dekat, .55*u+.75); sb = lambda y: rs.uniform(-1, 1)*(lebar if papan else min(lebar, 1.5+.36*y))   # layar tegak itu sempit: yang dekat jangan tersebar ke luar layar
    if s == 'tunggal': R = [(.75*m if u > 2 else 1.5*m, 4.2+1.0*u, -.02*u, rs.uniform(-14, 14), u)]
    elif s == 'dua': R = [(q*(.95+.42*u), 2.3+.6*u, 0, -q*14, u) for q in (-1, 1)]
    elif s == 'lingkaran': r = max(r0+.6, n*u*.62/TAU*1.25); R = [(r*math.cos(a), r*math.sin(a), 0, math.degrees(a)-90, u) for a in (np.arange(n)+.5)/n*TAU if not (math.sin(a) < -.35 and abs(math.cos(a)) < .8)]
    elif s == 'busur': r = max(3.2, r0+.7*u+.8); R = [(r*math.cos(a), r*math.sin(a)*.9+.6, 0, math.degrees(a)-90, u) for a in np.linspace(.12*math.pi, .88*math.pi, n)]
    elif s == 'spiral': R = [((r0+.4+1.7*q)*math.cos(a), (r0+.4+1.7*q)*math.sin(a)+.9, .1+7.2*q**1.15, math.degrees(a)-90, u) for i in range(n) for q in [i/max(1, n-1)] for a in [i*.52+1.2]]
    elif s == 'barisan': k = max(3, int(round(min(9, 2*lebar/(1.15*u))))); R = [((i % k-(k-1)/2)*1.18*u, 2.6+.4*u+1.25*u*(i//k), 0, 0, u) for i in range(n)]
    elif s == 'lorong': R = [((1 if i % 2 else -1)*(r0+.15), -1.2+(1.15*u+.35)*(i//2), 0, -78 if i % 2 else 78, u) for i in range(n)]
    elif s == 'terowongan': k = max(6, min(14, int(TAU*2.7/(.9*u)))); R = [(2.7*math.cos(a), .6+1.9*j, 1.35+2.4*math.sin(a), 0, u*.8) for j in range(n) for a in np.arange(k)/k*TAU+.2*j if 1.35+2.4*math.sin(a) > -.1]
    elif s == 'tumpukan': t = max(3, int(5/u)); R = [(x+rs.uniform(-.09, .09)*u, y+rs.uniform(-.09, .09)*u, (i % t)*.98*u, rs.uniform(-26, 26), u) for i in range(n) for q in [i//t] for x, y in [((-1)**q*(1.05+.5*u+.95*u*(q//2)), 2.4+.7*(q % 3)+.45*q)]]
    elif s == 'hujan': R = [(sb(y), y, rs.uniform(.2, 8), rs.uniform(0, 360), u*rs.uniform(.7, 1.25)) for y in rs.uniform(.6, 13, n)]
    elif s == 'gantung': R = [(sb(y), y, rs.uniform(1.9, 5.4), rs.uniform(-40, 40), u*rs.uniform(.8, 1.2)) for y in rs.uniform(1.4, 10, n)]
    elif s == 'ladang': R = [(sb(y), y, 0, rs.uniform(0, 360), u*rs.uniform(.8, 1.35)) for y in rs.uniform(.9, 11, n)]
    elif s == 'dinding': k = max(4, int(math.ceil(math.sqrt(n*.62)))); R = [((i % k-(k-1)/2)*1.02*u, 7.+.3*u, (i//k)*1.04*u, 0, u) for i in range(n)]
    elif s == 'kubah': R = [(5.2*math.cos(a)*math.cos(e), 3+5.2*math.sin(a)*math.cos(e), .2+5.4*math.sin(e), math.degrees(a)-90, u) for i in range(n) for e in [math.asin(.12+.86*(i+.5)/n)] for a in [i*2.39996]]
    elif s == 'undakan': R = [(m*(.9+.14*i)*(1 if d['apa'] != 'tangga' else .4), 1.9+.75*u*i, .42*u*i, 0, u) for i in range(n)]
    else: k = max(5, int(math.sqrt(n*1.1))); R = [((i % k-(k-1)/2)*1.1*u, 1.6+1.1*u*(i//k), .5*math.sin(i % k*.9)+.5*math.sin(i//k*.8), 0, u) for i in range(n)]
    if papan: return _papan(R, u)
    O = []
    for x, y, z, a, k in R:   # ruang di sekitar tokoh dan jalur kamera selalu kosong
        g = .42*k+.62
        if z < 2.6 and math.hypot(x, y) < g+.2 and s not in ('terowongan',): f = (g+.25)/max(.05, math.hypot(x, y)); x, y = x*f, y*f
        if y < .5 and abs(x) < 1.05+.4*k and z < 3.4: x = math.copysign(1.25+.42*k, x if abs(x) > .01 else 1.)
        O.append((x, y, z, a, k))
    return O
def sebar(spek, bentuk, ut, bl, dasar, rs, m, T0, a0, z0, ketukan, lebar=5., papan=False, tetap=False):
    """Bangun semua gugus. tetap=True untuk pembuka dan penutup: geraknya hanya bergantung waktu film, supaya ujungnya menyambung. dasar(x, y) tinggi tanah. Mengembalikan daftar benda; geraknya didaftarkan ke B._HIDUP."""
    semua = []
    for g, d in enumerate(KO.baca(spek, bentuk) if isinstance(spek, str) else spek):
        me = benda_cipta(d, bentuk, ut if g % 2 == 0 else bl); L = _letak(d, rs, m, lebar, papan=papan); G = d['gerak']; O = []
        for i, (x, y, z, a, k) in enumerate(L):
            zt = float(dasar(np.array(float(x)), np.array(float(y)))) if d['susun'] not in ('hujan', 'gantung', 'kubah', 'spiral', 'terowongan') else 0.; q = taruh(me, (x, y, z+zt), (rs.uniform(-40, 40), rs.uniform(-40, 40), a) if d['susun'] == 'hujan' and G != 'tatap' else (0, 0, a), k, 'cipta')
            if d['susun'] == 'gantung' and k < 3: w = taruh(pipa([(0, 0, 1.), (0, 0, 14.)], .006/k, 'besi', res=1), (0, 0, 0), nama='debu', induk=q)
            O.append((q, x, y, z+zt, math.radians(a), k, rs.uniform(0, TAU), q.rotation_euler.copy()))
        semua += [q[0] for q in O]
        if G == 'diam' or tetap and G == 'tumbuh': continue
        n = len(O); acak = rs.permutation(n); K = np.array(ketukan)
        def hidup(t, O=O, G=G, n=n, bundar=d['apa'] in ('roda', 'gigi', 'jam', 'koin', 'cincin', 'kompas', 'bola', 'kancing', 'bintang'), acak=acak, tegak=d['susun'] in ('hujan',)):
            R = []; nk = int((K <= t+1e-6).sum()); w = t-(K[nk-1] if nk else a0); p = t-T0
            for i, (q, x, y, z, a, k, f, r0) in enumerate(O):
                if G == 'putar': q.rotation_euler = (r0.x, r0.y, r0.z+t*1.5+f*.2)
                elif G == 'naik': q.location = (x+.12*math.sin(t+f), y, z+.75*(t-a0)); q.rotation_euler = (r0.x+.3*math.sin(t*.8+f), r0.y, r0.z+.4*t)
                elif G == 'jatuh': h = 8.5; zz = (z+9-(t-a0)*2.6*(1+.3*math.sin(f))) % h; q.location = (x, y, zz-.3); q.rotation_euler = (r0.x+t*1.3+f, r0.y+t*.9, r0.z)
                elif G == 'ayun': q.rotation_euler = (r0.x, r0.y+.38*math.sin(t*2.2+f*.35), r0.z)
                elif G == 'denyut': s = 1+.26*math.exp(-w/.13); q.scale = (k*s,)*3
                elif G == 'detak': u = nk-1+keluar(w/.14, 3); s = 1 if i % 2 else -1; q.rotation_euler = (r0.x, r0.y+s*u*.45, r0.z) if bundar else (r0.x, r0.y+s*.17*(2*keluar(w/.16, 3)-1)*(1 if nk % 2 else -1), r0.z+s*.25*u)   # yang bundar berputar, yang tegak mengangguk
                elif G == 'keliling': v = .55*(t-a0); c, s = math.cos(v), math.sin(v); yy = x*s+y*c; q.location = (x*c-y*s, yy, z+(max(0., -yy+.2)*1.5 if z > .9 else 0.)); q.rotation_euler = (r0.x, r0.y, r0.z+v)
                elif G == 'gelombang': q.location = (x, y, z+.42*math.sin(t*2.4+x*.8+y*.5)*min(1.6, k)+.42*min(1.6, k))
                elif G == 'pecah':
                    if p > 0: v = np.array([x, y-.5, z-.6]); v = v/max(.6, np.linalg.norm(v)); e = 5.5*(1-math.exp(-p*1.5)); q.location = (x+v[0]*e, y+v[1]*e, z+v[2]*e+1.4*(1-math.exp(-p*2))); q.rotation_euler = (r0.x+p*2*math.sin(f), r0.y+p*2.4*math.cos(f), r0.z+p)
                    else: g_ = .02*max(0, 1+p/.5)*math.sin(t*70+f); q.location = (x+g_, y, z+g_)
                elif G == 'tumbuh': u = keluar((t-a0-.55*(z0-a0)*acak[i]/n)/.34, 3); q.scale = (max(.001, k*u),)*3
                elif G == 'runtuh': u = max(0., p-.05*i); s = min(1.5, 3.4*u*u); q.rotation_euler = (r0.x-s, r0.y, r0.z)
                elif G == 'tatap': q.rotation_euler = (.12*math.sin(t*1.4+f), 0, math.atan2(-y, -x)+math.pi/2+.10*math.sin(t*2+f))
                R.append((None, q))
            return R
        B._HIDUP.append(hidup)
    return semua
