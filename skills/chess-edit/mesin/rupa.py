"""rupa: wajah tiap video. Bahan buah dan papan, gaya huruf, dan warna akhir. Ditulis di naskah: film.rupa = dict(buah='kaca', huruf='poster', gaya='pudar').

Bagian daftarnya jalan tanpa Blender."""
BUAH = dict(marmer='marmer gading lawan batu hitam', porselen='porselen putih lawan hitam retak emas', kaca='kaca susu lawan kaca asap', kayu='kayu maple lawan kayu gelap', logam='perak lawan perunggu tua', lahar='es lawan batu yang retak menyala', kertas='kertas polos lawan arang', cahaya='putih bersih lawan hitam bertepi cahaya', giok='giok pucat lawan batu merah tua', tanah='tanah liat terang lawan tanah bakar')
HURUF = dict(ukir='huruf ukir emas dengan tulisan tangan', gotik='huruf patah patah abad tengah', poster='huruf tegak rapat, besar dan rata', koran='huruf buku klasik', neon='huruf menyala seperti papan lampu', sunyi='huruf tipis tanpa kilau')
GAYA = dict(sinema='hangat di terang, biru di gelap', pudar='foto lama, hitamnya terangkat', satu_warna='hitam putih, hanya warna tokoh yang tersisa', dingin='biru baja', bara='jingga pekat dan hitam dalam', kontras='warna tipis, kontras keras', mimpi='lembut dan terang, pinggirnya mekar', malam='hijau toska di bayangan, merah muda di terang')
AWAL = dict(langit='papan dari atas', rendah='sejajar papan, menatap barisan lawan', sisi='dari samping papan', tokoh='dekat di belakang tokoh lalu mundur', sudut='dari pojok papan, menukik')
def cek(r):
    import difflib
    for k, D in (('buah', BUAH), ('huruf', HURUF), ('gaya', GAYA)):
        if k in r and r[k] not in D: q = difflib.get_close_matches(str(r[k]), D, 1, .5); raise ValueError('rupa %s=%r tidak ada.%s Pilih: %s' % (k, r[k], ' Maksudmu %r?' % q[0] if q else '', ', '.join(D)))
    return r
