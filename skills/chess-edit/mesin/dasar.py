"""Alat bantu Blender untuk chess edit: bahan, benda, kunci gerak, kamera. Koordinat: x kanan, y menjauh, z atas."""
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, Euler
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'font')
TAU = 2*math.pi

def hexa(h, a=1.):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]; return tuple((q/12.92 if q <= .04045 else ((q+.055)/1.055)**2.4) for q in c)+(a,)
def halus(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def kunci(t, *p):
    """kunci(t, (t0,v0), (t1,v1), ...) dengan peralihan halus. v boleh angka atau tuple."""
    if t <= p[0][0]: return p[0][1]
    for a, b in zip(p, p[1:]):
        if t <= b[0]:
            u = halus((t-a[0])/(b[0]-a[0]))
            return tuple(x+(y-x)*u for x, y in zip(a[1], b[1])) if isinstance(a[1], (tuple, list)) else a[1]+(b[1]-a[1])*u
    return p[-1][1]
def keluar(x, p=3): x = min(1, max(0, x)); return 1-(1-x)**p

def bersih():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    s = bpy.context.scene
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    return s

# ---------- bahan ----------
KABUT = dict(warna=(.02, .03, .05, 1), rapat=.0, mulai=0.)
def _sim(nt, tipe, **k):
    n = nt.nodes.new(tipe)
    for a, b in k.items():
        if a.startswith('i_'): n.inputs[a[2:].replace('_', ' ')].default_value = b
        else: setattr(n, a, b)
    return n
class Bahan:
    """Pembungkus pohon simpul. b.p = Principled, b.nt = pohon."""
    def __init__(b, nama, warna='#888888', kasar=.5, logam=0., kabut=1., **k):
        b.m = bpy.data.materials.new(nama); b.m.use_nodes = True; nt = b.nt = b.m.node_tree; nt.nodes.clear()
        b.p = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.o = nt.nodes.new('ShaderNodeOutputMaterial')
        b.atur('Base Color', hexa(warna) if isinstance(warna, str) else warna); b.atur('Roughness', kasar); b.atur('Metallic', logam)
        for a, v in k.items(): b.atur(a.replace('_', ' '), hexa(v) if isinstance(v, str) else v)
        b.keluar(b.p.outputs[0], kabut); b.m.diffuse_color = b.p.inputs['Base Color'].default_value
    def atur(b, a, v): b.p.inputs[a].default_value = v
    def keluar(b, sh, kabut=1.):
        nt = b.nt
        if KABUT['rapat'] <= 0 or kabut <= 0: nt.links.new(sh, b.o.inputs[0]); return
        cd = b.n('ShaderNodeCameraData'); q = b.mat('SUBTRACT', cd.outputs['View Distance'], KABUT['mulai']); q = b.mat('MAXIMUM', q, 0.); q = b.mat('MULTIPLY', q, -KABUT['rapat']*kabut); q = b.mat('EXPONENT', q); q = b.mat('SUBTRACT', 1., q)
        lp = b.n('ShaderNodeLightPath'); q = b.mat('MULTIPLY', q, lp.outputs['Is Camera Ray'])
        e = b.n('ShaderNodeEmission'); e.inputs[0].default_value = KABUT['warna']; mx = b.n('ShaderNodeMixShader'); nt.links.new(q, mx.inputs[0]); nt.links.new(sh, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], b.o.inputs[0])
    def n(b, tipe, **k): return _sim(b.nt, tipe, **k)
    def sam(b, a, inp):
        if hasattr(a, 'is_output'): b.nt.links.new(a, inp)
        else: inp.default_value = a
    def mat(b, op, x, y=None, z=None):
        n = b.n('ShaderNodeMath', operation=op); b.sam(x, n.inputs[0])
        if y is not None: b.sam(y, n.inputs[1])
        if z is not None: b.sam(z, n.inputs[2])
        return n.outputs[0]
    def koor(b, ruang='Object', skala=(1, 1, 1), putar=(0, 0, 0)):
        c = b.n('ShaderNodeTexCoord'); m = b.n('ShaderNodeMapping'); b.nt.links.new(c.outputs[ruang], m.inputs[0]); m.inputs['Scale'].default_value = skala; m.inputs['Rotation'].default_value = putar; return m.outputs[0]
    def derau(b, skala=5., rinci=6., kasar=.55, bengkok=0., koor=None):
        n = b.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = skala; n.inputs['Detail'].default_value = rinci; n.inputs['Roughness'].default_value = kasar; n.inputs['Distortion'].default_value = bengkok; b.nt.links.new(koor or b.koor(), n.inputs['Vector']); return n.outputs[0]
    def rentang(b, x, a, c, d=0., e=1.):
        n = b.n('ShaderNodeMapRange'); n.inputs[1].default_value = a; n.inputs[2].default_value = c; n.inputs[3].default_value = d; n.inputs[4].default_value = e; b.sam(x, n.inputs[0]); return n.outputs[0]
    def campur(b, f, x, y):
        n = b.n('ShaderNodeMix', data_type='RGBA'); I = [i for i in n.inputs if i.enabled]; b.sam(f, I[0]); b.sam(hexa(x) if isinstance(x, str) else x, I[1]); b.sam(hexa(y) if isinstance(y, str) else y, I[2]); return [o for o in n.outputs if o.enabled][0]
    def tonjol(b, h, kuat=.3, jarak=.02):
        n = b.n('ShaderNodeBump'); n.inputs['Strength'].default_value = kuat; n.inputs['Distance'].default_value = jarak; b.nt.links.new(h, n.inputs['Height']); b.nt.links.new(n.outputs[0], b.p.inputs['Normal']); return n
    def ke(b, x, a): b.nt.links.new(x, b.p.inputs[a])

