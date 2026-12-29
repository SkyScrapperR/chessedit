"""Kata sebagai benda di dunia. Huruf punya tebal, tepi miring, dan bahan. Bukan tempelan di layar."""
import os
import numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from .bentuk import ekstrusi
from .inti import bahan
from .alat import *
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'font')
FONT = dict(ukir='CinzelDecorative-Bold.ttf', indah='GreatVibes-Regular.ttf', tebal='BebasNeue-Regular.ttf', roman='PlayfairDisplaySC-Bold.ttf', ramping='CormorantSC-Bold.ttf', gotik='PirataOne-Regular.ttf')

@lru_cache(256)
def kata(teks, font='roman', tebal=.16, spasi=.04, lengkung_=0.):
    """(mesh, tekstur, lebar). Tinggi huruf besar = 1, alas di y=0, tengah di x=0. lengkung_ derajat: melengkung ke atas."""
    f = ImageFont.truetype(os.path.join(DIR, FONT.get(font, font)), 200); b = f.getbbox('H'); cap = b[3]-b[1]; sp = int(cap*spasi); x = 60; g = []
    for i, c in enumerate(teks):
        g.append((x, c)); x += f.getlength(teks[:i+1]+' ')-f.getlength(teks[:i]+' ')+sp if font != 'indah' else 0
    if font == 'indah': g = [(60, teks)]; x = 60+f.getlength(teks)
    w = int(x+60); h = int(cap*2.5); y0 = int(cap*1.65)-b[3]; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for q, c in g: d.text((q, y0), c, font=f, fill=255)
    m = np.asarray(im)/255.; isi = np.where(m.max(0) > .5)[0]
    if not len(isi): raise ValueError('Teks kosong')
    k0, k1 = isi[0], isi[-1]; m = m[:, max(0, k0-14):k1+15]; me, tx = ekstrusi(m, 1/cap, tebal, rentang=cap*(.045 if font == 'indah' else .085), asal=(m.shape[1]/2, int(cap*1.65)), tol=.28)
    L = m.shape[1]/cap
    if lengkung_:
        a = np.radians(lengkung_); R = L/a; v = me['v']; th = v[:, 0]/R; r = R+v[:, 1]; nx, ny = v[:, 3].copy(), v[:, 4].copy(); v[:, 0] = r*np.sin(th); v[:, 1] = r*np.cos(th)-R; v[:, 3] = nx*np.cos(th)+ny*np.sin(th); v[:, 4] = -nx*np.sin(th)+ny*np.cos(th)
    return me, tx, L

GAYA = dict(
    emas=dict(warna='#f2c14e', warna2='#6b430f', logam=1., kasar=.24, skala=.9),
    perak=dict(warna='#e8edf5', warna2='#5a6170', logam=1., kasar=.2, skala=.9),
    gading=dict(warna='#f3eadb', warna2='#9c8a6c', kasar=.35, lapis=.5, skala=.9),
    batu=dict(warna='#8b8a88', warna2='#3b3a3a', kasar=.85, skala=.7),
    hitam=dict(warna='#101014', warna2='#050506', kasar=.2, lapis=1., skala=.9),
    merah=dict(warna='#a3121b', warna2='#3f0508', kasar=.3, lapis=.8, skala=.9),
    neon=dict(warna='#ffffff', warna2='#20304a', nyala='#9fd8ff', kasar=.5, skala=.6),
    bara=dict(warna='#ffcf9a', warna2='#7a2200', nyala='#ff7a26', kasar=.5, skala=.6),
)
def tulis(s, teks, M, tinggi=.6, gaya='emas', font='roman', isi=1.01, tebal=.16, lengkung_=0., spasi=.04, lebar=None, terang=1., **ubah):
    """Menaruh kata di dunia. M menempatkan titik tengah alas huruf; huruf menghadap +z.
    isi 0..1 = tersingkap dari kiri. lebar = paksa lebar dunia. Rebah di lantai: susun(geser(..), putar('x',-90))."""
    me, tx, L = kata(teks, font, tebal, spasi, lengkung_); k = tinggi if lebar is None else lebar/L
    if isi <= 0: return L*k
    b = bahan(pola=4, tekstur=tx, isi=isi, **{**GAYA[gaya], **ubah}); s.gambar(me, susun(M, besar(k)), b, (terang, terang, terang, 1))
    s.__dict__.setdefault('catatan', []).append((teks, susun(M, besar(k)), L, isi)); return L*k
