"""Dunia siap pakai dan perabot adegan: katedral, aula marmer, hujan, laut, ladang, pasukan, huruf."""
from .benda import *
from . import benda as B, dasar as A
from .pahat import *
from .papan import *

def letup(t, a, d=.26):
    'Skala huruf: muncul cepat, lewat sedikit, lalu diam.'
    u = (t-a+.045)/d; return .001 if u <= 0 else (1. if u >= 1 else 1+2.2*(u-1)**3+1.2*(u-1)**2)
def suasana(s, warna_kabut='#0a1428', rapat=.03):
    KABUT.update(warna=hexa(warna_kabut), rapat=rapat, mulai=2.); s.world.node_tree.nodes['Background'].inputs[0].default_value = hexa('#1a2a4a'); s.world.node_tree.nodes['Background'].inputs[1].default_value = .12
def tokoh(lok=(0, 0, 0), rot=0., **k):
    g = kosong(lok, (0, 0, rot)); taruh(bidak('p'), induk=g); syal(g, **k); return g
def hadirin(baris=9, y0=1.2, jr=1.15):
    rs = random.Random(4); J = 'ppnpbprpp'
    for i in range(baris):
        for sx in (-1, 1):
            for k in range(2):
                j = rs.choice('ppprbn') if k == 0 else rs.choice('rbnbkq'); w = 'hitam' if sx < 0 else 'putih'; x = sx*(1.22+.72*k+rs.uniform(-.06, .06)); taruh(bidak(j, w), (x, y0+i*jr+k*.4+rs.uniform(-.1, .1), 0), (0, 0, (0 if sx < 0 else 180)+rs.uniform(-12, 12)), rs.uniform(.95, 1.08))
def altar(y, w=1.):
    for i in range(5): R = 2.3-.36*i; balok((-R, y-R*.8, i*.13), (R, y+1.6, (i+1)*.13), 'pilar', .02)
    z = .65; taruh(putaran([(.42, 0), (.44, .03), (.36, .09), (.24, .14), (.20, .2), (.19, .62), (.24, .7), (.36, .76), (.40, .80), (.40, .85), (0, .85)], 'pilar', 48), (0, y, z)); z += .85
    def bt(u, w): a = w*TAU; q = 6.; r = .34/((np.abs(np.cos(a))**q+np.abs(np.sin(a))**q)**(1/q)); b = u*math.pi; R = r*np.sin(b)**.5; return np.stack([R*np.cos(a), R*np.sin(a), .10-.10*np.sign(np.cos(b))*np.abs(np.cos(b))**.8], -1)
    taruh(permukaan(bt, 24, 96, 'beludru', 'bantal'), (0, y, z), (0, 0, 0)); return z+.2
def karpet(y0, y1, w=.62):
    taruh(permukaan(lambda u, v: np.stack([(v-.5)*2*w, y0+(y1-y0)*u, .012+.006*np.sin(u*170+np.sin(v*9))*np.exp(-((v-.5)/.6)**2)], -1), 400, 12, 'beludru', 'karpet'))
    for sx in (-1, 1): balok((sx*w*.93-.018, y0, .0), (sx*w*.93+.018, y1, .021), 'emas', .003)
def kuda(lok=(0, 0, 0), rot=0., **k):
    """Tokoh sesudah berubah: kuda hitam, syal merah yang sama."""
    g = kosong(lok, (0, 0, rot)); kuda_mewah(g); q = dict(arah=(-.9, .25, .25), panjang=1.15, lebar=.18, tebal=.05, r=(.262, .215), simpul=(.15, -1), laju=7., ayun=1.2); q.update(k); syal(g, .43, **q); return g
def _hias(teks):
    """CinzelDecorative: huruf besar berekor, huruf kecil polos. Cukup awal kata yang berekor supaya terbaca sekilas; C, H, I berekor mirip huruf lain."""
    return ' '.join((k[0] if k[0] not in 'CHI' else k[0].lower())+k[1:].lower() for k in teks.split(' ') if k)
