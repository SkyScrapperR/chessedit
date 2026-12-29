"""Inti mesin: Layar (kumpulan benda satu gambar) dan Mesin (penggambar OpenGL).
Tiap gambar disusun dari beberapa sub gambar pada waktu yang sedikit berbeda, jadi blur gerak,
tepi halus, bayangan lembut, dan blur lensa muncul bersama."""
import math, sys
import numpy as np
import moderngl
from . import shader as sh
from .alat import *

TERANG0 = dict(warna='#cccccc', warna2=None, nyala=None, nyala2=None, kasar=.45, logam=0., lapis=0., pola=0, skala=1.,
               kain=0., alfa=1., isi=1.01, retak=0., tembus=0., cermin=0., gelom=1., rata=0., tekstur=None, bayang=True, tambah=False)
def bahan(**k):
    b = dict(TERANG0); b.update(k); return b


class Layar:
    """Satu keadaan dunia pada detik t. Naskah mengisinya lewat fungsi-fungsi di bawah."""
    def __init__(s, t, w, h):
        s.t = t; s.w, s.h = w, h; s.benda = []; s.lampu_ = []; s.panel_ = []; s.part = []; s.riak_ = []
        s.langit_ = (V(.01, .012, .02), V(.02, .022, .03), V(.004, .004, .005)); s.kabut_ = (V(0, 0, 0), 0., 0.)
        s.petak_ = np.zeros((8, 8, 4), 'f4'); s.cermin_y = None; s.redup_ = 1.
        s.bintang = 0.; s.awan = 0.; s.bulan_ = None
        s.kam = dict(mata=V(0, 8, 8), target=V(0, 0, 0), fov=40., miring=0., fokus=None, buka=0.)
        s.ef = dict(pajan=1., mekar=.55, garis=0., garis_warna=V(.4, .7, 1.), vinyet=.45, bulir=.035, ca=.0016, jenuh=1.05, kontras=.35,
                    kilat=V(0, 0, 0), bayang_w=V(0, 0, 0), terang_w=V(1, 1, 1), sabet=0., sabet_arah=(1, 0), hitam=0., ao=.55, tinta=0., tinta_w=V(.35, 0, .01), batas=1.1)
    # kamera
    def kamera(s, mata, target, fov=40., miring=0., fokus=None, buka=0.):
        """fokus: titik dunia (atau jarak) yang tajam. buka 0 = semua tajam, .02 halus, .05 kuat."""
        s.kam = dict(mata=np.array(mata, float), target=np.array(target, float), fov=fov, miring=miring, fokus=fokus, buka=buka)
    # benda
    def gambar(s, mesh, M=None, b=None, tint=None):
        """M: matriks 4x4 atau (n,4,4). tint: (r,g,b,alfa) pengali warna, boleh (n,4)."""
        M = np.eye(4) if M is None else np.asarray(M, float)
        if M.ndim == 2: M = M[None]
        n = len(M); T = np.ones((n, 4)) if tint is None else np.broadcast_to(np.asarray(tint, float), (n, 4)).copy()
        s.benda.append((mesh, M, b or bahan(), T))
    # cahaya
    def lampu(s, pos, warna_, kuat=1., jari=.25, arah=None, sudut=None, lembut=.6, bayang=False):
        """arah + sudut (derajat) membuat lampu sorot. bayang=True paling banyak 2 lampu; lampu bayang pertama juga membuat sinar di udara."""
        s.lampu_.append(dict(p=np.array(pos, float), c=warna(warna_)*kuat, r=jari, d=None if arah is None else np.array(arah, float)-np.array(pos, float), a=sudut or 40., l=lembut, b=bayang))
    def panel(s, arah, warna_, kuat=1., tajam=12.):
        """Cahaya studio yang tampak sebagai pantulan mengilap. arah = dari mana datangnya. tajam 4 lebar, 60 sempit."""
        d = np.array(arah, float); s.panel_.append((d/np.linalg.norm(d), warna(warna_)*kuat, tajam))
    def langit(s, atas, ufuk, bawah='#000000', kuat=1.): s.langit_ = (warna(atas)*kuat, warna(ufuk)*kuat, warna(bawah)*kuat)
    def bulan(s, arah, jari=2.2, warna_='#cfe0ff', kuat=3.):
        d = np.array(arah, float); s.bulan_ = (d/np.linalg.norm(d), math.radians(jari), warna(warna_)*kuat)
    def kabut(s, warna_, padat=.03, sinar=0.): s.kabut_ = (warna(warna_), padat, sinar)
    # partikel: P (n,3), ukuran, warna, sudut ; jenis 0 titik 1 garis 2 cincin 3 bintang
    def partikel(s, P, ukuran, warna_, jenis=0, sudut=0.):
        P = np.atleast_2d(P); n = len(P); a = np.zeros((n, 8), 'f4'); a[:, :3] = P; a[:, 3] = ukuran; a[:, 4:7] = warna_ if np.ndim(warna_) else warna(warna_); a[:, 7] = sudut
        s.part.append((jenis, a))
    def riak(s, x, z, umur, kuat=1.): s.riak_.append((x, z, umur, kuat))
    def sorot_petak(s, nama, warna_, kuat=1.):
        """Menyalakan petak papan. kuat 0..1 menutup warna petak, di atas 1 makin berpendar."""
        f, r = ord(nama[0])-97, int(nama[1])-1; c = warna(warna_); s.petak_[7-r, f] = (*c, kuat)
    def efek(s, **k):
        for a, b in k.items(): s.ef[a] = warna(b) if isinstance(b, str) else b
    # posisi layar 0..1 dari titik dunia (untuk memeriksa teks)
    def proyeksi(s, P):
        P = np.atleast_2d(P); VP = s.vp(); q = np.c_[P, np.ones(len(P))]@VP.T; return np.c_[(q[:, :2]/q[:, 3:4])*.5+.5, q[:, 3]]
    def vp(s):
        k = s.kam; return perspektif(k['fov'], s.w/s.h, .05, 400.)@lihat(k['mata'], k['target'], k['miring'])


