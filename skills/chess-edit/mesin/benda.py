"""Perabot dunia: katedral, lilin, mahkota, cermin, syal, gaun, debu."""
from .dasar import *
from .dasar import _RESEP
import random
from mathutils import noise as mn

def lengkung_runcing(W, h, n=14, y0=0.):
    """Titik (x,z) lengkung gotik lebar W, kaki di z=h, tiang turun ke y0."""
    a = np.linspace(0, math.acos(.5), n); L = [(W/2-W+W*math.cos(q), h+W*math.sin(q)) for q in a]; R = [(-x, z) for x, z in L[::-1]]; return [(W/2, y0)]+L+R[1:]+[(-W/2, y0)]

# ---------- syal: ciri tokoh utama ----------
def syal(induk, z=.60, r=(.185, .185), tebal=.075, panjang=1.5, lebar=.17, arah=(0, -1, .15), bh='syal', benih=0, ekor=2, simpul=(0, -1), laju=5.5, ayun=1., fps=24):
    """Lilitan di leher dan ekor yang berkibar terus. arah = arah angin di ruang induk."""
    rs = np.random.RandomState(benih); kum = kosong(induk=induk)
    def lilit(u, w, dz=0., s=1., ph=0.):
        a = u*TAU; b = w*TAU; f = .10*tebal*np.sin(b*7+a*1.2+ph+.8*np.sin(a*3))+.06*tebal*np.sin(b*13-a*2.1+ph)+.16*tebal*np.sin(a*2+ph)+.07*tebal*np.sin(a*7+b+ph)+.03*tebal*np.sin(a*23+b*3); R = tebal*s*.62+f*.9; H = tebal*s*1.08+f
        zz = z+dz+.35*tebal*np.sin(a+ph); return np.stack([(r[0]+R*np.cos(b))*np.cos(a), (r[1]+R*np.cos(b))*np.sin(a), zz+H*np.sin(b)], -1)
    for dz, s, ph in ((-.75*tebal, 1.05, .3), (.80*tebal, .92, 2.1)): taruh(permukaan(lambda u, w: lilit(u, w, dz, s, ph), 160, 48, bh, 'lilit'), induk=kum)
    A = Vector(arah).normalized(); sm = Vector((simpul[0]*r[0]*1.25, simpul[1]*r[1]*1.25, z)); S = A.cross(Vector((0, 0, 1))).normalized(); U = S.cross(A).normalized()
    taruh(permukaan(lambda u, w: np.stack([sm.x+1.05*tebal*np.sin(u*math.pi)**.8*np.cos(w*TAU)*(1+.10*np.sin(w*38+u*3)), sm.y+.9*tebal*np.sin(u*math.pi)**.8*np.sin(w*TAU)*(1+.10*np.sin(w*38+u*3)), sm.z+1.3*tebal*np.cos(u*math.pi)], -1), 24, 90, bh, 'simpul'), induk=kum)
    for e in range(ekor):
        L = panjang*(1-.28*e); lb = lebar*(1-.1*e); ph = e*1.9; sis = (e-.5*(ekor-1))*.10
        gel = [(5.2, laju, .13*ayun, 0.), (10.5, laju*1.9, .045*ayun, 1.3)]
        nu, nv = 90, 27; uu, ww = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
        ro = rs.uniform(.86, 1., nv); uu2 = uu*(1-(1-ro[None, :])*uu**6)
        def bentuk(ko):
            off = np.zeros_like(uu); tw = .5*np.sin(uu2*3.1+ph)*uu2
            for (k, w, a, p0), c in zip(gel, ko): off += a*uu2**.8*(np.cos(k*uu2*L+p0+ph)*c[0]+np.sin(k*uu2*L+p0+ph)*c[1])
            jt = -.10*L*uu2**2; lebr = lb*.5*(.55+.45*np.minimum(1, uu2*4))*(1+.05*np.sin(uu2*20)); lip = (.020*np.sin(ww*8+uu2*5+ph)+.008*np.sin(ww*19-uu2*7+ph))*(1-.55*uu2)
            d = np.asarray(sm)[None, None]+np.asarray(A)*(uu2*L)[..., None]+np.asarray(S)*(off+sis*uu2*2+lip+ww*lebr*np.sin(tw))[..., None]+np.asarray(U)*(ww*lebr*np.cos(tw)+jt)[..., None]; return d.reshape(-1, 3)
        nol = [(0, 0)]*2; f = [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; me = jala('ekor', bentuk(nol), f, bh, True, np.stack([uu*L, ww*lb], -1).reshape(-1, 2)); o = taruh(me, induk=kum); o.shape_key_add(name='dasar'); ks = []
        for i, (k, w, a, p0) in enumerate(gel):
            for c in ((1, 0), (0, 1)):
                q = [(0, 0)]*2; q[i] = c; sk = o.shape_key_add(name='g%d%d' % (i, c[1])); sk.slider_min = -1; co = bentuk(q); sk.data.foreach_set('co', co.ravel()); ks.append((sk, w, c))
        m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .012
        kum['_'] = 1; _HIDUP.append(lambda t, ks=ks: [(setattr(s, 'value', math.cos(w*t) if c[0] else math.sin(w*t)), s) for s, w, c in ks])
    return kum
_HIDUP = []   # fungsi(t) yang mengatur kunci bentuk, dipanggil tiap bingkai

def gaun(induk, pinggang=.86, r0=.17, kaki=.72, lipat=17, bh='gaun', belakang=.35, trim=True, kerah=True):
    def fn(u, w):
        a = w*TAU; z = pinggang*(1-u)+.012*u; k = np.sin(u*math.pi/2)**1.7; R = r0+(kaki-r0)*(.18*u+.82*u**1.9); R = R+(.012+.085*u**1.1)*np.sin(lipat*a+1.6*np.sin(a*3)+u*1.2)+.03*u*np.sin(a*5+2); y = R*np.sin(a); y = y+belakang*u**2.2*np.maximum(0, np.sin(a)); return np.stack([R*np.cos(a), y, z], -1)
    taruh(permukaan(fn, 60, 420, bh, 'rok'), induk=induk)
    if trim:
        P = fn(np.full(420, .985), np.linspace(0, 1, 420)); taruh(pipa(P+[0, 0, .012], .011, 'emas', putus=True), induk=induk); P = fn(np.full(420, .93), np.linspace(0, 1, 420)); taruh(pipa(P*[1.012, 1.012, 1], .005, 'emas', putus=True), induk=induk)
        P = [(r0*1.06*math.cos(a), r0*1.06*math.sin(a), pinggang) for a in np.linspace(0, TAU, 60)]; taruh(pipa(P, .016, 'emas', putus=True), induk=induk)
    def bd(u, w): a = w*TAU; z = pinggang+u*.30; R = r0*(1.0-.12*np.sin(u*math.pi))+.085*u**2+.004*np.sin(a*30); return np.stack([R*np.cos(a), R*np.sin(a), z], -1)
    taruh(permukaan(bd, 24, 140, bh, 'badan'), induk=induk)
    def rl(u, w): a = w*TAU; R = r0+.085+.055*np.sin(u*math.pi)+.014*np.sin(a*24)*u; return np.stack([R*np.cos(a), R*np.sin(a), pinggang+.31-.10*u], -1)
    if kerah: taruh(permukaan(rl, 12, 260, bh, 'kerut'), induk=induk)

def mahkota(induk=None, r=.30, bh='emas'):
    k = kosong(induk=induk); P = [(r*.97, 0), (r*1.05, .0), (r*1.07, .02), (r*1.03, .035), (r*1.02, .05), (r*1.02, .13), (r*1.03, .145), (r*1.07, .16), (r*1.05, .18), (r*.97, .18), (r*.97, 0)]; taruh(putaran(P, bh, 96, 'gelang', 35), induk=k)
    pm = [bahan_permata(c) for c in ('#c4001a', '#0b4fd0', '#0a8a4a')]
    for i in range(8):
        a = i/8*TAU; c, s = math.cos(a), math.sin(a); g = kosong((r*1.03*c, r*1.03*s, .17), (0, 0, math.degrees(a)), k)
        if i % 2 == 0:   # bunga lili
            taruh(putaran([(.0, 0), (.035, .01), (.03, .05), (.055, .11), (.03, .18), (0, .215)], bh, 20), (0, 0, 0), (0, 0, 0), (.45, 1, 1), induk=g)
            for sg in (-1, 1): q = np.linspace(0, 1, 16); taruh(pipa([(0, sg*(.02+.085*math.sin(v*2.2)), .04+.13*v-.05*v**3*1.6) for v in q], .017, bh), induk=g); taruh(putaran([(0, -.024), (.018, -.016), (.024, 0), (.018, .016), (0, .024)], bh, 14), (0, sg*.095, .125), induk=g)
            taruh(putaran([(0, -.04), (.03, -.02), (.034, 0), (.03, .02), (0, .04)], pm[0], 10, sudut=20), (.022, 0, .085), (0, 90, 0), (1, .75, .5), induk=g)
        else: taruh(putaran([(.012, 0), (.02, .02), (.012, .07), (.02, .08)]+[(.034*math.cos(q), .11+.034*math.sin(q)) for q in np.linspace(-1.1, 1.57, 9)], bh, 20), induk=g)
    for i in range(16):
        a = (i+.5)/16*TAU; taruh(putaran([(0, -.028), (.022, -.014), (.026, 0), (.022, .014), (0, .028)], pm[1+(i % 2)], 8, sudut=15), (r*1.035*math.cos(a), r*1.035*math.sin(a), .09), (0, 90, math.degrees(a)), (1, .8, .5), induk=k)
    for i in range(40):
        for z in (.04, .14): a = i/40*TAU; taruh(_butir(bh), (r*1.04*math.cos(a), r*1.04*math.sin(a), z), induk=k)
    for i in range(4):
        a = i/4*TAU+0; q = np.linspace(0, 1, 26); taruh(pipa([((r*1.0*math.cos(v*1.57)**.55 if v < 1 else 0)*math.cos(a), (r*1.0*math.cos(v*1.57)**.55 if v < 1 else 0)*math.sin(a), .20+.27*math.sin(v*1.57)-.03*math.exp(-((v-1)/.18)**2)) for v in q], .016, bh), induk=k)
        for v in np.linspace(.12, .85, 7): taruh(_butir('mutiara'), (r*1.045*math.cos(v*1.57)**.55*math.cos(a), r*1.045*math.cos(v*1.57)**.55*math.sin(a), .215+.27*math.sin(v*1.57)), (0, 0, 0), 2., induk=k)
    taruh(putaran([(.0, .43), (.03, .43)]+[(.045*math.cos(q), .485+.045*math.sin(q)) for q in np.linspace(-1.2, 1.4, 12)]+[(0, .53)], bh, 24), induk=k)
    for a, b in (((-.011, -.011, .52), (.011, .011, .63)), ((-.045, -.0105, .567), (.045, .0105, .589))): balok(a, b, bh, .004).parent = k
    def tp(u, w): a = w*TAU; R = r*.95*np.cos(u*math.pi/2)**.5*(1+.03*np.sin(a*8)); return np.stack([R*np.cos(a), R*np.sin(a), .12+.25*np.sin(u*math.pi/2)*(1+.05*np.cos(a*8))], -1)
    taruh(permukaan(tp, 24, 96, 'beludru', 'topi'), induk=k); return k
_BT = {}
def _butir(bh):
    if bh in _BT:
        try: _BT[bh].name; return _BT[bh]
        except ReferenceError: pass
    _BT[bh] = putaran([(0, -.0085)]+[(.0085*math.cos(q), .0085*math.sin(q)) for q in np.linspace(-1.2, 1.2, 6)]+[(0, .0085)], bh, 10); return _BT[bh]
def bahan_permata(w):
    b = Bahan('permata'+w, w, .04, 0., Coat_Weight=1., Specular_IOR_Level=1.); b.atur('Emission Color', hexa(w)); b.atur('Emission Strength', .25); return b.m
def _r_mutiara(): return Bahan('mutiara', '#e9e2d6', .18, 0., Coat_Weight=.8)
_RESEP['mutiara'] = _r_mutiara

def lilin(lok, h=.22, r=.028, induk=None, bh_api=True):
    g = kosong(lok, induk=induk); rs = random.Random(hash(lok) % 9999); P = [(0, 0), (r*1.25, 0), (r*1.1, .02), (r, .05), (r, h-.02), (r*.95, h), (r*.7, h-.006), (0, h-.012)]; taruh(putaran(P, 'lilin', 18, fr=lambda T, Z, R: 1+.10*np.sin(T*3+Z*9)*np.sin(Z*30)), induk=g)
    f = taruh(putaran([(0, 0), (.0085, .008), (.0125, .025), (.0085, .055), (.003, .083), (0, .092)], 'api', 12), (0, 0, h+.004), induk=g); ph = rs.random()*9; b = rs.uniform(.85, 1.15)
    def hid(t): s = b*(1+.14*math.sin(t*13+ph)+.09*math.sin(t*29+ph*3)); f.scale = (b, b, s); f.rotation_euler = (.13*math.sin(t*7+ph), .13*math.sin(t*9+ph*2), 0); return [(None, f)]
    _HIDUP.append(hid); return g
def kandelabra(lok, tinggi=1.5, cabang=5, kuat=9., putar=0., lampunya=True):
    kuat *= KABUT.get('skala', 1.)**2.4; g = kosong(lok, (0, 0, putar)); P = [(0, 0), (.20, 0), (.21, .02), (.17, .045), (.07, .07), (.035, .12), (.05, .17), (.028, .22), (.024, tinggi*.5), (.045, tinggi*.5+.03), (.024, tinggi*.5+.06), (.022, tinggi-.12), (.05, tinggi-.08), (.02, tinggi-.04), (.055, tinggi), (0, tinggi)]; taruh(putaran(P, 'emas', 28), induk=g); lilin((0, 0, tinggi), .20, induk=g)
    for i in range(cabang-1):
        a = i/(cabang-1)*TAU; q = np.linspace(0, 1, 20); R = .30; taruh(pipa([(R*v*math.cos(a), R*v*math.sin(a), tinggi-.22-.12*math.sin(v*math.pi)+.13*v) for v in q], .012, 'emas'), induk=g); p = (R*math.cos(a), R*math.sin(a), tinggi-.09); taruh(putaran([(0, 0), (.02, 0), (.05, .02), (.052, .03), (0, .025)], 'emas', 18), p, induk=g); lilin((p[0], p[1], p[2]+.02), .15+.03*(i % 3), induk=g)
    if lampunya: l = lampu('POINT', (lok[0], lok[1], lok[2]+tinggi+.34), kuat, '#ff9a45', .12); ph = lok[1]*3+lok[0]; _HIDUP.append(lambda t: [(setattr(l.data, 'energy', kuat*(1+.12*math.sin(t*11+ph)+.08*math.sin(t*23+ph))), ('energy', l.data))])
    return g

def berkas_cahaya(dari, ke, r0, r1, warna='#8fb4ff', kuat=.25, n=48):
    """Berkas cahaya kerucut lembut, tanpa volume, jadi tidak berbintik."""
    b = Bahan('berkas', '#000'+'000', 1.); lw = b.n('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = b.mat('POWER', b.mat('SUBTRACT', 1., lw.outputs['Facing']), 2.6); c = b.n('ShaderNodeTexCoord'); s = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(c.outputs['UV'], s.inputs[0]); v = s.outputs[1]; g = b.mat('MULTIPLY', b.rentang(v, 0, .12), b.rentang(v, 1., .35)); d = b.rentang(b.derau(1.4, 4, .6, koor=b.koor('Object', (1.6, 1.6, .35))), .25, .75, .45, 1.2); q = b.mat('MULTIPLY', b.mat('MULTIPLY', f, g), b.mat('MULTIPLY', d, kuat))
    e = b.n('ShaderNodeEmission'); e.inputs[0].default_value = hexa(warna); b.nt.links.new(q, e.inputs[1]); t = b.n('ShaderNodeBsdfTransparent'); ad = b.n('ShaderNodeAddShader'); b.nt.links.new(e.outputs[0], ad.inputs[0]); b.nt.links.new(t.outputs[0], ad.inputs[1]); lp = b.n('ShaderNodeLightPath'); mx = b.n('ShaderNodeMixShader'); b.nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t2 = b.n('ShaderNodeBsdfTransparent'); b.nt.links.new(t2.outputs[0], mx.inputs[1]); b.nt.links.new(ad.outputs[0], mx.inputs[2]); b.nt.links.new(mx.outputs[0], b.o.inputs[0])
    A, B = Vector(dari), Vector(ke); L = (B-A).length; me = putaran([(r0+(r1-r0)*i/20, L*i/20) for i in range(21)], b.m, n); o = taruh(me, dari, nama='berkas'); o.rotation_euler = (B-A).to_track_quat('Z', 'Y').to_euler(); o.visible_shadow = False; o.visible_glossy = False; o.visible_diffuse = False; return o, b

def debu(n, kotak, warna='#ffd9a0', kuat=5., ukur=(.003, .008), naik=.12, benih=1, bh=None):
    rs = random.Random(benih); m = bh or pijar('debu%d' % benih, warna, kuat).m; me = putaran([(0, -1), (.8, -.5), (.8, .5), (0, 1)], m, 6); O = []
    for i in range(n):
        p = [rs.uniform(a, b) for a, b in zip(*kotak)]; o = taruh(me, p, sk=rs.uniform(*ukur), nama='debu'); o.visible_shadow = False; O.append((o, p, rs.random()*9, rs.uniform(.4, 1.5)))
    a, b = kotak
    def hid(t):
        r = []
        for o, p, ph, v in O: z = a[2]+(p[2]-a[2]+naik*v*t) % (b[2]-a[2]); o.location = (p[0]+.12*math.sin(t*.7*v+ph), p[1]+.12*math.cos(t*.6*v+ph*2), z); r.append((None, o))
        return r
    _HIDUP.append(hid); return O

# ---------- katedral ----------
def _kaca():
    b = Bahan('kacapatri', '#000000', .3); c = b.koor('UV', (1, 1, 1)); v = b.n('ShaderNodeTexVoronoi', feature='F1'); v.inputs['Scale'].default_value = 5.; b.nt.links.new(c, v.inputs['Vector']); e = b.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); e.inputs['Scale'].default_value = 5.; b.nt.links.new(c, e.inputs['Vector']); s = b.n('ShaderNodeSeparateColor'); b.nt.links.new(v.outputs['Color'], s.inputs[0]); r = b.n('ShaderNodeValToRGB'); b.nt.links.new(s.outputs[0], r.inputs[0]); R = r.color_ramp; R.interpolation = 'CONSTANT'
    W = [(0, '#1c4fae'), (.3, '#2f7fd6'), (.52, '#0f2f7a'), (.7, '#7fc0ea'), (.82, '#b07a2a'), (.92, '#8a1626')]; R.elements[0].position = 0; R.elements[0].color = hexa(W[0][1]); R.elements[1].position = W[1][0]; R.elements[1].color = hexa(W[1][1])
    for p, w in W[2:]: q = R.elements.new(p); q.color = hexa(w)
    g = b.rentang(e.outputs[0], .012, .03); em = b.n('ShaderNodeEmission'); b.nt.links.new(r.outputs[0], em.inputs[0]); b.nt.links.new(b.mat('MULTIPLY', g, b.rentang(s.outputs[1], 0, 1, .5, 1.7)), em.inputs[1]); b.nt.links.new(em.outputs[0], b.o.inputs[0]); return b
_RESEP['kacapatri'] = _kaca
def jendela(W, h, z0, me_cache={}):
    """Kaca patri lebar W, kaki lengkung setinggi h, dengan rangka batu. Menghadap -y, tengah x=0."""
    P = lengkung_runcing(W, h, 14, z0); n = len(P); v = [(0, 0, h)]+[(x, 0, z) for x, z in P]; f = [(0, i+1, i+2) for i in range(n-1)]+[(0, n, 1)]; uv = [(x/W+.5, z/W) for x, _, z in v]; g = [jala('kaca', v, f, 'kacapatri', False, uv)]
    g.append(pipa([(x, -.03, z) for x, z in P], W*.055, 'pilar', putus=True)); g.append(pipa([(x*1.13, -.06, h+(z-h)*1.13 if z > h else z) for x, z in P], W*.05, 'pilar', putus=True))
    for sx in (-1, 1): g.append(pipa([(sx*W/4+x, -.03, z) for x, z in lengkung_runcing(W/2, h-.05, 8, z0)], W*.026, 'pilar', putus=True))
    zc = h+W*.47; g.append(pipa([(W*.19*math.cos(a), -.03, zc+W*.19*math.sin(a)) for a in np.linspace(0, TAU, 30)[:-1]], W*.026, 'pilar', putus=True))
    for i in range(6): a = i/6*TAU; g.append(pipa([(0, -.03, zc), (W*.19*math.cos(a), -.03, zc+W*.19*math.sin(a))], W*.012, 'pilar'))
    for z in np.arange(z0+.6, h, .6): g.append(pipa([(-W/2, -.02, z), (W/2, -.02, z)], W*.010, 'besi'))
    return g
def katedral(panjang=7, jarak=3.2, lebar=2.75, samping=2.2, tinggi=5.2, apse=True):
    """Lorong tengah selebar 2*lebar, tiang tiap jarak, jendela di kedua sisi dan di ujung."""
    Y0 = -jarak; Y1 = panjang*jarak; lt = jala('lantai', [(-9, Y0-4, 0), (9, Y0-4, 0), (9, Y1+4, 0), (-9, Y1+4, 0)], [(0, 1, 2, 3)], 'lantai', False); taruh(lt)
    sh = lambda T, Z, R: 1+.16*np.abs(np.cos(T*4))**.6-.08; P = [(.52, 0), (.54, .02), (.54, .16), (.50, .20), (.46, .24), (.48, .29), (.44, .34), (.36, .40), (.33, .46), (.33, tinggi-.35), (.36, tinggi-.33), (.38, tinggi-.28), (.35, tinggi-.24), (.42, tinggi-.10), (.52, tinggi-.02), (.54, tinggi), (.54, tinggi+.10), (.30, tinggi+.12)]
    kol = putaran(P, 'pilar', 64, 'tiang', 45, fr=lambda T, Z, R: np.where((Z > .4) & (Z < tinggi-.3), sh(T, Z, R), 1.)); W = 2*lebar; rusuk = pipa([(x, 0, z) for x, z in lengkung_runcing(W, tinggi, 20, tinggi)], .13, 'pilar'); rs2 = pipa([(0, x, z) for x, z in lengkung_runcing(jarak, tinggi, 14, tinggi)], .13, 'pilar')
    jd = jendela(1.7, 3.7, 1.35); wl = samping+lebar
    for i in range(panjang+1):
        y = i*jarak-jarak*.5
        for sx in (-1, 1): taruh(kol, (sx*lebar, y, 0), (0, 0, 22))
        taruh(rusuk, (0, y, 0))
        if i < panjang:
            for sx in (-1, 1):
                taruh(rs2, (sx*lebar, y+jarak/2, 0))
                for g in jd: taruh(g, (sx*(wl-.06), y+jarak/2, 0), (0, 0, -90*sx))
            D = [Vector((-lebar, y, tinggi)), Vector((lebar, y+jarak, tinggi))]
            for A, B in ((D[0], D[1]), (Vector((lebar, y, tinggi)), Vector((-lebar, y+jarak, tinggi)))): taruh(pipa([tuple(A.lerp(B, u)+Vector((0, 0, W*.866*math.sqrt(max(0, 1-((1-2*abs(u-.5))*.0+(2*abs(u-.5))**1.7)))))) for u in np.linspace(0, 1, 24)], .09, 'pilar'))
    for sx in (-1, 1): q = [(sx*wl, Y0-3, 0), (sx*wl, Y1+3, 0), (sx*wl, Y1+3, 9), (sx*wl, Y0-3, 9)]; taruh(jala('tembok', q, [(0, 1, 2, 3)], 'batu', False))
    A = lengkung_runcing(W+.2, tinggi+.05, 14, tinggi+.05)[1:-1]; m = len(A); taruh(jala('langit', [(x, y, z) for y in (Y0-3, Y1+3) for x, z in A], [(i, i+1, m+i+1, m+i) for i in range(m-1)], 'batu', True))
    if apse:
        ye = Y1-jarak*.5+1.2; taruh(jala('ujung', [(-9, ye, 0), (9, ye, 0), (9, ye, 11), (-9, ye, 11)], [(0, 1, 2, 3)], 'batu', False))
        for x, w, h, z0 in ((0, 2.5, 4.6, 1.5), (-1.95, 1.05, 4.2, 1.7), (1.95, 1.05, 4.2, 1.7)):
            for g in jendela(w, h, z0): taruh(g, (x, ye-.06, 0))
        return ye

# ---------- cermin ----------
def bingkai_cermin(a=.72, b=1.12, zc=1.42, bh='emas'):
    """Bingkai oval berukir. Kaca tidak termasuk, supaya bisa dijadikan jendela ke dunia lain."""
    g = kosong((0, 0, zc)); T = np.linspace(0, TAU, 160)[:-1]
    def cincin(u, w, prof):
        th = u*TAU; d, h = prof(w, th); return np.stack([(a+d)*np.cos(th), h, (b+d)*np.sin(th)], -1)
    taruh(permukaan(lambda u, w: cincin(u, w, lambda w, th: (.02+.15*w, -.03-.075*np.sin(w*math.pi)**.6-.016*np.sin(w*math.pi*4)**2)), 200, 26, bh, 'bingkai'), induk=g)
    for q, r, n in ((.012, .013, 110), (.175, .015, 120)):
        me = putaran([(0, -r)]+[(r*math.cos(x), r*math.sin(x)) for x in np.linspace(-1.2, 1.2, 6)]+[(0, r)], bh, 10)
        for i in range(n): th = i/n*TAU; taruh(me, ((a+q)*math.cos(th), -.045, (b+q)*math.sin(th)), induk=g)
    dn = putaran([(0, 0), (.02, .01), (.03, .04), (.022, .08), (0, .13)], bh, 14)
    for i in range(44): th = i/44*TAU; o = taruh(dn, ((a+.10)*math.cos(th), -.10, (b+.10)*math.sin(th)), (0, 90-math.degrees(th)+(35 if i % 2 else -35), 0), (1, .5, 1), induk=g)
    def ulir(cx, cz, s, m, rot=0., p=2.2):
        q = np.linspace(0, 1, 46); P = []
        for v in q: an = m*v*p*math.pi+rot; R = s*(1-v*.85); P.append((cx+m*0+R*math.cos(an), -.07-.02*v, cz+R*math.sin(an)))
        taruh(pipa(P, .021*(s/.16)**.5, bh), induk=g); taruh(putaran([(0, -.03), (.03, 0), (0, .03)], bh, 14), P[-1], induk=g)
    for m in (-1, 1):
        ulir(m*.17, b+.25, .15, m, math.pi/2*1.0); ulir(m*.38, b+.12, .11, -m, math.pi/2); ulir(m*.20, -b-.23, .13, -m, -math.pi/2); ulir(m*(a+.23), .16, .12, m, -math.pi/2); ulir(m*(a+.23), -.16, .12, -m, math.pi/2)
    k = mahkota(g, .13); k.location = (0, -.05, b+.26); return g

def kaca_cermin(a=.735, b=1.135, zc=1.42, kasar=.02):
    """Kaca tembus pandang tipis dengan sedikit pantulan, dipasang di depan dunia cermin."""
    m = Bahan('kacacermin', '#ffffff', kasar, 0., kabut=0); gl = m.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = kasar; tr = m.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.82, .9, .95, 1); fr = m.n('ShaderNodeMixShader'); fr.inputs[0].default_value = .07; m.nt.links.new(tr.outputs[0], fr.inputs[1]); m.nt.links.new(gl.outputs[0], fr.inputs[2]); m.nt.links.new(fr.outputs[0], m.o.inputs[0]); T = np.linspace(0, TAU, 97)[:-1]; return taruh(jala('kc', [(0, 0, zc)]+[(a*math.cos(t), 0, zc+b*math.sin(t)) for t in T], [(0, 1+i, 1+(i+1) % 96) for i in range(96)], m.m, False))