_BH = {}
def bahan(nama, **k):
    if nama in _BH:
        try: _BH[nama].name; return _BH[nama]
        except ReferenceError: pass
    b = _RESEP[nama](**k); _BH[nama] = b.m; return b.m
def _hitam():
    b = Bahan('hitam', '#0b0a0c', .2, Coat_Weight=.6, Coat_Roughness=.08); d = b.derau(7, 8, .65); g = b.derau(60, 3, .6, koor=b.koor(skala=(1, 1, .08))); r = b.mat('ADD', b.rentang(d, .35, .7, .14, .42), b.rentang(g, .5, .8, 0, .12)); b.ke(r, 'Roughness')
    ge = b.n('ShaderNodeNewGeometry'); w = b.rentang(ge.outputs['Pointiness'], .515, .56); w = b.mat('MULTIPLY', w, b.rentang(d, .4, .62)); b.ke(b.campur(w, '#0b0a0c', '#6b5a48'), 'Base Color'); b.tonjol(b.derau(30, 6), .06, .01); return b
def _putih():
    b = Bahan('putih', '#e9dfcc', .32, Subsurface_Weight=.12, Coat_Weight=.35, Coat_Roughness=.15); b.p.inputs['Subsurface Radius'].default_value = (.08, .05, .03); d = b.derau(6, 9, .62, .8); v = b.derau(2.2, 9, .7, 3.); vein = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', v, .5)), 0, .018)); c = b.campur(b.rentang(d, .35, .7), '#efe6d5', '#cdbd9f'); c = b.campur(b.mat('MULTIPLY', vein, .55), c, '#5a4a38')
    ge = b.n('ShaderNodeNewGeometry'); k = b.rentang(ge.outputs['Pointiness'], .485, .44); b.ke(b.campur(b.mat('MULTIPLY', k, .6), c, '#4a3826'), 'Base Color'); b.ke(b.rentang(d, .3, .7, .22, .45), 'Roughness'); return b
def _emas():
    b = Bahan('emas', '#d79a3c', .22, 1.); d = b.derau(9, 8, .65); b.ke(b.rentang(d, .3, .7, .14, .42), 'Roughness'); ge = b.n('ShaderNodeNewGeometry'); k = b.rentang(ge.outputs['Pointiness'], .49, .43); b.ke(b.campur(b.mat('MULTIPLY', k, .85), '#e0a548', '#3a1e08'), 'Base Color'); b.tonjol(b.derau(40, 5), .08, .01); return b