class Mesin:
    def __init__(m, w=1080, h=1920, sampel=12, bayang=1536, rana=.5, fps=30, pantul=.5):
        m.w, m.h, m.n, m.rana, m.fps = w, h, sampel, rana, fps
        ctx = None; galat = []
        for k in ({}, {'backend': 'egl'}):
            if sys.platform.startswith('linux') is False and k: continue
            try: ctx = moderngl.create_standalone_context(**k); break
            except Exception as e: galat.append(str(e))
        if ctx is None: raise RuntimeError('OpenGL tidak bisa dibuka: '+' | '.join(galat)+'. Linux tanpa layar: apt install libegl1 libgl1-mesa-dri')
        m.c = ctx; m.info = ctx.info['GL_RENDERER']
        P = ctx.program
        m.p = P(vertex_shader=sh.VS, fragment_shader=sh.FS); m.pb = P(vertex_shader=sh.VS, fragment_shader=sh.FS_BAYANG)
        m.pl = P(vertex_shader=sh.VS_LATAR, fragment_shader=sh.FS_LATAR); m.pp = P(vertex_shader=sh.VS_PART, fragment_shader=sh.FS_PART)
        L = lambda f: P(vertex_shader=sh.VS_LAYAR, fragment_shader=f)
        m.ps, m.pc, m.pt, m.pn, m.pg, m.pa = map(L, (sh.FS_SUSUN, sh.FS_SALIN, sh.FS_TURUN, sh.FS_NAIK, sh.FS_GARIS, sh.FS_AKHIR))
        q = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4').tobytes()); m.q = q
        m.va = {p: ctx.vertex_array(p, [(q, '2f', 'in_p')]) for p in (m.pl, m.ps, m.pc, m.pt, m.pn, m.pg, m.pa)}
        m.qi = ctx.buffer(reserve=4000*32); m.vp = ctx.vertex_array(m.pp, [(q, '2f', 'in_p'), (m.qi, '4f 4f/i', 'q0', 'q1')])
        def T(w, h, d='f2', c=4): t = ctx.texture((w, h), c, dtype=d); t.repeat_x = t.repeat_y = False; return t
        def Z(w, h): t = ctx.depth_texture((w, h)); t.compare_func = ''; t.repeat_x = t.repeat_y = False; t.filter = (moderngl.NEAREST, moderngl.NEAREST); return t
        m.tw, m.tz = T(w, h), Z(w, h); m.fu = ctx.framebuffer([m.tw], m.tz)
        m.rw, m.rh = int(w*pantul), int(h*pantul); m.tr = T(m.rw, m.rh); m.fr = ctx.framebuffer([m.tr], ctx.depth_renderbuffer((m.rw, m.rh)))
        m.ta = T(w, h, 'f4'); m.fa = ctx.framebuffer([m.ta]); m.th = T(w, h); m.fh = ctx.framebuffer([m.th]); m.ta2 = T(w, h); m.fa2 = ctx.framebuffer([m.ta2])
        m.sh = [Z(bayang, bayang) for _ in range(2)]; m.fs = [ctx.framebuffer(depth_attachment=z) for z in m.sh]
        m.bl = []; a, b = w//2, h//2
        while min(a, b) > 8 and len(m.bl) < 7: t1, t2 = T(a, b), T(a, b); m.bl.append((t1, ctx.framebuffer([t1]), t2, ctx.framebuffer([t2]))); a, b = a//2, b//2
        m.fo = ctx.framebuffer([T(w, h, 'f1', 3)])
        m.tp = T(8, 8, 'f4'); m.tp.filter = (moderngl.NEAREST, moderngl.NEAREST); m.kosong = T(2, 2, 'f1'); m.mesh = {}; m.tex = {}
        m.ib = ctx.buffer(reserve=80*6000)
    # mesh: V (n,8) pos normal uv ; F (k,3)
    def _vao(m, me):
        if id(me) not in m.mesh or me.get('baru'):
            if id(me) in m.mesh: m.mesh[id(me)][0].write(np.asarray(me['v'], 'f4').tobytes()); me['baru'] = False
            else:
                vb = m.c.buffer(np.asarray(me['v'], 'f4').tobytes(), dynamic=True); ib = m.c.buffer(np.asarray(me['f'], 'i4').tobytes())
                def vao(p):
                    ada = [(n, f) for n, f in (('in_p', '3f'), ('in_n', '3f'), ('in_uv', '2f'))]
                    fm = ' '.join(f if n in p else ('%dx4' % int(f[0])) for n, f in ada); nm = [n for n, _ in ada if n in p]
                    im = ' '.join('4f' if n in p else '16x' for n in ('m0', 'm1', 'm2', 'm3', 'tint'))+'/i'; nn = [n for n in ('m0', 'm1', 'm2', 'm3', 'tint') if n in p]
                    return m.c.vertex_array(p, [(vb, fm, *nm), (m.ib, im, *nn)], ib)
                m.mesh[id(me)] = (vb, vao(m.p), vao(m.pb), me); me['baru'] = False
        return m.mesh[id(me)]
    def _tex(m, a):
        if id(a) not in m.tex:
            t = m.c.texture((a.shape[1], a.shape[0]), a.shape[2], a[::-1].tobytes() if a.dtype == np.uint8 else a[::-1].astype('f4').tobytes(), dtype='f1' if a.dtype == np.uint8 else 'f4')
            t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); m.tex[id(a)] = (t, a)
        return m.tex[id(a)][0]
    @staticmethod
    def u(p, n, v):
        if n not in p: return
        x = p[n]
        if isinstance(v, np.ndarray) and v.dtype != np.float32: v = v.astype('f4')
        if isinstance(v, np.ndarray): x.write(v.tobytes())
        else: x.value = v
    def _inst(m, M, T):
        a = np.empty((len(M), 20), 'f4'); a[:, :16] = np.transpose(M, (0, 2, 1)).reshape(-1, 16); a[:, 16:] = T; m.ib.write(a.tobytes()); return len(M)
    def _sama(m, p, s, i, acak):
        u = m.u; k = s.kam; u(p, 'uKam', k['mata'])
        n = len(s.lampu_[:6]); u(p, 'uNL', n); LP = np.zeros((6, 4)); LC = np.zeros((6, 4)); LD = np.zeros((6, 4)); LI = np.zeros(6); LC[:, 3] = -1; LD[:, 3] = -2
        for j, l in enumerate(s.lampu_[:6]):
            LP[j] = (*l['p'], l['r']); LC[j] = (*l['c'], l.get('i', -1))
            if l['d'] is not None: d = l['d']/np.linalg.norm(l['d']); co = math.cos(math.radians(l['a'])); LD[j] = (*d, co); LI[j] = math.cos(math.radians(l['a']*(1-l['l'])))
        for a, b in (('uLP', LP), ('uLC', LC), ('uLD', LD), ('uLI', LI)): u(p, a, b)
        ED = np.zeros((6, 4)); EC = np.zeros((6, 3))
        for j, (d, c, t) in enumerate(s.panel_[:6]): ED[j] = (*d, t); EC[j] = c
        u(p, 'uNE', len(s.panel_[:6])); u(p, 'uED', ED); u(p, 'uEC', EC)
        for a, b in zip(('uLangit', 'uUfuk', 'uBawah'), s.langit_): u(p, a, b)
        u(p, 'uT', float(s.t)); u(p, 'uAcak', float(acak))
    def _bahan(m, p, b):
        u = m.u; c = warna(b['warna']); u(p, 'uCol', c); u(p, 'uCol2', c*.5 if b['warna2'] is None else warna(b['warna2']))
        z = np.zeros(3); u(p, 'uEmi', z if b['nyala'] is None else warna(b['nyala'])); u(p, 'uEmi2', z if b['nyala2'] is None else warna(b['nyala2']))
        for a, n in (('uKasar', 'kasar'), ('uLogam', 'logam'), ('uLapis', 'lapis'), ('uSkala', 'skala'), ('uKain', 'kain'), ('uAlpha', 'alfa'), ('uIsi', 'isi'), ('uRetak', 'retak'), ('uTembus', 'tembus'), ('uCermin', 'cermin'), ('uGelom', 'gelom'), ('uRata', 'rata')): u(p, a, float(b[n]))
        u(p, 'uPat', int(b['pola']))
        (m._tex(b['tekstur']) if b['tekstur'] is not None else m.kosong).use(3)
    def _gambar(m, p, VP, s, lewat, mata):
        c = m.c; k = 1 if p is m.p else 2; m.u(p, 'uVP', VP.T)
        op = [x for x in s.benda if x[2]['alfa'] >= 1 and x[2]['pola'] not in (10,) and not x[2]['tambah']]; tr = [x for x in s.benda if not (x[2]['alfa'] >= 1 and x[2]['pola'] not in (10,) and not x[2]['tambah'])]
        jarak = lambda x: np.linalg.norm(x[1][:, :3, 3].mean(0)-mata); op.sort(key=jarak); tr.sort(key=jarak, reverse=True)
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND)
        def satu(x):
            me, M, b, T = x
            if lewat != 'utama': me = me.get('ringan', me)
            v = m._vao(me); n = m._inst(M, T); m._bahan(p, b); v[k].render(moderngl.TRIANGLES, instances=n)
        for x in op:
            if lewat == 'bayang' and not x[2]['bayang']: continue
            if lewat == 'pantul' and x[2]['cermin'] > 0: continue
            satu(x)
        if lewat != 'bayang':
            m.fu.depth_mask = m.fr.depth_mask = False
            c.enable(moderngl.BLEND)
            for x in tr:
                if lewat == 'pantul' and x[2]['cermin'] > 0: continue
                c.blend_func = (moderngl.ONE, moderngl.ONE) if (x[2]['pola'] == 10 or x[2]['tambah']) else (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA); satu(x)
            if s.part:
                c.blend_func = (moderngl.ONE, moderngl.ONE); kk = s.kam; R = lihat(kk['mata'], kk['target'], kk['miring'])[:3, :3]; at = R[1].copy(); 
                if lewat == 'pantul': at[1] *= -1
                m.u(m.pp, 'uVP', VP.T); m.u(m.pp, 'uKn', R[0]); m.u(m.pp, 'uAt', at)
                for j, a in s.part:
                    m.u(m.pp, 'uJenis', j); a = a[:4000]; m.qi.write(a.tobytes()); m.vp.render(moderngl.TRIANGLE_STRIP, instances=len(a))
            m.fu.depth_mask = m.fr.depth_mask = True; c.disable(moderngl.BLEND)
    def _satu(m, s, i, acak):
        c = m.c; k = s.kam; r = np.random.RandomState(i*7+3)
        # bayangan
        bi = 0; SM = np.zeros((2, 4, 4)); SM[:] = np.eye(4)
        for l in s.lampu_[:6]:
            l['i'] = -1
            if l['b'] and bi < 2:
                a, b = r.rand()*6.283, math.sqrt(r.rand()); d = l['d'] if l['d'] is not None else -l['p']; dn = d/np.linalg.norm(d)
                e1 = np.cross(dn, [0.3, .9, .2]); e1 /= np.linalg.norm(e1); e2 = np.cross(dn, e1); q = l['p']+(e1*math.cos(a)+e2*math.sin(a))*b*l['r']
                jd = np.linalg.norm(d); SM[bi] = perspektif(min(2*l['a']+4, 150) if l['d'] is not None else 100, 1., max(.05, jd*.04), jd*3.5+6)@lihat(q, l['p']+d)
                m.fs[bi].use(); m.fs[bi].clear(depth=1.); m._gambar(m.pb, SM[bi], s, 'bayang', q); l['i'] = bi; bi += 1
        p = m.p; m._sama(p, s, i, acak); m.u(p, 'uSM', np.transpose(SM, (0, 2, 1))); m.u(p, 'uRes', (float(m.w), float(m.h)))
        for n, j in (('uSh0', 0), ('uSh1', 1), ('uPantul', 2), ('uTex', 3), ('uPetak', 4)): m.u(p, n, j)
        m.tp.write(s.petak_[::1].astype('f4').tobytes()); m.tp.use(4)
        R = np.zeros((6, 4)); 
        for j, x in enumerate(s.riak_[-6:]): R[j] = x
        m.u(p, 'uRiak', R); m.u(p, 'uNRiak', min(6, len(s.riak_)))
        Vw = lihat(k['mata'], k['target'], k['miring']); jx, jy = (r.rand(2)-.5)*2/np.array([m.w, m.h]); J = geser(jx, jy, 0)
        VP = J@perspektif(k['fov'], m.w/m.h, .05, 400.)@Vw
        def latar(iv, mata):
            pl = m.pl; c.disable(moderngl.DEPTH_TEST); m.u(pl, 'uIVP', iv.T); m.u(pl, 'uKam', mata); ED = np.zeros((6, 4)); EC = np.zeros((6, 3)); m.u(pl, 'uNE', 0); m.u(pl, 'uED', ED); m.u(pl, 'uEC', EC)
            for a, b in zip(('uLangit', 'uUfuk', 'uBawah'), s.langit_): m.u(pl, a, b)
            m.u(pl, 'uT', float(s.t)); m.u(pl, 'uBintang', float(s.bintang)); m.u(pl, 'uAwan', float(s.awan))
            bu = s.bulan_; m.u(pl, 'uBulan', V(0, 0, 0, 0) if bu is None else V(*bu[0], bu[1])); m.u(pl, 'uBulanW', V(0, 0, 0) if bu is None else bu[2]); m.va[pl].render(moderngl.TRIANGLE_STRIP)
        # pantulan lantai
        cy = s.cermin_y
        if cy is None and any(x[2]['cermin'] > 0 for x in s.benda): cy = 0.
        if cy is not None:
            Mr = np.diag([1, -1, 1, 1.]); Mr[1, 3] = 2*cy; mata = k['mata'].copy(); mata[1] = 2*cy-mata[1]; VR = VP@Mr
            m.fr.use(); m.fr.clear(); latar(np.linalg.inv(VR), mata); m.sh[0].use(0); m.sh[1].use(1); m.tw.use(2); m.u(p, 'uCerminLewat', 1); m.u(p, 'uYcermin', cy); m.u(p, 'uKam', mata); m._gambar(p, VR, s, 'pantul', mata); m.u(p, 'uKam', k['mata'])
        m.fu.use(); m.fu.clear(); iv = np.linalg.inv(VP); latar(iv, k['mata']); m.sh[0].use(0); m.sh[1].use(1); m.tr.use(2); m.u(p, 'uCerminLewat', 0); m._gambar(p, VP, s, 'utama', k['mata'])
        # susun ke penampung
        q = m.ps; m._sama(q, s, i, acak); m.tw.use(0); m.tz.use(1); m.sh[0].use(2)
        for n, j in (('uW', 0), ('uZ', 1), ('uSh0', 2)): m.u(q, n, j)
        maju = -Vw[2, :3]; f = k['fokus']; f = np.linalg.norm(k['target']-k['mata']) if f is None else (float(f) if np.ndim(f) == 0 else float(np.dot(np.array(f)-k['mata'], maju)))
        m.u(q, 'uIVP', iv.T); m.u(q, 'uSM0', SM[0].T); m.u(q, 'uMaju', maju); m.u(q, 'uRes', (float(m.w), float(m.h))); m.u(q, 'uFokus', max(f, .05)); m.u(q, 'uBuka', float(k['buka'])); m.u(q, 'uAO', float(s.ef['ao'])); m.u(q, 'uJauh', 60.)
        kb = s.kabut_; m.u(q, 'uKabut', V(*kb[0], kb[1])); l0 = next((l for l in s.lampu_[:6] if l.get('i') == 0), None); m.u(q, 'uSinar', float(kb[2]) if l0 else 0.)
        if l0:
            d = l0['d']; m.u(q, 'uL0P', V(*l0['p'], l0['r'])); m.u(q, 'uL0C', V(*l0['c'], 0)); m.u(q, 'uL0D', V(*(d/np.linalg.norm(d)), math.cos(math.radians(l0['a']))) if d is not None else V(0, 0, 0, -2)); m.u(q, 'uL0I', math.cos(math.radians(l0['a']*(1-l0['l']))))
        m.fh.use(); c.disable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); m.va[q].render(moderngl.TRIANGLE_STRIP)
    def gambar(m, fungsi, t, sampel=None, t2=None, lebur=0.):
        """Menggambar satu frame. fungsi(Layar) mengisi dunia. Mengembalikan array (h,w,3) uint8."""
        c = m.c; n = sampel or m.n; m.fa.clear(); akhir = None
        for i in range(n):
            # detik sub gambar: rana terbuka sesudah t
            a = (i*.61803398875) % 1.; ts = t+(i+.5)/n*m.rana/m.fps if n > 1 else t
            s = Layar(ts, m.w, m.h); fungsi(s)
            if i == n//2 or akhir is None: akhir = s
            m._satu(s, i, i)
            m.fa.use(); c.enable(moderngl.BLEND); c.blend_func = (moderngl.ONE, moderngl.ONE); c.disable(moderngl.DEPTH_TEST); m.th.use(0); m.u(m.pc, 'uW', 0); m.u(m.pc, 'uK', 1./n); m.va[m.pc].render(moderngl.TRIANGLE_STRIP); c.disable(moderngl.BLEND)
        e = akhir.ef; S = moderngl.TRIANGLE_STRIP
        # mekar cahaya
        sm = m.ta
        for j, (t1, f1, t2_, f2) in enumerate(m.bl):
            f1.use(); sm.use(0); m.u(m.pt, 'uW', 0); m.u(m.pt, 'uPx', (.75/sm.width, .75/sm.height)); m.u(m.pt, 'uBatas', float(e['batas']) if j == 0 else 0.); m.va[m.pt].render(S); sm = t1
        for j in range(len(m.bl)-2, -1, -1):
            t1, f1, t2_, f2 = m.bl[j]; bw = m.bl[j+1][0]; f1.use(); c.enable(moderngl.BLEND); c.blend_func = (moderngl.ONE, moderngl.ONE); bw.use(0); m.u(m.pn, 'uW', 0); m.u(m.pn, 'uPx', (1./bw.width, 1./bw.height)); m.va[m.pn].render(S); c.disable(moderngl.BLEND)
        g = m.bl[2]
        if e['garis'] > 0:
            m.bl[3][3].use(); m.bl[2][0].use(0); m.u(m.pg, 'uW', 0); m.u(m.pg, 'uPx', .012); m.va[m.pg].render(S); g3 = m.bl[3][2]
        else: g3 = m.kosong
        m.fo.use(); q = m.pa; m.ta.use(0); m.bl[0][0].use(1); g3.use(2); m.kosong.use(3)
        for a, b in (('uW', 0), ('uB', 1), ('uG', 2), ('uS2', 3)): m.u(q, a, b)
        for a, b in (('uPajan', 'pajan'), ('uMekar', 'mekar'), ('uGaris', 'garis'), ('uVinyet', 'vinyet'), ('uBulir', 'bulir'), ('uCA', 'ca'), ('uJenuh', 'jenuh'), ('uKontras', 'kontras'), ('uSabet', 'sabet'), ('uHitam', 'hitam'), ('uTinta', 'tinta')): m.u(q, a, float(e[b]))
        m.u(q, 'uMekar', float(e['mekar'])/3.); m.u(q, 'uLebur', 0.)
        k = e['kilat']; m.u(q, 'uKilat', np.ones(3)*k if np.ndim(k) == 0 else np.array(k, float)); m.u(q, 'uBayangW', np.array(e['bayang_w'], float)); m.u(q, 'uTerangW', np.array(e['terang_w'], float)); m.u(q, 'uGarisW', np.array(e['garis_warna'], float)); m.u(q, 'uTintaW', np.array(e['tinta_w'], float))
        m.u(q, 'uSabetA', tuple(map(float, e['sabet_arah']))); m.u(q, 'uT', float(t)); m.u(q, 'uRes', (float(m.w), float(m.h))); m.va[q].render(S)
        return np.frombuffer(m.fo.read(components=3), 'u1').reshape(m.h, m.w, 3)[::-1]