def pecahan(a=.735, b=1.135, zc=1.42, n=150, benih=5, pusat=(0., .15), tebal=.014):
    """Kaca oval dipecah jadi serpihan Voronoi yang lebih rapat di titik hantam. Hasil: [(objek, titik pusat)]."""
    from scipy.spatial import Voronoi
    rs = np.random.RandomState(benih); P = []
    while len(P) < n:
        r = rs.rand()**1.5*1.15; th = rs.rand()*TAU; p = np.array([pusat[0]+a*r*math.cos(th), pusat[1]+b*r*math.sin(th)])
        if (p[0]/a)**2+(p[1]/b)**2 < 1: P.append(p)
    P = np.array(P); far = [(40*math.cos(t), 40*math.sin(t)) for t in np.linspace(0, TAU, 17)[:-1]]; V = Voronoi(np.r_[P, far]); O = []
    ov = [(a*math.cos(t), b*math.sin(t)) for t in np.linspace(0, TAU, 73)[:-1]]
    def potong(S, C):
        for (x0, y0), (x1, y1) in zip(C, C[1:]+C[:1]):
            R = []; sd = lambda p: (x1-x0)*(p[1]-y0)-(y1-y0)*(p[0]-x0)
            for p, q in zip(S, S[1:]+S[:1]):
                A, B_ = sd(p), sd(q)
                if A >= 0: R.append(p)
                if A*B_ < 0: u = A/(A-B_); R.append((p[0]+(q[0]-p[0])*u, p[1]+(q[1]-p[1])*u))
            S = R
            if len(S) < 3: return []
        return S
    for i in range(n):
        r = V.regions[V.point_region[i]]
        if -1 in r or len(r) < 3: continue
        S = [tuple(V.vertices[q]) for q in r]; ar = sum(p[0]*q[1]-p[1]*q[0] for p, q in zip(S, S[1:]+S[:1])); S = S if ar > 0 else S[::-1]; S = potong(S, ov)
        if len(S) < 3: continue
        c = np.mean(S, 0); m = len(S); q = [((x-c[0])*.985, (y-c[1])*.985) for x, y in S]; v = [(x, -tebal/2, z) for x, z in q]+[(x, tebal/2, z) for x, z in q]; f = [tuple(range(m)), tuple(range(2*m-1, m-1, -1))]+[(j, m+j, m+(j+1) % m, (j+1) % m) for j in range(m)]; me = jala('serpih', v, f, 'cermin', False); me.materials.append(bahan('tepikaca'))
        for pl in me.polygons[2:]: pl.material_index = 1
        O.append((taruh(me, (c[0], 0, zc+c[1])), c))
    return O