def huruf(teks, tinggi, lok, rot=(90, 0, 0), pijarnya=.6, font='CinzelDecorative-Bold', tebal=.05, lengkung=0., warna_='#e0a040', nyala='#ffb54a', alas=0., logam=1., lebar=None):
    """Kata 3D. alas .3 sampai .9 menaruh bayangan lembut di belakangnya supaya terbaca di latar ramai. lebar membatasi lebar kata, tingginya menyesuaikan."""
    if font.startswith('CinzelDecorative'): teks = _hias(teks)
    e = Bahan('huruf_'+teks, warna_, .3 if logam else .8, logam); e.atur('Emission Color', hexa(nyala)); e.atur('Emission Strength', pijarnya); o = taruh(tulis(teks, e.m, tinggi, tebal, font, lengkung), lok, rot); bpy.context.view_layer.update(); d = o.dimensions
    if lebar and d.x > lebar: q = lebar/d.x; o.data.size *= q; o.data.bevel_depth *= q; o.data.offset *= q; o.data.extrude *= q; bpy.context.view_layer.update(); d = o.dimensions
    if alas:
        b = Bahan('alas', '#000000', 1., kabut=0); c = b.koor('UV', (2, 2, 1)); s = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(c, s.inputs[0]); x = b.mat('ABSOLUTE', b.mat('SUBTRACT', s.outputs[0], 1.)); y = b.mat('ABSOLUTE', b.mat('SUBTRACT', s.outputs[1], 1.)); q = b.mat('MULTIPLY', b.mat('SUBTRACT', 1., b.mat('POWER', x, 3.)), b.mat('SUBTRACT', 1., b.mat('POWER', y, 2.))); q = b.mat('MULTIPLY', b.mat('POWER', b.mat('MAXIMUM', q, 0.), 1.4), alas); h = b.n('ShaderNodeEmission'); h.inputs[0].default_value = (.004, .005, .010, 1); t = b.n('ShaderNodeBsdfTransparent'); m = b.n('ShaderNodeMixShader'); b.nt.links.new(q, m.inputs[0]); b.nt.links.new(t.outputs[0], m.inputs[1]); b.nt.links.new(h.outputs[0], m.inputs[2]); b.nt.links.new(m.outputs[0], b.o.inputs[0])
        v = [Vector(k) for k in o.bound_box]; x0, x1, y0, y1 = min(k.x for k in v), max(k.x for k in v), min(k.y for k in v), max(k.y for k in v); X, Y = (x1-x0)*.62+tinggi*.35, (y1-y0)*.75+tinggi*.35; cx, cy = (x0+x1)/2, (y0+y1)/2; p = taruh(jala('alas', [(cx-X, cy-Y, 0), (cx+X, cy-Y, 0), (cx+X, cy+Y, 0), (cx-X, cy+Y, 0)], [(0, 1, 2, 3)], b.m, False, [(0, 0), (1, 0), (1, 1), (0, 1)]), (0, 0, -tebal-.05), induk=o); p.visible_shadow = p.visible_glossy = p.visible_diffuse = False
    return o
def petir(dari, ke, detik, benih=1, kuat=60., tebal=.035, warna_='#dfe8ff'):
    """Kilat bercabang di langit, menyala di tiap detik yang diminta lalu padam berkedip. Bentuknya beda di tiap sambaran."""
    m = pijar('petir', warna_, kuat).m; O = []
    for i, t0 in enumerate(detik):
        rs = np.random.RandomState(benih+i*7); a, b = np.array(dari, float), np.array(ke, float); g = kosong((rs.uniform(-1, 1)*.25*np.linalg.norm(b-a), 0, 0)); L = np.linalg.norm(b-a)
        def jalur(a, b, n, r):
            P = np.linspace(a, b, n); P[1:-1] += rs.randn(n-2, 3)*[1, .3, .5]*np.linalg.norm(b-a)*.045; taruh(pipa(P, r, m, res=1), induk=g); return P
        P = jalur(a, b, 15, tebal)
        for j in rs.choice(range(3, 12), 4, replace=False): d = (b-a)*rs.uniform(.18, .38)+np.array([rs.choice([-1, 1])*rs.uniform(.12, .25)*L, 0, 0]); Q = jalur(P[j], P[j]+d, 8, tebal*.45); jalur(Q[4], Q[4]+d*.5+np.array([.05*L*rs.randn(), 0, 0]), 5, tebal*.25)
        O.append((g, t0))
    def hid(t):
        for g, t0 in O: w = t-t0; g.scale = (1,)*3 if (-.01 <= w < .09 or .13 <= w < .19) else (.0001,)*3
        return [(None, g) for g, _ in O]
    B._HIDUP.append(hid)
