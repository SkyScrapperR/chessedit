"""Perabot ruang: kabut, langit, hujan, petir, panji, dan kata 3D."""
from .benda import *
from . import benda as B, dasar as A
from .pahat import *
from mathutils import Matrix, Vector
def letup(t, a, d=.26):
    'Skala huruf: muncul cepat, lewat sedikit, lalu diam.'
    u = (t-a+.045)/d; return .001 if u <= 0 else (1. if u >= 1 else 1+2.2*(u-1)**3+1.2*(u-1)**2)
def suasana(s, warna_kabut='#0a1428', rapat=.03):
    q = KABUT.get('skala', 1.); KABUT.update(warna=hexa(warna_kabut), rapat=rapat/q, mulai=2.*q); s.world.node_tree.nodes['Background'].inputs[0].default_value = hexa('#1a2a4a'); s.world.node_tree.nodes['Background'].inputs[1].default_value = .12
def karpet(y0, y1, w=.62):
    taruh(permukaan(lambda u, v: np.stack([(v-.5)*2*w, y0+(y1-y0)*u, .012+.006*np.sin(u*170+np.sin(v*9))*np.exp(-((v-.5)/.6)**2)], -1), 400, 12, 'beludru', 'karpet'))
    for sx in (-1, 1): balok((sx*w*.93-.018, y0, .0), (sx*w*.93+.018, y1, .021), 'emas', .003)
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