def _besi():
    b = Bahan('besi', '#1c1b1d', .45, .9); b.ke(b.rentang(b.derau(12, 8), .3, .7, .3, .65), 'Roughness'); return b
def kain(nama, warna, gelap, skala=1.):
    b = Bahan(nama, warna, .85, Sheen_Weight=.6, Sheen_Roughness=.35); b.p.inputs['Sheen Tint'].default_value = hexa(warna); c = b.koor('UV', (60*skala, 60*skala, 1)); w1 = b.n('ShaderNodeTexWave', bands_direction='X'); w2 = b.n('ShaderNodeTexWave', bands_direction='Y')
    for w in (w1, w2): b.nt.links.new(c, w.inputs[0]); w.inputs['Scale'].default_value = 1.; w.inputs['Distortion'].default_value = .6
    h = b.mat('ADD', w1.outputs[1], w2.outputs[1]); b.tonjol(h, .18, .004); d = b.derau(4, 7); b.ke(b.campur(b.rentang(d, .35, .7), warna, gelap), 'Base Color'); return b
def _batu():
    b = Bahan('batu', '#5a5550', .85); d = b.derau(1.6, 10, .62, .3); e = b.derau(14, 8, .7); b.ke(b.campur(b.rentang(d, .3, .72), '#6d675f', '#262322'), 'Base Color')
    br = b.n('ShaderNodeTexBrick'); mp = b.koor('Object', (1, 1, 1), (math.pi/2, 0, 0)); b.nt.links.new(mp, br.inputs['Vector']); br.inputs['Scale'].default_value = 1.; br.inputs['Mortar Size'].default_value = .012; br.inputs['Brick Width'].default_value = .9; br.inputs['Row Height'].default_value = .42; h = b.mat('ADD', b.mat('MULTIPLY', br.outputs[1], -1.2), b.mat('MULTIPLY', e, .8)); b.tonjol(h, .55, .04); return b
def _pilar():
    b = Bahan('pilar', '#6b645b', .7); d = b.derau(1.3, 10, .62, .3); e = b.derau(18, 8, .7); b.ke(b.campur(b.rentang(d, .3, .72), '#7c7469', '#2b2725'), 'Base Color'); b.tonjol(e, .35, .02); b.ke(b.rentang(d, .3, .7, .5, .85), 'Roughness'); return b
def _lantai():
    b = Bahan('lantai', '#222222', .12, Coat_Weight=.3); c = b.koor('Object'); ck = b.n('ShaderNodeTexChecker'); b.nt.links.new(c, ck.inputs[0]); ck.inputs['Scale'].default_value = 1.; v = b.derau(1.1, 10, .68, 2.6, c); ur = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', v, .5)), 0, .03)); d = b.derau(.8, 8, .6, .3, c)
    pu = b.campur(b.mat('MULTIPLY', ur, .6), b.campur(d, '#b9ae9c', '#81776a'), '#3a332c'); hi = b.campur(b.mat('MULTIPLY', ur, .5), '#0b0b0d', '#6a5c48'); b.ke(b.campur(ck.outputs[1], hi, pu), 'Base Color')
    sx = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(c, sx.inputs[0]); g = [b.mat('ABSOLUTE', b.mat('SUBTRACT', b.mat('FRACT', sx.outputs[i]), .5)) for i in (0, 1)]; gr = b.rentang(b.mat('MAXIMUM', *g), .485, .497); r = b.mat('ADD', b.rentang(b.derau(2.3, 9, .7, .5, c), .35, .7, .06, .32), b.mat('MULTIPLY', gr, .5)); b.ke(r, 'Roughness'); b.tonjol(b.mat('MULTIPLY', gr, -1.), .5, .02); return b