# nama huruf besar, huruf kecil, tebal, logam, warna besar, warna kecil, pijar, kapital hias, pengali tinggi, pengali tinggi kecil
_H = dict(ukir=('CinzelDecorative-Bold', 'GreatVibes-Regular', None, 1., None, None, 1., 1., 1.), gotik=('PirataOne-Regular', 'PirataOne-Regular', .03, .2, '#f2ead8', '#e6dcc4', .5, 1.22, .62), poster=('BebasNeue-Regular', 'BebasNeue-Regular', .012, 0., '#ffffff', '#ffffff', 1.5, 1.45, .50), koran=('PlayfairDisplaySC-Bold', 'PlayfairDisplaySC-Bold', .02, 0., '#fff4de', '#f0dfc0', 1.1, 1.05, .50), neon=('BebasNeue-Regular', 'GreatVibes-Regular', .012, 0., 'ut', '#eef4ff', 4.2, 1.35, 1.), sunyi=('CormorantSC-Bold', 'CormorantSC-Bold', .008, 0., '#f6f1ea', '#ddd6cc', 1.3, 1.05, .52))
def huruf_kini(film): return _H[(getattr(film, 'rupa', None) or {}).get('huruf', 'ukir')]
def pasang(film):
    """Ganti resep bahan buah dan papan sesuai rupa film. Dipanggil sebelum tiap adegan dibangun."""
    from . import dasar as A, papan as P
    from .dasar import Bahan, hexa
    r = getattr(film, 'rupa', None) or {}; n = cek(r).get('buah', 'marmer'); w = film.tokoh.warna if film.tokoh else '#d3141a'; R = A._RESEP
    if not hasattr(A, '_ASLI'): A._ASLI = {k: R[k] for k in ('putih', 'hitam', 'petak_terang', 'petak_gelap', 'kayu')}
    R.update(A._ASLI)
    if n == 'marmer': return
    def urat(b, a, c, lebar=.02, skala=2.2, kuat=1.):
        v = b.derau(skala, 9, .7, 3.); u = b.mat('SUBTRACT', 1., b.rentang(b.mat('ABSOLUTE', b.mat('SUBTRACT', v, .5)), 0, lebar)); return b.campur(b.mat('MULTIPLY', u, kuat), a, c), u
    def bawah(b, a, c, sk=5.): return b.campur(b.rentang(b.derau(sk, 9, .62, .8), .35, .7), a, c)
    def tepi(b, warna, kuat, pangkat=3.):
        l = b.n('ShaderNodeLayerWeight'); l.inputs[0].default_value = .35; b.atur('Emission Color', hexa(warna)); b.ke(b.mat('MULTIPLY', b.mat('POWER', l.outputs['Facing'], pangkat), kuat), 'Emission Strength')
    def porselen_p(): b = Bahan('putih', '#f6f5f1', .06, Coat_Weight=.8, Coat_Roughness=.03); b.ke(urat(b, '#f6f5f1', '#2f62b8', .012, 1.6)[0], 'Base Color'); return b
    def porselen_h(): b = Bahan('hitam', '#0b0c10', .1, Coat_Weight=.8, Coat_Roughness=.03); c, u = urat(b, '#0b0c10', '#e0a038', .02, 1.8); b.ke(c, 'Base Color'); b.ke(u, 'Metallic'); return b
    def kaca(nm, a, em, k): return lambda: Bahan(nm, a, .16, 0., Transmission_Weight=.55, IOR=1.4, Subsurface_Weight=.3, Coat_Weight=.6, Emission_Color=em, Emission_Strength=k)
    def kayu(nm, a, c): 
        def f(): b = Bahan(nm, a, .34, Coat_Weight=.45, Coat_Roughness=.12); d = b.derau(3.4, 9, .6, 2., b.koor('Object', (3, 3, .5))); b.ke(b.campur(b.rentang(d, .38, .62), a, c), 'Base Color'); b.tonjol(d, .06, .01); return b
        return f
    def logam(nm, a, c, r_):
        def f(): b = Bahan(nm, a, r_, 1.); b.ke(bawah(b, a, c), 'Base Color'); b.ke(b.rentang(b.derau(9, 8, .65), .3, .7, r_*.7, r_*1.7), 'Roughness'); return b
        return f
    def es_(): b = Bahan('putih', '#d8f1ff', .12, 0., Transmission_Weight=.3, Subsurface_Weight=.5, Coat_Weight=.5, Emission_Color='#8fd4ff', Emission_Strength=.10); b.p.inputs['Subsurface Radius'].default_value = (.03, .08, .12); b.ke(urat(b, '#dcf3ff', '#5fb4e8', .03, 2.6)[0], 'Base Color'); return b
    def lahar(): b = Bahan('hitam', '#0c0a0a', .62); c, u = urat(b, '#0c0a0a', '#ff5a10', .014, 1.5); b.ke(c, 'Base Color'); b.atur('Emission Color', hexa('#ff4a08')); b.ke(b.mat('MULTIPLY', u, 3.4), 'Emission Strength'); b.tonjol(b.derau(8, 9, .7), .5, .03); return b
    def polos(nm, a, c, r_, **k):
        def f(): b = Bahan(nm, a, r_, **k); b.ke(bawah(b, a, c, 7.), 'Base Color'); b.tonjol(b.derau(38, 6, .7), .16, .01); return b
        return f
    def cahaya(nm, a, warna, k):
        def f(): b = Bahan(nm, a, .3, Coat_Weight=.4); tepi(b, warna, k, 2.6); return b
        return f
    terang_gelap = lambda a, a2, a3, g, g2, g3: dict(petak_terang=P._petak(a, a2, a3), petak_gelap=P._petak(g, g2, g3))
    D = dict(
        porselen=dict(putih=porselen_p, hitam=porselen_h, kayu=polos('kayu', '#e8e6e0', '#c9ccd4', .15), **terang_gelap('#e9ebee', '#ccd3de', '#3f6fb8', '#233a63', '#16264a', '#8fb0e6')),
        kaca=dict(putih=kaca('putih', '#eef6ff', '#ffffff', .22), hitam=kaca('hitam', '#23262e', w, .10), kayu=logam('kayu', '#3a3e46', '#1c1f24', .2), **terang_gelap('#b9c8d6', '#93a6b8', '#ffffff', '#1c2430', '#0e141c', '#54708c')),
        kayu=dict(putih=kayu('putih', '#e2b878', '#b98544'), hitam=kayu('hitam', '#35190c', '#170a05'), kayu=kayu('kayu', '#4a2411', '#241007'), **terang_gelap('#d9b078', '#b98b50', '#7a5228', '#5a3018', '#3c1e0e', '#a0683a')),
        logam=dict(putih=logam('putih', '#d6dae2', '#8e96a4', .2), hitam=logam('hitam', '#7a4a26', '#2f6f62', .3), kayu=logam('kayu', '#2a2622', '#100e0c', .4), **terang_gelap('#a8a49c', '#86827a', '#d8c08a', '#2c2a28', '#1a1816', '#8a5a30')),
        lahar=dict(putih=es_, hitam=lahar, kayu=polos('kayu', '#1a1414', '#0a0808', .7), **terang_gelap('#9fb8c8', '#6f8c9e', '#e8f8ff', '#1a1212', '#0c0808', '#c23a0c')),
        kertas=dict(putih=polos('putih', '#f4eee0', '#ddd2ba', .92), hitam=polos('hitam', '#26262a', '#131315', .95), kayu=polos('kayu', '#c9b48c', '#a08a62', .9), **terang_gelap('#efe6d0', '#dccfb2', '#b8a67e', '#8a7a62', '#6c5e4a', '#4a3f30')),
        cahaya=dict(putih=cahaya('putih', '#f4f6fa', '#ffffff', 1.2), hitam=cahaya('hitam', '#08080c', w, 5.), kayu=polos('kayu', '#101116', '#08090c', .3), **terang_gelap('#8a93a4', '#6d7688', '#ffffff', '#0c0e14', '#06070a', w)),
        giok=dict(putih=lambda: Bahan('putih', '#cfe8cf', .14, Subsurface_Weight=.5, Coat_Weight=.6), hitam=polos('hitam', '#4a0f14', '#22060a', .18, Coat_Weight=.6), kayu=logam('kayu', '#b88a3c', '#5a3a10', .3), **terang_gelap('#c8d8bc', '#9fb698', '#5f8f6a', '#5a1a1e', '#360c12', '#c08040')),
        tanah=dict(putih=polos('putih', '#e6cfae', '#c8a880', .8), hitam=polos('hitam', '#7a3018', '#43160a', .78), kayu=polos('kayu', '#8a5a3a', '#5a3620', .85), **terang_gelap('#dcc3a0', '#bfa07a', '#8a6a48', '#9a4a28', '#6e3018', '#d89060')))
    R.update(D[n])