def muncul(o, t, a): s = letup(t, a); o.scale = (s,)*3; return o
def langit(s, atas, bawah, kuat=1., awan=None):
    nt = s.world.node_tree; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = -.05; mr.inputs[2].default_value = .55; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; I = [i for i in mx.inputs if i.enabled]; I[1].default_value = hexa(bawah); I[2].default_value = hexa(atas); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], I[0]); keluar_ = [o for o in mx.outputs if o.enabled][0]
    if awan:   # awan berlapis, dipipihkan ke arah cakrawala
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.6, 1.6, 7.); ns = nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.7; ns.inputs['Detail'].default_value = 9; ns.inputs['Roughness'].default_value = .62; ns.inputs['Distortion'].default_value = .5; r2 = nt.nodes.new('ShaderNodeMapRange'); r2.inputs[1].default_value = .46; r2.inputs[2].default_value = .68; r2.inputs[4].default_value = .85; m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; J = [i for i in m2.inputs if i.enabled]; nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], ns.inputs['Vector']); nt.links.new(ns.outputs[0], r2.inputs[0]); nt.links.new(r2.outputs[0], J[0]); nt.links.new(keluar_, J[1]); J[2].default_value = hexa(awan); keluar_ = [o for o in m2.outputs if o.enabled][0]
    nt.links.new(keluar_, bg.inputs[0]); bg.inputs[1].default_value = kuat
def suasana_papan(s, dingin=True):
    suasana(s, '#070d1a', .035)
    for i in range(12): a = i/12*TAU+.2; kandelabra((8.2*math.cos(a), 8.2*math.sin(a), -1.2), 2.4, 5, 26., 30*i, i % 2 == 0)
    for i in range(6):
        a = i/6*TAU+math.pi/2
        for g in jendela(3.2, 4.4, .2): taruh(g, (14*math.cos(a), 14*math.sin(a), -1.5), (0, 0, math.degrees(a)-90))
    taruh(jala('bawah', [(-30, -30, -1.25), (30, -30, -1.25), (30, 30, -1.25), (-30, 30, -1.25)], [(0, 1, 2, 3)], 'lantai', False))
    lampu('AREA', (-3, -2, 10), 2300, '#ffe3bd', 2.5, (0, 0, 0)); lampu('AREA', (5, 6, 6), 700, '#7fa8ff', 4, (0, 0, 0)); lampu('SPOT', (5, -7, 4), 500, '#ff9f55', .5, (1, 0, 0), 60)
def topi(bh='besi'): return putaran([(.30, .0), (.305, .012), (.215, .045), (.200, .07), (.195, .12), (.165, .18), (.09, .225), (0, .235)], bh, 40)
def hujan(n, kotak, benih=3, miring=(.10, .0), laju=9.):
    rs = random.Random(benih); m = pijar('hujan', '#9fc0ff', .55).m; me = putaran([(0, -1), (1, -.9), (1, .9), (0, 1)], m, 5); a, b = kotak; O = []
    for i in range(n): o = taruh(me, sk=(.0022, .0022, rs.uniform(.10, .22)), nama='hujan'); o.rotation_euler = (0, math.atan(miring[0]), 0); o.visible_shadow = False; O.append((o, rs.uniform(a[0], b[0]), rs.uniform(a[1], b[1]), rs.random()*(b[2]-a[2]), rs.uniform(.85, 1.15)))
    H = b[2]-a[2]
    def hid(t):
        r = []
        for o, x, y, z, v in O: q = (z-laju*v*t) % H; o.location = (x+miring[0]*q, y, a[2]+q); r.append((None, o))
        return r
    B._HIDUP.append(hid)
def lumpur():
    b = Bahan('lumpur', '#15120f', .3); d = b.derau(.9, 10, .62, .4); e = b.derau(7, 8, .65); g = b.rentang(d, .44, .52); b.ke(b.campur(g, '#0a0b0e', '#2b221a'), 'Base Color'); b.ke(b.rentang(g, 0, 1, .03, .75), 'Roughness'); b.tonjol(b.mat('MULTIPLY', b.mat('ADD', e, g), g), .7, .06); return b.m