def _lilin():
    b = Bahan('lilin', '#e8d3a8', .45, Subsurface_Weight=.0); c = b.n('ShaderNodeTexCoord'); s = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(c.outputs['Generated'], s.inputs[0]); k = b.mat('POWER', s.outputs[2], 3.); b.atur('Emission Color', hexa('#ff8a2a')); b.ke(b.mat('MULTIPLY', k, 1.1), 'Emission Strength'); return b
def _api():
    b = Bahan('api', '#000000', 1.); c = b.n('ShaderNodeTexCoord'); s = b.n('ShaderNodeSeparateXYZ'); b.nt.links.new(c.outputs['Generated'], s.inputs[0]); e = b.n('ShaderNodeEmission'); b.nt.links.new(b.campur(s.outputs[2], '#ffb046', '#ff7a1e'), e.inputs[0]); e.inputs[1].default_value = 28.; b.nt.links.new(e.outputs[0], b.o.inputs[0]); return b
def pijar(nama, warna, kuat):
    b = Bahan(nama, '#000000', 1.); e = b.n('ShaderNodeEmission'); e.inputs[0].default_value = hexa(warna); e.inputs[1].default_value = kuat; b.nt.links.new(e.outputs[0], b.o.inputs[0]); b.e = e; return b
_RESEP = dict(hitam=_hitam, putih=_putih, emas=_emas, besi=_besi, batu=_batu, pilar=_pilar, lantai=_lantai, lilin=_lilin, api=_api, syal=lambda: kain('syal', '#d3141a', '#8a070c'), gaunputih=lambda: kain('gaunputih', '#e4d3ae', '#a98f5e', 1.4), cermin=lambda: Bahan('cermin', '#f2f6ff', .015, 1.), tepikaca=lambda: Bahan('tepikaca', '#9fd8d0', .1, 0., Emission_Color='#7fc4c0', Emission_Strength=.25), beludru=lambda: kain('beludru', '#7a0b14', '#30030a', 2.), gaun=lambda: kain('gaun', '#1b1d33', '#07070f', 1.4))
def segarkan(): _BH.clear()

# ---------- benda ----------
def jala(nama, v, f, bh=None, halus_=True, uv=None, sudut=None):
    me = bpy.data.meshes.new(nama); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.validate(); me.update()
    if halus_:
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
        if sudut: me.set_sharp_from_angle(angle=math.radians(sudut))
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); l.data.foreach_set('uv', np.asarray(uv)[li].ravel())
    if bh is not None: me.materials.append(bh if not isinstance(bh, str) else bahan(bh))
    return me
def taruh(me, lok=(0, 0, 0), rot=(0, 0, 0), sk=1., nama=None, induk=None):
    o = bpy.data.objects.new(nama or getattr(me, 'name', 'o'), me); bpy.context.scene.collection.objects.link(o); o.location = lok; o.rotation_euler = [math.radians(q) for q in rot]; o.scale = (sk, sk, sk) if isinstance(sk, (int, float)) else sk
    if induk: o.parent = induk
    return o
def kosong(lok=(0, 0, 0), rot=(0, 0, 0), induk=None): return taruh(None, lok, rot, 1., 'kosong', induk)
def las(o, d=1e-4):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o); bm.free(); return o
_BD = {}
def bidak(j, bh='hitam', tanpa_duri=False):
    k = (j, bh, tanpa_duri)
    if k in _BD:
        try: _BD[k].name; return _BD[k]
        except ReferenceError: pass
    from . import buah as B
    m = B.ratu_polos() if tanpa_duri else B.bidak3d(j); v = m['v'][:, :3]; v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]; me = las(jala('bidak_'+j, v, m['f'], bh)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(48)); _BD[k] = me; return me
def putaran(P, bh, n=64, nama='putaran', sudut=40, fr=None):
    """Profil [(r,z)] diputar di sumbu z. fr(theta,z,r)->pengali jari jari."""
    P = np.array(P, float); th = np.arange(n)/n*TAU; R, T = np.meshgrid(P[:, 0], th, indexing='ij'); Z = np.repeat(P[:, 1:2], n, 1)
    if fr is not None: R = R*fr(T, Z, R)
    v = np.stack([R*np.cos(T), R*np.sin(T), Z], -1).reshape(-1, 3); m = len(P); f = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(m-1) for j in range(n)]; uv = np.stack([T/TAU, np.repeat(np.linspace(0, 1, m)[:, None], n, 1)], -1).reshape(-1, 2)
    return jala(nama, v, f, bh, True, uv, sudut)
