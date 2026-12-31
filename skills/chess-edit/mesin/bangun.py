"""Menjalankan satu bidikan di Blender: bangun dunia, kunci gerak tiap bingkai, lalu Cycles."""
import os, time
from .dasar import *
from . import benda as B

def jalankan(film, i, luar, lebar, sampel, hanya=None, kabur=.5):
    """Menggambar bidikan ke-i. hanya = daftar nomor bingkai di dalam bidikan. Bingkai yang sudah ada dilewati."""
    segarkan(); B._HIDUP.clear(); B._BT.clear(); a = time.time(); fps = film.fps; i0, i1 = film.bingkai(i); n = i1-i0; s = bersih(); gerak = film.bd[i][2](s); s.render.fps = fps; s.frame_start = 0; s.frame_end = n-1
    seri = range(-1, n+1) if hanya is None else sorted({f+d for f in hanya for d in (-1, 0, 1)})
    for f in seri:
        t = (i0+f)/fps; ob = set(gerak(t) or []); ob.add(s.camera)
        for g in B._HIDUP:
            for q in g(t-s.get('geser', 0.)) or []:
                x = q[1]
                if isinstance(x, bpy.types.ShapeKey): x.keyframe_insert('value', frame=f)
                elif isinstance(x, tuple): x[1].keyframe_insert(x[0], frame=f)
                else: ob.add(x)
        for o in ob:
            if isinstance(o, tuple): o[0].keyframe_insert(o[1], frame=f); continue
            for q in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(q, frame=f)
            if o.type == 'CAMERA': o.data.keyframe_insert('lens', frame=f); o.data.dof.keyframe_insert('focus_distance', frame=f)
    r = s.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = lebar, int(round(lebar*film.rasio[1]/film.rasio[0]/2)*2), 100; r.use_persistent_data = True; r.use_motion_blur = kabur > 0; r.motion_blur_shutter = kabur; r.image_settings.file_format = 'PNG'
    c = s.cycles; c.device = perangkat(); c.samples = sampel; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 20.; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = 1.; c.use_light_tree = False; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'FAST'   # dua kali lebih cepat, bedanya tidak terlihat
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; os.makedirs(luar, exist_ok=True); print('  dunia siap %.1f detik' % (time.time()-a), flush=True)
    for f in (range(n) if hanya is None else hanya):
        p = os.path.join(luar, '%04d.png' % f)
        if os.path.exists(p): continue
        a = time.time(); s.frame_set(f); gerak((i0+f)/fps); s.frame_set(f); _catat(s, os.path.join(luar, '%04d.json' % f)); r.filepath = p+'.sementara.png'; bpy.ops.render.render(write_still=True); os.replace(p+'.sementara.png', p); print('  bingkai %d dari %d, %.1f detik' % (f+1, n, time.time()-a), flush=True)

def _catat(s, p):
    """Letak tokoh dan kata di layar pada bingkai ini, dipakai pasca untuk menyinari tokoh dan pemeriksa untuk menilai gambarnya. (kiri, kanan, bawah, atas), 0 sampai 1."""
    import json; from .tata import _kotak, _titik
    k = s.camera; bpy.context.view_layer.update(); f = s.get('fokus'); d = {}
    if f:
        x, y, z0, z1, r = f; q = _kotak(s, k, [Vector((x+a*r, y+b*r, z)) for a in (-1, 1) for b in (-1, 1) for z in (z0, z1)])
        if q[4] > 0: m = (q[1]-q[0])*.14; d['tokoh'] = [round(v, 3) for v in (q[0]+m, q[1]-m, q[2], q[3])]; d['besar'] = round(q[3]-q[2], 3)
    d['kata'] = [[round(v, 3) for v in _kotak(s, k, _titik(o))[:4]] for o in s.objects if o.type == 'FONT' and o.matrix_world.to_scale().x > .9*o.get('ukur', 1.)]
    json.dump(d, open(p, 'w'))

_PR = None
def perangkat():
    """GPU kalau Blender menemukannya, kalau tidak prosesor."""
    global _PR
    if _PR: return _PR
    _PR = 'CPU'
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        for jenis in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
            try: p.compute_device_type = jenis
            except TypeError: continue
            p.get_devices(); g = [d for d in p.devices if d.type == jenis]
            if g:
                for d in p.devices: d.use = d.type == jenis
                _PR = 'GPU'; print('  memakai kartu grafis:', g[0].name); break
    except Exception: pass
    return _PR