def panji(lok, tinggi=2.6, bh='beludru', benih=0, arah=(1, .15, 0)):
    g = kosong(lok); taruh(pipa([(0, 0, 0), (0, 0, tinggi)], .018, 'besi'), induk=g); taruh(putaran([(0, 0), (.035, .02), (.02, .08), (0, .2)], 'emas', 14), (0, 0, tinggi), induk=g); L, W = .95, .62; nu, nv = 40, 14; uu, ww = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); Av = np.array(arah)/np.linalg.norm(arah); S = np.array([-Av[1], Av[0], 0])
    def btk(c, s_): lb = 1-.55*np.maximum(0, uu-.62)/.38*np.abs(ww*2-1)*0; of = .16*uu**.8*(np.cos(7*uu+ww*1.2+benih)*c+np.sin(7*uu+ww*1.2+benih)*s_); x = uu*(1-.28*np.clip(1-np.abs(ww*2-1), 0, 1)*uu**3)*L; return (Av[None, None]*x[..., None]+S[None, None]*of[..., None]+np.array([0, 0, 1.])[None, None]*(tinggi-.06-ww*W-.16*uu**2)[..., None]).reshape(-1, 3)
    f = [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; o = taruh(jala('panji', btk(0, 0), f, bh, True, np.stack([uu, ww], -1).reshape(-1, 2)), induk=g); o.shape_key_add(name='d'); K_ = []
    for c in ((1, 0), (0, 1)): sk = o.shape_key_add(name='k'); sk.slider_min = -1; sk.data.foreach_set('co', btk(*c).ravel()); K_.append(sk)
    B._HIDUP.append(lambda t: [(setattr(K_[0], 'value', math.cos(6.5*t)), K_[0]), (setattr(K_[1], 'value', math.sin(6.5*t)), K_[1])]); return g
def pasukan(baris, kolom, jx=.92, jy=1.05, y0=0., lewati=(), tombak=True):
    rs = random.Random(9); tp = topi(); tb = pipa([(0, 0, 0), (0, 0, 1.75)], .014, 'kayu'); uj = putaran([(0, 0), (.028, .02), (.034, .06), (0, .24)], 'besi', 4, sudut=10); O = []
    for i in range(baris):
        for j in range(kolom):
            if (i, j) in lewati: continue
            g = kosong(((j-(kolom-1)/2)*jx+rs.uniform(-.03, .03), y0+i*jy+rs.uniform(-.04, .04), 0), (0, 0, rs.uniform(-4, 4))); taruh(bidak('p'), induk=g); taruh(tp, (0, 0, .845), (rs.uniform(-5, 5), rs.uniform(-5, 5), 0), induk=g)
            if tombak: taruh(tb, (.30, 0, 0), (rs.uniform(-2, 2), rs.uniform(-2, 2), 0), induk=g); taruh(uj, (.30, 0, 1.73), induk=g)
            O.append((g, Vector(g.location), rs.random()))
    return O
def laut(besar=26, ombak=.55, benih=2, warna_='#01060b'):
    me = bpy.data.meshes.new('laut'); o = taruh(me); m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = m.repeat_y = 2; m.resolution = m.viewport_resolution = 11; m.spatial_size = besar; m.size = 1.; m.wave_scale = ombak; m.choppiness = 1.15; m.wind_velocity = 9.; m.wave_scale_min = .02; m.random_seed = benih; m.use_normals = False; m.wave_alignment = .35; m.wave_direction = 1.2
    b = Bahan('laut', warna_, .05, 0., IOR=1.33); e = b.derau(9, 6, .6, .3); b.tonjol(e, .16, .05); g = b.n('ShaderNodeNewGeometry'); z = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(g.outputs['Position'], z.inputs[0]); bs = b.mat('MULTIPLY', b.rentang(z.outputs[2], .34, .70), b.rentang(b.derau(11, 10, .78, .8), .50, .66)); b.ke(b.campur(bs, warna_, '#9fb6c6'), 'Base Color'); b.ke(b.rentang(bs, 0, 1, .05, .7), 'Roughness'); me.materials.append(b.m); o.location = (-besar, -besar*.5, 0); return o, m
def rakit(induk):
    """Rakit satu petak papan catur, dengan lentera."""
    b = balok((-.62, -.62, -.10), (.62, .62, 0), 'kayu', .02); b.parent = induk; q = taruh(jala('pt', [(-.55, -.55, .004), (.55, -.55, .004), (.55, .55, .004), (-.55, .55, .004)], [(0, 1, 2, 3)], 'petak_terang', False), induk=induk)
    for x in (-.42, .42): o = taruh(pipa([(x, -.72, -.13), (x, .72, -.13)], .07, 'kayu'), induk=induk)
    t = taruh(pipa([(.46, .44, 0), (.46, .44, .95), (.38, .36, 1.05), (.26, .25, 1.05)], .016, 'besi'), induk=induk); L = kosong((.26, .25, .86), induk=induk); taruh(putaran([(0, 0), (.06, 0), (.062, .012), (.05, .018), (.05, .02)], 'emas', 6, sudut=10), induk=L); taruh(putaran([(.066, .125), (.05, .15), (.018, .175), (0, .18)], 'emas', 6, sudut=10), induk=L); taruh(putaran([(0, .03), (.02, .04), (.026, .07), (.012, .105), (0, .12)], pijar('sumbu', '#ffb04a', 34.).m, 14), induk=L)
    for i in range(6): a = i/6*TAU; taruh(pipa([(.05*math.cos(a), .05*math.sin(a), .015), (.056*math.cos(a), .056*math.sin(a), .13)], .004, 'emas'), induk=L)
    l = lampu('POINT', (.26, .25, .93), 24, '#ff9a3c', .05); l.parent = induk; B._HIDUP.append(lambda t: [(setattr(l.data, 'energy', 90*(1+.16*math.sin(t*12)+.1*math.sin(t*27))), ('energy', l.data))]); return L
def goyang_laut(t): return .18+.13*math.sin(t*1.9)+.05*math.sin(t*3.7+1), math.radians(7*math.sin(t*1.7+.6)), math.radians(6*math.sin(t*2.1))
def suar(lok, sk, bh='putih', a0=0., kuat=.5):
    g = kosong(lok); taruh(bidak('r', bh), induk=g, sk=sk); z = 1.12*sk; taruh(putaran([(0, 0), (.10*sk, 0), (.10*sk, .10*sk), (0, .16*sk)], pijar('suar', '#fff0cf', 45.).m, 20), (0, 0, z-.08*sk), induk=g); o, b = berkas_cahaya((0, 0, 0), (0, 14, -.6), .10*sk, 1.5, '#ffe6b8', kuat); kp = kosong((lok[0], lok[1], z)); o.parent = kp; sp = lampu('SPOT', (0, 0, 0), 2600, '#ffe6b8', .15, None, 16); sp.parent = kp; sp.rotation_euler = (math.radians(88), 0, 0)
    def hid(t): kp.rotation_euler = (0, 0, a0+1.15*t); return [(None, kp)]
    B._HIDUP.append(hid); return g
def dasar_laut(s, benih=2, ombak=.55):
    suasana(s, '#12304f', .026); langit(s, '#060d1a', '#2c5684', .65); o, m = laut(26, ombak, benih); bl = taruh(putaran([(0, -1)]+[(math.cos(q), math.sin(q)) for q in np.linspace(-1.5, 1.5, 24)]+[(0, 1)], pijar('bulan', '#dfeaff', 5.).m, 40), (-5.5, 46, 15), sk=2.4); lampu('SUN', (0, 0, 9), 2.6, '#9fc0ff', .02).rotation_euler = (math.radians(-62), math.radians(-8), 0); lampu('SPOT', (-3.2, -4.5, 3.6), 620, '#b8ceff', .4, (0, 0, .5), 34); return m
def ladang(s):
    suasana(s, '#e07a34', .028); langit(s, '#43204a', '#ff9440', .95, '#ffc27a'); taruh(jala('tn', [(-40, -14, 0), (40, -14, 0), (40, 80, 0), (-40, 80, 0)], [(0, 1, 2, 3)], Bahan('tanah', '#2a1a0c', .9).m, False)); rs = np.random.RandomState(1)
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
def pecah_bidak(me_obj, n=46, benih=3):
    """Serpihan bidak: jala dipotong ke sel Voronoi memakai pengiris bmesh."""
    import bmesh
    rs = np.random.RandomState(benih); v = np.array([q.co[:] for q in me_obj.vertices]); P = v[rs.choice(len(v), n, replace=False)]*np.r_[rs.uniform(.35, .9), 1, 1]*1.; P[:, :2] *= rs.uniform(.3, .95, (n, 1)); O = []
    for i in range(n):
        bm = bmesh.new(); bm.from_mesh(me_obj); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); d = np.linalg.norm(P-P[i], axis=1)
        for j in np.argsort(d)[1:16]:
            c = (P[i]+P[j])/2; nn = P[j]-P[i]; g = bm.verts[:]+bm.edges[:]+bm.faces[:]
            if not g: break
            r = bmesh.ops.bisect_plane(bm, geom=g, plane_co=c, plane_no=nn, clear_outer=True); e = [q for q in r['geom_cut'] if isinstance(q, bmesh.types.BMEdge)]
            if e: bmesh.ops.holes_fill(bm, edges=[q for q in bm.edges if q.is_boundary], sides=0)
        if len(bm.faces) > 3:
            m = bpy.data.meshes.new('kepingan'); bm.to_mesh(m); q = np.array([w.co[:] for w in m.vertices]); c = q.mean(0); m.transform(Matrix.Translation(Vector(-c))); m.materials.append(me_obj.materials[0]); O.append((taruh(m, tuple(c)), c))
        bm.free()
    return O