def permukaan(fn, nu, nv, bh, nama='kain', tutup=False):
    u, w = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); v = np.asarray(fn(u, w)).reshape(-1, 3); f = [(i*nv+j, (i+1)*nv+j, (i+1)*nv+j+1, i*nv+j+1) for i in range(nu-1) for j in range(nv-1)]; return jala(nama, v, f, bh, True, np.stack([u, w], -1).reshape(-1, 2))
def balok(a, b, bh, tumpul=.01, nama='balok'):
    a, b = np.array(a, float), np.array(b, float); v = [(x, y, z) for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]; f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]; me = jala(nama, v, f, bh, False); o = taruh(me)
    if tumpul: m = o.modifiers.new('b', 'BEVEL'); m.width = tumpul; m.segments = 2
    return o
def pipa(P, r, bh, nama='pipa', putus=False, res=3):
    c = bpy.data.curves.new(nama, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(P)-1)
    for q, p in zip(s.points, P): q.co = (*p, 1)
    s.use_cyclic_u = putus; c.materials.append(bahan(bh) if isinstance(bh, str) else bh); return c
def tulis(teks, bh, tinggi=.5, tebal=.04, font='PlayfairDisplaySC-Bold', lengkung=0., tumpul=.008):
    c = bpy.data.curves.new('teks_'+teks, 'FONT'); c.body = teks; c.size = tinggi; (setattr(c, 'font', bpy.data.fonts.load(os.path.join(FONT, font+'.ttf'), check_existing=True)) if font else setattr(c, 'offset', .012*tinggi)); c.align_x = 'CENTER'; c.extrude = tebal; c.bevel_depth = min(tumpul, .02*tinggi); c.offset = -.9*c.bevel_depth if font else c.offset; c.bevel_resolution = 2; c.materials.append(bahan(bh) if isinstance(bh, str) else bh)
    if lengkung:
        L = 1/abs(lengkung); k = bpy.data.curves.new('lk', 'CURVE'); k.dimensions = '3D'; s = k.splines.new('POLY'); a = np.linspace(-1.2, 1.2, 60); s.points.add(59)
        for q, w in zip(s.points, a): q.co = (L*math.sin(w), L*(math.cos(w)-1)*(1 if lengkung > 0 else -1), 0, 1)
        o = bpy.data.objects.new('lk', k); bpy.context.scene.collection.objects.link(o); c.follow_curve = o; c.align_x = 'CENTER'
    return c
def lampu(tipe, lok, kuat, warna='#ffffff', ukur=.1, arah=None, sudut=45, **k):
    d = bpy.data.lights.new('l', tipe); d.energy = kuat; d.color = hexa(warna)[:3]
    if tipe == 'AREA': d.size = ukur if not isinstance(ukur, tuple) else ukur[0]; (setattr(d, 'shape', 'RECTANGLE'), setattr(d, 'size_y', ukur[1])) if isinstance(ukur, tuple) else 0
    elif tipe == 'SUN': d.angle = ukur
    else: d.shadow_soft_size = ukur
    if tipe == 'SPOT': d.spot_size = math.radians(sudut); d.spot_blend = .6
    o = taruh(d, lok); o.visible_camera = False
    if arah is not None: hadap(o, arah)
    return o
def hadap(o, ke, miring=0.):
    d = Vector(ke)-o.location; q = d.to_track_quat('-Z', 'Y'); o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(math.radians(miring), 3, 'Z')).to_euler('XYZ', o.rotation_euler)
def kamera(fov=35):
    c = bpy.data.cameras.new('kam'); o = taruh(c); c.sensor_fit = 'VERTICAL'; c.angle = math.radians(fov); c.clip_start = .02; c.clip_end = 400; bpy.context.scene.camera = o; return o
