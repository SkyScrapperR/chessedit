"""Alam terbuka: laut badai, ladang senja, medan bara, lautan awan, dan barisan pasukan. Langitnya terang di belakang, jadi buahnya terlihat sebagai siluet yang tegas."""
from .dunia import *
from . import benda as B, dasar as A
import random
from .dunia import langit as _langit
def laut(besar=26, ombak=.55, benih=2, warna_='#01060b'):
    me = bpy.data.meshes.new('laut'); o = taruh(me); m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = m.repeat_y = 2; m.resolution = m.viewport_resolution = 11; m.spatial_size = besar; m.size = 1.; m.wave_scale = ombak; m.choppiness = 1.15; m.wind_velocity = 9.; m.wave_scale_min = .02; m.random_seed = benih; m.use_normals = False; m.wave_alignment = .35; m.wave_direction = 1.2
    b = Bahan('laut', warna_, .05, 0., IOR=1.33); e = b.derau(9, 6, .6, .3); b.tonjol(e, .16, .05); g = b.n('ShaderNodeNewGeometry'); z = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(g.outputs['Position'], z.inputs[0]); bs = b.mat('MULTIPLY', b.rentang(z.outputs[2], .34, .70), b.rentang(b.derau(11, 10, .78, .8), .50, .66)); b.ke(b.campur(bs, warna_, '#9fb6c6'), 'Base Color'); b.ke(b.rentang(bs, 0, 1, .05, .7), 'Roughness'); me.materials.append(b.m); o.location = (-besar, -besar*.5, 0); return o, m