def _marmer():
    b = Bahan('marmer', '#ded6c8', .22, Coat_Weight=.4); v = b.derau(1.4, 10, .68, 2.6); ur = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', v, .5)), 0, .03)); b.ke(b.campur(b.mat('MULTIPLY', ur, .5), b.campur(b.derau(.7, 8, .6), '#e6decf', '#b3a78f'), '#6d5532'), 'Base Color'); return b
def _kaca_emas():
    b = B._kaca()
    for n in b.nt.nodes:
        if n.type == 'VALTORGB':
            for e, w in zip(n.color_ramp.elements, ('#ffb347', '#ffd98a', '#e07a22', '#fff0c8', '#c23a18', '#ffe6b0')): e.color = hexa(w)
    return b
def aula(s, n=5):
    simpan = {k: A._RESEP[k] for k in ('pilar', 'batu', 'kacapatri')}; A._RESEP.update(pilar=_marmer, batu=_marmer, kacapatri=_kaca_emas); suasana(s, '#6a4a26', .022); ye = katedral(n); karpet(-4, n*3.2-6.6, .75); yt = n*3.2-5.4
    for i in range(4): balok((-2.4+.25*i, yt-1.2+.4*i, i*.16), (2.4-.25*i, ye, (i+1)*.16), 'pilar', .02)
    z = .64; r = taruh(bidak('k', 'putih'), (-.15, yt+.55, z), sk=2.0); q = taruh(bidak('q', 'putih'), (1.35, yt+1.1, z), sk=1.75)
    for sx in (-1, 1):
        for y in (.6, 3.8, 7.0): panji((sx*2.05, y, 0), 3.2, 'beludru', y+sx, (-sx, .1, 0)); taruh(bidak(('n', 'b', 'r')[int(y) % 3], 'putih'), (sx*1.75, y+1.2, 0), (0, 0, 180 if sx > 0 else 0), 1.15)
        kandelabra((sx*1.75, yt-1.5, 0), 1.5, 7, 20., 10)
    return simpan, r, q, yt, ye
def garis(P, warna_, kuat, r=.03): c = pipa(P, r, pijar('grs'+warna_, warna_, kuat).m); o = taruh(c); c.bevel_factor_end = 0.; return o

def lantai_uji(s):
    """Adegan kecil untuk mengukur kecepatan komputer."""
    suasana(s); taruh(jala('l', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], 'lantai', False)); tokoh((-.5, 0, 0)); taruh(bidak('q', 'putih'), (.6, .4, 0)); kandelabra((1.3, 1, 0), 1.3); lampu('AREA', (-2, -3, 4), 300, '#ffe0b0', 1., (0, 0, .6)); k = kamera(40); k.data.dof.use_dof = True
    def gerak(t): k.location = (.4-t*.2, -5, 1.6); hadap(k, (0, 0, .8)); k.data.dof.focus_distance = 5; return []
    return gerak
