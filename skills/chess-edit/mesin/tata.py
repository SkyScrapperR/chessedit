"""Mata tanpa render: membangun tiap bidikan lalu menghitung letak kata dan tokoh di layar. Berguna untuk model yang tidak bisa melihat gambar."""
import math, numpy as np
from .dasar import *
from . import benda as B
from bpy_extras.object_utils import world_to_camera_view as layar
TEMBUS = ('berkas', 'debu', 'hujan', 'kelopak', 'alas', 'kaca', 'awan', 'langit', 'petir', 'cahaya', 'serbuk', 'tetes', 'bulir', 'kabut', 'retak')
def _titik(o): return [o.matrix_world @ Vector(q) for q in o.bound_box]
def _keturunan(o): return [q for c in o.children for q in [c]+_keturunan(c)]
def _kotak(s, k, P): L = [layar(s, k, q) for q in P]; return min(q.x for q in L), max(q.x for q in L), min(q.y for q in L), max(q.y for q in L), min(q.z for q in L)
def _tertutup(s, dg, k, P, sendiri):
    """Bagian titik P yang terhalang benda lain, dan nama penghalangnya."""
    K = k.matrix_world.translation; n = 0; siapa = {}
    for p in P:
        a = K.copy(); d = p-a; jauh = d.length-.06; d.normalize()
        for _ in range(12):
            kena, lok, _n, _i, o, _m = s.ray_cast(dg, a, d, distance=max(.01, jauh-(a-K).length))
            if not kena: break
            if not o.visible_camera or o.name.split('.')[0].startswith(TEMBUS) or o in sendiri or len(o.data.polygons if o.type == 'MESH' else ()) and max(o.dimensions) < .05: a = lok+d*.01; continue
            n += 1; q = o.name.split('.')[0]; siapa[q] = siapa.get(q, 0)+1; break
    return n/max(1, len(P)), max(siapa, key=siapa.get) if siapa else ''
def periksa(film, i):
    """Daftar masalah bidikan ke-i, sebagai kalimat."""
    segarkan(); B._HIDUP.clear(); B._BT.clear(); a, z, fn = film.bd[i]; s = bersih(); gerak = fn(s); s.render.resolution_x, s.render.resolution_y = 540, int(540*film.rasio[1]/film.rasio[0]); k = s.camera; M = {}; kam = []; H = [o for o in s.objects if o.get('tokoh')]; muncul = {}; L = z-a
    kali = {}
    def catat(q, t): M.setdefault(q, t); kali[q] = kali.get(q, 0)+1
    for u in (.12, .3, .5, .7, .9, .2, .4, .6, .8):
        t = a+L*u; gerak(t); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); kam.append(np.array([*k.location, *(5*q for q in k.rotation_euler)]))
        for o in s.objects:
            if o.type != 'FONT' or o.matrix_world.to_scale().x < .9*o.get('ukur', 1.): continue
            q = o.data.body.strip(); muncul[q] = muncul.get(q, 0)+1; x0, x1, y0, y1, dz = _kotak(s, k, _titik(o))
            if dz <= 0: catat('Kata "%s" ada di belakang kamera' % q, t); continue
            if x0 < .015 or x1 > .985: catat('Kata "%s" terpotong tepi %s. Kecilkan, pendekkan, atau geser' % (q, 'kiri' if x0 < .015 else 'kanan'), t)
            if y1 > .985: catat('Kata "%s" terpotong tepi atas' % q, t)
            elif y0 < .16: catat('Kata "%s" terlalu bawah, tertutup tombol dan keterangan aplikasi' % q, t)
            if y1-y0 < .016 and y1-y0 > 0: catat('Kata "%s" terlalu kecil untuk dibaca di ponsel' % q, t)
            c = [Vector(v) for v in o.bound_box]; bx = [min(v.x for v in c), max(v.x for v in c)]; by = [min(v.y for v in c), max(v.y for v in c)]; zz = max(v.z for v in c); P = [o.matrix_world @ Vector((bx[0]+(bx[1]-bx[0])*e, by[0]+(by[1]-by[0])*f, zz)) for e in (.06, .2, .35, .5, .65, .8, .94) for f in (.3, .7)]; n, w = _tertutup(s, dg, k, P, {o, *_keturunan(o)})
            if n > .28: catat('Kata "%s" tertutup %s sebanyak %d persen' % (q, w, 100*n), t)
        for h in H:
            D = [q for q in _keturunan(h) if q.type == 'MESH' and not q.name.startswith(('ekor', 'lilit', 'simpul', 'gigi'))]
            if not D or h.matrix_world.to_scale().x < .05: continue
            B_ = max(D, key=lambda q: q.dimensions.x*q.dimensions.y*q.dimensions.z); x0, x1, y0, y1, dz = _kotak(s, k, _titik(B_)); cx, cy = (x0+x1)/2, (y0+y1)/2
            if dz <= 0 or not (.0 < cx < 1. and -.05 < cy < 1.): catat('Tokoh keluar layar', t); continue
            if y1-y0 < .05: catat('Tokoh terlalu kecil, cuma %d persen tinggi layar' % (100*(y1-y0)), t)
            c = [B_.matrix_world @ Vector(v) for v in B_.bound_box]; m = sum(c, Vector())/8; P = [m.lerp(v, .45) for v in c]+[m]; n, w = _tertutup(s, dg, k, P, {B_, h, *_keturunan(h)})
            if n > .6: catat('Tokoh tertutup %s' % w, t)
    if max(np.abs(kam[-1]-kam[0])) < .12 and L > .8: catat('Kamera hampir diam', a)
    for o in s.objects:
        if o.type == 'FONT' and muncul.get(o.data.body.strip(), 0) < 1: catat('Kata "%s" tidak pernah tampil penuh, mungkin muncul terlalu akhir' % o.data.body.strip(), z)
    return ['%.2f  %s' % (t, q) for q, t in M.items() if not q.startswith('Tokoh') or kali[q] > 1]   # sekelebat masih wajar