def ladang(s):
    suasana(s, '#c8622a', .024); langit(s, '#2a1238', '#ff8a34', .85, '#ffb060'); taruh(jala('tn', [(-40, -14, 0), (40, -14, 0), (40, 80, 0), (-40, 80, 0)], [(0, 1, 2, 3)], Bahan('tanah', '#2a1a0c', .9).m, False)); rs = np.random.RandomState(1)
    b = Bahan('rumput', '#7a6a22', .6, Subsurface_Weight=.0); c = b.n('ShaderNodeTexCoord'); z = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(c.outputs['Object'], z.inputs[0]); b.ke(b.campur(b.rentang(z.outputs[2], 0, .55), '#2c2a0e', '#d6a03a'), 'Base Color'); tl = b.n('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = hexa('#ffb040'); mx = b.n('ShaderNodeMixShader'); mx.inputs[0].default_value = .35; b.nt.links.new(b.p.outputs[0], mx.inputs[1]); b.nt.links.new(tl.outputs[0], mx.inputs[2]); b.keluar(mx.outputs[0])
    rumpun = []
    for q in range(4):
        v, f = [], []
        for i in range(170):
            x, y = rs.uniform(-.75, .75, 2); h = rs.uniform(.28, .62); a = rs.rand()*TAU; bn = rs.uniform(.06, .22); w = rs.uniform(.005, .011); d = np.array([math.cos(a), math.sin(a)]); s_ = np.array([-d[1], d[0]])*w; n = len(v)
            for j, u in enumerate((0, .35, .7, 1.)): c_ = np.array([x, y])+d*bn*u*u; e = s_*(1-u*.92); v += [(*(c_-e), h*u), (*(c_+e), h*u)]
            f += [(n+2*j, n+2*j+1, n+2*j+3, n+2*j+2) for j in range(3)]
        rumpun.append(jala('rumput', v, f, b.m))
    poppy = Bahan('poppy', '#e0140c', .6, Emission_Color='#ff2a10', Emission_Strength=.10).m; kl = permukaan(lambda u, w: np.stack([(.012+.06*np.sin(u*1.5))*np.cos(w*TAU)*(1+.12*np.sin(w*TAU*4+u*3)), (.012+.06*np.sin(u*1.5))*np.sin(w*TAU)*(1+.12*np.sin(w*TAU*4+u*3)), .05*u**1.6+.008*np.sin(w*TAU*4)*u], -1), 8, 40, poppy, 'poppy'); R = []
    for i in range(-5, 6):
        for j in range(-3, 14):
            if abs(i) < 2 and -4 < j < 1: continue
            o = taruh(rumpun[rs.randint(4)], (i*1.05+rs.uniform(-.2, .2), j*1.05+rs.uniform(-.2, .2), 0), (0, 0, rs.uniform(0, 360)), (1, 1, rs.uniform(.8, 1.35)*(1 if j > 1 else .55))); R.append((o, rs.rand()*6))
    for i in range(130): x, y = rs.uniform(-4, 4), rs.uniform(-1.8, 10); h = rs.uniform(.35, .68); _ = None if abs(x) < 1.9 and y < .9 else (taruh(kl, (x, y, h), (rs.uniform(-25, 25), rs.uniform(-25, 25), 0), rs.uniform(.8, 1.4)), taruh(pipa([(x, y, 0), (x+.01, y, h)], .004, b.m)))
    B._HIDUP.append(lambda t: [(setattr(o, 'rotation_euler', (.10*math.sin(t*2.4+p+o.location.x), .13+.09*math.sin(t*2.0+p), o.rotation_euler[2])), o) for o, p in R]); mt = taruh(putaran([(0, -1)]+[(math.cos(q), math.sin(q)) for q in np.linspace(-1.5, 1.5, 24)]+[(0, 1)], pijar('mentari', '#ffd9a0', 26.).m, 40), (3.2, 60, 4.0), sk=4.2)
    for i in range(14): a = rs.uniform(-1, 1); taruh(putaran([(1, -.2), (.9, .12), (.6, .3), (.25, .42), (0, .45)], Bahan('bukit%d' % i, '#5a2a24', 1.).m, 40), (a*46, 44+rs.uniform(0, 22), 0), sk=(rs.uniform(9, 17), 7, rs.uniform(5, 9)))
    l = lampu('SUN', (0, 0, 9), 5.2, '#ffb060', .02); l.rotation_euler = (math.radians(-76), math.radians(-3), 0); rendah = permukaan(lambda u, w: np.stack([(u-.5)*5, (w-.5)*4.4-1.2, -.01+.025*np.sin(u*13+w*5)*np.sin(w*9)], -1), 60, 50, Bahan('gembur', '#2a160a', 1.).m); taruh(rendah); [taruh(rumpun[i % 4], (rs.uniform(-2.2, 2.2), rs.uniform(-2.6, .8), 0), (0, 0, rs.uniform(0, 360)), (1, 1, rs.uniform(.12, .42))) for i in range(70)]; lampu('AREA', (-2.4, -3, 2.4), 150, '#a8b4ff', 2, (0, 0, .6))
def kelopak(n, kotak, benih=2):
    rs = np.random.RandomState(benih); m = Bahan('klp', '#d8120c', .6, Emission_Color='#ff2a10', Emission_Strength=.15).m; me = permukaan(lambda u, w: np.stack([(u-.5)*2, (w-.5)*1.6*np.sin(u*math.pi)**.6, .35*(u-.5)**2+.2*(w-.5)**2], -1), 7, 7, m); a, b = np.array(kotak); O = [(taruh(me, sk=rs.uniform(.016, .034)), rs.uniform(a, b), rs.rand()*6, rs.uniform(.6, 1.5)) for _ in range(n)]; L = b-a
    def hid(t):
        for o, p, ph, v in O: q = a+np.mod(p-a+np.array([1.5*v*t, -.15*t, -.30*v*t]), L); o.location = (q[0], q[1], q[2]+.10*math.sin(t*2+ph)); o.rotation_euler = (t*2.4*v+ph, t*1.7*v, ph)
        return [(None, q[0]) for q in O]
    B._HIDUP.append(hid)
def pasukan(buah, sisi, baris, kolom, jx=.95, jy=1.1, y0=0., x0=0., hadap=0, bolong=.0, benih=3):
    """Barisan buah sejenis di belakang tokohnya. bolong = lebar lorong kosong di tengah. Satu jala dipakai bersama, jadi murah."""
    rs = random.Random(benih); O = []
    for i in range(baris):
        for k in range(kolom):
            x = x0+(k-(kolom-1)/2)*jx
            if abs(x) < bolong: continue
            j = buah[(i*kolom+k) % len(buah)]; o = kosong((x+rs.uniform(-.05, .05), y0+i*jy+rs.uniform(-.06, .06), 0), (0, 0, hadap+rs.uniform(-5, 5)+(90 if j == 'n' else 0))); taruh(bidak(j, sisi), induk=o); O.append(o)
    return O
def bara(n, kotak, benih=5): debu(n, kotak, '#ff7a22', 40., (.004, .012), .55, benih)
def r_senja(c, s, w):
    """Ladang ilalang dan bunga merah saat matahari terbenam, semua bayangan memanjang ke kamera."""
    ladang(s); kelopak(46, ((-3, -3, .2), (3, 5, 3.2))); return dict(ut='#ffc07a', bl='#ff9a50')
def r_badai(c, s, w):
    """Batu karang di tengah laut badai, petir menyambar di pukulan."""
    suasana(s, '#14304e', .022); langit(s, '#050a16', '#3a6c98', .8, '#8fb4d8'); o, m = laut(26, .42, 2); m.time = 1.; B._HIDUP.append(lambda t: [(setattr(m, 'time', 1.+t*.55), ('time', m))])
    T = [c.pukul if c.pukul is not None else c.a+.25]; petir((4.5, 26, 14), (3.2, 26, .3), T, 4, 60., .08); petir((-6, 30, 15), (-5, 30, .5), [T[0]+.10], 7, 40., .06)
    b = Bahan('karang', '#15181d', .55, Coat_Weight=.5, Coat_Roughness=.15); d = b.derau(2.4, 10, .66); b.ke(b.campur(d, '#1c2128', '#050709'), 'Base Color'); b.tonjol(b.derau(5, 9, .7), .6, .06)
    taruh(permukaan(lambda u, v: np.stack([3.4*(.25+.75*u)*np.cos(v*TAU)*(1+.10*np.sin(v*TAU*3)+.06*np.sin(v*TAU*7)), .5+2.9*(.25+.75*u)*np.sin(v*TAU)*(1+.08*np.sin(v*TAU*4+1)), .0-1.4*np.clip(u-.62, 0, 1)**1.2-.02*np.abs(np.sin(v*31+u*17))], -1), 60, 150, b.m, 'karang')); taruh(jala('karangdatar', [(math.cos(q)*1.1, .5+math.sin(q)*1.0, -.004) for q in np.linspace(0, TAU, 40)[:-1]], [tuple(range(39))], b.m, False)); o.location.z = -.75
    hujan(260, ((-3.2, -4.2, 0), (3.2, 6, 5)), 4, (.34, .0), 11.); lampu('AREA', (-2, 13, 6), 2600, '#9cc4ff', (12, 5), (0, 0, .5)); return dict(ut='#ffcf9a', bl='#9cc4ff')
def r_bara(c, s, w):
    """Medan perang sesudah semuanya terbakar: cakrawala menyala, abu berterbangan, buah buah gugur di sekeliling."""
    suasana(s, '#4a1a10', .034); langit(s, '#08060c', '#c04a1c', .62, '#ff8a40'); b = Bahan('abu', '#1a1412', .8); d = b.derau(1.4, 10, .65); r = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', b.derau(1.1, 9, .72, 2.), .5)), 0, .007)); b.ke(b.campur(d, '#2c211d', '#0a0706'), 'Base Color'); b.atur('Emission Color', hexa('#ff4a10')); b.ke(b.mat('MULTIPLY', r, 3.), 'Emission Strength'); b.tonjol(b.derau(7, 9, .7), .6, .05)
    taruh(jala('tanah', [(-40, -14, 0), (40, -14, 0), (40, 70, 0), (-40, 70, 0)], [(0, 1, 2, 3)], b.m, False)); rs = np.random.RandomState(11)
    for i in range(26): X, Y = rs.uniform(-7, 7), rs.uniform(3.2, 15); q = rs.rand() < .5; taruh(bidak('ppnbrq'[rs.randint(6)], 'hitam' if rs.rand() < .5 else 'putih'), (X, Y, .28 if q else -.12), (90, 0, rs.uniform(0, 360)) if q else (rs.uniform(-18, 18), rs.uniform(-18, 18), rs.uniform(0, 360)))
    for x, y, q in ((-3.6, 5., 0), (3.3, 6.2, 1), (-1.6, 10, 2)): panji((x, y, 0), 3.4, w_kain(w), q)
    bara(170, ((-4, -3, .05), (4, 9, 4.5))); lampu('AREA', (0, 14, 3.2), 2200, '#ff7a3a', (16, 4), (0, 0, .6)); lampu('AREA', (-3, -4, 3), 130, '#9fb4ff', 3, (0, 0, .6)); return dict(ut='#ffc79a', bl='#ff7a3a')
def r_awan(c, s, w):
    """Di atas lautan awan, bulan raksasa tepat di belakang tokohnya."""
    suasana(s, '#3c5f96', .020); langit(s, '#050a1e', '#5f8fce', .7); b = Bahan('awan', '#c8d8f0', 1., Subsurface_Weight=.2); rs = np.random.RandomState(3)
    def fn(u, v): X = (u-.5)*60; Y = (v-.12)*60; z = -.55+.42*np.sin(X*.55+1.7*np.sin(Y*.31))*np.sin(Y*.47+X*.12)+.22*np.sin(X*1.3+Y*.9)*np.sin(Y*1.7-X*.4)+.09*np.sin(X*3.1+Y*2.3)*np.sin(Y*3.7); return np.stack([X, Y, z], -1)
    taruh(permukaan(fn, 260, 260, b.m, 'awan')); m = Bahan('puncak', '#7d8796', .8); d = m.derau(2., 10, .65); m.ke(m.campur(d, '#8d97a6', '#39414e'), 'Base Color'); m.tonjol(m.derau(6, 9, .7), .5, .05); taruh(putaran([(4.2, -3.2), (3.0, -1.2), (2.35, -.35), (2.1, -.06), (1.9, -.004), (0, -.004)], m.m, 90, fr=lambda T, Z, R: 1+.07*np.sin(T*5)+.05*np.sin(T*11+Z*3)), (0, .5, 0))
    g = Bahan('bulanraya', '#000000', 1., kabut=0); e = g.n('ShaderNodeEmission'); q = g.derau(1.1, 9, .62, .3); g.nt.links.new(g.campur(g.rentang(q, .40, .64), '#fff4dc', '#a9a49c'), e.inputs[0]); kt = bool(c.o.get('kecil') or c.o.get('besar')); e.inputs[1].default_value = 1.25 if kt else 1.9; g.nt.links.new(e.outputs[0], g.o.inputs[0]); r_ = 4.7 if kt else 7.; c.bulan = taruh(putaran([(r_*math.cos(a), r_*math.sin(a)) for a in np.linspace(-math.pi/2, math.pi/2, 50)], g.m, 80), (1.2, 52, 4.4 if kt else 9.5))   # kalau ada kata, bulannya turun ke belakang kepala tokohnya supaya katanya terbaca
    lampu('AREA', (1, 14, 6), 2600, '#cfe0ff', (9, 6), (0, 0, .6)); debu(70, ((-3, -2, .1), (3, 6, 3)), '#dfeaff', 9., (.003, .008), .06, 6); return dict(ut='#ffe2b4', bl='#bcd2ff')
def w_kain(w):
    from .lakon import _kain
    return _kain(w)