def warna_akhir(x, gaya, aksen='#d3141a'):
    """Gambar akhir (tinggi, lebar, 3) nilai 0 sampai 1 sesudah pasca biasa."""
    import numpy as np
    if gaya in (None, 'sinema'): return x
    l = (x @ np.array([.2126, .7152, .0722], 'f4'))[..., None]; campur = lambda s: l+(x-l)*s; f = lambda *v: np.array(v, 'f4')
    if gaya == 'pudar': y = campur(.62); y = .075+y*.86; return y*f(1.03, 1., .92)+f(.012, .004, .02)*(1-l)
    if gaya == 'satu_warna':
        a = f(*(int(aksen[i:i+2], 16)/255 for i in (1, 3, 5))); a = a/max(1e-3, float(np.linalg.norm(a-a.mean()))); c = x-x.mean(2, keepdims=True); d = (c*(a-a.mean())).sum(2, keepdims=True)/(np.linalg.norm(c, axis=2, keepdims=True)*float(np.linalg.norm(a-a.mean()))+1e-3); m = np.clip((d-.80)/.14, 0, 1)*np.clip((np.linalg.norm(c, axis=2, keepdims=True)-.14)/.12, 0, 1); g = np.clip(l+.16*(l-.5)*(1-np.abs(2*l-1)), 0, 1)*f(1., .985, .96); return g*(1-m)+(l+(x-l)*1.25)*m
    if gaya == 'dingin': y = campur(.74); return y*f(.90, 1., 1.10)+f(.0, .012, .035)*(1-l)
    if gaya == 'bara': y = campur(1.08); return np.clip(y-.02, 0, 1)**1.10*f(1.10, .97, .80)+f(.02, .0, -.01)*l
    if gaya == 'kontras': y = campur(.48); return y+.30*(y-.5)*(1-np.abs(2*np.clip(y, 0, 1)-1))
    if gaya == 'mimpi':
        from .pasca import blur
        b = blur(np.ascontiguousarray(x), 26*x.shape[1]/1080); y = 1-(1-x)*(1-.42*b); y = l+(y-l)*.9; return y*f(1.02, .99, 1.02)
    if gaya == 'malam': y = campur(.92); return y+f(-.02, .035, .03)*(1-l)**2+f(.05, -.012, .03)*l
    return x
